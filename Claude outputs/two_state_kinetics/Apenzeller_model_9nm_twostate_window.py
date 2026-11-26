# TWO-STATE KINETICS + WINDOW EXPONENTS (p_set, p_reset). Only the model class and the state-update lines differ from the original file.
import numpy as np
import sys
np.set_printoptions(threshold=sys.maxsize)
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, AutoMinorLocator

# from matplotlib.ticker import AutoMinorLocator, MultipleLocator
# plt.rcParams.update({
#     'axes.labelsize': 20,
#     'xtick.labelsize': 28,
#     'ytick.labelsize': 28,
#     "xtick.major.size": 12,
#     "ytick.major.size": 12,
#     "xtick.minor.size": 6,  # Minor tick length on X-axis
#     "ytick.minor.size": 6,  # Minor tick length on Y-axis
#     "xtick.minor.width": 0.9,  # (Optional) Minor tick thickness on X-axis
#     "ytick.minor.width": 0.9,  # (Optional) Minor tick thickness on Y-axis
#     "xtick.minor.visible": False,  # Enables minor ticks on X-axis automatically
#     "ytick.minor.visible": False,  # Enables minor ticks on Y-axis automatically
# }) 
# fig, ax = plt.subplots()
# fig, ax = plt.subplots()
# ax.yaxis.set_minor_locator(AutoMinorLocator())
# plt.minorticks_on()
# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 1.5e-4             # DP1 conductance
L = 9e-9                # Device thickness (7nm)

# --- 2. Model Parameters (Updated for Ea = 2.0 eV) ---
Ea = 2.0                # NEW: High Activation Energy (2 eV)
beta = 0.83e-8          # Field coupling constant (eV*m/V)
k_attempt = 8e12        # Attempt frequency (Hz)
alpha = 0.576e19
alpha_fp=0.56e19
q=1.6e-19
# Schottky Parameters (Initial 2H Phase)
Is = 0.6e-7
n_set=7
n_reset=8
vt = 0.026

# Metallic Parameters (Final 1T' Phase)
N_channels = 1
G_metallic = N_channels * G0
s_set=0.12
s_reset=1

freq = 1e3                          # 1 kHz
t = np.linspace(0, 1/freq, 25000)   # 2 full cycles
V_max = 2.0                           # 2V Amplitude
V_signal = V_max * np.sin(2 * np.pi * freq * t)
dt = t[1] - t[0]

class MoTe2:
    """Two-state population kinetics WITH window exponents:
        dw/dt = kf(V)*(1-w)**p_set - kr(V)*w**p_reset      (w = fraction of ON sites)
        kf = k_attempt*exp(-(Eset   - field)/kT)   forward (SET) rate
        kr = k_attempt*exp(-(Ereset + field)/kT)   reverse (RESET) rate
    p_set = p_reset = 1 gives back the plain two-state model (exact exponential step).
    For other exponents the equation is no longer linear in w and has no simple closed
    solution, so each time step uses the 'frozen-window exact step':
        kf_eff = kf*(1-w)**(p_set-1),  kr_eff = kr*w**(p_reset-1)   (evaluated at the start of the step)
        w_new  = w_inf + (w - w_inf)*exp(-(kf_eff+kr_eff)*dt),  w_inf = kf_eff/(kf_eff+kr_eff)
    which is exact for p_set = p_reset = 1, stays in [0,1], and has the correct equilibrium
    (kf*(1-w)**p_set = kr*w**p_reset). For other exponents it is a first-order-in-dt scheme."""
    def __init__(self): # Fixed to double underscores
        self.v_off = 0
        self.v_on = 0
        self.Eset = 1.8
        self.Ereset = 1.0
        self.Eset_fp = 2
        self.Ereset_fp = 0.5

        self.w_off = 10e-9
        self.w_on = 0.0
        self.w_init = 0    # Starts in OFF State
        self.w = self.w_init
        self.w_fp = self.w_init
        self.p_set = 2       # window exponent of (1-w)  (used again in this version)
        self.p_reset = 15.0  # window exponent of w      (used again in this version)

    @staticmethod
    def step(w, kf, kr, dt, p_set=1.0, p_reset=1.0):
        # frozen-window exact step of dw/dt = kf(1-w)^p_set - kr w^p_reset over one step at constant V
        wc = min(max(w, 1e-12), 1 - 1e-12)      # keeps 0**(p-1) finite when an exponent is below 1
        kf_eff = kf * (1 - wc) ** (p_set - 1)
        kr_eff = kr * wc ** (p_reset - 1)
        ks = kf_eff + kr_eff
        if ks * dt < 1e-12:
            return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt
        w_inf = kf_eff / ks
        return w_inf + (w - w_inf) * np.exp(-ks * dt)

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
    dw_val = (memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset) - memristor.w) / dt   # exact two-state step, expressed as a rate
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
    # I_sch = Is * (exp(v/nVt) - 1) (Thermionic emission current)
    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1)  * np.sign(v)
    I_met = G_metallic * v
    
    # Total current blending
    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-10)
    current.append(I_clipped)
    
    I_total_fp = (1 - memristor.w_fp) * I_sch + memristor.w_fp * I_met
    I_clipped_fp = np.maximum(np.abs(I_total_fp), 1e-10)    
    current_fp.append(I_clipped_fp)
