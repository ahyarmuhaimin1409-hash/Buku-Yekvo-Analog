
import pandas as pd
import matplotlib.pyplot as plt

# Baca data hasil simulasi NGSpice
data = pd.read_csv("startup_28.csv", sep=r"\s+")

# Konversi waktu dari detik ke mikrodetik
time = data["time"] * 1e6

# Konversi arus dari Ampere ke mikroAmpere
i_ref = data["i_ref"] * 1e6
i_out = data["i_out"] * 1e6

# Ambil data tegangan
v_bias = data["v_bias"]
v_out = data["v_out"]

# ==================================
# GRAFIK 1: TEGANGAN
# ==================================
plt.figure(figsize=(10, 5))

plt.plot(time, v_bias, label="VBIAS")
plt.plot(time, v_out, label="VOUT")

plt.axvline(
    x=20,
    color="red",
    linestyle="--",
    label="Batas 20 us"
)

plt.xlabel("Waktu (us)")
plt.ylabel("Tegangan (V)")
plt.title("Startup Transient - Voltage")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig("startup_voltage.png", dpi=300)
plt.show()

# ==================================
# GRAFIK 2: ARUS
# ==================================
plt.figure(figsize=(10, 5))

plt.plot(time, i_ref, label="IREF")
plt.plot(time, i_out, label="IOUT")

plt.axvline(
    x=20,
    color="red",
    linestyle="--",
    label="Batas 20 us"
)

plt.xlabel("Waktu (us)")
plt.ylabel("Arus (uA)")
plt.title("Startup Transient - Current")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig("startup_current.png", dpi=300)
plt.show()

print("Grafik berhasil disimpan!")
print("startup_voltage.png")
print("startup_current.png")
