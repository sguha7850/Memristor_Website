# Verilog-A model & TCAM circuit

> **Circuit simulation is not run on this website.** Verilog-A and SPICE netlists need a circuit simulator with a Verilog-A compiler. The circuit results shown here are the author's **SmartSpice output** (the data file `TCAM_final.xlsx`, plotted for this page). See [Running the circuit simulation](#code-verilog/running-the-circuit-simulation) for the requirements.

{{toc}}

## Summary

| | |
|---|---|
| **Files** | `twostate_code/A_Mem_Code_Alpha_twostate.va` (device model), `twostate_code/TCAM_new_twostate.in` (3T1R TCAM test bench; only the module file and name differ from `TCAM_new.in`) |
| **Simulator used by the author** | Silvaco SmartSpice (commercial); the circuit works as intended there (author) |
| **Device model** | Same equations as the two-state Python model: forward and backward kinetics $dw/dt = k_f|1-w|^{p_\mathrm{set}} - k_r|w|^{p_\mathrm{reset}}$, and a linear Schottky/metallic current blend |
| **Parameter set** | Device **D4** (Gra/h-BN/Gra), free-parameter model of Supplementary Table S2, including $p_\mathrm{set}=9$ and $p_\mathrm{reset}=0.8$. See the table below |

> **Replaced model.** The previous page documented `A_Mem_Code_Alpha.va`, which selected separate SET and RESET expressions by the sign of $V$. It is replaced by the two-state module `A_Mem_Code_Alpha_twostate`. The SmartSpice waveforms below were **regenerated with the two-state module** and the D4 parameters in the table; the earlier figure (old module) is no longer used.

## Device model: terminals

`module A_Mem_Code_Alpha_twostate(p, n, w_position)` has three terminals, all of the `electrical` discipline:

| Terminal | Direction | Meaning |
|---|---|---|
| `p` | input | positive device terminal; $V = V(p,n)$ |
| `n` | input | negative device terminal |
| `w_position` | output | voltage equal to the state $w$ (`V(w_position) <+ w`, line 80), for monitoring |

**Contributions:**
- Device current: `I(p,n) <+ I_total` (line 81).
- In the TCAM deck, `w_position` is tied to ground through a 1 GΩ resistor (`r_dummy`), so the node has a DC path.

## Device model: parameters

Values are as written in the `.va` file. Units are from the file's comments or from the author; others are *to be added*.

| Name | Value | Units | Comment in code | Python deterministic value |
|---|---|---|---|---|
| `kB` | 8.617e-5 | eV/K | Boltzmann constant | same |
| `T` | 300.0 | K | Temperature | same |
| `vt` | 0.026 | <span class="todo">to be added</span> | Thermal voltage | same |
| `q_charge` | 1.602e-19 | Coulombs | Elementary electron charge | same |
| `alpha` | 5.35e18 | eV/J ($\alpha q$ in eV/V; $\alpha q = 0.857$ eV/V) | Barrier lowering coefficient | 5.35e18 (free data), 5.00e18 (ab initio, `alpha_fp`) |
| `k_attempt` | 45e12 | Hz | Attempt frequency | same |
| `Eset` | 3.1 | eV | Activation Energy SET | 3.1 (free data); 3.0 (ab initio `Eset_fp`) |
| `Ereset` | 3.7 | eV | Activation Energy RESET | 3.7 (free data); 3.5 (ab initio `Ereset_fp`) |
| `Is` | 5.0e-9 | A | Schottky Saturation Current | 5.0e-9 |
| `n_set` | 16.28 | dimensionless | Ideality factor (SET) | 16.28 |
| `n_reset` | 15.0 | dimensionless | Ideality factor (RESET) | same |
| `G_metallic` | 0.05e-2 | S | Metallic (compliance) conductance | same ($G_0$) |
| `w_init` | 0.0 | — | Starts in OFF State (Semiconducting) | same |
| `p_set` | 9.0 | dimensionless | Polynomial window for SET | same (9) |
| `p_reset` | 0.8 | dimensionless | Polynomial window for RESET | same (0.8) |

**Fixed in the code body (not parameters):**
- State limits 0.001 / 0.999, used by the "anti-windup" check (lines 54–55).
- Hard clip to $[0,1]$ (lines 59–60).