plt.plot(V_signal,state)
plt.show()
#print(V_signal,state)

# --- Plotting ---
plt.figure(figsize=(10, 6.8))
plt.minorticks_on()

# Major ticks: length, thickness, and label (number) size
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=22)

# Minor ticks: shorter and thinner (labelsize has no effect on minor ticks, since they have no numbers)
plt.tick_params(axis='both', which='minor', length=6, width=1)
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Free Model",linewidth=3)
plt.semilogy(V_signal, current_fp, color="#02F802", linestyle='dotted', label="Ab inito Model", linewidth=3)

# Experimental Data Reference
x_exp = [-0.01405,
-0.01405,
0.00121,
0.01646,
0.04697,
0.07866,
0.12442,
0.18545,
0.24764,
0.30866,
0.38611,
0.46239,
0.57035,
0.66305,
0.78509,
0.89305,
1.04678,
1.21576,
1.41643,
1.57015,
1.66168,
1.84709,
2.01608,
1.54668,
1.54668,
1.54668,
1.50092,
1.43872,
1.36245,
1.30025,
1.22398,
1.14653,
1.05499,
0.9928,
0.88601,
0.79331,
0.73229,
0.67009,
0.62433,
0.56213,
0.50111,
0.44009,
0.3779,
0.31688,
0.26994,
0.22417,
0.1784,
0.13264,
0.11621,
0.10095,
0.07044,
0.05519,
0.02468,
0.02468,
0.02468,
0.02468,
0.00942,
-0.06803,
-0.09854,
-0.15956,
-0.2065,
-0.26752,
-0.34497,
-0.45175,
-0.55971,
-0.66767,
-0.77564,
-0.86717,
-0.94462,
-1.02089,
-1.08309,
-1.15936,
-1.23681,
-1.31309,
-1.42105,
-1.48207,
-1.52901,
-1.52901,
-1.69799,
-1.83646,
-1.97493,
-1.95968,
-1.89748,
-1.83646,
-1.77427,
-1.7285,
-1.65223,
-1.60529,
-1.60529,
-1.55952,
-1.49733,
-1.42105,
-1.31309,
-1.23681,
-1.15936,
-1.06783,
-0.95987,
-0.86717,
-0.77564,
-0.66767,
-0.59844,
-0.50573,
-0.42946,
-0.33675,
-0.26048,
-0.21354,
-0.15252,
-0.12201,
-0.09032,
-0.05981,
-0.05981,
-0.04456,
-0.04456,
-0.0293,
-0.0293]
y_exp = [0.000000340961,
0.000000545629,
0.000000873153,
0.00000147156,
0.00000235489,
0.00000376846,
0.00000572613,
0.0000101635,
0.0000171291,
0.0000288684,
0.0000486531,
0.000077858,
0.000131217,
0.000199383,
0.00030296,
0.000374196,
0.000374196,
0.000374196,
0.000374196,
0.000374196,
0.000374196,
0.000374196,
0.000374196,
0.00030296,
0.000222029,
0.000179762,
0.000146121,
0.000106662,
0.0000819972,
0.0000632878,
0.0000461971,
0.0000320194,
0.0000211567,
0.0000154434,
0.00000870077,
0.00000543707,
0.00000396881,
0.00000248009,
0.0000019142,
0.00000125977,
0.000000787225,
0.000000545629,
0.000000359088,
0.000000224392,
0.000000133143,
0.0000000832007,
0.0000000468751,
0.0000000249765,
0.0000000148198,
0.00000000879337,
0.00000000495417,
0.00000000293956,
0.00000000148722,
0.000000000929359,
0.000000000646715,
0.000000000404129,
0.00000000023979,
0.000000945582,
0.00000186155,
0.00000366481,
0.00000620112,
0.000010451,
0.0000167244,
0.0000281864,
0.0000475038,
0.0000685376,
0.0000935199,
0.000115509,
0.0000984917,
0.0000984917,
0.0000984917,
0.000103728,
0.000103728,
0.00012165,
0.000134929,
0.000184846,
0.000280871,
0.00038325,
0.00038325,
0.00038325,
0.00038325,
0.000345534,
0.000295803,
0.000295803,
0.000280871,
0.000280871,
0.000265632,
0.000227402,
0.000175515,
0.000142102,
0.00012165,
0.000103728,
0.0000843164,
0.0000685376,
0.0000554901,
0.0000428288,
0.0000329251,
0.0000253115,
0.0000176135,
0.000012208,
0.00000870077,
0.00000635115,
0.0000041798,
0.00000235489,
0.00000147156,
0.000000919573,
0.000000545629,
0.000000307407,
0.000000172504,
0.0000000971884,
0.0000000750128,
0.0000000519917,
0.0000000308493,
0.0000000192776,
0.0000000133614]

