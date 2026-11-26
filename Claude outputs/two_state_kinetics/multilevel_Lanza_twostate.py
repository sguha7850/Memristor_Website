import numpy as np
import matplotlib.pyplot as plt
import matplotlib.cm as cm
plt.rcParams.update({
    'axes.labelsize': 24,
    'xtick.labelsize': 18,
    'ytick.labelsize': 18
}) 
# --- 1. Physical Constants ---
k_B = 8.617e-5          # Boltzmann constant (eV/K)
T = 300                 # Temperature (K)
G0 = 1.139e-2           # DP1 conductance
L = 0.7e-9              # Device thickness (0.7nm)

# --- 2. Model Parameters ---
Ea = 2.0                # Activation Energy (eV)
beta = 1.779e-9         # Field coupling constant (eV*m/V)
q = 1.6e-19
alpha = beta / (L * q)
k_attempt = 6e12        # Attempt frequency (Hz)

# Schottky Parameters
Is = 1e-4
n_set = 12
n_reset = 13.56
vt = 0.026

# Metallic Parameters
N_channels = 1
G_metallic = N_channels * G0

# --- 3. Simulation Setup ---
freq = 1e3
num_cycles = 10
pts_per_cycle = 1000
total_pts = num_cycles * pts_per_cycle
t = np.linspace(0, num_cycles/freq, total_pts)

V_max = 1.5
V_signal = V_max * np.sin(2 * np.pi * freq * t)
dt = t[1] - t[0]

Eset_array = np.linspace(3.98, 3.0, num_cycles)
Ereset_array = np.linspace(3.772, 2.8, num_cycles)

class MoTe2:
    def __init__(self):
        self.v_off = 0
        self.v_on = 0
        self.Eset = 3.98
        self.Ereset = 3.772
        self.w = 0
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

for idx, v in enumerate(V_signal):
    cycle_idx = idx // pts_per_cycle
    memristor.Eset = Eset_array[cycle_idx]
    memristor.Ereset = Ereset_array[cycle_idx]

    kf, kr = memristor.rates(v)
    memristor.w = np.clip(memristor.step(memristor.w, kf, kr, dt, memristor.p_set, memristor.p_reset), 0, 1)

    n_current = n_set if v >= 0 else n_reset
    I_sch = Is * (np.exp(np.abs(v) / (n_current * vt)) - 1) * np.sign(v)
    I_met = G_metallic * v
    
    I_total = (1 - memristor.w) * I_sch + memristor.w * I_met
    I_clipped = np.maximum(np.abs(I_total), 1e-6)
    current.append(I_clipped)
    

current = np.array(current)

I_comp_max = np.max(current[:pts_per_cycle])
positive_v_mask = V_signal > 0
current = np.where(positive_v_mask & (current > I_comp_max), I_comp_max, current)


colors = cm.plasma(np.linspace(0, 0.85, num_cycles))

fig_iv, ax_iv = plt.subplots(figsize=(7, 5))

for i in range(num_cycles):
    start = i * pts_per_cycle
    end = (i + 1) * pts_per_cycle
    v_cycle = V_signal[start:end]
    i_cycle = current[start:end]
    
    ax_iv.plot(v_cycle, np.abs(i_cycle), color=colors[i], linewidth=1.5)

ax_iv.set_yscale('log')
ax_iv.set_xlim([-2.0, 2.0])

sm = plt.cm.ScalarMappable(cmap=cm.plasma, norm=plt.Normalize(vmin=1, vmax=num_cycles))
sm.set_array([])
cbar = fig_iv.colorbar(sm, ax=ax_iv)
cbar.set_label('Cycle Progression')

fig_iv.savefig('multilevel_Lanza_plot.png', dpi=300, bbox_inches='tight')

plt.show()