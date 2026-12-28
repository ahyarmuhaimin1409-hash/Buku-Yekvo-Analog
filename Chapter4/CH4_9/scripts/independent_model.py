import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

DATA.mkdir(parents=True, exist_ok=True)
PLOTS.mkdir(parents=True, exist_ok=True)

# =====================================
# CIRCUIT PARAMETERS
# =====================================

VDD = 5.0
VCM_REF = 2.0
IT_NOMINAL = 100e-6

RD = 10e3
VTH = 0.8
KP = 100e-6
W = 10e-6
L = 1e-6
LAMBDA = 0.02

BETA = KP * W / L


# =====================================
# INDEPENDENT MOSFET EQUATIONS
# =====================================

def mos_current(vgs, vds, vth):

    vov = vgs - vth

    if vov <= 0 or vds <= 0:
        return 0.0

    if vds < vov:

        # Triode region
        return BETA * (
            vov * vds - 0.5 * vds**2
        ) * (1 + LAMBDA * vds)

    # Saturation region
    return (
        0.5 * BETA * vov**2
        * (1 + LAMBDA * vds)
    )


# Solve one transistor branch
def branch_current(vgate, vtail, rd, vth):

    low = 0.0
    high = max((VDD - vtail) / rd, 0)

    for _ in range(40):

        current = (low + high) / 2

        vdrain = VDD - current * rd
        vgs = vgate - vtail
        vds = vdrain - vtail

        predicted = mos_current(
            vgs, vds, vth
        )

        if predicted > current:
            low = current
        else:
            high = current

    return (low + high) / 2


# Solve differential pair using KCL
def solve_pair(
    vd=0.0,
    vcm=VCM_REF,
    rd1=RD,
    rd2=RD,
    vth1=VTH,
    vth2=VTH,
    rtail=np.inf,
    it_source=IT_NOMINAL
):

    vp = vcm + vd / 2
    vn = vcm - vd / 2

    def tail_current(vtail):

        if np.isinf(rtail):
            return it_source

        return it_source + vtail / rtail

    def residual(vtail):

        i1 = branch_current(
            vp, vtail, rd1, vth1
        )

        i2 = branch_current(
            vn, vtail, rd2, vth2
        )

        return i1 + i2 - tail_current(vtail)

    low = 0.0
    high = min(max(vp, vn), VDD)

    if residual(low) < 0 or residual(high) > 0:
        raise ValueError("No valid solution in search range")

    for _ in range(40):

        vtail = (low + high) / 2

        if residual(vtail) > 0:
            low = vtail
        else:
            high = vtail

    vtail = (low + high) / 2

    i1 = branch_current(
        vp, vtail, rd1, vth1
    )

    i2 = branch_current(
        vn, vtail, rd2, vth2
    )

    outp = VDD - i1 * rd1
    outn = VDD - i2 * rd2

    return {
        "i1": i1,
        "i2": i2,
        "itotal": i1 + i2,
        "outp": outp,
        "outn": outn,
        "vod": outp - outn,
        "vtail": vtail
    }


# Numerical small-signal gain
def calculate_gain(**kwargs):

    h = 0.0001

    ad = (
        solve_pair(vd=h, **kwargs)["vod"]
        - solve_pair(vd=-h, **kwargs)["vod"]
    ) / (2 * h)

    acm = (
        solve_pair(
            vcm=VCM_REF + h,
            **kwargs
        )["vod"]
        - solve_pair(
            vcm=VCM_REF - h,
            **kwargs
        )["vod"]
    ) / (2 * h)

    return ad, acm


# Save plots
def save_plot(filename, title, xlabel, ylabel):

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        PLOTS / filename,
        dpi=300
    )


# =====================================
# BASELINE OPERATING POINT
# =====================================

baseline = solve_pair()
ad_base, acm_base = calculate_gain()

print("\nVIEW B - INDEPENDENT MODEL")
print("=" * 60)

print("\nBASELINE OPERATING POINT")
print(f"I1    : {baseline['i1']*1e6:.6f} uA")
print(f"I2    : {baseline['i2']*1e6:.6f} uA")
print(f"IT    : {baseline['itotal']*1e6:.6f} uA")
print(f"Vtail : {baseline['vtail']:.6f} V")
print(f"Vout+ : {baseline['outp']:.6f} V")
print(f"Vout- : {baseline['outn']:.6f} V")
print(f"Ad    : {ad_base:.6f} V/V")
print(f"Acm   : {acm_base:.6e} V/V")


# =====================================
# TEST 1: CURRENT STEERING
# =====================================

vd_values = np.linspace(-0.6, 0.6, 241)

i1_values = []
i2_values = []

for vd in vd_values:

    r = solve_pair(vd=vd)

    i1_values.append(r["i1"])
    i2_values.append(r["i2"])

i1_values = np.array(i1_values)
i2_values = np.array(i2_values)

itotal_values = i1_values + i2_values

