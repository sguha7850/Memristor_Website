# Model & Equations

{{toc}}

## Overview

The device is described by a single internal state variable $w \in [0, 1]$:

| State | $w$ | Description |
|---|---|---|
| OFF | $w = 0$ | OFF state, semiconducting, high resistance (HRS) |
| ON | $w = 1$ | ON state, metallic, low resistance (LRS) |

- **Switching:** $w$ is governed by **two-state kinetics**: a forward (OFF → ON, SET) and a backward (ON → OFF, RESET) thermally activated process. Both processes act at every voltage. The applied voltage lowers the barrier of one and raises the barrier of the other.
- **Current:** a linear blend of a Schottky-type (OFF) term and a metallic (ON) term, weighted by $w$.

Two parameter sets of the same model are provided:

| Model | Parameters | Origin of values |
|---|---|---|
| Free data | `alpha`, `Eset`, `Ereset` | Every parameter value is a fitted value, chosen to best match the experimental data |
| Ab initio | `alpha_fp`, `Eset_fp`, `Ereset_fp` | $E_\mathrm{set,fp}$ and $E_\mathrm{reset,fp}$ from first principles; $\alpha_\mathrm{fp}$ calibrated to the experimental data |

All other parameters are shared by both models.

## Governing equations

### 1. Applied voltage

$$
V(t) = V_{\max}\,\sin(2\pi f t)
$$

### 2. State kinetics: two-state model

$$
\frac{dw}{dt} = k_f\,(1-w)^{p_\mathrm{set}} \;-\; k_r\,w^{\,p_\mathrm{reset}}
$$

$$
k_f = k_\mathrm{attempt}\,\exp\!\left[-\frac{E_\mathrm{set} - \alpha\, q\, V}{k_B T}\right],
\qquad
k_r = k_\mathrm{attempt}\,\exp\!\left[-\frac{E_\mathrm{reset} + \alpha\, q\, V}{k_B T}\right]
$$

- **Two competing processes:** $k_f$ (forward, OFF → ON) and $k_r$ (backward, ON → OFF) are both always present. A positive voltage lowers the forward barrier and raises the backward barrier; a negative voltage does the opposite. There is no switching threshold and no separate equation for $V>0$ and $V<0$.
- **Barrier lowering:** the term $\alpha q V$ is the shift of the activation energy produced by the applied voltage (in eV when $E$ is in eV).
- **Window exponents:** $p_\mathrm{set}$ and $p_\mathrm{reset}$ shape the approach to the limits $w=1$ and $w=0$. With $p_\mathrm{set}=p_\mathrm{reset}=1$ the equation is linear in $w$, and for a constant voltage it has the exact solution $w(t) = w_\infty + (w_0 - w_\infty)\,e^{-(k_f+k_r)t}$ with $w_\infty = k_f/(k_f+k_r)$. The website defaults are $p_\mathrm{set}=9$ and $p_\mathrm{reset}=0.8$ (D4, Supplementary Table S2). With $p_\mathrm{set}=1$ a SET pulse drives $w$ to about 1, so no partial SET is possible; the steep window $(1-w)^9$ is what allows an intermediate state, which the TCAM circuit uses as its don't-care state (see the Verilog-A page).
- **Ab initio model:** the same expressions, with $\alpha \to \alpha_\mathrm{fp}$, $E_\mathrm{set} \to E_\mathrm{set,fp}$ and $E_\mathrm{reset} \to E_\mathrm{reset,fp}$.

### 3. Time integration

Explicit (forward) Euler with a fixed time step $\Delta t$, followed by clipping:

$$
w_{i} = \operatorname{clip}\!\Big(w_{i-1} + \big[k_f(1-w_{i-1})^{p_\mathrm{set}} - k_r\,w_{i-1}^{\,p_\mathrm{reset}}\big]\,\Delta t,\; 0,\; 1\Big), \qquad w_\mathrm{init} = 0
$$

### 4. Current

$$
I_\mathrm{sch} = I_s\left[\exp\!\left(\frac{|V|}{n\, v_t}\right) - 1\right]\operatorname{sgn}(V),
\qquad
n = \begin{cases} n_\mathrm{set}, & V \ge 0\\ n_\mathrm{reset}, & V < 0\end{cases}
$$

$$
I_\mathrm{met} = G_0\, V, \qquad I = (1-w)\,I_\mathrm{sch} + w\, I_\mathrm{met}
$$

### 5. Stochastic model

The stochastic code adds a Gaussian random increment to the state. The deterministic part $w_\mathrm{det}$ follows the kinetics above:

$$
w = w_\mathrm{det} + w_\mathrm{stoch}, \qquad
w_\mathrm{stoch} \leftarrow w_\mathrm{stoch} + \delta\,\xi\,\sqrt{\Delta t}, \quad \xi \sim \mathcal{N}(0, 1)
$$

