# plot_f2a.py - grafik Failure 2A dari f2a_sweep.csv
import numpy as np
import matplotlib.pyplot as plt

d = np.genfromtxt("f2a_sweep.csv", names=True)
vo = d["voc"]
ic = d["ic"] * 1e6          # A -> uA
err = (ic / 100 - 1) * 100  # error terhadap target 100 uA (%)

# cari VO terkecil yang error-nya masih dalam -5 %
idx = np.where(err < -5)[0][-1] + 1
print("Batas fisik -5%% : VO = %.3f V" % vo[idx])
i25 = np.argmin(abs(vo - 0.25))
print("Pada VO = 0.25 V : IC = %.2f uA (error %.2f %%)" % (ic[i25], err[i25]))

plt.figure(figsize=(7, 4))
plt.plot(vo, ic, label="IC (SPICE)")
plt.axhspan(95, 105, alpha=0.15, label="Jendela 100 uA +-5%")
plt.axvline(0.25, ls="--", color="tab:orange", label="Kontrak 0.25 V")
plt.axvline(0.198, ls=":", color="gray", label="VDSAT 0.198 V")
plt.plot(0.149, 92.67, "o", color="tab:red", label="Fault RLC=34k")
plt.plot(1.624, 101.6, "s", color="tab:green", label="Repair RLC=16.5k")
plt.xlabel("VO cabang C (V)")
plt.ylabel("IC (uA)")
plt.title("2.10A - Break compliance")
plt.xlim(0, 3.3); plt.ylim(0, 110); plt.grid(alpha=0.3); plt.legend(fontsize=8)
plt.tight_layout()
plt.savefig("fig_210A_compliance_simple.png", dpi=150)
print("Grafik disimpan: fig_210A_compliance_simple.png")
