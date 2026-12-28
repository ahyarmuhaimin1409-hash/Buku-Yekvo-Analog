
import pandas as pd
import matplotlib.pyplot as plt

# Membaca data simulasi NGSpice
data = pd.read_csv("supply_variation_29.csv", sep=r"\s+")

# Mengambil kolom yang benar
vdd = data["vdd_data"]
iref = data["iref_data"].abs() * 1e6
iout = data["iout_data"].abs() * 1e6

# Membuat grafik
plt.figure(figsize=(10, 6))

plt.plot(vdd, iref, label="IREF")
plt.plot(vdd, iout, label="IOUT")

plt.xlabel("Supply Voltage (V)")
plt.ylabel("Current (uA)")
plt.title("Current Mirror - Supply Variation")

plt.grid(True)
plt.legend()
plt.tight_layout()

# Menyimpan grafik
plt.savefig("supply_variation_29.png", dpi=300)
plt.show()

# Menampilkan hasil pengukuran
print("SUPPLY VARIATION RESULT")
print("-----------------------")
print(f"IREF minimum = {iref.min():.4f} uA")
print(f"IREF maksimum = {iref.max():.4f} uA")
print(f"IOUT minimum = {iout.min():.4f} uA")
print(f"IOUT maksimum = {iout.max():.4f} uA")

print("-----------------------")
print("Grafik tersimpan: supply_variation_29.png")