The deterministic part is advanced with the same two-state Euler step as above (using $w_\mathrm{det}$, not the total $w$) and limited to $0 \le w_\mathrm{det} \le 0.9$, while $w_\mathrm{stoch}$ is unrestricted. After every step $w_\mathrm{stoch}$ is adjusted so that the total $w$ stays within $[0, 1]$. The current is computed from the total $w$.

On the **Simulator** page, the *Stochastic model* switch runs this model with the current slider values and draws it behind the deterministic curve in the current–voltage and state-variable-vs-voltage plots. The random numbers come from a seeded Gaussian generator in the browser (the original code uses `numpy.random.normal`), so individual curves differ from the original's but have the same statistics. The *New noise* button draws a new random realisation.

## Parameters

The default values are those of the D4 Gra/h-BN/Gra device in Supplementary Table S2 (free and ab initio sets), as in `twostate_code/D4_Luisier_IOP_deterministic_twostate.py`: $k_\mathrm{attempt}=45\times10^{12}$ Hz, $\alpha=5.35\times10^{18}$ eV/J (free) and $5.00\times10^{18}$ eV/J (ab initio), $p_\mathrm{set}=9$, $p_\mathrm{reset}=0.8$, $q=1.602\times10^{-19}$ C. The product $\alpha q$ is in eV/V: 0.857 eV/V (free) and 0.801 eV/V (ab initio).

{{param-table}}

### Stochastic parameters

These are used only by the stochastic code, in addition to the parameters above (free-data values).

| Parameter | Symbol | Value in code | Units | Description |
|---|---|---|---|---|
| `delta` (= `sigma/eta`) | $\delta$ | 1 (= 1 / 1) | <span class="todo">to be added</span> | Amplitude of the random state increment |
| `w_det` upper limit | $w_\mathrm{det,max}$ | 0.90 | - | Upper limit of the deterministic part of the state |
| `V_read` | $V_\mathrm{read}$ | 0.3 | V | Read voltage used to extract the HRS and LRS resistance in each cycle |

## How each parameter shapes the I–V curve

The effects below come from one-parameter-at-a-time simulations of the free data model with the two-state backend, at the default settings (second cycle). They were generated by running the website's own `backend/memristor_model.py`. The SET and RESET voltages are the voltages of the steepest increase and decrease of the state variable $w$ ($\max dw/dt$ and $\min dw/dt$).

**Baseline (free data model, $p_\mathrm{set}=9$, $p_\mathrm{reset}=0.8$):**
- SET at about $+3.05$ V.
- RESET at about $-3.75$ V.
- Peak $w$ of 0.989.
- ON/OFF current ratio at +1 V of about $9.7\times10^3$.

| Parameter | Main effect on the hysteresis | Example |
|---|---|---|
| $k_\mathrm{attempt}$ | Shifts **both** switching voltages. A higher value gives earlier switching. | ×10 → SET 2.98 V, RESET −3.68 V (about −0.07 V per decade, $\approx k_BT\ln10/\alpha q$) |
| $\alpha$ | Sets how strongly the voltage shifts the barriers. Switching voltages scale roughly as $1/\alpha$. A lower value can prevent RESET within ±4 V, so the device stays ON. | ×1.1 → SET 2.78 V, RESET −3.42 V; ×0.95 → SET 3.21 V, RESET −3.92 V; ×0.9 → HRS no longer recovered (ON/OFF 1.06) |
| $E_\mathrm{set}$ | Moves the SET voltage (about 1.2 V per eV, $\approx 1/\alpha q$). | ×0.9 → SET 2.68 V; ×1.1 → SET 3.40 V |
| $E_\mathrm{reset}$ | Moves the RESET voltage (about 1.2 V per eV). The most sensitive parameter. | ×0.9 → RESET −3.32 V; ×1.1 → no RESET within ±4 V (ON/OFF 1.0) |
| $p_\mathrm{set}$ | Slows the approach to $w=1$. A larger value gives a lower LRS state; with $p_\mathrm{set}=1$ the state saturates at $w\approx1$ and there is no partial SET. | 1 → peak $w$ 1.00; 9 (default) → 0.989; 17 → 0.899, ON/OFF $8.8\times10^3$ |
| $p_\mathrm{reset}$ | Values below 1 change little. Values above 1 make the backward rate vanish as $w\to0$, so RESET becomes incomplete and the HRS is not recovered. | 0.5 → ON/OFF $9.7\times10^3$ (as at 0.8); 3 → ON/OFF 280; 9 → ON/OFF 4.8 |
| $n_\mathrm{set}$ | Slope of the **positive** HRS branch only. | ×0.5 → ON/OFF 801 |
| $n_\mathrm{reset}$ | Slope of the **negative** HRS branch only. | ×0.5 → $I_\mathrm{HRS}(-1\,\mathrm{V})$ ×13.8 |
| $I_s$ | Moves both HRS branches up or down on the log axis. ON/OFF $\propto 1/I_s$. | ×2 → ON/OFF $4.85\times10^3$ |
| $G_0$ | Moves the LRS branch up or down. ON/OFF $\propto G_0$. | ×2 → ON/OFF $1.94\times10^4$ |

