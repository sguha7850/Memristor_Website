import numpy as np
import sys
np.set_printoptions(threshold=sys.maxsize)
import matplotlib.pyplot as plt

# plt.rcParams.update({
#     'axes.labelsize': 24,
#     'xtick.labelsize': 28,
#     'ytick.labelsize': 28
# })
# fig, ax = plt.subplots()

# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 10**(-1.474)             # DP1 conductance
L = 0.7e-9              # Device thickness (0.7nm)

# --- 2. Model Parameters ---
Ea = 2.0                # Activation Energy (eV)
beta = 10**(-8.89)          # Field coupling constant (eV*m/V)
beta_fp = 10**(-9.292)        # FP Field coupling constant (eV*m/V)
q = 1.6e-19
alpha = beta / (L * q)
alpha_fp = beta_fp / (L * q)
k_attempt = 6e12        # Attempt frequency (Hz)

# Schottky Parameters
Is = 5.0e-6
n_set = 10
n_reset = 5.2
vt = 0.026

# Metallic Parameters
N_channels = 1
G_metallic = N_channels * G0

# --- 3. Simulation Setup (UPDATED FOR MULTIPLE CYCLES) ---
freq = 1e3
num_cycles = 40

# Adjusted total points to ensure clean array slicing per cycle (exactly 1000 pts per cycle)
pts_per_cycle = 1000
total_pts = num_cycles * pts_per_cycle
t = np.linspace(0, num_cycles/freq, total_pts)

V_max = 1
V_signal = V_max * np.sin(2 * np.pi * freq * t)
V_signal[V_signal < 0] *= 0.6
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.Eset = 1.852
        self.Ereset = 1.258
        self.Eset_fp = 0.83
        self.Ereset_fp = 0.83

        self.w_init = 0
        self.w = self.w_init
        self.w_fp = self.w_init
        self.p_set = 1
        self.p_reset = 1
        self.eta = 1.0
        self.sigma = 5

    @staticmethod
    def rates(v, Eset, Ereset, a):
        kf = k_attempt * np.exp(-(Eset - a*q*v) / (k_B * T))
        kr = k_attempt * np.exp(-(Ereset + a*q*v) / (k_B * T))
        return kf, kr

    @staticmethod
    def step(w, kf, kr, dt, p_set, p_reset):
        return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt

memristor = MoTe2()
current = []
state = []

current_fp = []
state_fp = []

for v in V_signal:
    kf, kr = memristor.rates(v, memristor.Eset, memristor.Ereset, alpha)
    memristor.w = np.clip(memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset), 0, 1)
    state.append(memristor.w)

    kf_fp, kr_fp = memristor.rates(v, memristor.Eset_fp, memristor.Ereset_fp, alpha_fp)
    memristor.w_fp = np.clip(memristor.step(memristor.w_fp, kf_fp, kr_fp, dt, memristor.p_set, memristor.p_reset), 0, 1)
    state_fp.append(memristor.w_fp)

    if v >= 0:
        n_current = n_set
    else:
        n_current = n_reset

    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1) * np.sign(v)
    I_met = G_metallic * v

    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-11)
    current.append(I_clipped)

    I_total_fp = (1 - memristor.w_fp) * I_sch + memristor.w_fp * I_met
    I_clipped_fp = np.maximum(np.abs(I_total_fp), 1e-11)
    current_fp.append(I_clipped_fp)

current = np.array(current)
current_fp = np.array(current_fp)

