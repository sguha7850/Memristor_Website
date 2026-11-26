"""
Tests for the optional stochastic mode.

The reference stochastic script (twostate_code/stochastic_final_twostate.py)
is executed read-only up to its simulation loop (plotting/statistics cut off), with
np.random.normal replaced by the exact same Gaussian sequence that the website
model draws (random.Random(seed).gauss).  The result must then agree with
backend/memristor_model.simulate_stochastic point by point.
"""
import math
import random
import sys
import types
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import memristor_model as mm  # noqa: E402
import web_api  # noqa: E402

# The stochastic reference script has its own parameter set (k_attempt = 6e12, q = 1.6e-19,
# alpha = beta/(L q) with beta = 0.6e-9 and L = 0.7e-9, linear window p_set = p_reset = 1).
# It has not been updated to the D4 Table S2 values used as website defaults, so the
# comparison passes the script's own values explicitly.
_Q_STOCH = 1.6e-19
STOCH_PARAMS = {"k_attempt": 6e12, "q": _Q_STOCH, "alpha": 0.6e-9 / (0.7e-9 * _Q_STOCH),
                "p_set": 1.0, "p_reset": 1.0}

SRC = (ROOT / "twostate_code" / "stochastic_final_twostate.py").read_text()


def run_original(seed, cycles=3, pts=400, sigma=1.0):
    code = SRC.split("V_set_list = []")[0]
    code = code.replace("import matplotlib.pyplot as plt", "plt = None")
    code = code.replace("from matplotlib.ticker import LogLocator, AutoMinorLocator", "")
    code = code.replace("num_cycles = 20", f"num_cycles = {cycles}")
    code = code.replace("pts_per_cycle = 1000", f"pts_per_cycle = {pts}")
    code = code.replace("self.delta = 1.0", f"self.delta = {sigma}")
    rng = random.Random(seed)
    g = {"__name__": "orig"}
    real = np.random.normal
    np.random.normal = lambda m, s: rng.gauss(m, s)
    try:
        exec(compile(code, "stochastic_final_twostate.py", "exec"), g)
    finally:
        np.random.normal = real
    return g


def test_matches_original_stochastic_script():
    g = run_original(seed=7)
    r = mm.simulate_stochastic({**STOCH_PARAMS, "num_cycles": 3, "pts_per_cycle": 400}, "empirical", seed=7)
    np.testing.assert_allclose(r["V"], g["V_signal"], rtol=1e-12)
    np.testing.assert_allclose(r["I"], np.array(g["current"]), rtol=1e-9, atol=1e-18)
    assert r["status"] == "ok"


def test_noise_off_equals_original_with_sigma_zero():
    g = run_original(seed=1, sigma=0.0)
    r = mm.simulate_stochastic({**STOCH_PARAMS, "num_cycles": 3, "pts_per_cycle": 400}, "empirical", seed=1, delta=0.0)
    np.testing.assert_allclose(r["I"], np.array(g["current"]), rtol=1e-9, atol=1e-18)


def test_state_bounds_and_reproducibility():
    a = mm.simulate_stochastic({"num_cycles": 5}, "empirical", seed=3)
    b = mm.simulate_stochastic({"num_cycles": 5}, "empirical", seed=3)
    c = mm.simulate_stochastic({"num_cycles": 5}, "empirical", seed=4)
    assert a["w"] == b["w"] and a["w"] != c["w"]
    assert min(a["w"]) >= 0.0 and max(a["w"]) <= 1.0


def test_web_api_adds_stochastic_only_when_requested():
    base = {"shared": {"num_cycles": 2}, "empirical": {}, "variants": ["empirical"]}
    assert "stochastic" not in web_api.run(base)["results"]
    out = web_api.run({**base, "stochastic": {"seed": 5, "delta": 1.0, "w_det_max": 0.9}})["results"]
    assert set(out) == {"empirical", "stochastic"}
    det = web_api.run(base)["results"]["empirical"]
    assert out["empirical"]["w"] == det["w"]          # deterministic result unaffected
