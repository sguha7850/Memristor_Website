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
G0 = 10**(-7.64)             # DP1 conductance
L = 0.7e-9                # Device thickness (7nm)

# --- 2. Model Parameters (Updated for Ea = 2.0 eV) ---
#Ea = 2.0                # NEW: High Activation Energy (2 eV)
beta = 10**(-9.18)
beta_fp = 10**(-9.925)   # Field coupling constant (eV*m/V)
q = 1.6e-19
alpha = beta / (L * q)
alpha_fp = beta_fp / (L * q)
k_attempt = 28E12       # Attempt frequency (Hz)

# Schottky Parameters (Initial 2H Phase)
Is = 10**(-10.94)
n_set=28.94
n_reset=25.8
vt = 0.026

# Metallic Parameters (Final 1T' Phase)
N_channels = 1
G_metallic = N_channels * G0
s_set=5
s_reset=1

freq = 1e3                          # 1 kHz
t = np.linspace(0, 1/freq, 25000)   # 2 full cycles
V_max = 6.008                         # 2V Amplitude
V_signal = V_max * np.sin(2 * np.pi * freq * t)
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.v_off = 0.0
        self.v_on = 0
        self.Eset = 6.062
        self.Ereset = 6.027
        self.Eset_fp = 1.17
        self.Ereset_fp = 1.42

        self.w_off = 10e-9
        self.w_on = 0.0
        self.w_init = 0
        self.w = self.w_init
        self.w_fp = self.w_init
        self.p_set = 9
        self.p_reset = 15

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
    derivative_fp.append(dw_val)
    memristor.w_fp = np.clip(memristor.w_fp + dw_val_fp * dt, 0, 1)
    state_fp.append(memristor.w_fp)
    if v >= 0:
        n_current = n_set
    else:
        n_current = n_reset
    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1)  * np.sign(v)
    I_met = G_metallic * v
    
    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-13)
    current.append(I_clipped)
    I_total_fp = (1 - memristor.w_fp) * I_sch + memristor.w_fp * I_met
    I_clipped_fp = np.maximum(np.abs(I_total_fp), 1e-13)    
    current_fp.append(I_clipped_fp)
plt.plot(V_signal,state)

plt.figure(figsize=(10, 6.8))
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Emperical Model",linewidth=3)
plt.semilogy(V_signal, current_fp, color="#02F8EC", linestyle='dotted', label="Ab inito Model", linewidth=3)

x_exp = [
0.03181,
0.10854,
0.18528,
0.30872,
0.43549,
0.56227,
0.73909,
0.91591,
1.16613,
1.51976,
2.07691,
2.68077,
3.38805,
4.11868,
4.47232,
4.90269,
5.37977,
5.86019,
5.98696,
5.98696,
5.98696,
5.98696,
5.91023,
5.60663,
5.253,
4.95274,
4.5991,
4.2955,
3.86846,
3.48813,
3.1345,
2.65742,
2.22704,
1.74663,
1.31959,
0.93926,
0.46218,
0.23532,
0.18528,
0.1319,
0.08185,
0.08185,
0.08185,
-0.04159,
-0.09497,
-0.09497,
-0.21841,
-0.47196,
-0.95238,
-1.42945,
-1.90987,
-2.39029,
-3.17096,
-3.90159,
-4.58218,
-5.26611,
-5.79323,
-6.02009,
-6.02009,
-6.02009,
-5.79323,
-5.31615,
-4.65892,
-3.87824,
-3.04419,
-2.21347,
-1.60627,
-1.05246,
-0.62209,
-0.27179,
-0.14501,
-0.09497]
y_exp = [
0.0000000000270878,
0.0000000000517155,
0.000000000113607,
0.000000000248052,
0.000000000544913,
0.00000000131176,
0.00000000286412,
0.00000000546811,
0.0000000120122,
0.0000000262276,
0.0000000456944,
0.0000000691877,
0.00000010476,
0.000000114799,
0.000000114799,
0.000000114799,
0.000000114799,
0.000000114799,
0.000000114799,
0.000000091045,
0.0000000525777,
0.000000038052,
0.0000000330704,
0.000000021841,
0.00000001144,
0.00000000546811,
0.00000000286412,
0.0000000018125,
0.00000000119705,
0.000000000866341,
0.000000000497261,
0.000000000328412,
0.000000000216897,
0.000000000172017,
0.000000000108196,
0.0000000000714569,
0.0000000000410148,
0.0000000000298653,
0.0000000000148978,
0.00000000000447891,
0.00000000000205134,
0.000000000000616717,
0.000000000000170232,
0.0000000000009805,
0.00000000000326136,
0.00000000000855104,
0.0000000000225574,
0.0000000000684696,
0.00000000022636,
0.000000000597131,
0.00000000131176,
0.00000000207285,
0.00000000361137,
0.00000000546811,
0.00000000827949,
0.0000000131633,
0.0000000199311,
0.000000021841,
0.000000047688,
0.000000091045,
0.0000000997697,
0.000000109999,
0.000000109999,
0.0000000997697,
0.0000000796099,
0.0000000525777,
0.0000000275394,
0.0000000104396,
0.00000000343934,
0.000000000717059,
0.000000000216897,
0.0000000000652082]
plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)

plt.minorticks_on()

plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=28)
plt.tick_params(axis='both', which='minor', length=6, width=1)

ax = plt.gca()

from matplotlib.ticker import LogLocator, AutoMinorLocator
ax.xaxis.set_minor_locator(AutoMinorLocator())

ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=(0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9), numticks=100))
ax.yaxis.set_minor_formatter(plt.NullFormatter())

plt.tight_layout()
plt.savefig("Sanchali_NbOCl2.png", dpi=900)
plt.show()

