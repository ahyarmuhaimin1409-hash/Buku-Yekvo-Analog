# cek_compliance.py - butir 4: batas compliance tiap cabang dari compl_A/B/C.csv
import numpy as np
for br, target in [("A", 20e-6), ("B", 40e-6), ("C", 100e-6)]:
    d = np.genfromtxt("compl_%s.csv" % br, names=True)
    vo, err = d["vo"], (d["io"] / target - 1) * 100
    vmin = vo[np.where(err < -5)[0][-1] + 1]
    e025 = err[np.argmin(abs(vo - 0.25))]
    e295 = err[np.argmin(abs(vo - 2.95))]
    print("Cabang %s: VO min (-5%%) = %.3f V | error @0.25 V = %+.2f%% | error @2.95 V = %+.2f%%" % (br, vmin, e025, e295))
