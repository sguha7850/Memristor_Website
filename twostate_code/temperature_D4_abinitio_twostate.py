import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# 1. Physical Constants
# =====================================================================
k_B = 8.617e-5          # Boltzmann constant (eV/K)
q = 1.602e-19           # Elementary charge (C), converts alpha (eV/J) to eV/V

# =====================================================================
# 2. Model Parameters -- D4 Gra/h-BN/Gra, ab-initio model (Supplementary Table S2)
# =====================================================================
# Switching parameters
alpha = 5.00e18         # Barrier-lowering coefficient, ab-initio (eV/J); alpha*q = 0.801 eV/V
k_attempt = 45e12       # Attempt frequency (Hz)
Eset = 3.0              # SET activation barrier, ab-initio (eV)
Ereset = 3.5            # RESET activation barrier, ab-initio (eV)
p_set = 9               # Window exponent, SET path
p_reset = 0.8           # Window exponent, RESET path

# Schottky Parameters (HRS)
Is = 5.0e-9             # Saturation current at T_ref (A)
n_set = 16.28           # Ideality factor, SET path
n_reset = 15.0          # Ideality factor, RESET path
vt = 0.026              # Thermal voltage at T_ref (V)

# Metallic Parameters (LRS)
G_metallic = 5e-4       # Compliance conductance at T_ref (S)

# Simulation Setup
freq = 1e3
num_cycles = 40
V_max = 4               # D4 sweep amplitude (V); 1 V is far below the D4 switching voltage
w_init = 0              # Starts in OFF state

# ---------------------------------------------------------------------
# Temperature Dependence Parameters (Supplementary Note S1)
# ---------------------------------------------------------------------
T_ref = 300.0           # Reference temperature for Is, vt, and G_metallic (K)
phi_b = 0.115           # Schottky barrier height (eV), Note S1 (C/hBN, refs 8,9)
tcr = 1e-3              # alpha_TCR, representative value for 2D materials (1/K)

# =====================================================================
# 3. The Device Model: two-state kinetics (Arrhenius, explicit T)
#    dw/dt = kf*(1-w)^p_set - kr*w^p_reset
#    kf = k_attempt*exp(-(Eset   - alpha*q*V)/(kB*T))
#    kr = k_attempt*exp(-(Ereset + alpha*q*V)/(kB*T))
# =====================================================================
class Device:
    def __init__(self):
        self.w = w_init

    def dw_dt(self, v, T):
        kf = k_attempt * np.exp(-(Eset - alpha * q * v) / (k_B * T))
        kr = k_attempt * np.exp(-(Ereset + alpha * q * v) / (k_B * T))
        return kf * (1 - self.w)**p_set - kr * self.w**p_reset

# =====================================================================
# 4. Current Model (Temperature-Dependent)
# =====================================================================
def device_current(v, w, T):
    # 1. Schottky component (HRS): Is(T) from Note S1 Eq. (2), thermal voltage scales with T
    vt_T = vt * (T / T_ref)
    Is_T = Is * (T / T_ref)**2 * np.exp(phi_b / k_B * (1 / T_ref - 1 / T))
    n_current = n_set if v >= 0 else n_reset
    I_sch = Is_T * (np.exp(np.abs(v) / (n_current * vt_T)) - 1) * np.sign(v)

    # 2. Metallic component (LRS): R(T) = R0[1 + tcr (T - T0)], Note S1 Eq. (3)
    G_T = G_metallic / (1 + tcr * (T - T_ref))
    I_met = G_T * v

    # Total current blending
    I_total = (1 - w) * I_sch + w * I_met
    return max(abs(I_total), 1e-11)

# =====================================================================
# 5. Simulation Loop
# =====================================================================
def run_sweep(freq, num_cycles, V_max, T):
    pts_per_cycle = 1000
    total_pts = num_cycles * pts_per_cycle
    t = np.linspace(0, num_cycles / freq, total_pts)

    V_signal = V_max * np.sin(2 * np.pi * freq * t)
    dt = t[1] - t[0]

    m = Device()
    w_hist = np.empty(total_pts)
    I_hist = np.empty(total_pts)

    for i, v in enumerate(V_signal):
        rate = m.dw_dt(v, T)
        m.w = np.clip(m.w + (rate * dt), 0, 1)
        w_hist[i] = m.w
        I_hist[i] = device_current(v, m.w, T)

    return V_signal, w_hist, I_hist

