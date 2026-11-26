import numpy as np
import sys
np.set_printoptions(threshold=sys.maxsize)
import matplotlib.pyplot as plt
# plt.rcParams.update({
#     'axes.labelsize': 24,
#     'xtick.labelsize': 28,
#     'ytick.labelsize': 28
# }) 
fig, ax = plt.subplots()

# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 10e-2             # DP1 conductance
L = 0.7e-9              # Device thickness (0.7nm)

# --- 2. Model Parameters ---
Ea = 2.0                # Activation Energy (eV)
beta = 0.88e-9           # Field coupling constant (eV*m/V)
q = 1.6e-19
alpha = beta / (L * q)
k_attempt = 6e12        # Attempt frequency (Hz)

# Schottky Parameters
Is = 1.0e-3
n_set = 15
n_reset = 9
vt = 0.026

# Metallic Parameters
N_channels = 1
G_metallic = N_channels * G0

freq = 1e3                          # 1 kHz
t = np.linspace(0, 1/freq, 25000)   # 1 cycle
V_max = 1.0                         # 4.5V Amplitude
V_signal = V_max * np.sin(2 * np.pi * freq * t)
#V_signal[V_signal < 0] *= 0.4
dt = t[1] - t[0]


class MoTe2:

    def __init__(self):

        self.v_off =0
        self.v_on = 0
        self.Eset = 1.2
        self.Ereset = 1.6

        self.w_init = 0
        self.w = self.w_init
        self.p_set = 1
        self.p_reset = 1

    @staticmethod
    def step(w, kf, kr, dt, p_set, p_reset):
        return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt

    def rates(self, v):
        kf = k_attempt * np.exp(-(self.Eset - alpha*q*v) / (k_B * T))
        kr = k_attempt * np.exp(-(self.Ereset + alpha*q*v) / (k_B * T))
        return kf, kr

memristor = MoTe2()

current = []
state = []
derivative = []

for v in V_signal:

    kf, kr = memristor.rates(v)
    dw_val = (memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset) - memristor.w) / dt
    derivative.append(dw_val)

    memristor.w = np.clip(memristor.w + dw_val * dt, 0, 1)
    state.append(memristor.w)

    if v >= 0:
        n_current = n_set
    else:
        n_current = n_reset

    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1) * np.sign(v)

    I_met = G_metallic * v

    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met

    I_clipped = np.maximum(np.abs(I_total), 1e-5)
    current.append(I_clipped)



plt.figure(figsize=(8, 4))
plt.plot(V_signal, state)
plt.title("State Variable (w) vs Voltage")
plt.xlabel("Voltage (V)")
plt.ylabel("State (w)")
plt.grid(True)


plt.figure(figsize=(10, 6.8))
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Free Data",linewidth=3)

x_exp = [
0.01605,
0.01605,
0.01605,
0.01605,
0.01605,
0.01605,
0.02204,
0.03403,
0.03403,
0.07341,
0.13419,
0.21338,
0.31355,
0.40173,
0.48991,
0.60206,
0.60206,
0.60206,
0.60206,
0.60206,
0.61747,
0.62945,
0.66926,
0.75701,
0.8636,
0.93637,
0.98516,
0.59606,
0.50189,
0.40173,
0.29557,
0.174,
0.09181,
0.04302,
0.02504,
0.01905,
0.01262,
0.01262,
0.00663,
0.000638903,
0.000638903,
0.000638903,
-0.02076,
-0.03275,
-0.06014,
-0.10852,
-0.18771,
-0.26989,
-0.34266,
-0.42185,
-0.44283,
-0.47621,
-0.49162,
-0.53999,
-0.53999,
-0.57381,
-0.5798,
-0.59179,
-0.64658,
-0.66798,
-0.72235,
-0.76215,
-0.82294,
-0.86831,
-0.9231,
-0.98389,
-0.59478,
-0.47621,
-0.33667,
-0.18771,
-0.08754,
-0.02676,
-0.01434,
-0.01434,
-0.00236
]

y_exp = [
0.0000000520211,
0.000000106223,
0.000000299224,
0.000000758442,
0.00000245943,
0.00000645719,
0.0000151781,
0.0000458736,
0.0000936706,
0.000205216,
0.000419036,
0.000717584,
0.00114,
0.00157,
0.00233,
0.0037,
0.00587,
0.01117,
0.02126,
0.03622,
0.0434,
0.05175,
0.05988,
0.05988,
0.05988,
0.05988,
0.05988,
0.05553,
0.04824,
0.03886,
0.02831,
0.01774,
0.01117,
0.00587,
0.0025,
0.00122,
0.00055809,
0.000293245,
0.000104101,
0.000038472,
0.0000151781,
0.00000558117,
0.0000703316,
0.000178269,
0.000419036,
0.000855641,
0.00152,
0.00241,
0.00357,
0.00459,
0.00782,
0.01241,
0.01712,
0.01712,
0.01712,
0.01712,
0.03037,
0.05175,
0.05553,
0.0714,
0.0714,
0.0714,
0.0714,
0.0714,
0.0714,
0.0714,
0.0714,
0.0714,
0.05175,
0.02831,
0.01386,
0.00459,
0.00152,
0.000598785,
0.000159603
]
y_exp_clipped = np.clip(y_exp, 1e-5, None)
plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)
plt.minorticks_on()
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.savefig("hBN_jno193.png", dpi=900)