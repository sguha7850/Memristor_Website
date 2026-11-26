import numpy as np
import matplotlib.pyplot as plt

# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 0.9e-4             # DP1 conductance
L = 0.7e-9                # Device thickness (7nm)

# --- 2. Model Parameters (Updated for Ea = 2.0 eV) ---
Ea = 2.0                # NEW: High Activation Energy (2 eV)
beta = 0.6e-9   
beta_fp = 10**(-10.017) # Field coupling constant (eV*m/V)
k_attempt = 6e12        # Attempt frequency (Hz)
q=1.6e-19
alpha = beta / (L * q)
alpha_fp = beta_fp / (L * q)
# Schottky Parameters (Initial 2H Phase)
Is = 1e-12
n_set=45
n_reset=45
vt = 0.026

# Metallic Parameters (Final 1T' Phase)
N_channels = 1
G_metallic = N_channels * G0
s_set=0.12
s_reset=1

freq = 1e3                          # 1 kHz
t = np.linspace(0, 1/freq, 25000)   # 2 full cycles
V_max = 4.5                          # 2V Amplitude
V_signal = V_max * np.sin(2 * np.pi * freq * t)
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.v_off = 0.0
        self.v_on = 0
        self.Eset = 3.6
        self.Ereset = 4.1
        self.Eset_fp = 1.091
        self.Ereset_fp = 1.107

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
plt.show()

