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
