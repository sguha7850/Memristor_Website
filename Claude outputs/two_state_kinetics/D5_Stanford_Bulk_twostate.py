import numpy as np
import matplotlib.pyplot as plt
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
G0 = 10**(-3.78)            # DP1 conductance
L = 9e-9                # Device thickness (7nm)

# --- 2. Model Parameters (Updated for Ea = 2.0 eV) ---
Ea = 2.0                # NEW: High Activation Energy (2 eV)
beta = 10**(-8.04)          # Field coupling constant (eV*m/V)
k_attempt = 26E12        # Attempt frequency (Hz)
alpha = 0.60e19
q=1.6e-19
# Schottky Parameters (Initial 2H Phase)
Is = 10**(-7.35)
n_set=16.4
n_reset=15.2
vt = 0.026

# Metallic Parameters (Final 1T' Phase)
N_channels = 1
G_metallic = N_channels * G0
s_set=0.12
s_reset=1

freq = 1e3                          # 1 kHz
t = np.linspace(0, 1/freq, 25000)   # 2 full cycles
V_max = 1.35                           # 2V Amplitude
V_signal = V_max * np.sin(2 * np.pi * freq * t)
V_signal[V_signal < 0] *= 1.8
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.v_off = 0.348
        self.v_on = -0.2
        self.Eset = 1.8
        self.Ereset = 1.4

        self.w_off = 10e-9
        self.w_on = 0.0
        self.w_init = 0
        self.w = self.w_init
        self.p_set = 3
        self.p_reset = 3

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
    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1)  * np.sign(v)
    I_met = G_metallic * v
    
    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-8)
    current.append(I_clipped)
plt.plot(V_signal,state)
plt.show()

plt.figure(figsize=(10, 6.8))
plt.minorticks_on()
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Free Model",linewidth=3)

x_exp = [0.0706,
0.09066,
0.11073,
0.13079,
0.20952,
0.32683,
0.46575,
0.64172,
0.81923,
0.97667,
1.15418,
1.2329,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.25297,
1.19431,
0.99674,
0.79916,
0.62319,
0.5244,
0.46575,
0.38548,
0.34689,
0.28824,
0.20952,
0.16938,
0.13079,
0.11073,
0.09066,
0.0706,
0.03201,
0.03201,
-0.00813,
-0.00813,
-0.02665,
-0.04672,
-0.10692,
-0.16557,
-0.24429,
-0.34308,
-0.46039,
-0.57925,
-0.65797,
-0.77528,
-0.83548,
-0.9142,
-1.09017,
-1.24916,
-1.42512,
-1.66283,
-1.8388,
-2.05644,
-2.21389,
-2.40992,
-2.48864,
-2.37133,
-2.23395,
-2.05644,
-1.93759,
-1.74156,
-1.54398,
-1.36647,
-1.24916,
-1.07165,
-0.89414,
-0.73669,
-0.53911,
-0.4218,
-0.28288,
-0.1455,
-0.08685,
-0.02665,
0.01194,
0.03201,
0.03201,
0.03201]
y_exp = [0.0000000057248,
0.00000000957638,
0.0000000168031,
0.0000000267968,
0.0000000408907,
0.0000000789422,
0.000000132054,
0.000000243046,
0.000000406564,
0.000000620397,
0.00000103779,
0.00000144461,
0.0000023038,
0.00000368751,
0.00000560632,
0.00000855497,
0.0000124455,
0.000016516,
0.0000240268,
0.0000383168,
0.0000557419,
0.0000739732,
0.0000935878,
0.0000935878,
0.0000935878,
0.0000935878,
0.0000935878,
0.0000850595,
0.0000705223,
0.0000557419,
0.0000462153,
0.0000366638,
0.0000263388,
0.0000181052,
0.000011353,
0.00000709287,
0.00000536445,
0.00000305729,
0.00000182096,
0.00000137722,
0.00000284064,
0.00000413246,
0.00000760582,
0.0000121741,
0.0000160965,
0.0000257644,
0.0000410879,
0.0000689843,
0.0000956743,
0.000121043,
0.000153138,
0.00013269,
0.000100356,
0.0000793229,
0.0000571945,
0.0000452074,
0.0000393153,
0.0000357327,
0.0000357327,
0.0000393153,
0.0000430984,
0.0000495576,
0.0000519826,
0.0000340657,
0.0000245625,
0.0000146836,
0.0000105873,
0.00000630594,
0.00000395419,
0.0000024704,
0.00000161893,
0.00000101516,
0.000000606867,
0.000000379144,
0.000000226654,
0.000000141604,
0.0000000846513,
0.0000000482441,
0.0000000256408,
0.0000000129918,
0.00000000740425,
0.00000000402294,
0.00000000240493,
0.00000000172768]


plt.semilogy(x_exp, y_exp, 'r--', marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)
plt.minorticks_on()
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.savefig("Stanford.png", dpi=900)