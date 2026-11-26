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

# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 0.6e-2             # DP1 conductance
L = 0.7e-9              # Device thickness (0.7nm)

# --- 2. Model Parameters ---
Ea = 2.0                # Activation Energy (eV)
beta = 1.130e-9           # Field coupling constant (eV*m/V)
q = 1.6e-19
alpha = beta / (L * q)
k_attempt = 6e12        # Attempt frequency (Hz)

# Schottky Parameters
Is = 3000e-9
n_set = 14.62
n_reset = 13.56
vt = 0.026

# Metallic Parameters
N_channels = 1
G_metallic = N_channels * G0
# --- 3. Simulation Setup (UPDATED FOR MULTIPLE CYCLES) ---
freq = 1e3
num_cycles = 1

# Adjusted total points to ensure clean array slicing per cycle (exactly 1000 pts per cycle)
pts_per_cycle = 1000
total_pts = num_cycles * pts_per_cycle
t = np.linspace(0, num_cycles/freq, total_pts)

V_max = 3
V_signal = V_max * np.sin(2 * np.pi * freq * t)
V_signal[V_signal < 0] *= 0.8
dt = t[1] - t[0]

class MoTe2:
    def __init__(self):
        self.v_off = 0
        self.v_on = 0
        self.Eset = 4.2
        self.Ereset =3.571

        self.w_init = 0
        self.w = self.w_init
        self.p_set = 1
        self.p_reset = 1
        self.U0 = 10.0
        self.delta_E = 0.0
        self.eta = 1.0
        self.sigma = 0.005

    @staticmethod
    def step(w, kf, kr, dt, p_set, p_reset):
        return w + (kf * (1 - w) ** p_set - kr * w ** p_reset) * dt

    def rates(self, v):
        kf = k_attempt * np.exp(-(self.Eset - alpha*q*v) / (k_B * T))
        kr = k_attempt * np.exp(-(self.Ereset + alpha*q*v) / (k_B * T))
        return kf, kr

    def dU_dw(self):
            return self.U0 * (4 * self.w**3 - 6 * self.w**2 + 2 * self.w) + self.delta_E

memristor = MoTe2()
current = []
state = []

for v in V_signal:
    kf, kr = memristor.rates(v)
    dw_det = memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset) - memristor.w

    drift_stoch = - (1.0 / memristor.eta) * memristor.dU_dw() * dt
    diffusion_stoch = (memristor.sigma / memristor.eta) * np.random.normal(0, 1) * np.sqrt(dt)

    dw_stoch = drift_stoch + diffusion_stoch
    total_dw = dw_det 

    memristor.w = np.clip(memristor.w + total_dw, 0, 1)
    state.append(memristor.w)

    if v >= 0:
        n_current = n_set
    else:
        n_current = n_reset

    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1) * np.sign(v)
    I_met = G_metallic * v

    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-7)
    current.append(I_clipped)
current = np.array(current)

HRS_list = []
LRS_list = []

for i in range(num_cycles):
    start_idx = i * pts_per_cycle
    end_idx = (i + 1) * pts_per_cycle

    v_cycle = V_signal[start_idx:end_idx]
    i_cycle = current[start_idx:end_idx]

    valid_indices = np.where(v_cycle > 0.05)[0]

    if len(valid_indices) > 0:
        r_cycle = np.abs(v_cycle[valid_indices]) / np.abs(i_cycle[valid_indices])

        HRS_list.append(np.max(r_cycle))
        LRS_list.append(np.min(r_cycle))
    else:
        HRS_list.append(np.nan)
        LRS_list.append(np.nan)
fig = plt.figure(figsize=(10, 6.8))


x_exp = [-0.00878,
-0.00878,
0.03016,
0.09999,
0.25576,
0.45181,
0.6237,
0.83452,
0.97552,
1.03058,
1.06952,
1.1944,
1.31929,
1.39046,
1.54623,
1.71811,
1.91417,
2.03905,
2.12499,
2.21093,
2.21093,
2.31299,
2.31299,
2.31299,
2.31299,
2.31299,
2.31299,
2.48487,
2.79641,
3.05558,
2.11693,
1.88999,
1.60934,
1.39717,
1.20246,
0.97552,
0.80364,
0.63175,
0.63175,
0.50687,
0.40482,
0.26382,
0.13893,
0.01405,
-0.01684,
-0.03295,
-0.06384,
-0.11889,
-0.17395,
-0.32972,
-0.54054,
-0.69766,
-0.90848,
-1.13542,
-1.41607,
-1.6269,
-1.8149,
-1.8149,
-1.8149,
-1.83101,
-1.84578,
-1.8619,
-1.87801,
-2.04989,
-2.24461,
-2.4326,
-1.78401,
-1.50202,
-1.20525,
-0.89237,
-0.62648,
-0.41566,
-0.22095,
-0.11889,
-0.08801,
-0.08801]
y_exp = [0.000000995984,
0.00000151737,
0.00000338787,
0.00000688437,
0.0000139895,
0.0000250269,
0.000035676,
0.0000508563,
0.0000682103,
0.0000972342,
0.000138608,
0.000121353,
0.000114179,
0.000142501,
0.000134077,
0.000178835,
0.000224434,
0.000319932,
0.000535543,
0.000572352,
0.00102,
0.00102,
0.00137,
0.00195,
0.0037,
0.00564,
0.00804,
0.00804,
0.00804,
0.00804,
0.00804,
0.00804,
0.00804,
0.00804,
0.00708,
0.0062,
0.00496,
0.00396,
0.00278,
0.00207,
0.00166,
0.00116,
0.000650124,
0.000319932,
0.000168263,
0.000074946,
0.000099965,
0.000178835,
0.000363405,
0.000990454,
0.00166,
0.00278,
0.00465,
0.00583,
0.00728,
0.00778,
0.00778,
0.00778,
0.00435,
0.00244,
0.00102,
0.000401508,
0.000178835,
0.000178835,
0.000224434,
0.000224434,
0.000125454,
0.000099965,
0.0000800972,
0.0000561886,
0.0000368817,
0.000022033,
0.0000098137,
0.00000411271,
0.00000172355,
0.0000011376]
plt.semilogy(V_signal, current, color="#0A0A0A", linestyle='-', label="Emperical Model",linewidth=3)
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
plt.show()
plt.savefig("honey.png", dpi=900)