np.savetxt(
    DATA / "01_current_steering.csv",
    np.column_stack([
        vd_values,
        i1_values,
        i2_values,
        itotal_values
    ]),
    delimiter=",",
    header="vd_V,i1_A,i2_A,itotal_A",
    comments=""
)

plt.figure(figsize=(10, 6))

plt.plot(
    vd_values * 1000,
    i1_values * 1e6,
    label="Branch M1"
)

plt.plot(
    vd_values * 1000,
    i2_values * 1e6,
    label="Branch M2"
)

plt.plot(
    vd_values * 1000,
    itotal_values * 1e6,
    "--",
    label="Total Tail Current"
)

save_plot(
    "01_current_steering.png",
    "Independent Model - Current Steering",
    "Differential Input Voltage (mV)",
    "Current (uA)"
)

max_error = np.max(
    np.abs(itotal_values - IT_NOMINAL)
)

print("\nTEST 1 - CURRENT STEERING")
print(f"Maximum current error: {max_error*1e6:.8f} uA")


# =====================================
# TEST 2: COMMON MODE VS TAIL ERROR
# =====================================

vcm_values = np.linspace(1.5, 3.0, 301)

ideal_current = []
nonideal_current = []

for vcm in vcm_values:

    ideal = solve_pair(vcm=vcm)

    nonideal = solve_pair(
        vcm=vcm,
        rtail=100e3,
        it_source=91e-6
    )

    ideal_current.append(ideal["itotal"])
    nonideal_current.append(nonideal["itotal"])

ideal_current = np.array(ideal_current)
nonideal_current = np.array(nonideal_current)

ideal_error = (
    (ideal_current - IT_NOMINAL)
    / IT_NOMINAL * 100
)

nonideal_error = (
    (nonideal_current - IT_NOMINAL)
    / IT_NOMINAL * 100
)

np.savetxt(
    DATA / "02_tail_error.csv",
    np.column_stack([
        vcm_values,
        ideal_current,
        nonideal_current,
        ideal_error,
        nonideal_error
    ]),
    delimiter=",",
    header=(
        "vcm_V,ideal_A,nonideal_A,"
        "ideal_error_pct,nonideal_error_pct"
    ),
    comments=""
)

plt.figure(figsize=(10, 6))

plt.plot(
    vcm_values,
    ideal_error,
    label="Ideal Tail Source"
)

plt.plot(
    vcm_values,
    nonideal_error,
    label="Finite Tail Resistance"
)

plt.axhline(1, linestyle="--", color="gray")
plt.axhline(-1, linestyle="--", color="gray")

save_plot(
    "02_tail_current_error.png",
    "Independent Model - Tail Current Error",
    "Common-Mode Voltage (V)",
    "Tail Current Error (%)"
)

print("\nTEST 2 - TAIL CURRENT ERROR")
print(f"Ideal variation: {np.ptp(ideal_current)*1e6:.6f} uA")
print(f"Nonideal minimum: {nonideal_current.min()*1e6:.6f} uA")
print(f"Nonideal maximum: {nonideal_current.max()*1e6:.6f} uA")
print(f"Nonideal variation: {np.ptp(nonideal_current)*1e6:.6f} uA")


# =====================================
# TEST 3: Ad AND Acm SENSITIVITY
# =====================================

rtail_values = np.logspace(4, 7, 61)

ad_symmetric = []
ad_asymmetric = []
acm_symmetric = []
acm_asymmetric = []

for rtail in rtail_values:

    # Maintain approximately equal nominal bias
    source_current = (
        IT_NOMINAL - baseline["vtail"] / rtail
    )

    ad1, acm1 = calculate_gain(
        rtail=rtail,
        it_source=source_current
    )

    ad2, acm2 = calculate_gain(
        rd2=12e3,
        rtail=rtail,
        it_source=source_current
    )

    ad_symmetric.append(ad1)
    ad_asymmetric.append(ad2)

    acm_symmetric.append(acm1)
    acm_asymmetric.append(acm2)

np.savetxt(
    DATA / "03_gain_sensitivity.csv",
    np.column_stack([
        rtail_values,
        ad_symmetric,
        ad_asymmetric,
        acm_symmetric,
        acm_asymmetric
    ]),
    delimiter=",",
    header="rtail_ohm,Ad_sym,Ad_asym,Acm_sym,Acm_asym",
    comments=""
)

plt.figure(figsize=(10, 6))

plt.semilogx(
    rtail_values / 1000,
    np.abs(ad_symmetric),
    label="Symmetric Load"
)

plt.semilogx(
    rtail_values / 1000,
    np.abs(ad_asymmetric),
    label="Asymmetric Load"
)

save_plot(
    "03a_Ad_sensitivity.png",
    "Independent Model - Differential Gain Sensitivity",
    "Tail Output Resistance (kOhm)",
    "Differential Gain Magnitude (V/V)"
)

plt.figure(figsize=(10, 6))

plt.semilogx(
    rtail_values / 1000,
    np.abs(acm_symmetric),
    label="Symmetric Load"
)

