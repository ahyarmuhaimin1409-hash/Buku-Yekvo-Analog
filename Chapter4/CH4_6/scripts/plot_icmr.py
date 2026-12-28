import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

# Read ngspice data
data = np.loadtxt(
    DATA / "icmr_sweep.csv",
    skiprows=1
)

vcm = data[:, 0]
vinp = data[:, 1]
vinn = data[:, 2]
voutp = data[:, 3]
voutn = data[:, 4]
vod = data[:, 5]
vtail = data[:, 6]

id1 = data[:, 7]
id2 = data[:, 8]
itotal = data[:, 9]

margin1 = data[:, 16]
margin2 = data[:, 17]
margin3 = data[:, 18]

vov1 = data[:, 19]
vov2 = data[:, 20]
vov3 = data[:, 21]

tail_error = data[:, 22]

# Reference operating point
ref = np.argmin(np.abs(vcm - 2.0))

# Device-region criteria
valid_m1 = (margin1 >= 0) & (vov1 > 0)
valid_m2 = (margin2 >= 0) & (vov2 > 0)
valid_m3 = (margin3 >= 0) & (vov3 > 0)

valid_region = valid_m1 & valid_m2 & valid_m3

# Tail-current tolerance: +/- 1 percent
valid_tail = np.abs(tail_error) <= 1

# Operational common-mode supply limit
valid_supply = (vcm >= 0) & (vcm <= 5)

# Combined acceptance criteria
valid_icmr = (
    valid_region
    & valid_tail
    & valid_supply
)

# Find continuous valid interval around VCM = 2 V
def find_interval(mask):

    if not mask[ref]:
        return None

    lower = ref
    upper = ref

    while lower > 0 and mask[lower - 1]:
        lower -= 1

    while upper < len(mask) - 1 and mask[upper + 1]:
        upper += 1

    return lower, upper


checks = {
    "M1 saturation": valid_m1,
    "M2 saturation": valid_m2,
    "M3 saturation": valid_m3,
    "All MOSFETs saturation": valid_region,
    "Tail current tolerance": valid_tail,
    "Final ICMR": valid_icmr
}

summary = [
    "CHAPTER 4.6 - ICMR RESULTS",
    "=" * 60,
    f"Number of data points : {len(vcm)}",
    f"Sweep minimum         : {vcm.min():.6f} V",
    f"Sweep maximum         : {vcm.max():.6f} V",
    f"Reference VCM         : {vcm[ref]:.6f} V",
    f"Reference tail current: {itotal[ref]*1e6:.6f} uA",
    f"Reference VOD         : {vod[ref]*1000:.6f} mV"
]

for name, mask in checks.items():

    interval = find_interval(mask)

    summary.append(f"\n{name}")

    if interval is None:
        summary.append("Reference point is invalid.")
        continue

    lower, upper = interval

    summary.append(
        f"Lower valid limit : {vcm[lower]:.6f} V"
    )

    summary.append(
        f"Upper valid limit : {vcm[upper]:.6f} V"
    )

    if lower > 0:
        summary.append(
            f"First lower failure: {vcm[lower-1]:.6f} V"
        )

    if upper < len(vcm) - 1:
        summary.append(
            f"First upper failure: {vcm[upper+1]:.6f} V"
        )

# Identify first divergence
interval = find_interval(valid_icmr)

criteria = {
    "M1 region": valid_m1,
    "M2 region": valid_m2,
    "M3 region": valid_m3,
    "Tail current tolerance": valid_tail,
    "Supply limit": valid_supply
}

if interval is not None:

    lower, upper = interval

    summary.append("\nFIRST ICMR DIVERGENCE")

    for direction, index in [
        ("Lower", lower - 1),
        ("Upper", upper + 1)
    ]:

        if 0 <= index < len(vcm):

            failed = [
                name for name, mask in criteria.items()
                if not mask[index]
            ]

            summary.append(
                f"{direction} divergence: "
                f"{vcm[index]:.6f} V"
            )

            summary.append(
                "Failed criteria: " + ", ".join(failed)
            )

    summary.append(
        f"Final ICMR: {vcm[lower]:.6f} V "
        f"to {vcm[upper]:.6f} V"
    )

    summary.append(
        f"ICMR width: {vcm[upper]-vcm[lower]:.6f} V"
    )

# Save numerical results
report = "\n".join(summary)

print(report)

(ROOT / "results" / "icmr_summary.txt").write_text(
    report,
    encoding="utf-8"
)


