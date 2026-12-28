"""Convert ngspice vectors to CSV and plot the measured AC/DC curves."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIGURES = ROOT / "gambar"

AC_COLUMNS = "frequency_hz,gain_v_per_v,gain_db"
DC_COLUMNS = "vdiff_v,vout_v,vleft_v,vtail_v,margin_m2_v,margin_m4_v"
CASES = {
    "nominal": ("Nominal", "#154a76", "-"),
    "fault_5a": ("5A · Beban 30 kΩ", "#b63a3a", "-"),
    "regresi_5a": ("Regresi 5A", "#333333", "--"),
    "fault_5c": ("5C · Lebar M4 +2%", "#9a6513", "-"),
    "regresi_5c": ("Regresi 5C", "#333333", "--"),
}

def load_case(stem, analysis, columns):
    path = DATA / f"{stem}_{analysis}"
    values = np.loadtxt(path.with_suffix(".dat"), skiprows=1)
    np.savetxt(path.with_suffix(".csv"), values, delimiter=",", header=columns, comments="")
    return values

fig, (ax_ac, ax_dc) = plt.subplots(1, 2, figsize=(10.4, 4.0), layout="constrained")
for stem, (label, color, style) in CASES.items():
    ac = load_case(stem, "ac", AC_COLUMNS)
    dc = load_case(stem, "dc", DC_COLUMNS)
    if stem.startswith("regresi"):
        np.testing.assert_allclose(ac, np.loadtxt(DATA / "nominal_ac.dat", skiprows=1), rtol=1e-7)
        np.testing.assert_allclose(dc, np.loadtxt(DATA / "nominal_dc.dat", skiprows=1), rtol=1e-7)
        continue
    ax_ac.semilogx(ac[:, 0], ac[:, 2], label=label, color=color, ls=style)
    ax_dc.plot(dc[:, 0] * 1000, dc[:, 1], label=label, color=color, ls=style)

ax_ac.axhline(20 * np.log10(30), color="#6d7780", ls="--", lw=1, label="Target gain DC")
ax_dc.axhspan(1.125, 1.175, color="#c5dbeb", alpha=0.65, label="Batas offset saat vd = 0")
ax_dc.axvline(0, color="#666666", lw=0.8)
ax_ac.set(xlabel="Frekuensi (Hz)", ylabel="Magnitudo gain (dB)", title="Respons AC")
ax_dc.set(xlabel="Masukan diferensial (mV)", ylabel="Tegangan keluaran (V)", title="Transfer DC")
for axis in (ax_ac, ax_dc):
    axis.grid(alpha=0.23)
    axis.legend(fontsize=8, loc="best")
FIGURES.mkdir(exist_ok=True)
fig.savefig(FIGURES / "kurva_ngspice.png", dpi=190)
