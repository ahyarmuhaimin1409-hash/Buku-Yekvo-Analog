"""Pemeriksaan manual §1.12; jalankan dengan Python 3 tanpa paket tambahan."""
from math import pi
from pathlib import Path
import json

vdd, id_q, vov, rl, ro, cl = 1.8, 50e-6, 0.10, 20e3, 100e3, 2e-12
gm = 2 * id_q / vov
rout = 1 / (1 / rl + 1 / ro)
vd = vdd - id_q * rl
gain = -gm * rout
pole = 1 / (2 * pi * rout * cl)
print(f"Q: VD={vd:.3f} V; gm={gm*1000:.3f} mS; margin saturasi={vd-vov:.3f} V")
print(f"Gain={gain:.3f} V/V; pole={pole/1e6:.3f} MHz; tau={rout*cl*1e9:.2f} ns")
print(f"Pada 10 mV: arus terkendali={gm*.010*1e6:.2f} uA; keluaran={gain*.010*1000:.2f} mV")
# Contoh pembebanan BJT pada suhu kamar dengan emitter di AC ground.
ic, beta, vt, rs = 50e-6, 100, .02585, 10e3
rpi = beta * vt / ic
print(f"BJT: IB={ic/beta*1e6:.2f} uA; rpi={rpi/1000:.1f} kohm; vb/vsensor={rpi/(rs+rpi):.3f}")
# Pembanding sesudah prediksi. Perhitungan di atas independen dari data SPICE.
results = json.loads((Path(__file__).parent/'data/hasil.json').read_text())['cases']
for name in ('nominal','f1','f2','f3_023mV','f3_039mV'):
    c=results[name]
    print(f"{name:12} ID={c['drain_uA']:.2f} uA; margin min={c['min_margin_V']:.3f} V; galat={c['output_error_pct']:.2f}%")
assert abs(results['nominal']['gain_VV'] - abs(gain)) < .001
assert abs(results['nominal']['bandwidth_Hz']/pole - 1) < .001