**Parameters.** The `.va` defaults and the D4 Python file now use the same values, the **D4 free-model values of Supplementary Table S2** ($G_\mathrm{metallic}=5\times10^{-4}$ S, $k_\mathrm{attempt}=45\times10^{12}$ Hz, $\alpha=5.35\times10^{18}$ eV/J, $I_s=5\times10^{-9}$ A, $n=16.28/15$, $E=3.1/3.7$ eV, $p=9/0.8$, $q=1.602\times10^{-19}$ C). The Python file additionally carries the ab initio set ($\alpha=5.00\times10^{18}$ eV/J, $E=3.0/3.5$ eV). The only remaining difference in the equations is the use of `abs()` in the window terms (below).

**Why $p_\mathrm{set}=9$ matters for the TCAM.** In the author's test with $p_\mathrm{set}=p_\mathrm{reset}=1$ and the same fine time step, the state saturates at $w\approx1$ after the partial-SET pulse, so no intermediate state is obtained. The steep window ($p_\mathrm{set}=9$) makes the state creep and gives $w\approx0.635$. The I–V hysteresis of the D4 device barely depends on $p$ (SET 2.98 V for $p=1$, 2.95 V for $p=9/0.8$ at 300 K, from the temperature script with the free parameters), so the same parameters are used for both.

## Device model: key equations

**Two-state rate** (lines 45–47), with $V = V(p,n)$:

$$
k_f = k_\mathrm{attempt}\exp\!\left[-\frac{E_\mathrm{set}-\alpha\,q\,V}{k_B T}\right],\quad
k_r = k_\mathrm{attempt}\exp\!\left[-\frac{E_\mathrm{reset}+\alpha\,q\,V}{k_B T}\right],\quad
\frac{dw}{dt} = k_f\,|1-w|^{p_\mathrm{set}} - k_r\,|w|^{p_\mathrm{reset}}
$$

Both terms are evaluated at every voltage: there is no `if (V > v_off)` branch and no dead zone.

**Anti-windup and integration** (lines 52–60):

$$
\text{window} = \begin{cases} 0, & w \ge 0.999 \text{ and } \dot w > 0\\ 0, & w \le 0.001 \text{ and } \dot w < 0\\ 1, & \text{otherwise}\end{cases}
\qquad
w = \int \dot w\cdot\text{window}\;dt \;\; (\texttt{idt}, \; w(0)=w_\mathrm{init}),\qquad w \leftarrow \min(\max(w,0),1)
$$

**Current** (lines 65–78):

$$
I_\mathrm{sch} = \begin{cases} I_s\big(e^{V/(n_\mathrm{set} v_t)}-1\big), & V\ge 0\\ -I_s\big(e^{|V|/(n_\mathrm{reset} v_t)}-1\big), & V<0\end{cases}
\qquad
I_\mathrm{met} = G_\mathrm{metallic}\,V,\qquad
I_\mathrm{total} = (1-w)\,I_\mathrm{sch} + w\,I_\mathrm{met}
$$

**Differences from the Python model:**
- **Absolute values:** the window terms use `abs(1-w)` and `abs(w)` so that `pow` never receives a negative base if the solver overshoots $[0,1]$. Inside $[0,1]$ this equals the Python expression.
- **State handling:** the state is held by the simulator's `idt()` integrator, not by an explicit Euler loop.
- **State limits:** they are applied through the anti-windup window and the clip.
- **No current floor:** there is no current floor (none is needed in a circuit simulator).

## Notes for the author to check

- **Use of `w` before assignment:** `w` is read in the rate and window expressions (lines 47, 54–55) before `w = idt(...)` assigns it (line 57). The code therefore relies on the simulator keeping `w` from the previous evaluation. This works in SmartSpice (author). Other Verilog-A compilers, such as OpenVAF for ngspice, may treat it differently.
- **The clip does not change the integrator:** the clip at lines 59–60 changes the variable `w`, not the value held inside `idt()`.
- **Include file names:** the include files are `constants.h` and `discipline.h`. Standard Verilog-A uses `constants.vams` and `disciplines.vams`, so other simulators may need these renamed.
- **No numerical limiting:** there is no `limexp()` or `$bound_step`. Convergence relies on the simulator options (`.options itl4=100 reltol=0.001` in the deck) and on a **fine time step around the write pulses** (see below).
- **Time step matters:** with a coarse transient step (10 µs, `reltol=0.005`) the state jumped to 1 during the partial-SET pulse. This is a numerical artefact, not the equation: the rates reach about $10^{7}\,\mathrm{s^{-1}}$ at 3 V, i.e. a time constant of about 0.1 µs. The deck therefore uses a multi-interval `.tran` with a 2 ns step across the SET, RESET and partial-SET pulses (maximum internal step 20 ns).

