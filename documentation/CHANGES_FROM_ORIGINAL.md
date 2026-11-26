# Differences between the reference code and the website implementation

## Website layout changes (26 Nov 2026)

- `twostate_code/stochastic_final_twostate.py`: `sigma` and `eta` replaced by a single noise amplitude `delta = 1.0` (`dw_stoch = delta * N(0,1) * sqrt(dt)`); results are unchanged. `validation/test_stochastic.py` and the Simulator note updated accordingly.

- Site title changed to the manuscript title, "Energy-Landscape Based Compact Model for 2D Memristor" (`config/site.json`, `index.html`, `README.md`).
- Page order: Model & Equations (now the landing page), Simulator, Simulate Your Device. The About page was removed from the navigation (`content/about.md` is kept in the repository but no longer linked).
- Model & Equations page ends after the stochastic-model section; the parameter table, parameter-sensitivity table, D1–D4 figure and temperature section were removed from `content/model.md`. The temperature script is no longer shown in the page's code column (the file `twostate_code/temperature_D4_abinitio_twostate.py` is kept).
- Simulator: the state-variable-vs-time plot was removed; the state-variable-vs-voltage plot is kept (`frontend/js/simulator.js`). The simulation itself is unchanged.

## Version 2.1.0: D4 parameters of Supplementary Table S2 (26 Nov 2026, current)

The Python reference script, the website simulator and the configuration now use the D4 Gra/h-BN/Gra parameters of Supplementary Table S2, the same values as the Verilog-A file and the temperature script.

| | v2.0.0 | v2.1.0 |
|---|---|---|
| `k_attempt` | $6\times10^{12}$ Hz | $45\times10^{12}$ Hz |
| `p_set`, `p_reset` | 1, 1 | 9, 0.8 |
| `alpha` (free / ab initio) | $\beta/(Lq)$ = $5.357\times10^{18}$ / $5.0\times10^{18}$ eV/J | written directly: $5.35\times10^{18}$ / $5.00\times10^{18}$ eV/J |
| `q` | $1.6\times10^{-19}$ C | $1.602\times10^{-19}$ C (as in the Verilog-A file; $\alpha q$ = 0.857 / 0.801 eV/V) |
| Removed from the reference script | | `Ea`, `beta`, `beta_fp`, `L` (unused or only used to compute `alpha`) |
| Slider range of `k_attempt` | $6\times10^{11}$ to $6\times10^{13}$ Hz | $4.5\times10^{12}$ to $4.5\times10^{14}$ Hz |
| Slider range of `alpha` (free) | $4.29$ to $6.43\times10^{18}$ eV/J | $4.28$ to $6.42\times10^{18}$ eV/J |

- `twostate_code/D4_Luisier_IOP_deterministic_twostate.py` was edited at the author's request (parameters above; legend text "Ab inito" corrected to "Ab initio"). The unmodified originals are still in `original_code/`.
- `backend/memristor_model.py` (model version 2.1.0) and `config/model_config.json` (config version 2.1.0) carry the new defaults; `validation/test_model_equivalence.py` passes unchanged (21 tests pass): the website model still reproduces the reference script (about 98 % of points bit-identical, maximum relative difference 3.7e-15).
- Resulting switching voltages (last cycle; SET = maximum slope of $\log|I|$ above 1 V, RESET = maximum $|I|$ on the negative branch): free model +2.95 V / −3.61 V, ab initio model +3.03 V / −3.61 V. With v2.0.0 defaults they were +3.05 V / −3.66 V and +3.14 V / −3.67 V.
- The parameter-sensitivity table on the Model page was recomputed with the new defaults (baseline SET 3.05 V, RESET −3.75 V by the steepest-change-of-$w$ definition; the v2.0.0 baseline was 3.11 V / −3.80 V). The Verilog-A page, the temperature section and the Python defaults now use the same parameters.
- `validation/test_stochastic.py` now passes the stochastic reference script's own parameter set ($k_\mathrm{attempt}=6\times10^{12}$ Hz, $q=1.6\times10^{-19}$ C, $\alpha=\beta/(Lq)$, $p=1/1$) explicitly, because `twostate_code/stochastic_final_twostate.py` has not been updated to Table S2. The *Stochastic model* switch on the Simulator page uses the current slider values, i.e. the new defaults.
- New figure `frontend/assets/figures/Fig2_D1_D4_fits.jpg` (Fig. 2 of the manuscript, D1–D4 free model, ab initio model and experiment) on the Model page.
- Not changed: `backend/templates/user_model_template.py` (an example device for the *Simulate Your Device* page, not D4).

