"""
Website-compatible implementation of the two-state kinetics memristor model.

Source of truth (read-only reference):
    twostate_code/D4_Luisier_IOP_deterministic_twostate.py

State kinetics (forward SET and backward RESET fluxes act at every voltage):
    dw/dt = kf*(1 - w)**p_set - kr*w**p_reset
    kf = k_attempt*exp(-(Eset   - alpha*q*V)/(k_B*T))
    kr = k_attempt*exp(-(Ereset + alpha*q*V)/(k_B*T))
advanced with one explicit-Euler step per time step and clipped to [0, 1].

This module reproduces the numerical behaviour of that script exactly
(Euler update, clipping, polarity-selected ideality factor, linear HRS/LRS
current blend, current floor). The previous model (separate SET/RESET
expressions selected by the sign of V) has been removed; see
documentation/CHANGES_FROM_ORIGINAL.md. Differences from the reference script
are purely structural and are listed there:

  * parameters are passed in as a dict instead of module globals;
  * the empirical and ab initio ("_fp") variants are run as two calls of the
    same function with different (alpha, Eset, Ereset) instead of one loop;
  * pure-Python `math` replaces numpy scalar calls (no numpy needed in the
    browser; equivalence is verified in validation/test_model_equivalence.py);
  * `alpha` is a direct input (Table S2 values), as in the reference script;
  * the unused stochastic draw `np.random.normal` in the reference script
    (whose result was discarded) and all plotting code are omitted;
  * non-finite results are detected and reported (the arithmetic itself is
    unchanged, an exp overflow still yields inf exactly as numpy does).

The module has NO third-party dependencies, so it runs unchanged in CPython
(Windows/Linux/macOS) and in the browser via Pyodide.
"""

from __future__ import annotations

import math
import random

MODEL_VERSION = "2.1.0"

# ---------------------------------------------------------------------------
# Reference values, transcribed from
# twostate_code/D4_Luisier_IOP_deterministic_twostate.py, which holds the D4
# Gra/h-BN/Gra parameters of Supplementary Table S2.
# Line numbers refer to that file.  Units are given ONLY where the source
# states them; "" means "not stated in source" (to be added by author).
# ---------------------------------------------------------------------------
Q_ORIG = 1.602e-19                   # line 16 (C); converts alpha (eV/J) to eV/V

ORIGINAL_DEFAULTS = {
    # shared parameters
    "k_B": 8.617e-5,                 # line 13 (eV/K)
    "T": 300.0,                      # line 14 (K)
    "q": Q_ORIG,                     # line 16
    "k_attempt": 45e12,              # line 21 (Hz), Table S2
    "Is": 5.0e-9,                    # line 24
    "n_set": 16.280,                 # line 25
    "n_reset": 15.0,                 # line 26
    "vt": 0.026,                     # line 27
    "Go": 0.05e-2,                   # line 15 (G0); N_channels = 1 ignored (decision B1)
    "p_set": 9.0,                    # line 58, Table S2
    "p_reset": 0.8,                  # line 59, Table S2
    "w_init": 0.0,                   # line 55
    "current_floor": 1e-11,          # line 114 (visualisation only, decision B9)
    # stimulus / numerical settings
    "V_max": 4.0,                    # line 41
    "freq": 1e3,                     # line 33
    "num_cycles": 40,                # line 34
    "pts_per_cycle": 1000,           # line 37
}

VARIANT_DEFAULTS = {
    # free (fitted) model: lines 19, 50, 51
    "empirical": {
        "alpha": 5.35e18,            # eV/J, alpha*q = 0.857 eV/V
        "Eset": 3.1,
        "Ereset": 3.7,
    },
    # ab initio model: lines 20, 52, 53
    "ab_initio": {
        "alpha": 5.00e18,            # eV/J, alpha*q = 0.801 eV/V
        "Eset": 3.0,
        "Ereset": 3.5,
    },
}

REQUIRED_KEYS = tuple(ORIGINAL_DEFAULTS) + ("alpha", "Eset", "Ereset")


def default_params(variant: str = "empirical") -> dict:
    """Full parameter dict reproducing the original script for one variant."""
    if variant not in VARIANT_DEFAULTS:
        raise ValueError(f"unknown variant {variant!r}")
    p = dict(ORIGINAL_DEFAULTS)
    p.update(VARIANT_DEFAULTS[variant])
    return p