x_24nm=[0.02356,
0.0384,
0.07427,
0.10272,
0.13241,
0.16085,
0.21157,
0.26228,
0.31299,
0.40824,
0.50224,
0.61851,
0.77807,
0.97351,
1.14791,
1.34335,
1.53878,
1.73421,
1.94449,
2.10405,
2.30072,
2.51099,
2.70643,
2.2933,
2.2933,
2.2933,
2.2933,
2.19929,
2.11889,
1.95933,
1.82945,
1.7206,
1.56104,
1.40148,
1.25676,
1.12565,
0.99454,
0.82137,
0.64696,
0.51709,
0.37113,
0.25486,
0.12498,
-0.00613,
-0.00613,
-0.03458,
-0.03458,
-0.06303,
-0.11374,
-0.1793,
-0.28815,
-0.41926,
-0.59243,
-0.84723,
-1.08596,
-1.26036,
-1.37663,
-1.58691,
-1.74647,
-1.91964,
-2.1596,
-2.39832,
-2.63829,
-2.47872,
-2.47872,
-2.39832,
-2.34761,
-2.34761,
-2.34761,
-2.25361,
-2.0792,
-1.96293,
-1.81821,
-1.64381,
-1.49909,
-1.49909,
-1.49909,
-1.49909,
-1.43353,
-1.28881,
-1.14409,
-0.94866,
-0.8027,
-0.65798,
-0.51326,
-0.38215,
-0.30299,
-0.20898,
-0.14343,
-0.06303,
-0.04942,
-0.01974,
-0.01974,
-0.01974,
-0.00613,
-0.00613,
-0.00613,
-0.00613,
-0.00613]

y_24nm=[0.0000000523849,
0.0000000879346,
0.000000196828,
0.000000348428,
0.000000739551,
0.00000148851,
0.00000263498,
0.00000530347,
0.0000112568,
0.0000251967,
0.0000468293,
0.0000828979,
0.000146747,
0.000234624,
0.000355717,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000346393,
0.000273947,
0.000136108,
0.000102073,
0.0000807249,
0.0000641251,
0.0000422957,
0.0000317192,
0.000023893,
0.0000170666,
0.0000121906,
0.00000825711,
0.00000544623,
0.00000389021,
0.00000243315,
0.00000130916,
0.000000739551,
0.000000438624,
0.0000002613,
0.000000147609,
0.000000298414,
0.000000417775,
0.000000930995,
0.00000156973,
0.00000249865,
0.00000442314,
0.00000782989,
0.0000131434,
0.0000210142,
0.0000371996,
0.0000748724,
0.000150697,
0.000266766,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000426515,
0.000355717,
0.000222485,
0.000167591,
0.00013254,
0.000210974,
0.000281321,
0.000281321,
0.000337313,
0.000337313,
0.000337313,
0.000337313,
0.000337313,
0.00024094,
0.000163197,
0.0000967915,
0.0000549205,
0.000032573,
0.0000215799,
0.0000134973,
0.00000890253,
0.00000502907,
0.00000299595,
0.00000141149,
0.000000840864,
0.000000450431,
0.000000242356,
0.0000000815595,
0.000000040343,
0.000000019007,
0.00000000944343,
0.00000000469188,
0.00000000265046,
0.00000000131685,
0.000000000705408,
0.00000000042023,
0.000000000250342]
plt.semilogy(x_exp, y_exp, marker='o', markerfacecolor='none', markeredgecolor="#070707", linestyle='none', label="Experimental Data", markersize=9, markeredgewidth=1.5)

# ... (Your plotting code above this remains unchanged)

plt.minorticks_on()

# Major ticks: length, thickness, and label (number) size
plt.tick_params(axis='both', which='major', length=12, width=2, labelsize=28)
# Minor ticks: shorter and thinner
plt.tick_params(axis='both', which='minor', length=6, width=1)

ax = plt.gca()

# X-axis is linear, so AutoMinorLocator works perfectly
from matplotlib.ticker import LogLocator, AutoMinorLocator
ax.xaxis.set_minor_locator(AutoMinorLocator())

# Y-axis is logarithmic, so it requires LogLocator. 
# CRITICAL FIX: Add 'numticks=100' so it doesn't suppress the 56 minor ticks you need.
ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=(0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9), numticks=100))
ax.yaxis.set_minor_formatter(plt.NullFormatter())

plt.tight_layout()
plt.savefig("Apenzeller_9nm.png", dpi=900)
plt.show()