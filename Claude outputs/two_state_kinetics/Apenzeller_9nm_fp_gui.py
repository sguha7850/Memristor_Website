# Interactive first-principles (ab initio) two-state-kinetics memristor model, MoTe2 9 nm device.
# Based on Apenzeller_model_9nm_twostate.py (original file untouched). Only the first-principles
# branch (rates_fp / w_fp / current_fp) is simulated here; the "free model" branch is not drawn.
# Requirements: python 3, numpy, matplotlib.   Run:  python Apenzeller_9nm_fp_gui.py
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.ticker import LogLocator, AutoMinorLocator

# ---- fixed constants (same as original file) ----
k_B = 8.617e-5      # eV/K
q = 1.6e-19
vt = 0.026
freq = 1e3
N_STEPS = 25000

# ---- experimental data, 9 nm device (copied verbatim from the original file) ----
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

# ---- default parameters (original values) ----
DEFAULTS = dict(
    Eset_fp=2.0, Ereset_fp=0.5, alpha_fp=0.56,          # first-principles (alpha_fp in units of 1e19)
    k_attempt=8e12, Is=0.6e-7, n_set=7.0, n_reset=8.0,  # shared with the free model
    G0=1.5, T=300.0, V_max=2.0,                         # G0 in units of 1e-4 S
)

def simulate(Eset_fp, Ereset_fp, alpha_fp, k_attempt, Is, n_set, n_reset, G0, T, V_max):
    """Two-state kinetics, first-principles branch. Same equations as the original file.
    alpha_fp in 1e19, G0 in 1e-4 S."""
    alpha = alpha_fp * 1e19
    G_met = G0 * 1e-4
    t = np.linspace(0, 1 / freq, N_STEPS)
    V = V_max * np.sin(2 * np.pi * freq * t)
    dt = t[1] - t[0]
    kT = k_B * T
    w = 0.0
    W = np.empty(N_STEPS); I = np.empty(N_STEPS)
    for i, v in enumerate(V):
        kf = k_attempt * math.exp(-(Eset_fp - alpha * q * v) / kT)
        kr = k_attempt * math.exp(-(Ereset_fp + alpha * q * v) / kT)
        ks = kf + kr
        if ks * dt < 1e-12:                       # small-step branch (same as original)
            w_new = w + (kf * (1 - w) - kr * w) * dt
        else:                                     # exact solution over one step
            w_inf = kf / ks
            w_new = w_inf + (w - w_inf) * math.exp(-ks * dt)
        dw = (w_new - w) / dt
        w = min(max(w + dw * dt, 0.0), 1.0)       # same clip as original
        n = n_set if v >= 0 else n_reset
        # exponent of the Schottky term can overflow for extreme slider values -> cap (only affects absurd settings)
        arg = min(abs(v) / (n * vt), 700.0)
        I_sch = Is * (math.exp(arg) - 1) * np.sign(v)
        I_met = G_met * v
        I_tot = (1 - w) * I_sch + w * I_met
        W[i] = w
        I[i] = max(abs(I_tot), 1e-10)
    return V, W, I

# ---- figure ----
fig = plt.figure(figsize=(13, 8.2))
fig.canvas.manager.set_window_title("MoTe2 9 nm - first-principles two-state kinetics model")
ax = fig.add_axes([0.07, 0.10, 0.50, 0.84])
axw = fig.add_axes([0.38, 0.17, 0.17, 0.22])   # inset: w(V)
V0, W0, I0 = simulate(**{k: DEFAULTS[k] for k in DEFAULTS})
ax.semilogy(x_exp, y_exp, 'o', mfc='none', mec='k', ms=7, mew=1.3, ls='none', label='Experimental data')
line, = ax.semilogy(V0, I0, color='#02A802', lw=2.6, ls='-', label='First-principles two-state model')
ax.set_xlabel('Voltage (V)', fontsize=14); ax.set_ylabel('|Current| (A)', fontsize=14)
ax.set_xlim(-2.2, 2.2); ax.set_ylim(1e-10, 3e-3)
ax.xaxis.set_minor_locator(AutoMinorLocator())
ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=(0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9), numticks=100))
ax.yaxis.set_minor_formatter(plt.NullFormatter())
ax.tick_params(axis='both', which='major', length=8, width=1.5, labelsize=12)
ax.tick_params(axis='both', which='minor', length=4, width=1)
ax.legend(loc='upper left', fontsize=11, frameon=False)
title = ax.set_title('', fontsize=11)
lw_, = axw.plot(V0, W0, color='#0066cc', lw=1.5)
axw.set_xlabel('V (V)', fontsize=9); axw.set_ylabel('w', fontsize=9); axw.set_ylim(-0.05, 1.05)
axw.tick_params(labelsize=8); axw.set_title('state w(V)', fontsize=9)

