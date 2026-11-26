#https://doi.org/10.1038/s41928-023-01071-2
import numpy as np
import sys
np.set_printoptions(threshold=sys.maxsize)
import matplotlib.pyplot as plt
plt.rcParams.update({
    'axes.labelsize': 24,
    'xtick.labelsize': 28,
    'ytick.labelsize': 28
}) 
fig, ax = plt.subplots()

# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 10**(-2.43)            # DP1 conductance
L = 0.7e-8                # Device thickness (7nm)

# --- 2. Model Parameters (Updated for Ea = 2.0 eV) ---
Ea = 2.0                # NEW: High Activation Energy (2 eV)
beta = 1.48e-8          # Field coupling constant (eV*m/V)
beta_fp=1.40e-8 
q = 1.6e-19
alpha = beta / (L * q)
alpha_fp = beta_fp / (L * q)
k_attempt = 8E12      # Attempt frequency (Hz)

# Schottky Parameters (Initial 2H Phase)
Is = 0.3e-5
n_set=9
n_reset=9
vt = 0.026

# Metallic Parameters (Final 1T' Phase)
N_channels = 1
G_metallic = N_channels * G0
s_set=0.12
s_reset=1

freq = 1e3                          
num_cycles = 50                   

# Adjusted total points to ensure clean array slicing per cycle (exactly 1000 pts per cycle)
pts_per_cycle = 1000
total_pts = num_cycles * pts_per_cycle
t = np.linspace(0, num_cycles/freq, total_pts)   

V_max = 0.343                         
V_signal = V_max * np.sin(2 * np.pi * freq * t)
V_signal[V_signal < 0] *= 1
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.v_off = 0
        self.v_on = 0
        self.Eset = 0.9
        self.Ereset = 0.85
        self.Eset_fp = 0.9
        self.Ereset_fp = 0.8

        self.w_off = 10e-9
        self.w_on = 0.0
        self.w_init = 0
        self.w = self.w_init
        self.w_fp = self.w_init
        self.p_set = 1
        self.p_reset = 1

    @staticmethod
    def step(w, kf, kr, dt, p_set, p_reset):
        return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt

    def rates(self, v):
        kf = k_attempt * np.exp(-(self.Eset - alpha*q*v) / (k_B * T))
        kr = k_attempt * np.exp(-(self.Ereset + alpha*q*v) / (k_B * T))
        return kf, kr

    def rates_fp(self, v):
        kf = k_attempt * np.exp(-(self.Eset_fp - alpha_fp*q*v) / (k_B * T))
        kr = k_attempt * np.exp(-(self.Ereset_fp + alpha_fp*q*v) / (k_B * T))
        return kf, kr

memristor = MoTe2()
current = []
state = []
derivative = []

current_fp = []
state_fp = []
derivative_fp = []

for v in V_signal:
    kf, kr = memristor.rates(v)
    dw_val = (memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset) - memristor.w) / dt
    derivative.append(dw_val)
    memristor.w = np.clip(memristor.w + dw_val * dt, 0, 1)
    state.append(memristor.w)
    
    kf_fp, kr_fp = memristor.rates_fp(v)
    dw_val_fp = (memristor.step(memristor.w_fp, kf_fp, kr_fp, dt, memristor.p_set, memristor.p_reset) - memristor.w_fp) / dt
    derivative_fp.append(dw_val_fp)
    memristor.w_fp = np.clip(memristor.w_fp + dw_val_fp * dt, 0, 1)
    state_fp.append(memristor.w_fp)
    
    print(v,memristor.w )
    if v >= 0:
        n_current = n_set
    else:
        n_current = n_reset
    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1)  * np.sign(v)
    I_met = G_metallic * v
    
    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-9)
    
    I_total_fp = (1 - memristor.w_fp) * I_sch + memristor.w_fp * I_met
    I_clipped_fp = np.maximum(np.abs(I_total_fp), 1e-9)    
    current_fp.append(I_clipped_fp)
    current.append(I_clipped)
plt.plot(V_signal,state)
plt.show()