plt.figure(figsize=(10, 6.8))
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Emperical Model",linewidth=3)
plt.minorticks_on()
x_exp = [0.05689,
0.05689,
0.05689,
0.05689,
0.05689,
0.08927,
0.08927,
0.19453,
0.32946,
0.72078,
1.14179,
1.59249,
2.11875,
2.75026,
3.38447,
3.70023,
4.22648,
4.57193,
4.88768,
4.04567,
4.04567,
4.04567,
4.04567,
4.04567,
4.04567,
3.91073,
3.80548,
3.80548,
3.80548,
3.80548,
3.56259,
3.56259,
3.56259,
3.56259,
3.56259,
3.56259,
3.56259,
3.56259,
3.42765,
3.35208,
3.3224,
3.18746,
3.15777,
3.05252,
2.84202,
2.6612,
2.55595,
2.4507,
2.37513,
2.37513,
2.19431,
2.19431,
2.11875,
2.04318,
2.01349,
1.98381,
1.87856,
1.84887,
1.81918,
1.7895,
1.75711,
1.72743,
1.65186,
1.54661,
1.51692,
1.44136,
1.36579,
1.1256,
0.94478,
0.76397,
0.58585,
0.58585,
0.44821,
0.41852,
0.41852,
0.41852,
0.28358,
0.28358,
0.14865,
0.14865,
-0.03217,
-0.06186,
-0.06186,
-0.06186,
-0.09154,
-0.22918,
-0.22918,
-0.22918,
-0.33443,
-0.4073,
-0.43969,
-0.43969,
-0.54494,
-0.6205,
-0.69337,
-0.79862,
-0.97944,
-1.11438,
-1.11438,
-1.32758,
-1.34107,
-1.44633,
-1.44633,
-1.55158,
-1.55158,
-1.62714,
-1.7324,
-1.86733,
-2.00227,
-2.13991,
-2.27485,
-2.3801,
-2.3801,
-2.5906,
-2.5906,
-2.72554,
-2.83079,
-2.93605,
-3.0413,
-3.14655,
-3.28149,
-3.28149,
-3.38674,
-3.41913,
-3.49199,
-3.62963,
-3.80775,
-3.88331,
-3.95888,
-4.19907,
-4.30432,
-4.40957,
-4.51752,
-4.59039,
-4.69564,
-4.83328,
-4.83328,
-4.83328,
-4.69564,
-4.5607,
-4.48514,
-4.45545,
-4.45545,
-4.45545,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.42577,
-4.21526,
-4.03444,
-3.689,
-3.26799,
-2.74173,
-2.28834,
-1.83765,
-1.38695,
-0.96595,
-0.57462,
-0.22918,
-0.09154,
-0.06186,
-0.06186,
-0.06186,
-0.06186,
-0.06186,
-0.06186,
-0.06186,
-0.06186,
-0.06186]
y_exp = [0.0000000464104,
0.0000000635817,
0.000000130415,
0.000000306846,
0.000000788991,
0.00000202873,
0.00000525875,
0.0000107865,
0.0000221246,
0.0000520554,
0.0000779372,
0.000116687,
0.00015986,
0.000219007,
0.000274546,
0.000300038,
0.000376125,
0.000376125,
0.000376125,
0.000274546,
0.000146278,
0.0000453807,
0.000017649,
0.00000628066,
0.0000026694,
0.00000178293,
0.00000458446,
0.00000940338,
0.0000303105,
0.000116687,
0.00000399662,
0.00000155432,
0.000000441236,
0.000000136887,
0.0000000424672,
0.0000000131748,
0.00000000468847,
0.00000000133095,
0.000000000709131,
0.00000000272997,
0.00000000642316,
0.00000000342227,
0.00000000199269,
0.00000000468847,
0.00000000701957,
0.00000000961674,
0.00000000642316,
0.00000000429013,
0.00000000228578,
0.00000000151444,
0.00000000151444,
0.000000000881814,
0.000000000588977,
0.000000000429913,
0.000000000287146,
0.000000000152991,
0.0000000000544444,
0.0000000000265434,
0.0000000000112815,
0.00000000000479485,
0.0000000000025547,
0.000000000000901822,
0.000000000000386398,
0.000000000000186867,
7.94223E-14,
0.000000000000038721,
2.82637E-14,
2.82637E-14,
2.06306E-14,
2.06306E-14,
2.06306E-14,
4.23163E-14,
5.79729E-14,
0.000000000000038721,
2.58623E-14,
1.50589E-14,
1.50589E-14,
0.000000000000038721,
5.30474E-14,
1.64572E-14,
4.62454E-14,
4.23163E-14,
0.000000000000030888,
1.79853E-14,
1.20126E-14,
2.82637E-14,
0.000000000000038721,
7.94223E-14,
7.94223E-14,
7.94223E-14,
4.62454E-14,
2.46396E-14,
8.75003E-14,
0.000000000000149066,
0.000000000000279777,
0.000000000000480492,
0.000000000000602341,
0.000000000000901822,
0.0000000000015488,
0.0000000000015488,
0.00000000000279191,
0.00000000000279191,
0.00000000000418004,
0.00000000000418004,
0.00000000000857386,
0.0000000000117461,
0.0000000000160921,
0.0000000000160921,
0.0000000000160921,
0.0000000000160921,
0.0000000000160921,
0.0000000000302027,
0.0000000000566867,
0.0000000000566867,
0.0000000000973543,
0.0000000000973543,
0.000000000229058,
0.0000000000890827,
0.000000000071062,
0.000000000122042,
0.000000000209597,
0.000000000359963,
0.000000000359963,
0.000000000209597,
0.000000000122042,
0.000000000182722,
0.000000000145758,
0.000000000199688,
0.000000000275787,
0.000000000199688,
0.000000000301395,
0.000000000517618,
0.000000000517618,
0.00000000133095,
0.00000000182339,
0.00000000272997,
0.00000000468847,
0.00000000642316,
0.00000000642316,
0.00000000642316,
0.0000000120555,
0.0000000338764,
0.0000000464104,
0.000000130415,
0.000000223976,
0.000000526979,
0.00000185636,
0.00000477327,
0.0000122735,
0.0000347686,
0.0000818047,
0.000167793,
0.000471507,
0.000515288,
0.000411049,
0.000376125,
0.000300038,
0.000239343,
0.000192473,
0.000153537,
0.000112072,
0.0000818047,
0.0000476327,
0.0000232225,
0.00000987001,
0.00000419495,
0.0000024426,
0.00000130142,
0.000000693399,
0.000000369443,
0.000000215117,
0.000000125257,
0.0000000667369,
0.0000000355575]



import matplotlib.ticker as ticker

plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)

ax = plt.gca()

ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(5))

subs_2_decades = np.concatenate([np.arange(2, 10) * 0.01, np.arange(1, 10) * 0.1])
ax.yaxis.set_major_locator(ticker.LogLocator(base=100.0, numticks=15))
ax.yaxis.set_minor_locator(ticker.LogLocator(base=100.0, subs=subs_2_decades, numticks=100))

ax.yaxis.set_minor_formatter(ticker.NullFormatter())

plt.tick_params(axis='both', which='major', direction='out', length=12, width=2, labelsize=22)
plt.tick_params(axis='both', which='minor', direction='out', length=6, width=1)

plt.savefig("atomrister_graphene.png", dpi=900, bbox_inches='tight')
plt.show()