## TCAM circuit: architecture

`TCAM_new_twostate.in` defines one **3T1R TCAM cell**: three transistors and one memristor (subcircuit `TCAM_3T1R`, lines 12–18), together with a match-line precharge circuit.

```
            SLp                     SLr
             │                       │
     DLp ──┤ MP1 (PMOS, 10µ/180n)    ┴
             │                     [XR1]  memristor A_Mem_Code_Alpha_twostate (p = SLr, n = NX)
             ├───────── NX ──────────┘        └─ w_position → w1 ── r_dummy 1 GΩ ── GND
             │                │
     DLn ──┤ MN1 (NMOS, 10µ/180n)    └──┤ MNML (NMOS, 20µ/180n)
             │                              │
            SLn (0 V)              ML ──────┴────── GND

     VDD (1.8 V) ── M_PRE (PMOS, gate PRE_EN) ── ML ── C_ML 1 pF ── GND
```

| Element | Netlist line | Connection (drain gate source bulk) / value |
|---|---|---|
| `MP1` | 13 | `NX DLp SLp SLp`, PMOS, L = 180 nm, W = 10 µm |
| `MN1` | 14 | `NX DLn SLn SLn`, NMOS, L = 180 nm, W = 10 µm |
| `MNML` | 15 | `ML NX 0 0`, NMOS, L = 180 nm, W = 20 µm (match-line pull-down) |
| `XR1` | 16 | memristor between `SLr` (p) and `NX` (n); state output `w1` |
| `r_dummy` | 17 | 1 GΩ from `w1` to ground |
| `M_PRE` | 32 | `ML PRE_EN VDD VDD`, PMOS precharge |
| `C_ML` | 30 | 1 pF match-line capacitance |
| `V_VDD`, `V_SLn` | 24–25 | 1.8 V, 0 V |

The transistor models are generic Level-1 cards with **no parameters** (`.model nmos180 nmos level=1`, lines 6–7), so the simulator's default Level-1 values apply. No foundry process design kit (PDK) is used.

## TCAM circuit: operation sequence

The sequence is read from the piecewise-linear sources (lines 34–45). Transient analysis: `.tran 10u 0.98m 2n 1.02m 10u 2.98m 2n 3.02m 10u 4.98m 2n 5.08m 10u 7m` (10 µs steps, with 2 ns steps from 0.98–1.02 ms, 2.98–3.02 ms and 4.98–5.08 ms).

| Time (ms) | Phase | Bias (from the netlist) | Expected memristor action |
|---|---|---|---|
| 1 – 2 | **SET** write | DLn = 6 V (MN1 on, NX → SLn = 0 V), SLr = 4.5 V | NX ≈ 0.3 V, so about 4.2 V across the memristor → $w \to 0.997$ |
| 2.2 – 2.4 | precharge | PRE_EN = 0 V → ML charged to VDD | — |
| 2.2 – 2.9 | **Search 1** | SLp = 1.8 V; DLp = 1.65 V during 2.4 – 2.8 | read |
| 3 – 4 | **RESET** write | DLp = 0 V (MP1 on), SLp = 4.5 V → NX high, SLr = 0 V | NX ≈ 4.42 V, so −4.42 V across the memristor → $w \to 0$ |
| 4.2 – 4.9 | **Search 2** | precharge 4.2 – 4.4; DLp = 1.65 V during 4.4 – 4.8 | read |
| 5 – 5.05 | **SET-M** (partial) write | DLn = 0.25 V (MN1 weakly on), SLr = 3.8 V | NX spike ≈ 0.65 V; partial SET, $w \to 0.635$ |
| 6.2 – 6.9 | **Search 3** | precharge 6.2 – 6.4; DLp = 1.65 V during 6.4 – 6.8 | read |

