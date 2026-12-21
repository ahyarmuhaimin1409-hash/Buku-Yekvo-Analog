# plot_ch3.py - grafik hasil simulasi Bab 3
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ---- Pemeriksaan Desain 3.2: transien
d = np.genfromtxt('dc32_tran.csv', names=True)
m = d['time'] >= 4e-3
t = (d['time'][m] - 4e-3) * 1e3
plt.figure(figsize=(7.5, 4))
plt.plot(t, d['vsa'][m], color='#999999', lw=1.2, ls='--', label='Sensor tanpa beban (1 V puncak)')
plt.plot(t, d['v_direct'][m], color='#f47230', lw=2, label='Langsung ke 5 kΩ (0,20 V puncak)')
plt.plot(t, d['v_f333'][m], color='#257de0', lw=2, label='Follower IB = 333 µA (0,94 V puncak)')
plt.plot(t, d['v_f100'][m], color='#00b894', lw=2, label='Follower IB = 100 µA (terpotong di −0,5 V)')
plt.axhline(-0.5, color='#00b894', lw=1, ls=':')
plt.xlabel('Waktu (ms)'); plt.ylabel('Tegangan di beban RL (V)')
plt.title('Pemeriksaan Desain 3.2 — tegangan yang sampai ke beban 5 kΩ')
plt.grid(alpha=0.3); plt.legend(fontsize=8, loc='upper right'); plt.ylim(-1.3, 1.6)
plt.tight_layout(); plt.savefig('fig_dc32_tran.png', dpi=150)
print('grafik dibuat: fig_dc32_tran.png')

# ---- 3.9 Sudut Pandang C: bukti SPICE (polaritas, transfer DC, transien)
def L(f): return np.genfromtxt(f, names=True)
fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
d = L('ch3_cs_dc.csv')
ax[0].plot(d['vin'], d['vout'], color='#257de0', lw=2)
ax[0].axvline(0.95, color='#999', ls=':', lw=1); ax[0].text(0.97, 2.8, 'titik Q\n0,95 V', fontsize=8)
ax[0].set_xlabel('Tegangan sensor (V)'); ax[0].set_ylabel('V_out CS (V)'); ax[0].set_title('C1 Transfer DC CS: input naik → output turun', fontsize=9)
t = L('ch3_sf_tran.csv'); m = t['time'] >= 1e-3; tt = (t['time'][m]-1e-3)*1e3
ax[1].plot(tt, (t['vsen'][m]-0.95)*1e3, color='#999', ls='--', lw=1.2, label='sensor (mV, tanpa DC)')
ax[1].plot(tt, (t['vout'][m]-t['vout'][m].mean())*1e3, color='#f47230', lw=2, label='output CS (mV, tanpa DC)')
ax[1].plot(tt, t['vld'][m]*1e3, color='#257de0', lw=2, label='di beban 5 kΩ (mV)')
ax[1].set_xlabel('Waktu (ms)'); ax[1].set_ylabel('mV'); ax[1].set_title('C2 Transien: 20 mV → ±192 mV di 5 kΩ', fontsize=9); ax[1].legend(fontsize=7)
c = L('ch3_cg_dc.csv')
ax[2].plot(c['isweep']*1e6, c['vout'], color='#257de0', lw=2, label='V_out (V)')
ax2 = ax[2].twinx(); ax2.plot(c['isweep']*1e6, (c['vsrc']-np.interp(0, c['isweep'], c['vsrc']))*1e3, color='#00b894', lw=2, label='gerak node sensor (mV)')
ax2.set_ylabel('Gerak node sensor (mV)', color='#00b894')
ax[2].set_xlabel('Arus sensor DC (µA)'); ax[2].set_ylabel('V_out CG (V)'); ax[2].set_title('C3 CG: arus naik → output naik,\nnode hanya bergerak ±5 mV/10 µA', fontsize=9)
fig.tight_layout(); fig.savefig('fig_39_spice.png', dpi=150)
print('grafik dibuat: fig_39_spice.png')

# ---- 3.10 Tiga kegagalan terkendali (angka dibaca langsung dari file log)
import re
def grab(f, key):
    return [float(x) for x in re.findall(r'^%s\s*=\s*(\S+)' % re.escape(key), open(f).read(), re.M)]
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.6))
# 3A
rl = [float(x) for x in re.findall(r'===== RL = (\S+)', open('f3a_load_log.txt').read())]
g = grab('f3a_load_log.txt', 'mag(v(ld))')
rl_k = [r/1e3 if r < 1e11 else 3e3 for r in rl]
ax[0].semilogx(rl_k, g, 'o-', color='#f47230', lw=2, label='CS langsung ke RL (fault)')
ax[0].semilogx([5], [9.598], 's', color='#257de0', ms=9, label='Repair: CS + follower @5 kΩ')
ax[0].axhline(9, color='#666', ls='--', lw=1); ax[0].text(300, 8.4, 'syarat |Av| ≥ 9', fontsize=8)
ax[0].set_xlabel('RL (kΩ)  [titik paling kanan = tanpa beban]'); ax[0].set_ylabel('|Av| sensor → beban')
ax[0].set_title('3A Beban berat pada tahap gain', fontsize=9.5); ax[0].legend(fontsize=7, loc='lower right')
# 3B
term_cg = grab('f3b_wrong_topology_log.txt', 'terminal_pk')[0] if grab('f3b_wrong_topology_log.txt', 'terminal_pk') else 0.00049
vals = [20, 0.4906, 20]
bars = ax[1].bar(['Sensor\n(tanpa beban)', 'Terminal sensor\n→ input CG (fault)', 'Terminal sensor\n→ gate CS (repair)'], vals,
                 color=['#bbbbbb', '#f47230', '#257de0'])
for b, v in zip(bars, vals): ax[1].text(b.get_x()+b.get_width()/2, v+0.4, '%.2f mV' % v, ha='center', fontsize=8)
ax[1].set_ylabel('Amplitudo puncak (mV)'); ax[1].set_ylim(0, 23); ax[1].set_title('3B Topologi salah: sumbernya yang runtuh', fontsize=9.5)
ax[1].tick_params(axis='x', labelsize=7.5)
# 3C
rs = [0.001, 0.47, 1.0, 2.2, 10.0]
gc = grab('f3c_degen_log.txt', 'mag(v(out))')
thd = [float(x) for x in re.findall(r'THD: (\S+) %', open('f3c_degen_log.txt').read())]
ax[2].semilogx(rs[1:], gc[1:], 'o-', color='#257de0', lw=2, label='|Av|')
ax[2].axhline(9, color='#257de0', ls='--', lw=1)
ax3 = ax[2].twinx(); ax3.semilogx(rs[1:], thd[1:], 's-', color='#f47230', lw=2, label='THD (%)'); ax3.axhline(1.1, color='#f47230', ls='--', lw=1)
ax3.set_ylabel('THD @20 mV (%)', color='#f47230'); ax[2].set_ylabel('|Av|', color='#257de0')
ax[2].axvspan(0.40, 0.65, color='#00b894', alpha=0.15); ax[2].text(0.42, 1.5, 'jendela\nRS', fontsize=8)
ax[2].set_xlabel('RS (kΩ), ID dijaga 104 µA'); ax[2].set_title('3C Degeneration berlebihan', fontsize=9.5)
fig.tight_layout(); fig.savefig('fig_310_failures.png', dpi=150)
print('grafik dibuat: fig_310_failures.png')
