
import pandas as pd
import matplotlib.pyplot as plt

# Baca data simulasi
data = pd.read_csv("mirror_sweep_29.csv", sep=r"\s+")

# Ambil data berdasarkan urutan kolom
vout = data.iloc[:, 0]
iout = data.iloc[:, 2].abs() * 1e6
iref = data.iloc[:, 3].abs() * 1e6

# Grafik arus keluaran terhadap tegangan output
plt.figure(figsize=(10, 6))

plt.plot(vout, iout, label="IOUT")
plt.axhline(
    y=iref.iloc[0],
    linestyle="--",
    label="IREF"
)

plt.xlabel("Output Voltage (V)")
plt.ylabel("Current (uA)")
plt.title("NMOS Current Mirror - Output Sweep")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig("mirror_sweep_29.png", dpi=300)
plt.show()

# Informasi hasil
print("Mirror Output Sweep selesai.")
print(f"IREF = {iref.iloc[0]:.4f} uA")
print(f"IOUT minimum = {iout.min():.4f} uA")
print(f"IOUT maksimum = {iout.max():.4f} uA")
print("Grafik tersimpan: mirror_sweep_29.png")