# ---- sliders ----
specs = [  # key, label, min, max, valinit, valfmt
    ('Eset_fp',   'E_set,fp (eV)',        0.5, 3.0,  '%.3f'),
    ('Ereset_fp', 'E_reset,fp (eV)',      0.0, 2.5,  '%.3f'),
    ('alpha_fp',  'alpha_fp (x1e19 1/C)', 0.1, 1.5,  '%.3f'),
    ('k_attempt', 'k_attempt (Hz, log10)', 9.0, 15.0, '%.2f'),
    ('Is',        'Is (A, log10)',        -10.0, -4.0, '%.2f'),
    ('n_set',     'n_set',                1.0, 20.0, '%.2f'),
    ('n_reset',   'n_reset',              1.0, 20.0, '%.2f'),
    ('G0',        'G0 (x1e-4 S)',         0.1, 10.0, '%.3f'),
    ('T',         'T (K)',                200., 450., '%.0f'),
    ('V_max',     'V_max (V)',            0.5, 3.0,  '%.2f'),
]
fig.text(0.62, 0.955, 'First-principles parameters', fontsize=12, weight='bold')
fig.text(0.62, 0.690, 'Shared / circuit parameters (same in free model)', fontsize=12, weight='bold')
sliders = {}
ys = [0.91, 0.865, 0.82,   0.645, 0.60, 0.555, 0.51, 0.465, 0.42, 0.375]
def init_val(k):
    d = DEFAULTS[k]
    return math.log10(d) if k in ('k_attempt', 'Is') else d
for (k, lab, lo, hi, fmt), y in zip(specs, ys):
    a = fig.add_axes([0.70, y, 0.26, 0.025])
    s = Slider(a, lab, lo, hi, valinit=init_val(k), valfmt=fmt)
    s.label.set_fontsize(10); s.label.set_position((-0.03, 0.5)); s.label.set_horizontalalignment('right')
    sliders[k] = s

def params():
    p = {k: s.val for k, s in sliders.items()}
    p['k_attempt'] = 10 ** p['k_attempt']; p['Is'] = 10 ** p['Is']
    return p

def update(_=None):
    p = params()
    V, W, I = simulate(**p)
    line.set_data(V, I); lw_.set_data(V, W)
    axw.set_xlim(V.min() * 1.05, V.max() * 1.05)
    title.set_text('E_set,fp=%.3f eV  E_reset,fp=%.3f eV  alpha_fp=%.3fe19  k_attempt=%.2e Hz  |  w_max=%.3f' %
                   (p['Eset_fp'], p['Ereset_fp'], p['alpha_fp'], p['k_attempt'], W.max()))
    fig.canvas.draw_idle()

for s in sliders.values():
    s.on_changed(update)

# ---- buttons ----
bax = fig.add_axes([0.70, 0.27, 0.12, 0.045]); breset = Button(bax, 'Reset to defaults')
def reset(_):
    for k, s in sliders.items():
        s.set_val(init_val(k))
breset.on_clicked(reset)
sax = fig.add_axes([0.84, 0.27, 0.12, 0.045]); bsave = Button(sax, 'Save PNG')
def save(_):
    fig.savefig('Apenzeller_9nm_fp_gui.png', dpi=300); print('saved Apenzeller_9nm_fp_gui.png')
bsave.on_clicked(save)
note = ('Model: dw/dt = kf(1-w) - kr w ;  kf = k_attempt exp[-(E_set - alpha q V)/kT],  kr = k_attempt exp[-(E_reset + alpha q V)/kT]\n'
        'w advanced with the exact one-step solution. I = (1-w) I_sch + w G0 V,  I_sch = Is (exp(|V|/(n vt)) - 1) sign(V);  1 kHz, 25000 steps.\n'
        'p_set, p_reset, v_on, v_off, w_on, w_off of the original class are not used by the two-state model.')
fig.text(0.62, 0.10, note, fontsize=8, va='top', wrap=True)
update()
plt.show()