**Simulated levels** (author's SmartSpice run, `TCAM_final.xlsx`):

| Search | Stored state | $w$ | V(NX) | V(ML) | Result |
|---|---|---|---|---|---|
| 1 (2.4–2.8 ms) | LRS | 0.997 | ≈ 0 V | 1.8 V | MATCH |
| 2 (4.4–4.8 ms) | HRS | 0 | 1.46 V | 0 V | MISMATCH |
| 3 (6.4–6.8 ms) | intermediate | 0.635 | ≈ 0.001 V | 1.8 V | MATCH |

- **During a search:** MP1 (gate 1.65 V, source 1.8 V, so $V_\mathrm{SG}=0.15$ V) and the memristor (to SLr = 0 V) form a divider at node NX. The memristor state sets the NX voltage, and with it whether MNML discharges the precharged match line. The 1.46 V in the HRS search is this divider; it depends on the default Level-1 transistor parameters, which are not set in the deck.
- **Intermediate state:** in this one search the intermediate state ($w=0.635$) behaves exactly like the LRS (MATCH). The deck does not apply a second, complementary search, and the lowest $w$ that still gives MATCH has not been determined, so the "don't care" role is shown only for this search.
- **ML at 0–1 ms:** the 0.9 V on ML at the start is the DC operating point of a floating node, not a driven level.

## TCAM circuit: simulation result (SmartSpice)

<figure>
<img src="frontend/assets/figures/TCAM_final_waveform.png" alt="SmartSpice transient waveforms of the 3T1R TCAM test bench with the two-state D4 model" loading="lazy">
<figcaption><b>SmartSpice output</b> of <code>TCAM_new_twostate.in</code> with <code>A_Mem_Code_Alpha_twostate.va</code> (D4 free model, $p_\mathrm{set}=9$, $p_\mathrm{reset}=0.8$, fine time step), plotted from the author's data file <code>TCAM_final.xlsx</code>. It is a real circuit simulation, not computed on this website. Panels: (a) V(DLn), (b) V(DLp), (c) V(ML), (d) V(SLn), (e) V(SLp), (f) V(SLr), (g) V(NX) and (h) the memristor state ("reaction coordinate" $w$). $w$ rises to 0.997 at 1 ms (SET), returns to 0 at 3 ms (RESET), and stays at 0.635 after the partial SET at 5 ms.</figcaption>
</figure>

## Running the circuit simulation

This website runs the **device equations** (in Python) but not the **circuit**.

**Option 1: SmartSpice.** This is what the author used. It is commercial (Silvaco), so a licence is required. Place `A_Mem_Code_Alpha_twostate.va` next to `TCAM_new_twostate.in` and run the deck; it loads the model through `.verilog "A_Mem_Code_Alpha_twostate.va"`. The author has run this deck in SmartSpice (figure above); keep the multi-interval `.tran` line, because a coarse step gives a wrong state ($w\to1$).

**Option 2: open-source, untested.** This uses ngspice ≥ 39 with the OpenVAF Verilog-A compiler. The required changes:
1. Compile the model with `openvaf A_Mem_Code_Alpha_twostate.va`, which produces a `.osdi` file. The include names may need to change to `constants.vams` and `disciplines.vams`.
2. Replace `.verilog "…"` with a `pre_osdi` load in a `.control` block, and instantiate the device as an `N` element with a `.model … a_mem_code_alpha_twostate` line.
3. Check the behaviour of the use-before-assignment of `w` described in the notes above.
4. Replace `.plot`, `.print` and `.iplot` with ngspice `.control` / `plot` commands.

These steps have **not** been tested yet. The author's SmartSpice result is the reference. These steps have not been run with the fine time step.

**On this website:** running a full transistor-level simulation in the browser would need a SPICE engine compiled to WebAssembly plus a compiled Verilog-A model. This is possible in principle, but it is left for a later phase if needed.

## Source code

{{code src="twostate_code/A_Mem_Code_Alpha_twostate.va" lang="verilog" title="A_Mem_Code_Alpha_twostate.va"}}

{{code src="twostate_code/TCAM_new_twostate.in" lang="plaintext" title="TCAM_new_twostate.in"}}