# Highlight final valid ICMR
def highlight_icmr(ax):

    interval = find_interval(valid_icmr)

    if interval is not None:

        lower, upper = interval

        ax.axvspan(
            vcm[lower],
            vcm[upper],
            color="green",
            alpha=0.12,
            label="Valid ICMR"
        )

    ax.axvline(
        2.0,
        color="gray",
        linestyle=":",
        label="Reference VCM"
    )

    ax.axvline(
        5.0,
        color="black",
        linestyle="--",
        label="Supply limit"
    )


# Graph 1: Saturation margin
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(vcm, margin1, label="M1 Margin")
ax.plot(vcm, margin2, label="M2 Margin")
ax.plot(vcm, margin3, label="M3 Margin")

ax.axhline(
    0,
    color="red",
    linestyle="--",
    label="Saturation Boundary"
)

highlight_icmr(ax)

ax.set_title("MOSFET Saturation Margin vs Common-Mode Voltage")
ax.set_xlabel("Common-Mode Voltage (V)")
ax.set_ylabel("Saturation Margin (V)")
ax.grid(True, alpha=0.3)
ax.legend()

fig.tight_layout()
fig.savefig(PLOTS / "01_saturation_margin.png", dpi=300)


# Graph 2: Tail current
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(vcm, itotal * 1e6, label="Total Tail Current")
ax.plot(vcm, id1 * 1e6, label="Branch Current M1")
ax.plot(vcm, id2 * 1e6, label="Branch Current M2")

ax.axhline(100, color="gray", linestyle="--")

ax.axhspan(
    99, 101,
    color="orange",
    alpha=0.15,
    label="Tail Current Tolerance"
)

highlight_icmr(ax)

ax.set_title("Tail and Branch Currents vs Common-Mode Voltage")
ax.set_xlabel("Common-Mode Voltage (V)")
ax.set_ylabel("Current (uA)")
ax.grid(True, alpha=0.3)
ax.legend()

fig.tight_layout()
fig.savefig(PLOTS / "02_tail_current.png", dpi=300)


# Graph 3: Tail-current error
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(vcm, tail_error, label="Tail Current Error")

ax.axhline(1, color="red", linestyle="--")
ax.axhline(-1, color="red", linestyle="--")

ax.axhspan(
    -1, 1,
    color="orange",
    alpha=0.15,
    label="Allowed Error"
)

highlight_icmr(ax)

ax.set_title("Tail Current Error vs Common-Mode Voltage")
ax.set_xlabel("Common-Mode Voltage (V)")
ax.set_ylabel("Tail Current Error (%)")
ax.set_ylim(-10, 10)
ax.grid(True, alpha=0.3)
ax.legend()

fig.tight_layout()
fig.savefig(PLOTS / "03_tail_current_error.png", dpi=300)


# Graph 4: Differential output
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(vcm, vod * 1000, label="Differential Output")

highlight_icmr(ax)

ax.set_title("Differential Output vs Common-Mode Voltage")
ax.set_xlabel("Common-Mode Voltage (V)")
ax.set_ylabel("Differential Output Voltage (mV)")
ax.grid(True, alpha=0.3)
ax.legend()

fig.tight_layout()
fig.savefig(PLOTS / "04_differential_output.png", dpi=300)


# Graph 5: Valid operating regions
fig, ax = plt.subplots(figsize=(10, 6))

regions = [
    ("M1 Saturation", valid_m1),
    ("M2 Saturation", valid_m2),
    ("M3 Saturation", valid_m3),
    ("Tail Current Tolerance", valid_tail),
    ("Supply Limit", valid_supply),
    ("Final ICMR", valid_icmr)
]

for i, (name, mask) in enumerate(regions):

    ax.fill_between(
        vcm,
        i - 0.3,
        i + 0.3,
        where=mask,
        color="green",
        alpha=0.7
    )

    ax.fill_between(
        vcm,
        i - 0.3,
        i + 0.3,
        where=~mask,
        color="red",
        alpha=0.35
    )

ax.set_yticks(range(len(regions)))
ax.set_yticklabels([name for name, _ in regions])

ax.set_xlabel("Common-Mode Voltage (V)")
ax.set_title("ICMR Acceptance Criteria")
ax.set_xlim(vcm.min(), vcm.max())
ax.grid(axis="x", alpha=0.3)

fig.tight_layout()
fig.savefig(PLOTS / "05_valid_operating_regions.png", dpi=300)

print("\nAll plots and ICMR summary successfully saved.")

plt.show()
