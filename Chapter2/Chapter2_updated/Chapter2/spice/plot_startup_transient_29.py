
import pandas as pd
import matplotlib.pyplot as plt

# Membaca data simulasi
data = pd.read_csv("startup_transient_29.csv", sep=r"\s+")

time = data.iloc[:, 0] * 1e6
v_bias = data["v_bias"]
v_out = data["v_out"]
i_ref = data["i_ref"].abs() * 1e6
i_out = data["i_out"].abs() * 1e6

# Grafik tegangan
plt.figure(figsize=(10, 6))
plt.plot(time, v_bias, label="VBIAS")
plt.plot(time, v_out, label="VOUT")
plt.xlabel("Time (us)")
plt.ylabel("Voltage (V)")
plt.title("Current Mirror - Startup Voltage Response")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("startup_transient_voltage_29.png", dpi=300)
plt.show()

# Grafik arus
plt.figure(figsize=(10, 6))
plt.plot(time, i_ref, label="IREF")
plt.plot(time, i_out, label="IOUT")
plt.xlabel("Time (us)")
plt.ylabel("Current (uA)")
plt.title("Current Mirror - Startup Current Response")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("startup_transient_current_29.png", dpi=300)
plt.show()

print("TRANSIENT STARTUP RESULT")
print("------------------------")
print(f"IREF akhir = {i_ref.iloc[-1]:.4f} uA")
print(f"IOUT akhir = {i_out.iloc[-1]:.4f} uA")
print(f"VBIAS akhir = {v_bias.iloc[-1]:.4f} V")
print(f"VOUT akhir = {v_out.iloc[-1]:.4f} V")
print("Grafik startup berhasil disimpan.")