# =====================================================================
# 6. SET / RESET voltage extraction (last cycle, steady state)
# =====================================================================
def extract_vset_vreset(V, I, pts_per_cycle=1000, v_search_min=1.0):
    """
    V, I : full sweep history (I = |I|).  Only the last cycle is analysed.
    SET   : voltage of the steepest rise, max d(log10|I|)/dV, on the forward
            (positive-voltage, increasing-V) branch, searched only above
            v_search_min (V).  Near V = 0 the current tends to zero, so
            d(log|I|)/dV diverges there; that region is not a switching event.
    RESET : on the negative-voltage branch, the voltage at which |I| is maximum
            (returned as |V|).
    """
    Vc = V[-pts_per_cycle:]
    Ic = I[-pts_per_cycle:]

    # --- SET: positive voltage, V increasing
    dV = np.gradient(Vc)
    fwd = (Vc > v_search_min) & (dV > 0)
    Vf, If = Vc[fwd], Ic[fwd]
    slope = np.gradient(np.log10(If), Vf)
    v_set = Vf[np.argmax(slope)]

    # --- RESET: negative voltage, current maximum
    neg = Vc < 0
    Vn, In = Vc[neg], Ic[neg]
    v_reset = abs(Vn[np.argmax(In)])
    return v_set, v_reset

# =====================================================================
# 7. Execution and Plotting
# =====================================================================
if __name__ == "__main__":
    # ---------- (a) I-V hysteresis at selected temperatures ----------
    Ts = [250, 300, 350, 400]
    colors = ["tab:blue", "tab:green", "tab:orange", "tab:red"]

    plt.figure(figsize=(9, 7))
    for Tk, color in zip(Ts, colors):
        V, w_state, I = run_sweep(freq, num_cycles, V_max, Tk)
        pts_last_cycles = 2000   # last 2 cycles: steady-state hysteresis
        plt.semilogy(V[-pts_last_cycles:], I[-pts_last_cycles:], color=color, label=f"{Tk} K", linewidth=2)

    plt.minorticks_on()
    plt.tick_params(axis='both', which='major', length=10, width=2, labelsize=16)
    plt.tick_params(axis='both', which='minor', length=5, width=1)
    plt.xlabel("Voltage (V)", fontsize=18)
    plt.ylabel("|Current| (A)", fontsize=18)
    plt.title("Temperature-Dependent I-V Hysteresis (D4, ab-initio)", fontsize=20)
    plt.legend(fontsize=14, loc="lower right")
    plt.tight_layout()
    plt.savefig('temperature.png', dpi=300)   # save before show()

    # ---------- (b) SET and RESET voltage vs temperature ----------
    T_scan = np.arange(250, 401, 10)
    V_set_T, V_reset_T = [], []
    for Tk in T_scan:
        V, w_state, I = run_sweep(freq, num_cycles, V_max, Tk)
        vs, vr = extract_vset_vreset(V, I)
        V_set_T.append(vs)
        V_reset_T.append(vr)

    plt.figure(figsize=(9, 7))
    plt.plot(T_scan, V_set_T, "o-", color="tab:blue", linewidth=2, markersize=8, label="SET voltage")
    plt.plot(T_scan, V_reset_T, "s-", color="tab:red", linewidth=2, markersize=8, label="|RESET voltage|")
    plt.minorticks_on()
    plt.tick_params(axis='both', which='major', length=10, width=2, labelsize=16)
    plt.tick_params(axis='both', which='minor', length=5, width=1)
    plt.xlabel("Temperature (K)", fontsize=18)
    plt.ylabel("Switching voltage (V)", fontsize=18)
    plt.title("SET and RESET Voltage vs Temperature (D4, ab-initio)", fontsize=18)
    plt.legend(fontsize=14, loc="best")
    plt.tight_layout()
    plt.savefig('switching_voltage_vs_temperature.png', dpi=300)

    for Tk, vs, vr in zip(T_scan, V_set_T, V_reset_T):
        print(f"T = {Tk:3d} K   V_SET = {vs:.3f} V   |V_RESET| = {vr:.3f} V")

    plt.show()