plt.semilogx(
    rtail_values / 1000,
    np.abs(acm_asymmetric),
    label="Asymmetric Load"
)

save_plot(
    "03b_Acm_sensitivity.png",
    "Independent Model - Common-Mode Gain Sensitivity",
    "Tail Output Resistance (kOhm)",
    "Common-Mode Gain Magnitude (V/V)"
)

ad_combined, acm_combined = calculate_gain(
    rd2=12e3,
    rtail=100e3,
    it_source=91e-6
)

cmrr_combined = 20 * np.log10(
    abs(ad_combined / acm_combined)
)

print("\nTEST 3 - GAIN SENSITIVITY")
print(f"Baseline Ad: {ad_base:.6f} V/V")
print(f"Combined Ad: {ad_combined:.6f} V/V")
print(f"Combined Acm: {acm_combined:.8e} V/V")
print(f"Combined CMRR: {cmrr_combined:.4f} dB")


# =====================================
# TEST 4: DEVICE MISMATCH VS OFFSET
# =====================================

mismatch_values = np.linspace(-0.02, 0.02, 81)

output_offsets = []
input_offsets = []

for mismatch in mismatch_values:

    r = solve_pair(
        vth2=VTH + mismatch
    )

    ad, _ = calculate_gain(
        vth2=VTH + mismatch
    )

    vos = -r["vod"] / ad

    output_offsets.append(r["vod"])
    input_offsets.append(vos)

output_offsets = np.array(output_offsets)
input_offsets = np.array(input_offsets)

np.savetxt(
    DATA / "04_device_mismatch.csv",
    np.column_stack([
        mismatch_values,
        output_offsets,
        input_offsets
    ]),
    delimiter=",",
    header="delta_vth_V,output_offset_V,input_offset_V",
    comments=""
)

plt.figure(figsize=(10, 6))

plt.plot(
    mismatch_values * 1000,
    output_offsets * 1000,
    label="Output Offset"
)

plt.plot(
    mismatch_values * 1000,
    input_offsets * 1000,
    label="Input-Referred Offset"
)

plt.axhline(0, color="gray", linestyle="--")

save_plot(
    "04_device_mismatch_offset.png",
    "Independent Model - Device Mismatch and Offset",
    "Threshold Voltage Mismatch (mV)",
    "Offset Voltage (mV)"
)

idx = np.argmin(
    np.abs(mismatch_values - 0.01)
)

print("\nTEST 4 - DEVICE MISMATCH")
print(f"Threshold mismatch: {mismatch_values[idx]*1000:.3f} mV")
print(f"Output offset: {output_offsets[idx]*1000:.6f} mV")
print(f"Input offset: {input_offsets[idx]*1000:.6f} mV")


# =====================================
# TEST 5: LOAD ASYMMETRY
# =====================================

load_mismatch = np.linspace(-0.2, 0.2, 81)

vod_errors = []

for mismatch in load_mismatch:

    rd2 = RD * (1 + mismatch)

    r = solve_pair(rd2=rd2)

    vod_errors.append(r["vod"])

vod_errors = np.array(vod_errors)

np.savetxt(
    DATA / "05_load_asymmetry.csv",
    np.column_stack([
        load_mismatch * 100,
        vod_errors
    ]),
    delimiter=",",
    header="load_mismatch_pct,output_error_V",
    comments=""
)

plt.figure(figsize=(10, 6))

plt.plot(
    load_mismatch * 100,
    vod_errors * 1000,
    label="Differential Output Error"
)

plt.axhline(0, color="gray", linestyle="--")
plt.axvline(0, color="gray", linestyle="--")

save_plot(
    "05_load_asymmetry_error.png",
    "Independent Model - Load Asymmetry",
    "RD2 Mismatch (%)",
    "Differential Output Error (mV)"
)

print("\nTEST 5 - LOAD ASYMMETRY")
print(f"RD1: {RD/1000:.2f} kOhm")
print(f"RD2: {RD*1.2/1000:.2f} kOhm")
print(f"Output error at +20%: {vod_errors[-1]*1000:.6f} mV")


# =====================================
# ACCEPTANCE CHECKS
# =====================================

checks = {
    "Current conservation":
        max_error <= IT_NOMINAL * 0.0001,

    "Current steering direction":
        i1_values[-1] > i2_values[-1]
        and i1_values[0] < i2_values[0],

    "Tail stability":
        np.ptp(ideal_current)
        < np.ptp(nonideal_current),

    "Baseline differential gain":
        abs(abs(ad_base) - 3.1623) / 3.1623 <= 0.05,

    "Common-mode sensitivity":
        abs(acm_combined) > abs(acm_base),

    "Device mismatch offset sign":
        output_offsets[idx] < 0
        and input_offsets[idx] < 0,

    "Load mismatch error sign":
        vod_errors[-1] > 0
}

print("\nACCEPTANCE CHECKS")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

print("\nAll independent model plots and data saved.")

plt.show()
