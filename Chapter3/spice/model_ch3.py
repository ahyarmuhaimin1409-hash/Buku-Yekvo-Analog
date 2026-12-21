"""
model_ch3.py - 3.9 Sudut Pandang B: model komputasi INDEPENDEN (tanpa SPICE, numpy saja)
Persamaan square-law + lambda (sama parameter dengan models_ch3.inc: VT=0.7, KP=100u, lambda=0.02)
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
VT, KP, LAM, VDD = 0.7, 100e-6, 0.02, 3.3

def ids(vgs, vds, wl):
    vov = vgs - VT
    if vov <= 0: return 0.0
    if vds >= vov: return 0.5*KP*wl*vov**2*(1+LAM*vds)
    return KP*wl*(vov*vds - vds**2/2)*(1+LAM*vds)
def ss(vgs, vds, wl):          # gm, gds di saturasi
    vov = vgs - VT
    return KP*wl*vov*(1+LAM*vds), 0.5*KP*wl*vov**2*LAM
def bisect(f, a, b, n=200):
    fa = f(a)
    for _ in range(n):
        m = 0.5*(a+b); fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return 0.5*(a+b)
par = lambda *r: 1/sum(1/x for x in r)

# ---------------- Tahap 1: common-source + degeneration ----------------
def cs_op(VG=0.95, RS=470, RD=15e3, WL=50):
    f = lambda I: ids(VG - I*RS, (VDD - I*RD) - I*RS, WL) - I
    I = bisect(f, 1e-9, VDD/RD)
    VS, VD = I*RS, VDD - I*RD
    gm, gds = ss(VG - VS, VD - VS, WL); ro = 1/gds
    av = -gm*RD*ro/(RD + ro + RS*(1 + gm*ro))     # gain CS terdegenerasi, ro ikut dihitung
    rout = par(RD, ro*(1 + gm*RS) + RS)
    return dict(I=I, VS=VS, VD=VD, gm=gm, ro=ro, av=av, rout=rout, vds=VD-VS, vdsat=VG-VS-VT)
cs = cs_op()

# ---------------- Tahap 2: source follower (arus bias dari sink W/L=150, VG=0.9) ----------------
def sf_op(VIN, WL=150, WLT=150, VBT=0.9):
    f = lambda VS: ids(VIN - VS, VDD - VS, WL) - ids(VBT, VS, WLT)
    VS = bisect(f, 0.0, VIN - VT)
    I = ids(VBT, VS, WLT)
    gm, gds = ss(VIN - VS, VDD - VS, WL); _, gdst = ss(VBT, VS, WLT)
    return dict(I=I, VS=VS, gm=gm, ro=1/gds, roT=1/gdst)
sf = sf_op(cs['VD'])
def sf_gain(gm, ro, roT, RL): R = par(RL, ro, roT); return gm*R/(1 + gm*R)
sf['av_5k'] = sf_gain(sf['gm'], sf['ro'], sf['roT'], 5e3)
sf['zout'] = par(1/sf['gm'], sf['ro'], sf['roT'])

# ---------------- Tahap 3: common-gate ----------------
def cg_op(VBG=1.4, VBT=0.9, WL=100, WLT=100, RD=6.5e3, RSI=100e3):
    def f(VS):
        It = ids(VBT, VS, WLT)
        I1 = It + VS/RSI                     # KCL node sensor: arus M1 = arus sink MT + arus RSI
        g = lambda I: ids(VBG - VS, VDD - I*RD - VS, WL) - I
        return g(I1)
    VS = bisect(f, 0.2, VBG - VT - 1e-6)
    It = ids(VBT, VS, WLT); I1 = It + VS/RSI; VD = VDD - I1*RD
    gm, gds = ss(VBG - VS, VD - VS, WL); ro = 1/gds; _, gdst = ss(VBT, VS, WLT)
    zin = (RD + ro)/(1 + gm*ro)
    znode = par(zin, 1/gdst, RSI)
    # fraksi arus sensor yang masuk ke M1, lalu ke RD (paralel dengan ro dari sisi drain)
    frac = znode/zin
    zt = frac*RD*(1 + 0)*(ro*(1) / (ro + RD)) * (1 + gm*ro*0) # ~RD untuk ro >> RD
    zt = frac*RD*ro/(ro+RD) * (1 + (1/(gm*ro)))**-1 * (1 + 1/(gm*ro))  # bentuk ringkas: ~ frac*RD
    return dict(VS=VS, VD=VD, I=I1, gm=gm, ro=ro, zin=zin, znode=znode, frac=frac, zt=frac*RD)
cg = cg_op()

out = dict(cs=cs, sf=sf, cg=cg)
out['cs']['out_peak_20mV'] = abs(cs['av'])*0.02
out['chain_gain'] = cs['av']*sf_gain(sf['gm'], sf['ro'], sf['roT'], 5e3)
out['cg']['node_peak_10uA'] = cg['znode']*10e-6
out['cg']['out_peak_10uA'] = cg['zt']*10e-6

# ---------------- Sweep B1: gain CS terhadap RL (langsung vs lewat follower) ----------------
RL = np.logspace(3, 6, 200)
# gain CS dibebani: |Av| ~ gm_eff*(Rout || RL) dengan Rout CS
gm_eff = abs(cs['av'])/cs['rout']
cs_loaded = [gm_eff*par(cs['rout'], r) for r in RL]
chain = [abs(cs['av'])*sf_gain(sf['gm'], sf['ro'], sf['roT'], r) for r in RL]
# ---------------- Sweep B2: gain follower vs gm*RL ----------------
gmRL = np.logspace(-1, 2, 200); av_f = gmRL/(1 + gmRL)
# ---------------- Sweep B3: Zin CG vs gm, ayunan node untuk 10 uA ----------------
gms = np.linspace(0.2e-3, 4e-3, 200); node_mv = 10e-6/gms*1e3
gm_min = 10e-6/10e-3
# ---------------- Sweep B4: degeneration (arus Q DIJAGA sama = 104 uA; VG disesuaikan) ----------------
RSs = np.array([0, 100, 220, 470, 1000, 2200, 4700, 10e3])
deg = []
IQ, VDQ = cs['I'], cs['VD']
for r in RSs:
    VS = IQ*r
    # cari VGS yang memberi IQ pada VDS = VDQ - VS
    vgs = bisect(lambda v: ids(v, VDQ - VS, 50) - IQ, VT + 1e-6, 2.0)
    gm, gds = ss(vgs, VDQ - VS, 50); ro = 1/gds
    av = lambda g: -g*15e3*ro/(15e3 + ro + r*(1 + g*ro))
    deg.append(dict(RS=float(r), VG=vgs + VS, av=av(gm), VRS=VS, swing_down=VDQ - VS - (vgs - VT),
                    dgain_pct=(av(0.8*gm)/av(gm) - 1)*100))
out['degeneration'] = deg
# ---------------- B5: swing yang diizinkan + margin ----------------
out['swing'] = dict(
    cs=dict(Q=cs['VD'], down=cs['vds']-cs['vdsat'], up=VDD-cs['VD'], need=abs(cs['av'])*0.02),
    sf=dict(Q=sf['VS'], down=sf['VS']-0.25, up=(VDD-(sf['gm']>0)*0) - sf['VS'] - 0.9, need=abs(out['chain_gain'])*0.02),
    cg=dict(Q=cg['VD'], down=cg['VD']-cg['VS']-0.2, up=VDD-cg['VD'], need=cg['zt']*10e-6))

fig, ax = plt.subplots(2, 2, figsize=(9.5, 6.6))
a = ax[0,0]; a.semilogx(RL/1e3, cs_loaded, color='#f47230', lw=2, label='CS langsung ke RL')
a.semilogx(RL/1e3, chain, color='#257de0', lw=2, label='CS + follower ke RL')
a.axhline(9, color='#666', ls='--', lw=1); a.text(1.1, 9.3, 'syarat |Av| ≥ 9', fontsize=8)
a.axvline(5, color='#999', ls=':', lw=1); a.set_xlabel('RL (kΩ)'); a.set_ylabel('|Av|'); a.set_title('B1 Gain saat dibebani', fontsize=10); a.legend(fontsize=8)
a = ax[0,1]; a.semilogx(gmRL, av_f, color='#257de0', lw=2); a.axvline(sf['gm']*5e3, color='#f47230', ls='--', lw=1)
a.text(sf['gm']*5e3*1.1, 0.4, 'desain kita\ngm·RL = %.1f' % (sf['gm']*5e3), fontsize=8); a.set_xlabel('gm·RL'); a.set_ylabel('Av follower'); a.set_title('B2 Gain follower vs gm·RL', fontsize=10)
a = ax[1,0]; a.plot(gms*1e3, node_mv, color='#257de0', lw=2); a.axhline(10, color='#666', ls='--', lw=1); a.axvline(cg['gm']*1e3, color='#f47230', ls='--', lw=1)
a.text(cg['gm']*1e3+0.05, 25, 'desain gm = %.2f mS' % (cg['gm']*1e3), fontsize=8); a.text(2.6, 11, 'batas 10 mV', fontsize=8)
a.set_ylim(0, 50); a.set_xlabel('gm (mS)'); a.set_ylabel('Ayunan node @10 µA (mV puncak)'); a.set_title('B3 Common-gate: Zin = 1/gm', fontsize=10)
a = ax[1,1]; rs = [d['RS']/1e3 for d in deg]; a.plot(rs, [abs(d['av']) for d in deg], 'o-', color='#257de0', label='|Av|')
a.plot(rs, [abs(d['dgain_pct']) for d in deg], 's-', color='#f47230', label='|Δgain| (%) bila gm −20%')
a.plot(rs, [d['swing_down']*10 for d in deg], '^-', color='#00b894', label='ruang ayun bawah ×10 (V)')
a.set_xscale('symlog', linthresh=0.1); a.set_xlabel('RS (kΩ)'); a.set_title('B4 Trade-off degeneration', fontsize=10); a.legend(fontsize=7)
fig.tight_layout(); fig.savefig('fig_39_modelB.png', dpi=150)

def conv(o):
    if isinstance(o, dict): return {k: conv(v) for k, v in o.items()}
    if isinstance(o, list): return [conv(v) for v in o]
    return float(o)
json.dump(conv(out), open('modelB_ch3.json', 'w'), indent=1)
print('CS : I=%.2f uA VD=%.3f gm=%.3f mS Av=%.2f Rout=%.0f' % (cs['I']*1e6, cs['VD'], cs['gm']*1e3, cs['av'], cs['rout']))
print('SF : VS=%.3f I=%.1f uA gm=%.3f mS Av(5k)=%.3f Zout=%.0f  chain=%.2f' % (sf['VS'], sf['I']*1e6, sf['gm']*1e3, sf['av_5k'], sf['zout'], out['chain_gain']))
print('CG : VS=%.3f VD=%.3f I=%.1f uA gm=%.3f mS Zin=%.0f Znode=%.0f Zt=%.0f node@10uA=%.2f mV' % (cg['VS'], cg['VD'], cg['I']*1e6, cg['gm']*1e3, cg['zin'], cg['znode'], cg['zt'], cg['znode']*10e-6*1e3))
for d in deg: print('RS=%6.0f VG=%.3f Av=%.2f VRS=%.3f swing_down=%.3f dgain(gm-20%%)=%.1f%%' % (d['RS'], d['VG'], d['av'], d['VRS'], d['swing_down'], d['dgain_pct']))
print(out['swing'])