> This table was recomputed with the D4 Table S2 defaults. The previous version used $k_\mathrm{attempt}=6\times10^{12}$ Hz and $p_\mathrm{set}=p_\mathrm{reset}=1$ (baseline SET 3.11 V, RESET −3.80 V); see `documentation/CHANGES_FROM_ORIGINAL.md`.

### Model versus experiment (D1–D4)

<figure>
<img src="frontend/assets/figures/Fig2_D1_D4_fits.jpg" alt="Free model, ab initio model and experimental I-V curves for devices D1 to D4" loading="lazy">
<figcaption>Simulated and measured I–V hysteresis of D1 (Au/m-MoS<sub>2</sub>/Au), D2 (Ti/Ni/MoTe<sub>2</sub>/Ti/Au), D3 (Pd/NbOCl<sub>2</sub>/Pd) and D4 (Gra/h-BN/Gra): free model (black line), ab initio model (cyan dotted line) and experimental data (circles). Parameters are those of Supplementary Table S2.</figcaption>
</figure>

## Temperature dependence (D4, ab initio)

This section is computed by `twostate_code/temperature_D4_abinitio_twostate.py`, which is run offline (the website simulator itself uses the fixed temperature of the parameter set). It uses the two-state model with the D4 **ab-initio** parameters of Supplementary Table S2 ($\alpha=5.00\times10^{18}$ eV/J, $E_\mathrm{set}=3.0$ eV, $E_\mathrm{reset}=3.5$ eV, $k_\mathrm{attempt}=45\times10^{12}$ Hz, $p_\mathrm{set}=9$, $p_\mathrm{reset}=0.8$, $I_s=5\times10^{-9}$ A, $n=16.28/15$, $G_\mathrm{metallic}=5\times10^{-4}$ S) and a 4 V, 1 kHz sine sweep.

Temperature enters in three places:

1. **Switching kinetics:** $k_B T$ in the Arrhenius exponents of $k_f$ and $k_r$ (the attempt frequency is kept fixed).
2. **HRS current:** $V_T(T)=V_T(T_0)\,T/T_0$ in the Schottky term, and the saturation current
$I_s(T)=I_s(T_0)\left(\frac{T}{T_0}\right)^{2}\exp\!\left[\frac{\Phi_B}{k_B}\left(\frac{1}{T_0}-\frac{1}{T}\right)\right],\qquad \Phi_B = 0.115\ \text{eV},\ T_0=300\ \text{K}.$
3. **LRS current:** $R(T)=R_0\,[1+\alpha_\mathrm{TCR}(T-T_0)]$, so $G(T)=G_\mathrm{metallic}/[1+\alpha_\mathrm{TCR}(T-T_0)]$.

$\alpha_\mathrm{TCR}=1\times10^{-3}\ \mathrm{K^{-1}}$ is a **representative value**, not fitted to D4: measured temperature coefficients of resistance of 2D materials are of this order (for example about $5\times10^{-3}\ \mathrm{K^{-1}}$ for monolayer MoS$_2$, Khan et al., 2019 Device Research Conference), but reported values span roughly $10^{-4}$ to $10^{-2}\ \mathrm{K^{-1}}$.

**Switching-voltage definitions** (last of 40 cycles): the SET voltage is where $d\log_{10}|I|/dV$ is largest on the forward (positive, increasing-voltage) branch, searched above 1 V because $d\log|I|/dV$ diverges at $V\to0$; the RESET voltage is the voltage of maximum $|I|$ on the negative-voltage side, reported as $|V|$.

| $T$ (K) | $V_\mathrm{SET}$ (V) | $\lvert V_\mathrm{RESET}\rvert$ (V) |
|---|---|---|
| 250 | 3.16 | 3.73 |
| 300 | 3.03 | 3.61 |
| 350 | 2.92 | 3.49 |
| 400 | 2.79 | 3.36 |

Both voltages fall almost linearly with temperature (about 2.4 and 2.5 mV/K). The HRS current rises strongly with temperature (negative TCR of resistance, semiconducting) and the LRS current falls slightly (positive TCR of resistance, metallic).

<figure>
<img src="frontend/assets/figures/temperature_D4_abinitio.jpg" alt="Temperature-dependent I-V hysteresis and SET/RESET voltage versus temperature for D4" loading="lazy">
<figcaption>(a) I–V hysteresis of D4 (ab-initio parameters) at 250, 300, 350 and 400 K; (b) SET voltage and |RESET voltage| against temperature (250–400 K in 10 K steps). Computed with <code>temperature_D4_abinitio_twostate.py</code>.</figcaption>
</figure>

{{code src="twostate_code/temperature_D4_abinitio_twostate.py" lang="python" title="temperature_D4_abinitio_twostate.py"}}
