# Stochastic Python code

> **Two-state version.** The stochastic code now uses the two-state kinetics Euler step for its deterministic part. On the **Simulator** page the *Stochastic model* switch runs this model with the current slider values. The descriptions below are transcribed from the code and are for the author to review.

{{toc}}

## Summary

| | |
|---|---|
| **File** | `twostate_code/stochastic_final_twostate.py` |
| **Language / dependencies** | Python 3; `numpy`, `matplotlib` |
| **What it computes** | I–V cycling of the empirical model with an added random (Wiener) term in the state variable over 20 cycles, then cycle-to-cycle statistics of $V_\mathrm{SET}$, $V_\mathrm{RESET}$, HRS and LRS |
| **Integration** | Euler–Maruyama: deterministic two-state Euler step plus a Gaussian increment $\propto\sqrt{\Delta t}$ |
| **Random seed** | not set, so results differ on every run |
| **Output** | Four separate figures: I–V curve, $V_\mathrm{SET}$ histogram, $V_\mathrm{RESET}$ histogram, endurance (HRS/LRS at 0.3 V against cycle number). Printed mean and standard deviation of $V_\mathrm{SET}$ and $V_\mathrm{RESET}$ |

## Parameters used in the code

Values are as written in `stochastic_final_twostate.py`. Units are *to be added* unless the source states them; this file has no unit comments.

| Name | Value | Line | Role |
|---|---|---|---|
| `k_B` | 8.617e-5 | 5 | Boltzmann constant |
| `T` | 300 | 6 | temperature |
| `G0` | 0.05e-2 | 7 | metallic conductance ($G_\mathrm{metallic} = N_\mathrm{channels}\,G_0$, line 21) |
| `L` | 0.7e-9 | 8 | thickness |
| `beta` | 0.6e-9 | 10 | field coupling; $\alpha = \beta/(Lq)$ (line 12) |
| `q` | 1.6e-19 | 11 | elementary charge |
| `k_attempt` | 6e12 | 13 | attempt frequency |
| `Is` | 5.0e-9 | 15 | Schottky saturation current |
| `n_set`, `n_reset` | 16.280, 15 | 16–17 | ideality factors (V ≥ 0 / V < 0) |
| `vt` | 0.026 | 18 | thermal voltage (fixed) |
| `freq` | 1e3 | 23 | sweep frequency |
| `num_cycles` | 20 | 24 | number of cycles |
| `pts_per_cycle` | 1000 | 25 | |
| `V_max` | 4 | 29 | sweep amplitude |
| `Eset`, `Ereset` | 3.1, 3.7 | 35–36 | activation energies |
| `eta`, `sigma` | 1.0, 1 | 41–42 | noise amplitude $\sigma/\eta$ |
| `w_det` cap | **0.90** | 62 | upper clip of the deterministic part of the state |
| `V_read` | 0.3 | 94 | read voltage for HRS/LRS |
| Extraction window | 2.5 – 3.7 | 123 | voltage window searched for $V_\mathrm{SET}$ |

This file has **no** window exponents: the deterministic step is the linear case $p_\mathrm{set}=p_\mathrm{reset}=1$ (`step`, line 46). The website simulator applies the $p$ exponents from its sliders, whose defaults are 1.

## Key equations (with code lines)

**Rates** (lines 48–51):

$$
k_f = k_\mathrm{attempt}\, e^{-(E_\mathrm{set} - \alpha q V)/k_BT},
\qquad
k_r = k_\mathrm{attempt}\, e^{-(E_\mathrm{reset} + \alpha q V)/k_BT}
$$

**State update** (lines 45–46 and 56–74). The deterministic part uses the two-state Euler step with $w_\mathrm{det}$; the stochastic part is integrated separately and the two are summed:

$$
w_\mathrm{det} \leftarrow \operatorname{clip}\big(w_\mathrm{det} + [k_f(1-w_\mathrm{det}) - k_r w_\mathrm{det}]\Delta t,\ 0,\ 0.90\big),
\qquad
w_\mathrm{stoch} \leftarrow w_\mathrm{stoch} + \frac{\sigma}{\eta}\,\xi\,\sqrt{\Delta t},\quad \xi\sim\mathcal N(0,1)
$$

$$
w = w_\mathrm{det} + w_\mathrm{stoch}, \quad\text{limited to } [0,1]
$$

At a limit, $w_\mathrm{stoch}$ is reset so that the sum equals the limit (lines 67–72).

**Current** (lines 76–85): the same Schottky/metallic blend as the deterministic model. The signed current is stored, with no $10^{-11}$ floor:

$$
I = (1-w)\,I_s\big(e^{|V|/(n v_t)}-1\big)\operatorname{sgn}V + w\,G_0 V
$$

**Cycle metrics** (lines 96–144), computed for each cycle $k$ on the quarter-periods:

| Metric | How it is computed (as coded) |
|---|---|
| $V_\mathrm{SET}$ | In the first quarter ($V$ rising, $V>0.1$): the $V$ that maximises $d\log_{10}I/dV$ within $2.5 \le V \le 3.7$ |
| $V_\mathrm{RESET}$ | In the third quarter: $V$ at the maximum of $|I|$, `argmax(np.abs(i_q3))` |
| HRS | $V/I$ at the point nearest $V_\mathrm{read} = 0.3$ in the first quarter |
| LRS | $V/I$ at the point nearest $V_\mathrm{read} = 0.3$ in the second quarter |

## Additional notes for the author to check

- **Removed from this version:** the unused `_fp` path, the unused double-well helper (`U0`, `delta_E`, `dU_dw`) and the polarity thresholds `v_off`, `v_on` no longer appear in the file.
- **Noise only on the total state:** the noise acts on $w_\mathrm{stoch}$, which is not bounded by the 0.90 cap, so the total $w$ can still reach 1.
- **Linear current axis:** the I–V figure uses `ax1.plot` (linear axis) with a `LogLocator` on y, and plots the signed current in mA although the axis label says "Current (A)". A semilog view would need `ax1.semilogy` with $|I|$.
- **Cycle slicing:** the grid has 999.975 points per period, as in the deterministic code, so slicing every 1000 points drifts slightly over 20 cycles.
- **Parameters fitted to the old model:** the values are unchanged from the previous model; refit if needed.

## Source code

{{code src="twostate_code/stochastic_final_twostate.py" lang="python" title="stochastic_final_twostate.py (reference, read-only)"}}