## Version 2.0.0: two-state kinetics model


The website model was changed from the previous threshold-based model (v1.x) to the two-state kinetics model.

| | v1.x (removed) | v2.0.0 (current) |
|---|---|---|
| State equation | SET rate for $V>v_\mathrm{off}$, separate RESET rate for $V<v_\mathrm{on}$, 0 otherwise | $dw/dt = k_f(1-w)^{p_\mathrm{set}} - k_r w^{p_\mathrm{reset}}$ at every voltage |
| Rates | $k\,e^{-(E_\mathrm{set}-\alpha qV)/k_BT}$ (SET), $k\,e^{-(E_\mathrm{reset}-\alpha q\lvert V\rvert)/k_BT}$ (RESET) | $k_f = k\,e^{-(E_\mathrm{set}-\alpha qV)/k_BT}$, $k_r = k\,e^{-(E_\mathrm{reset}+\alpha qV)/k_BT}$ |
| Parameters removed | `v_off`, `v_on` | none added |
| Defaults changed | | `p_set` 9 → 1, `p_reset` 0.8 → 1 (match D4 two-state code) |
| Reference (read-only) | `Luisier_IOP_deterministic.py` | `twostate_code/D4_Luisier_IOP_deterministic_twostate.py` |
| Stochastic reference | `original_code/stochastic.py` | `twostate_code/stochastic_final_twostate.py` |
| Verilog-A | `A_Mem_Code_Alpha.va` | `A_Mem_Code_Alpha_twostate.va` |
| Netlist | `TCAM_new.in` | `TCAM_new_twostate.in` (module name only) |

**Consequences to be aware of**
- All parameter values are unchanged, but they were fitted with the old model. Baseline free-model results move from SET 3.22 V / RESET −3.80 V / ON/OFF 1.03e4 to SET 3.11 V / RESET −3.80 V / ON/OFF 1.05e4. Refit if needed.
- The stochastic mode now advances $w_\mathrm{det}$ with the two-state step (the old code evaluated the rate with the total $w$) and applies the $p$ exponents from the sliders.
- The SmartSpice TCAM figure on the Verilog-A page was produced with the old module and has not been regenerated.
- (Superseded by v2.1.0: the Python defaults now equal the `.va` defaults, $p=9/0.8$ and $k_\mathrm{attempt}=45\times10^{12}$ Hz.)
- Old files (`Luisier_IOP_deterministic.py`, `original_code/`) are kept unchanged but are no longer referenced by the site or the tests.
- Verified numerically: the website model reproduces D4 (about 98 % of points bit-identical, maximum relative difference 3.7e-15); the stochastic mode reproduces `stochastic_final_twostate.py` with the same random sequence.

The tables below describe the v1.x adaptation; items 1–10 still apply to v2.0.0 with "original" read as the D4 script.

---

- **Reference (read-only):** `twostate_code/D4_Luisier_IOP_deterministic_twostate.py`
- **Adapted:** `backend/memristor_model.py` v2.0.0

## Numerical behaviour: unchanged
Verified by `validation/test_model_equivalence.py`, which runs the original file itself:
- **Voltage grid:** identical to within 1e-13 V.
- **Current (`current`, `current_fp`):**
  - 98.3 % of the 40,000 points are bit-identical.
  - Maximum relative difference is 3.7e-15 (floating-point rounding: `math.exp` vs `np.exp`).
- **State (`state`, `state_fp`):** maximum absolute difference is 1.1e-16.

## Structural changes (needed for the website)

