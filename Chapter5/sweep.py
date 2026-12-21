"""Independent first-order sweeps. No SPICE data is used."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
gm_stage = 0.5e-3
rout_stage = 1 / (2 * 6e-6)
cout = 2e-12

current = np.linspace(25, 100, 151) * 1e-6
beta = 2.4e-3
lam = 0.12
overdrive = np.sqrt(2 * current / beta)
gm = beta * overdrive
ro = 1 / (lam * current)

load = np.geomspace(20e3, 1e6, 200)
load_gain = gm_stage / (1 / rout_stage + 1 / load)
capacitance = np.geomspace(0.5e-12, 10e-12, 200)
effective_rout = 1 / (1 / rout_stage + 1 / 300e3)
cascode_bias = np.linspace(0.65, 1.1, 200)
x = cascode_bias - 0.45 - 0.20
width_error = np.linspace(-0.04, 0.04, 200)

fig, axes = plt.subplots(3, 2, figsize=(10, 9), layout="constrained")
ax = axes[0, 0]
ax.plot(current * 1e6, gm * ro, label="gm ro")
ax.set(xlabel="Arus drain (µA)", ylabel="Gain intrinsik (V/V)")
ax2 = ax.twinx()
ax2.plot(current * 1e6, overdrive, color="tab:orange")
ax2.set_ylabel("Overdrive (V)", color="tab:orange")
ax = axes[0, 1]
ax.semilogx(load / 1e3, load_gain, label="Rout = 83.3 kΩ")
ax.semilogx(load / 1e3, gm_stage / (1 / 150e3 + 1 / load), label="Rout = 150 kΩ")
ax.axhline(30, ls="--", color="tab:red")
ax.set(xlabel="RL (kΩ)", ylabel="Gain berbeban (V/V)")
ax.legend()
ax = axes[1, 0]
ax.plot(cascode_bias, x - 0.20, label="NMOS bawah")
ax.plot(cascode_bias, 0.95 - x - 0.20, label="NMOS cascode")
ax.axhline(0.05, ls="--", color="tab:red")
ax.set(xlabel="VCAS (V)", ylabel="Margin saturasi (V)")
ax.legend()
ax = axes[1, 1]
ax.loglog(capacitance * 1e12, 1 / (2 * np.pi * effective_rout * capacitance) / 1e6)
ax.axhline(0.75, ls="--", color="tab:red")
ax.set(xlabel="Cout (pF)", ylabel="Estimasi pole (MHz)")
ax = axes[2, 0]
ax.plot(width_error * 100, 50e-6 * width_error * effective_rout * 1e3)
ax.axhline(25, ls="--", color="tab:red")
ax.axhline(-25, ls="--", color="tab:red")
ax.set(xlabel="Perubahan lebar M4 (%)", ylabel="Estimasi pergeseran Vout (mV)")
ax = axes[2, 1]
ax.plot(current * 1e6, gm * 1e3, label="gm (mS)")
ax.set(xlabel="Arus drain (µA)", ylabel="gm (mS)")
ax2 = ax.twinx()
ax2.plot(current * 1e6, ro / 1e3, color="tab:orange")
ax2.set_ylabel("ro (kΩ)", color="tab:orange")
for ax in axes.flat:
    ax.grid(alpha=0.25)
(ROOT / "gambar").mkdir(exist_ok=True)
fig.savefig(ROOT / "gambar" / "sweep_bab5.png", dpi=170)