def _exp(x: float) -> float:
    """exp() with numpy's overflow semantics (returns inf instead of raising)."""
    try:
        return math.exp(x)
    except OverflowError:
        return math.inf


def _sign(x: float) -> float:
    """np.sign for real scalars."""
    if x > 0:
        return 1.0
    if x < 0:
        return -1.0
    return 0.0 if x == 0 else math.nan


def _clip01(x: float) -> float:
    """np.clip(x, 0, 1) for scalars (NaN propagates, as in numpy)."""
    if x != x:  # NaN
        return x
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _clip(x: float, lo: float, hi: float) -> float:
    """np.clip(x, lo, hi) for scalars (NaN propagates)."""
    if x != x:
        return x
    return lo if x < lo else (hi if x > hi else x)


def time_grid(freq: float, num_cycles: int, pts_per_cycle: int):
    """Replicates  t = np.linspace(0, num_cycles/freq, num_cycles*pts_per_cycle)."""
    n = int(num_cycles) * int(pts_per_cycle)
    stop = num_cycles / freq
    if n < 2:
        raise ValueError("need at least 2 time points")
    step = stop / (n - 1)
    t = [i * step for i in range(n)]
    t[-1] = stop                     # numpy forces the endpoint exactly
    return t, step


def rates(v: float, p: dict):
    """Forward (SET) and backward (RESET) Arrhenius rates, reference lines 69-76 (rates / rates_fp)."""
    kT = p["k_B"] * p["T"]
    kf = p["k_attempt"] * _exp(-(p["Eset"] - p["alpha"] * (p["q"] * v)) / kT)
    kr = p["k_attempt"] * _exp(-(p["Ereset"] + p["alpha"] * (p["q"] * v)) / kT)
    return kf, kr


def step(w: float, kf: float, kr: float, dt: float, p_set: float, p_reset: float) -> float:
    """One explicit-Euler step of dw/dt = kf*(1-w)**p_set - kr*w**p_reset (reference lines 66-67)."""
    return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt


def current(v: float, w: float, p: dict):
    """Current, reference lines 105-118. Returns (I_total_signed, I_plotted)."""
    n_current = p["n_set"] if v >= 0 else p["n_reset"]
    I_sch = p["Is"] * (_exp(abs(v) / (n_current * p["vt"])) - 1) * _sign(v)
    I_met = p["Go"] * v
    I_total = (1 - w) * I_sch + w * I_met
    I_plot = max(abs(I_total), p["current_floor"]) if I_total == I_total else math.nan
    return I_total, I_plot


def simulate(params: dict | None = None, variant: str = "empirical") -> dict:
    """
    Run the two-state kinetics model over the sinusoidal voltage sweep.

    params  : dict overriding any key of default_params(variant).
    returns : dict with lists t [s], V, w, I (signed I_total), I_abs (plotted,
              |I| floored at current_floor), plus 'params' (resolved) and
              'status' / 'warnings'.
    """
    p = default_params(variant)
    if params:
        unknown = set(params) - set(p)
        if unknown:
            raise KeyError(f"unknown parameter(s): {sorted(unknown)}")
        p.update(params)

    t, dt = time_grid(p["freq"], p["num_cycles"], p["pts_per_cycle"])
    two_pi_f = 2 * math.pi * p["freq"]
    V_max = p["V_max"]

    V_out, w_out, I_out, Iabs_out = [], [], [], []
    w = p["w_init"]
    for ti in t:
        v = V_max * math.sin(two_pi_f * ti)
        kf, kr = rates(v, p)
        dw_det = step(w, kf, kr, dt, p["p_set"], p["p_reset"]) - w
        w = _clip01(w + dw_det)
        I_tot, I_abs = current(v, w, p)
        V_out.append(v)
        w_out.append(w)
        I_out.append(I_tot)
        Iabs_out.append(I_abs)

    warnings = []
    n_bad = sum(1 for x in Iabs_out if not math.isfinite(x))
    if n_bad:
        warnings.append(
            f"{n_bad} of {len(t)} points are non-finite (exp overflow -> inf*0 = NaN "
            "in the original arithmetic). Parameters are outside the numerically "
            "valid range of the model."
        )
    return {
        "model_version": MODEL_VERSION,
        "variant": variant,
        "params": p,
        "dt": dt,
        "t": t,
        "V": V_out,
        "w": w_out,
        "I": I_out,
        "I_abs": Iabs_out,
        "status": "ok" if not warnings else "invalid",
        "warnings": warnings,
    }


