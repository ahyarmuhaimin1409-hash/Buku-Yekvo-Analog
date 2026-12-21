
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CHAPTER 0.12 - Independent Model
# ==========================================

RIN = 100e3
CIN = 200e-12
LP = 100e-9

VI = 0.2
VF = 1.2
T_ACQ = 1e-6

DC_LIMIT = 1.0
SETTLING_LIMIT = 0.1

# Fungsi perhitungan RC
def calculate(rs):

    gain = RIN / (rs + RIN)

    v_initial = VI * gain
    v_final = VF * gain

    rth = (rs * RIN) / (rs + RIN)

    tau = rth * CIN

    dc_error = (1 - gain) * 100

    settling_error = 100 * np.exp(-T_ACQ / tau)

    v_sample = v_final + (
        v_initial - v_final
    ) * np.exp(-T_ACQ / tau)

    return dc_error, settling_error, tau, v_final, v_sample


# ==========================================
# 1. Nominal dan controlled fault
# ==========================================

for name, rs in [
    ("NOMINAL", 5000),
    ("CONTROLLED FAULT", 50000)
]:

    dc, settling, tau, vf, vs = calculate(rs)

    print("\n==============================")
    print(name)
    print("==============================")

    print(f"Rs             : {rs:.2f} ohm")
    print(f"Time constant  : {tau*1e6:.6f} us")
    print(f"Final voltage  : {vf:.6f} V")
    print(f"Sample voltage : {vs:.6f} V")
    print(f"DC error       : {dc:.6f}%")
    print(f"Settling error : {settling:.6f}%")

    if dc <= DC_LIMIT and settling <= SETTLING_LIMIT:
        print("RESULT: PASS")
    else:
        print("RESULT: FAIL")


# ==========================================
# 2. Menghitung batas resistansi
# ==========================================

rs_max_dc = RIN * 0.01 / (1 - 0.01)

rth_max = T_ACQ / (
    CIN * np.log(100 / SETTLING_LIMIT)
)

rs_max_settling = (
    rth_max * RIN / (RIN - rth_max)
)

rs_max = min(rs_max_dc, rs_max_settling)

print("\n==============================")
print("DESIGN BOUNDARY")
print("==============================")

print(f"DC limit       : {rs_max_dc:.2f} ohm")
print(f"Settling limit : {rs_max_settling:.2f} ohm")
print(f"Maximum Rs     : {rs_max:.2f} ohm")


# ==========================================
# 3. Parameter sweep
# ==========================================

rs = np.geomspace(100, 100000, 2000)

dc, settling, tau, vf, vs = calculate(rs)


# ==========================================
# 4. Grafik DC loading error
# ==========================================

plt.figure(figsize=(9, 5))

plt.plot(rs, dc, label="DC loading error")

plt.axhline(
    DC_LIMIT,
    color="red",
    linestyle="--",
    label="Limit 1%"
)

plt.axvline(
    rs_max_dc,
    color="black",
    linestyle=":"
)

plt.axvspan(
    100, rs_max_dc,
    color="green", alpha=0.15,
    label="PASS"
)

plt.xscale("log")
plt.xlabel("Source resistance (ohm)")
plt.ylabel("DC error (%)")
plt.title("Chapter 0.12 - DC Loading Error")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    Path(__file__).with_name("grafik_0_12_dc.png"),
    dpi=200
)


# ==========================================
# 5. Grafik settling error
# ==========================================

plt.figure(figsize=(9, 5))

plt.plot(
    rs, settling,
    label="Settling error"
)

plt.axhline(
    SETTLING_LIMIT,
    color="red",
    linestyle="--",
    label="Limit 0.1%"
)

plt.axvline(
    rs_max_settling,
    color="black",
    linestyle=":"
)

plt.axvspan(
    100, rs_max_settling,
    color="green", alpha=0.15,
    label="PASS"
)

plt.xscale("log")
plt.yscale("log")

plt.xlabel("Source resistance (ohm)")
plt.ylabel("Settling error (%)")
plt.title("Chapter 0.12 - Settling Error")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    Path(__file__).with_name("grafik_0_12_settling.png"),
    dpi=200
)


# ==========================================
# 6. Grafik transient response
# ==========================================

t = np.linspace(0, 60e-6, 3000)

plt.figure(figsize=(9, 5))

for name, rs_value in [
    ("Nominal 5k", 5000),
    ("Fault 50k", 50000)
]:

    gain = RIN / (rs_value + RIN)

    rth = rs_value * RIN / (rs_value + RIN)
    tau = rth * CIN

    vout = VF * gain + (
        VI * gain - VF * gain
    ) * np.exp(-t / tau)

    plt.plot(t * 1e6, vout, label=name)

plt.axhline(
    VF,
    color="green",
    linestyle="--",
    label="Source voltage"
)

plt.axvline(
    1,
    color="red",
    linestyle=":",
    label="Sampling 1 us"
)

plt.xlabel("Time (us)")
plt.ylabel("Voltage (V)")
plt.title("Chapter 0.12 - Transient Response")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    Path(__file__).with_name("grafik_0_12_transient.png"),
    dpi=200
)

plt.show()