| # | Original | Adapted | Effect on results |
|---|---|---|---|
| 1 | Parameters are module globals and class attributes | Passed in as a dict; defaults in `ORIGINAL_DEFAULTS` / `VARIANT_DEFAULTS` with original line numbers | none |
| 2 | Empirical and `_fp` variants updated in one loop | One function called twice with different `alpha`, `Eset`, `Ereset` | none (the variants never interact) |
| 3 | `alpha = beta/(L*q)` computed from `beta`, `L` | `alpha` is a direct input (decision A2); its default is the same expression, so the value is identical | none at defaults |
| 4 | `G_metallic = N_channels * G0` with `N_channels = 1` | `Go` used directly (decision B1) | none |
| 5 | numpy scalar operations (`np.exp`, `np.sin`, `np.clip`, `np.sign`, `np.maximum`) | Python `math` equivalents with numpy semantics (overflow → `inf`, NaN propagation) | ≤ 4e-15 relative |
| 6 | `np.linspace` time grid | Same formula, endpoint forced exactly as numpy does | ≤ 1e-13 |
| 7 | `np.random.normal` drawn every step, result discarded (`total_dw = dw_det`) | Omitted | none (random value was never used) |
| 8 | Unused items: `Ea`, `U0`, `delta_E`, `eta`, `sigma`, `dU_dw` (absent in this copy) | Omitted (decision B4) | none |
| 9 | Plotting, `plt.show()`, `savefig` at 900 dpi | Moved to the frontend (Plotly) | display only |
| 10 | Non-finite results silently plotted (or dropped) by matplotlib | `status="invalid"` + warning; frontend does not draw them | display only |

## Not changed (deliberately kept as in the original)
- Explicit Euler integration with `dt = t[1] - t[0]`, followed by clipping `w` to [0, 1].
- Ideality factor selected by voltage polarity (`n_set` for V ≥ 0, `n_reset` for V < 0).
- Fixed `vt = 0.026`, independent of `T` (decision B2).
- Linear current blend `(1-w)·I_sch + w·I_met` (decision B6).
- Current floor `1e-11`, used for display only (decision B9).
- `num_cycles = 40` and `pts_per_cycle = 1000`. This gives 999.975 points per cycle; it is kept for identical results.

## Stochastic mode (v1.1.0)

`simulate_stochastic` in `backend/memristor_model.py` implements the loop of `twostate_code/stochastic_final_twostate.py` (lines 55-84): the state is `w = w_det + w_stoch`, `w_det` is clipped to [0, 0.90], `w_stoch` accumulates `delta * N(0,1) * sqrt(dt)` with `delta = 1`, and the total is kept in [0, 1] by adjusting `w_stoch`. Differences: `random.Random(seed).gauss` replaces `np.random.normal` (same distribution, different numbers; a seed makes runs repeatable), `math` replaces numpy, and the free-model parameters from the sliders are used. `validation/test_stochastic.py` runs the original script with the same random sequence and checks that the currents agree. `delta` and `w_det_max` are stored in `config/model_config.json` under `stochastic`.

## Verilog-A, TCAM and temperature update (26 Nov 2026)

These files are the author's own code and were changed at the author's request; the originals in `original_code/` are untouched.

| File | Change |
|---|---|
| `twostate_code/A_Mem_Code_Alpha_twostate.va` | Parameters set to the D4 free model of Supplementary Table S2 ($k_\mathrm{attempt}=45\times10^{12}$, $\alpha=5.35\times10^{18}$, $E=3.1/3.7$ eV, $I_s=5\times10^{-9}$, $n=16.28/15$, $p=9/0.8$). The header comment no longer says D11. |
| `twostate_code/TCAM_new_twostate.in` | `.options reltol=0.001` and a multi-interval `.tran` with a 2 ns step across the SET, RESET and partial-SET pulses. The earlier coarse step (10 µs, `reltol=0.005`) made the state jump to 1 in the partial-SET window. |
| `twostate_code/temperature_D4_abinitio_twostate.py` | New. Temperature-dependent two-state model with D4 ab-initio parameters, $\alpha_\mathrm{TCR}=10^{-3}\ \mathrm{K^{-1}}$, $I_s(T)$ of Supplementary Note S1 (Eq. 2, $\Phi_B=0.115$ eV), and SET/RESET extraction. |
| `frontend/assets/figures/TCAM_final_waveform.png` | New TCAM figure from the author's SmartSpice data (`verilog/TCAM_final.xlsx`). The old `TCAM_new_all.png` (old model) is kept but no longer used. |
| `frontend/assets/figures/temperature_D4_abinitio.jpg` | New. Supplementary Fig. S3. |
| `content/code_verilog.md`, `content/model.md`, `config/site.json` | Verilog-A page updated (parameters, fine time step, simulated levels, new figure); new temperature section and file in the model page. |

**Python defaults:** aligned with Table S2 in v2.1.0 (see the section at the top).

**Finding about $p$:** with $p_\mathrm{set}=p_\mathrm{reset}=1$ the partial-SET pulse drives $w$ to about 1 even with a fine time step; the intermediate state ($w\approx0.635$) requires $p_\mathrm{set}=9$.