def simulate_both(shared: dict | None = None,
                  empirical: dict | None = None,
                  ab_initio: dict | None = None) -> dict:
    """Run both variants as in the original script (same V(t), same shared params)."""
    shared = shared or {}
    return {
        "empirical": simulate({**shared, **(empirical or {})}, "empirical"),
        "ab_initio": simulate({**shared, **(ab_initio or {})}, "ab_initio"),
    }


# ---------------------------------------------------------------------------
# Stochastic variant (documented source:
# twostate_code/stochastic_final_twostate.py, loop at lines 56-85).
# Optional on the website (switch); the deterministic functions above are
# untouched.
#   w = w_det + w_stoch
#   w_det   : two-state Euler kinetics evaluated with w_det itself, clipped to [0, w_det_max]
#   w_stoch : accumulates delta * N(0,1) * sqrt(dt)    (delta = sigma/eta)
#   the total w is kept inside [0, 1] by adjusting w_stoch.
# Differences from the source: math/random instead of numpy (so the random
# numbers differ from np.random.normal, the statistics are the same), an
# explicit seed so that a run can be repeated, and the window exponents p_set
# and p_reset (the stochastic source has none, i.e. p_set = p_reset = 1; the defaults here are the Table S2 values 9 and 0.8)
# are applied to w_det as in the deterministic model.
# ---------------------------------------------------------------------------
STOCHASTIC_DEFAULTS = {"delta": 1.0,        # sigma / eta = 1 / 1   (source lines 41-42)
                       "w_det_max": 0.90}   # np.clip(..., 0, 0.90)  (source line 62)


def simulate_stochastic(params: dict | None = None, variant: str = "empirical",
                        seed: int | None = None, delta: float = STOCHASTIC_DEFAULTS["delta"],
                        w_det_max: float = STOCHASTIC_DEFAULTS["w_det_max"]) -> dict:
    """Stochastic run over the same voltage sweep. Returns the same fields as simulate()."""
    p = default_params(variant)
    if params:
        unknown = set(params) - set(p)
        if unknown:
            raise KeyError(f"unknown parameter(s): {sorted(unknown)}")
        p.update(params)

    t, dt = time_grid(p["freq"], p["num_cycles"], p["pts_per_cycle"])
    two_pi_f = 2 * math.pi * p["freq"]
    sqrt_dt = math.sqrt(dt)
    rng = random.Random(seed)

    V_out, w_out, I_out, Iabs_out = [], [], [], []
    w = p["w_init"]
    w_det = p["w_init"]
    w_stoch = 0.0
    for ti in t:
        v = p["V_max"] * math.sin(two_pi_f * ti)
        kf, kr = rates(v, p)
        dw_det = step(w_det, kf, kr, dt, p["p_set"], p["p_reset"]) - w_det
        dw_stoch = delta * rng.gauss(0.0, 1.0) * sqrt_dt
        w_det = _clip(w_det + dw_det, 0.0, w_det_max)
        w_stoch += dw_stoch
        w_total = w_det + w_stoch
        if w_total > 1.0:
            w_total = 1.0
            w_stoch = 1.0 - w_det
        elif w_total < 0.0:
            w_total = 0.0
            w_stoch = 0.0 - w_det
        w = w_total
        I_tot, I_abs = current(v, w, p)
        V_out.append(v)
        w_out.append(w)
        I_out.append(I_tot)
        Iabs_out.append(I_abs)

    warnings = []
    n_bad = sum(1 for x in Iabs_out if not math.isfinite(x))
    if n_bad:
        warnings.append(f"{n_bad} of {len(t)} points are non-finite. Parameters are outside "
                        "the numerically valid range of the model.")
    return {"model_version": MODEL_VERSION, "variant": variant, "params": p, "dt": dt,
            "t": t, "V": V_out, "w": w_out, "I": I_out, "I_abs": Iabs_out,
            "seed": seed, "delta": delta, "w_det_max": w_det_max,
            "status": "ok" if not warnings else "invalid", "warnings": warnings}


if __name__ == "__main__":
    import time
    t0 = time.perf_counter()
    r = simulate_both()
    print(f"both variants, {len(r['empirical']['t'])} steps each: "
          f"{time.perf_counter() - t0:.3f} s")