plt.figure(figsize=(10, 6.8))
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Free Data",linewidth=3)
plt.semilogy(V_signal, current_fp, color="#02F8EC", linestyle='dotted', label="Ab inito Model", linewidth=3)

x_exp = [-0.000741466,
0.00185,
0.00444,
0.00726,
0.00985,
0.01244,
0.01503,
0.01762,
0.02938,
0.04138,
0.05974,
0.08069,
0.10563,
0.12399,
0.14235,
0.1607,
0.16329,
0.16588,
0.16871,
0.17529,
0.17788,
0.18447,
0.19365,
0.20283,
0.22119,
0.24213,
0.26308,
0.28143,
0.30262,
0.32356,
0.34451,
0.30779,
0.27767,
0.25649,
0.23813,
0.21719,
0.19624,
0.17529,
0.15411,
0.13317,
0.11481,
0.09387,
0.0781,
0.05715,
0.04515,
0.02938,
0.0202,
0.0202,
0.01762,
0.01503,
0.01244,
0.00985,
0.00726,
0.00444,
0.00185,
-0.000741466,
-0.00733,
-0.00992,
-0.01251,
-0.0151,
-0.01769,
-0.02428,
-0.03604,
-0.05463,
-0.07958,
-0.10053,
-0.12147,
-0.14242,
-0.16077,
-0.18572,
-0.19231,
-0.20408,
-0.20408,
-0.21067,
-0.21326,
-0.21608,
-0.22243,
-0.22526,
-0.23444,
-0.24103,
-0.25679,
-0.28151,
-0.30269,
-0.32363,
-0.34858,
-0.22243,
-0.20408,
-0.18313,
-0.1556,
-0.13465,
-0.11629,
-0.09794,
-0.07676,
-0.06099,
-0.04263,
-0.03087,
-0.02169,
-0.0191,
-0.01651,
-0.01651,
-0.01251,
-0.01251,
-0.00992,
-0.00733,
-0.00474,
-0.00192,
-0.00192]
y_exp = [0.00000000284765,
0.00000000411605,
0.00000000756984,
0.0000000166586,
0.0000000366599,
0.0000000874207,
0.000000182643,
0.000000317391,
0.000000458764,
0.000000701776,
0.00000101436,
0.00000146618,
0.00000176272,
0.00000201196,
0.00000229643,
0.00000290812,
0.00000479779,
0.00000878206,
0.000016075,
0.0000318843,
0.0000701664,
0.000129043,
0.000186522,
0.000255954,
0.000324132,
0.000410471,
0.000519808,
0.000624943,
0.000713303,
0.000814157,
0.000978825,
0.00103,
0.000978825,
0.000857573,
0.000814157,
0.000713303,
0.00067719,
0.000593303,
0.000519808,
0.00043236,
0.000359624,
0.000299124,
0.000248802,
0.00018131,
0.000132127,
0.0000914107,
0.0000632416,
0.0000499393,
0.0000363924,
0.0000251777,
0.0000165371,
0.00000899192,
0.00000455489,
0.00000229643,
0.00000131525,
0.000000597664,
0.00000216989,
0.00000479779,
0.0000100237,
0.000023903,
0.000047411,
0.0000685288,
0.000104335,
0.000158851,
0.000229606,
0.000290766,
0.000349576,
0.00042028,
0.000479703,
0.000479703,
0.000331877,
0.00026207,
0.00018131,
0.0000914107,
0.0000632416,
0.0000415379,
0.0000226929,
0.0000156998,
0.0000108106,
0.00000791534,
0.00000693483,
0.00000833744,
0.0000100237,
0.000011441,
0.0000130586,
0.00000547615,
0.00000479779,
0.00000420346,
0.0000033193,
0.00000276089,
0.00000229643,
0.00000167348,
0.00000131525,
0.000000963007,
0.000000629536,
0.000000497118,
0.000000326514,
0.00000017838,
0.000000123411,
0.0000000748039,
0.0000000477594,
0.0000000289488,
0.0000000158152,
0.0000000115251,
0.0000000069858,
0.0000000055164,
0.00000000317442]
plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)

plt.minorticks_on()
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.show()
plt.savefig("nature_electronics.png", dpi=900)

