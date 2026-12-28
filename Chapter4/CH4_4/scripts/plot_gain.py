import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

scenarios = {
    "Lightly Loaded": "lightly_loaded.csv",
    "Symmetric Load": "symmetric_load.csv",
    "Asymmetric Load": "asymmetric_load.csv"
}

results = {}

plt.figure(figsize=(10, 6))

for name, filename in scenarios.items():

    # Read ngspice data
    data = np.loadtxt(DATA / filename, skiprows=1)

    vd = data[:, 0]
    vinp = data[:, 1]
    vinn = data[:, 2]
    voutp = data[:, 3]
    voutn = data[:, 4]
    vod = data[:, 5]

    # Small-signal gain around vd = 0
    mask = np.abs(vd) <= 0.005

    gain, intercept = np.polyfit(
        vd[mask], vod[mask], 1
    )

    # Find operating point at vd = 0
    idx = np.argmin(np.abs(vd))
    offset = vod[idx]

    results[name] = {
        "gain": gain,
        "offset": offset,
        "voutp": voutp[idx],
        "voutn": voutn[idx]
    }

    plt.plot(
        vd * 1000,
        vod * 1000,
        linewidth=2,
        label=name
    )

plt.axhline(0, color="gray", linestyle="--")
plt.axvline(0, color="gray", linestyle="--")

plt.xlabel("Differential Input Voltage (mV)")
plt.ylabel("Differential Output Voltage (mV)")
plt.title("Differential Gain under Different Loading Conditions")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "differential_gain_comparison.png",
    dpi=300
)

# Print numerical results
reference_gain = abs(results["Lightly Loaded"]["gain"])

summary = []

print("\nCHAPTER 4.4 - SIMULATION RESULTS")
print("=" * 55)

for name, result in results.items():

    gain = result["gain"]

    gain_loss = (
        1 - abs(gain) / reference_gain
    ) * 100

    text = (
        f"\n{name}\n"
        f"Differential Gain : {gain:.6f} V/V\n"
        f"Gain Magnitude    : {abs(gain):.6f} V/V\n"
        f"Gain Loss         : {gain_loss:.2f} %\n"
        f"Output Offset     : {result['offset'] * 1000:.6f} mV\n"
        f"Vout+             : {result['voutp']:.6f} V\n"
        f"Vout-             : {result['voutn']:.6f} V\n"
    )

    print(text)
    summary.append(text)

# Save numerical results
output_file = ROOT / "results" / "gain_summary.txt"

output_file.write_text(
    "\n".join(summary),
    encoding="utf-8"
)

# Plot gain magnitude
names = list(results.keys())
gains = [abs(results[n]["gain"]) for n in names]

plt.figure(figsize=(9, 5))

bars = plt.bar(names, gains)

plt.bar_label(bars, fmt="%.3f")
plt.ylabel("Differential Gain Magnitude (V/V)")
plt.title("Differential Gain Comparison")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    PLOTS / "gain_magnitude_comparison.png",
    dpi=300
)

print("\nPlots and summary successfully saved.")

plt.show()