x_exp = [0.02203,
0.03068,
0.03633,
0.04235,
0.048,
0.05364,
0.06832,
0.09166,
0.15527,
0.17861,
0.20194,
0.22791,
0.23657,
0.24523,
0.25125,
0.28588,
0.31486,
0.3382,
0.3382,
0.3382,
0.3382,
0.36116,
0.40482,
0.45413,
0.50344,
0.52677,
0.52677,
0.54973,
0.55877,
0.58775,
0.61372,
0.61936,
0.61936,
0.63969,
0.64571,
0.65136,
0.6747,
0.71535,
0.72099,
0.72099,
0.72099,
0.72099,
0.72099,
0.72099,
0.72099,
0.72099,
0.77896,
0.84859,
0.91258,
0.99952,
0.65136,
0.58775,
0.49478,
0.38751,
0.28588,
0.20194,
0.16393,
0.12328,
0.08865,
0.05364,
0.03934,
0.01901,
0.01337,
0.01337,
0.00735,
0.00735,
0.00735,
0.0017,
-0.01298,
-0.05062,
-0.10858,
-0.16655,
-0.20155,
-0.23054,
-0.23054,
-0.23919,
-0.25387,
-0.27382,
-0.27382,
-0.27382,
-0.27984,
-0.30883,
-0.35249,
-0.37545,
-0.39879,
-0.40443,
-0.41045,
-0.41045,
-0.4161,
-0.42212,
-0.42212,
-0.43642,
-0.45675,
-0.48573,
-0.50907,
-0.51472,
-0.53805,
-0.57569,
-0.58134,
-0.56139,
-0.51472,
-0.48009,
-0.45976,
-0.4161,
-0.40744,
-0.35249,
-0.33216,
-0.28286,
-0.28286,
-0.24785,
-0.21322,
-0.17822,
-0.13493,
-0.08562,
-0.05062,
-0.02728,
-0.01863,
-0.00432,
-0.00432,
-0.00432,
-0.00432,
0.0017,
0.0017,
0.0017,
0.00735]
y_exp = [0.0000000847282,
0.000000128874,
0.000000304407,
0.000000616626,
0.0000011306,
0.00000207298,
0.00000369198,
0.00000559233,
0.00000963451,
0.0000165984,
0.0000150865,
0.0000116623,
0.00000636057,
0.000012831,
0.0000165984,
0.0000176651,
0.000022852,
0.0000285959,
0.0000165984,
0.000012831,
0.00000795933,
0.0000259912,
0.0000304336,
0.0000380832,
0.0000492652,
0.0000393695,
0.000025142,
0.0000267578,
0.0000476556,
0.000059634,
0.0000634664,
0.0000406993,
0.000025142,
0.0000194354,
0.0000132644,
0.0000295618,
0.0000460985,
0.0000634664,
0.000102738,
0.000188373,
0.000345386,
0.000595033,
0.00121,
0.00335,
0.00542,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00874,
0.00746,
0.00493,
0.00286,
0.00189,
0.000875491,
0.000508177,
0.000136824,
0.0000285959,
0.000010958,
0.00000744771,
0.000615132,
0.00117,
0.00324,
0.00698,
0.01027,
0.01203,
0.00961,
0.00614,
0.00419,
0.00461,
0.00335,
0.00614,
0.00994,
0.01456,
0.01712,
0.01712,
0.01323,
0.01323,
0.00722,
0.00358,
0.00194,
0.00106,
0.000577987,
0.000304933,
0.000243682,
0.000228019,
0.000243682,
0.000304933,
0.000475512,
0.0004322,
0.0004322,
0.000268103,
0.00015562,
0.000120298,
0.0000873777,
0.0000873777,
0.0000873777,
0.0000794189,
0.0000746232,
0.0000507182,
0.0000368389,
0.0000368389,
0.0000406993,
0.0000346144,
0.0000221053,
0.0000141168,
0.00000905273,
0.00000477602,
0.00000221538,
0.00000141478,
0.000000877618,
0.000000476667,
0.000000295687,
0.000000160598,
0.00000012059,
0.000000102988,
0.00000008759,
0.0000000796119]

plt.figure(figsize=(10, 6.8))
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Emperical Model",linewidth=3)
plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)

plt.minorticks_on()
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.savefig("atomrister_hBN_twostate.png", dpi=300)
plt.show()
