import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

scenarios = {
    "Baseline": "baseline",
    "Tail Degradation": "tail_degradation",
    "Load Asymmetry": "load_asymmetry",
    "Device Mismatch": "device_mismatch",
    "Combined Failure": "combined_failure"
}

results = {}

fig1, ax1 = plt.subplots(figsize=(10, 6))
fig2, ax2 = plt.subplots(figsize=(10, 6))
fig3, ax3 = plt.subplots(figsize=(10, 6))
fig4, ax4 = plt.subplots(figsize=(10, 6))
fig5, ax5 = plt.subplots(figsize=(10, 6))

for name, filename in scenarios.items():

    # Read differential sweep
    diff = np.loadtxt(
        DATA / f"{filename}_diff.csv",
        skiprows=1
    )

    vd = diff[:, 0]
    vod_diff = diff[:, 5]

    # Differential gain near vd = 0
    mask_d = np.abs(vd) <= 0.005

    Ad = np.polyfit(
        vd[mask_d],
        vod_diff[mask_d],
        1
    )[0]

    # Read common-mode sweep
    cm = np.loadtxt(
        DATA / f"{filename}_cm.csv",
        skiprows=1
    )

    vcm = cm[:, 0]
    vod_cm = cm[:, 5]
    id1 = cm[:, 6]
    id2 = cm[:, 7]
    itotal = cm[:, 8]
    idiff = cm[:, 9]

    # Common-mode gain near VCM = 2 V
    mask_cm = np.abs(vcm - 2.0) <= 0.1

    Acm = np.polyfit(
        vcm[mask_cm],
        vod_cm[mask_cm],
        1
    )[0]

    # Reference operating point
    idx = np.argmin(np.abs(vcm - 2.0))

    offset = vod_cm[idx]

    # Remove static output offset
    leakage = vod_cm - offset

    # CMRR calculation
    if abs(Acm) < 1e-12:
        cmrr_db = np.inf
    else:
        cmrr_db = 20 * np.log10(
            abs(Ad / Acm)
        )

    # Tail-current variation
    tail_variation = np.ptp(itotal)

    results[name] = {
        "Ad": Ad,
        "Acm": Acm,
        "CMRR": cmrr_db,
        "offset": offset,
        "tail_min": np.min(itotal),
        "tail_max": np.max(itotal),
        "tail_variation": tail_variation,
        "leakage_pp": np.ptp(vod_cm)
    }

    # Graph 1: Differential gain
    ax1.plot(
        vd * 1000,
        vod_diff * 1000,
        label=name
    )

    # Graph 2: Total tail current
    ax2.plot(
        vcm,
        itotal * 1e6,
        label=name
    )

    # Graph 3: Common-mode output
    ax3.plot(
        vcm,
        vod_cm * 1000,
        label=name
    )

    # Graph 4: Offset-removed leakage
    ax4.plot(
        vcm,
        leakage * 1000,
        label=name
    )

    # Graph 5: Branch current difference
    ax5.plot(
        vcm,
        idiff * 1e6,
        label=name
    )

# Graph settings
plots = [
    (
        fig1, ax1,
        "Differential Gain Comparison",
        "Differential Input Voltage (mV)",
        "Differential Output Voltage (mV)",
        "01_differential_gain.png"
    ),
    (
        fig2, ax2,
        "Tail Current vs Common-Mode Voltage",
        "Common-Mode Voltage (V)",
        "Total Tail Current (uA)",
        "02_tail_current.png"
    ),
    (
        fig3, ax3,
        "Differential Output vs Common-Mode",
        "Common-Mode Voltage (V)",
        "Differential Output Voltage (mV)",
        "03_common_mode_output.png"
    ),
    (
        fig4, ax4,
        "Common-Mode Leakage Without DC Offset",
        "Common-Mode Voltage (V)",
        "Output Change (mV)",
        "04_common_mode_leakage.png"
    ),
    (
        fig5, ax5,
        "Branch Current Imbalance",
        "Common-Mode Voltage (V)",
        "Current Difference (uA)",
        "05_branch_current_imbalance.png"
    )
]

for fig, ax, title, xlabel, ylabel, filename in plots:

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        PLOTS / filename,
        dpi=300
    )

# Graph 6: Finite CMRR comparison
finite_names = [
    n for n in results
    if np.isfinite(results[n]["CMRR"])
]

finite_cmrr = [
    results[n]["CMRR"]
    for n in finite_names
]

fig6, ax6 = plt.subplots(figsize=(9, 5))

bars = ax6.bar(finite_names, finite_cmrr)

ax6.bar_label(bars, fmt="%.2f dB", padding=3)
ax6.set_ylabel("CMRR (dB)")
ax6.set_title("Finite CMRR Comparison")
ax6.set_ylim(0, max(finite_cmrr, default=1) * 1.15)
ax6.grid(axis="y", alpha=0.3)

fig6.tight_layout()

fig6.savefig(
    PLOTS / "06_cmrr_comparison.png",
    dpi=300
)

# Print and save simulation summary
summary = []

print("\nCHAPTER 4.5 - CMRR RESULTS")
print("=" * 60)

for name, r in results.items():

    if np.isinf(r["CMRR"]):
        cmrr_text = "Unresolved (ideal/numerical limit)"
    else:
        cmrr_text = f"{r['CMRR']:.2f} dB"

    text = (
        f"\n{name}\n"
        f"Ad               : {r['Ad']:.8f} V/V\n"
        f"Acm              : {r['Acm']:.8e} V/V\n"
        f"CMRR             : {cmrr_text}\n"
        f"Output Offset    : {r['offset']*1000:.6f} mV\n"
        f"Tail Minimum     : {r['tail_min']*1e6:.6f} uA\n"
        f"Tail Maximum     : {r['tail_max']*1e6:.6f} uA\n"
        f"Tail Variation   : {r['tail_variation']*1e6:.6f} uA\n"
        f"CM Leakage (pp)  : {r['leakage_pp']*1000:.8f} mV\n"
    )

    print(text)
    summary.append(text)

(ROOT / "results" / "cmrr_summary.txt").write_text(
    "\n".join(summary),
    encoding="utf-8"
)

print("\nAll plots and summary successfully saved.")

plt.show()
