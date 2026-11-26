# Deterministic Python code

{{toc}}

## Summary

| | |
|---|---|
| **File** | `twostate_code/D4_Luisier_IOP_deterministic_twostate.py` (two-state kinetics version of the deterministic code, with the D4 Gra/h-BN/Gra parameters of Supplementary Table S2; uses `alpha`) |
| **Language / dependencies** | Python 3; `numpy`, `matplotlib` |
| **What it computes** | Deterministic I–V hysteresis of the memristor under a sinusoidal sweep. Two variants: empirical and ab initio ("`_fp`") |
| **State equation** | Two-state kinetics: $dw/dt = k_f(1-w)^{p_\mathrm{set}} - k_r w^{p_\mathrm{reset}}$ |
| **Integration** | Explicit Euler, fixed time step, state clipped to $[0,1]$ |
| **Output** | Semilog plot of $\max(|I|, 10^{-11})$ against $V$ for both variants, with the experimental data overlaid |
| **Simulated on this website?** | **Yes.** The [Simulator](#simulator) runs a validated, restructured copy (below) |

> **Replaced model.** The previous version of this page documented `Luisier_IOP_deterministic.py`, in which separate SET ($V>v_\mathrm{off}$) and RESET ($V<v_\mathrm{on}$) rate expressions were selected by the sign of the voltage. That model has been removed from the website and replaced by the two-state kinetics model. The old files remain unchanged in the repository for reference (`Luisier_IOP_deterministic.py`, `original_code/`).

## Parameters used in the code

The values below are exactly as written in the code. Units are shown where the source states them; others are *to be added*. The same table drives the simulator sliders.

{{param-table}}

**Defined in the code but not used for the result:**

| Name | Value | Line | Note |
|---|---|---|---|
| `N_channels` | 1 | 30 | `G_metallic = N_channels*G0`; ignored on the website (author) |
| `v_off`, `v_on` | 0, 0 | 48–49 | **no longer used**: the two-state equation has no voltage thresholds |
| `U0`, `delta_E`, `eta`, `sigma` | 10.0, 0.0, 1.0, 5 | 60–63 | `U0`, `delta_E` unused; `eta`, `sigma` used only in the discarded stochastic term |

**Source of the values.** `k_attempt`, `alpha`, `alpha_fp`, `Eset`, `Ereset`, `Eset_fp`, `Ereset_fp`, `Is`, `n_set`, `n_reset`, `G0`, `p_set` and `p_reset` are the D4 Gra/h-BN/Gra entries of Supplementary Table S2. `alpha` and `alpha_fp` (eV/J) are now written directly (5.35e18 and 5.00e18) instead of being computed from `beta/(L*q)`; the variables `Ea`, `beta`, `beta_fp` and `L` were removed, and `q` is 1.602e-19 C.

## Key equations (with code lines)

**Rates, lines 69–77** (`rates`; the `_fp` version `rates_fp` uses `alpha_fp`, `Eset_fp`, `Ereset_fp`):

$$
k_f = k_\mathrm{attempt}\, e^{-(E_\mathrm{set} - \alpha q V)/k_BT},
\qquad
k_r = k_\mathrm{attempt}\, e^{-(E_\mathrm{reset} + \alpha q V)/k_BT}
$$

**Euler step, lines 66–67 (`step`) and update with clipping, lines 87–95:**

$$
w \leftarrow \operatorname{clip}\!\Big(w + \big[k_f(1-w)^{p_\mathrm{set}} - k_r w^{p_\mathrm{reset}}\big]\Delta t,\ 0,\ 1\Big)
$$

**Current, lines 105–119:**

$$
I_\mathrm{sch} = I_s\big(e^{|V|/(n v_t)}-1\big)\operatorname{sgn}V,\quad
I_\mathrm{met} = G_0 V,\quad
I = (1-w) I_\mathrm{sch} + w I_\mathrm{met},\quad
I_\mathrm{plot} = \max(|I|, 10^{-11})
$$

Here $n = n_\mathrm{set}$ for $V \ge 0$ and $n = n_\mathrm{reset}$ for $V<0$. A full derivation and explanation are on the [Model & Equations](#model) page.

**Window exponents.** In this file `p_set = 9` and `p_reset = 0.8` (lines 58–59, Table S2), so the website defaults are the same. They remain adjustable sliders. With `p_set = 1` the state saturates at $w\approx1$ and no partial SET is possible; the steep SET window gives the intermediate state.

## Additional notes for the author to check

- **Unused random draw:** `np.random.normal(0, 1)` is evaluated at every step (line 90), but its result is not used (`total_dw = dw_det`, line 93). It does not change the result.
- **Legend never shown:** `plt.show()` is called before `plt.savefig()` (lines 264–265). With an interactive backend the saved PNG can be empty. `plt.legend()` is never called, so the curve labels are not displayed.
- **Points per cycle:** the comment on line 40 says "exactly 1000 pts per cycle". Because `np.linspace` includes the end point, the grid actually has 999.975 points per period. The effect is negligible, and it is kept unchanged on the website.
- **Spelling in plot labels:** "Emperical" (line 245). "Ab inito" was corrected to "Ab initio".
- **Parameters:** the defaults are the D4 values of Supplementary Table S2 (the earlier version of this page used $k_\mathrm{attempt}=6\times10^{12}$ Hz and $p_\mathrm{set}=p_\mathrm{reset}=1$ from the previous model). With the Table S2 values the SET/RESET voltages are about +2.95 V / −3.61 V (free model) and +3.03 V / −3.61 V (ab initio model), taking SET as the maximum slope of $\log|I|$ above 1 V and RESET as the maximum $|I|$ on the negative branch (last cycle, the same definitions as in the temperature section of the Model page).

## Original source code

{{code src="twostate_code/D4_Luisier_IOP_deterministic_twostate.py" lang="python" title="D4_Luisier_IOP_deterministic_twostate.py (reference, read-only)"}}

## Website implementation

This is the file that runs in your browser. It contains the same arithmetic, restructured into functions that take a parameter dictionary, with plotting removed. It is tested against the original by `validation/test_model_equivalence.py`:
- about 98 % of points are bit-identical.
- The maximum relative difference is $3.7\times10^{-15}$.

| # | Change | Effect on numbers |
|---|---|---|
| 1 | Parameters passed as a dictionary instead of globals | none |
| 2 | Empirical and ab initio run as two calls of one function | none |
| 3 | `alpha` is a direct input; its defaults are the Table S2 values 5.35e18 and 5.00e18 eV/J, as in the reference script | none |
| 3a | Rates `kf`, `kr` and the Euler `step` are separate functions, as in the reference script | none |
| 4 | `math` instead of `numpy` scalar functions, with the same overflow behaviour | ≤ 4e-15 |
| 5 | Unused random draw and plotting removed | none |
| 6 | Non-finite results flagged as invalid instead of silently plotted | display only |

{{code src="backend/memristor_model.py" lang="python" title="backend/memristor_model.py (website version)"}}
