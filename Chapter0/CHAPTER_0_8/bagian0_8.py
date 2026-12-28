
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# 1. Parameter rangkaian
# =====================================

C = 300e-12
T_ACQ = 1e-6
RS_NOM = 1000

VI = 0.2
VF = 1.2

LIMIT = 0.1  # persen

# =====================================
# 2. Perhitungan kondisi nominal
# =====================================

tau = RS_NOM * C

error_nom = 100 * np.exp(-T_ACQ / tau)

v_sample = VF + (VI - VF) * np.exp(-T_ACQ / tau)

rs_max = T_ACQ / (C * np.log(100 / LIMIT))

print(f'Time constant : {tau*1e6:.6f} us')
print(f'Settling error: {error_nom:.6f}%')
print(f'V at 1 us     : {v_sample:.6f} V')
print(f'Maximum Rs    : {rs_max:.2f} ohm')

print('Result        :',
      'PASS' if error_nom <= LIMIT else 'FAIL')

# =====================================
# 3. Parameter sweep Rs
# =====================================

rs = np.linspace(100, 20000, 2000)

error = 100 * np.exp(-T_ACQ / (rs * C))

# =====================================
# 4. Grafik settling error
# =====================================

fig, ax = plt.subplots(figsize=(9, 5))

ax.plot(rs, error, label='Settling error')

ax.axhline(
    LIMIT,
    color='red',
    linestyle='--',
    label='Limit 0.1%'
)

ax.axvline(
    rs_max,
    color='black',
    linestyle=':',
    label=f'Boundary {rs_max:.2f} ohm'
)

ax.axvspan(
    100, rs_max,
    color='green',
    alpha=0.12,
    label='PASS region'
)

ax.scatter(
    [RS_NOM], [error_nom],
    color='orange',
    label='Nominal 1 kOhm'
)

ax.set_xscale('log')
ax.set_yscale('log')

ax.set_xlabel('Source resistance (ohm)')
ax.set_ylabel('Settling error (%)')
ax.set_title('Settling error versus source resistance')

ax.grid(True, which='both', alpha=0.25)
ax.legend()

fig.tight_layout()

fig.savefig(
    Path(__file__).with_name('grafik_settling_error.png'),
    dpi=160
)

# =====================================
# 5. Grafik respons tegangan kapasitor
# =====================================

t = np.linspace(0, 3e-6, 1000)

vc = VF + (VI - VF) * np.exp(-t / tau)

fig, ax = plt.subplots(figsize=(9, 5))

ax.plot(
    t * 1e6, vc,
    label='RC prediction'
)

ax.axhline(
    VF,
    linestyle='--',
    label='Final voltage 1.2 V'
)

ax.axvline(
    T_ACQ * 1e6,
    color='red',
    linestyle=':',
    label='Sampling at 1 us'
)

ax.scatter(
    [1], [v_sample],
    color='orange',
    label=f'{v_sample:.6f} V'
)

ax.set_xlabel('Time (us)')
ax.set_ylabel('Voltage (V)')
ax.set_title('RC transient response')

ax.grid(True, alpha=0.25)
ax.legend()

fig.tight_layout()

fig.savefig(
    Path(__file__).with_name('grafik_respons_rc.png'),
    dpi=160
)

plt.show()
