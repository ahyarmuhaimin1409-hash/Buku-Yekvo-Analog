"""
2.11 View B - Independent computational model (NOT SPICE).
Square-law long-channel equations with channel-length modulation, solved with a small Newton solver (numpy only, no SciPy needed).
Same parameter values as the Level-1 teaching model: VT=0.7 V, KPn=100uA/V^2, KPp=50uA/V^2, lambda=0.02 1/V.
"""
import numpy as np, json, sys

def fsolve(f, x0, xtol=1e-12, maxiter=200):
    """Pengganti scipy.optimize.fsolve: Newton-Raphson dengan Jacobian numerik (cukup numpy)."""
    x = np.array(x0, dtype=float)
    for _ in range(maxiter):
        fx = np.atleast_1d(np.array(f(x), dtype=float))
        J = np.zeros((len(fx), len(x)))
        for j in range(len(x)):
            h = 1e-9 * max(1.0, abs(x[j]))
            xp = x.copy(); xp[j] += h
            J[:, j] = (np.atleast_1d(np.array(f(xp), dtype=float)) - fx) / h
        dx = np.linalg.solve(J, -fx)
        x = x + dx
        if np.max(np.abs(dx)) < xtol:
            break
    return x
VT, KPN, KPP, LAM, VDD = 0.7, 100e-6, 50e-6, 0.02, 3.3

def id_n(vgs, vds, wl):
    vov = vgs - VT
    if vov <= 0: return 0.0
    if vds >= vov: return 0.5*KPN*wl*vov**2*(1+LAM*vds)
    return KPN*wl*(vov*vds - vds**2/2)*(1+LAM*vds)

def id_p(vsg, vsd, wl):
    vov = vsg - VT
    if vov <= 0: return 0.0
    if vsd >= vov: return 0.5*KPP*wl*vov**2*(1+LAM*vsd)
    return KPP*wl*(vov*vsd - vsd**2/2)*(1+LAM*vsd)

def beta_multiplier(rs, vdd=VDD, guess=(0.9, 0.9, 2e-5)):
    # unknowns: VGS1 (=VBN), VSG4 (=VDD-VBP), I2
    def f(x):
        vgs1, vsg4, i2 = x
        vbp = vdd - vsg4; vs2 = i2*rs
        e1 = id_n(vgs1, vgs1, 10) - id_p(vsg4, vdd - vgs1, 20)   # M1 current = M3 current
        e2 = id_n(vgs1 - vs2, vbp - vs2, 40) - i2                 # M2
        e3 = id_p(vsg4, vsg4, 20) - i2                            # M4 diode
        return [e1*1e6, e2*1e6, e3*1e6]
    vgs1, vsg4, i2 = fsolve(f, guess, xtol=1e-12)
    return vgs1, vsg4, id_n(vgs1, vgs1, 10), i2

def ideal_iref(rs, wl1=10, K=4):
    return 2/(KPN*wl1*rs**2)*(1-1/np.sqrt(K))**2

out = {}
out['ideal_iref_5k'] = ideal_iref(5e3)
out['ideal_rs_for_20uA'] = np.sqrt(2/(KPN*10*20e-6))*(1-0.5)
vbn, vsg4, iref, i2 = beta_multiplier(5.24e3)
out['model_rs5k24'] = dict(vbn=vbn, vbp=VDD-vsg4, iref=iref, i2=i2)
vbn5, _, iref5, _ = beta_multiplier(5e3)
out['model_rs5k'] = dict(vbn=vbn5, iref=iref5)

# branch currents at VO = 1.62 V (consumer mid-window)
ratios = {'A':1,'B':2,'C':5}
br = {}
for k, m in ratios.items():
    br[k] = id_n(vbn, 1.6236, 10*m)
out['branches_at_1p62'] = br
out['ratio'] = {k: br[k]/iref for k in br}

# (a) output voltage vs branch-current error
vo = np.linspace(0, 3.3, 661)
err = {k: np.array([id_n(vbn, v, 10*m) for v in vo])/(20e-6*m) - 1 for k, m in ratios.items()}
vmin = {k: float(vo[np.where(err[k] < -0.05)[0][-1]+1]) for k in err}
out['vo_min_5pct'] = vmin
out['err_at_0p25'] = {k: float(err[k][np.argmin(abs(vo-0.25))]) for k in err}
out['err_at_2p95'] = {k: float(err[k][np.argmin(abs(vo-2.95))]) for k in err}
np.savetxt('modelB_vo_sweep.csv', np.column_stack([vo]+[err[k] for k in 'ABC']), delimiter=',', header='vo,errA,errB,errC', comments='')

# (b) branch-ratio sensitivity: analytic + Monte Carlo (ASSUMED Pelgrom coefficients, no PDK)
AVT, ABETA = 5e-3, 0.01   # 5 mV*um and 1 %*um  -> teaching assumptions only
vov = vbn - VT
out['dI_per_mV_VT'] = 2*1e-3/vov
rng = np.random.default_rng(1)
N = 20000
def sig(area): return AVT/np.sqrt(2*area), ABETA/np.sqrt(2*area)
mc = {}
for k, m in ratios.items():
    s1v, s1b = sig(10); sov, sob = sig(10*m)
    dvt = rng.normal(0, sov, N) - rng.normal(0, s1v, N)
    db  = rng.normal(0, sob, N) - rng.normal(0, s1b, N)
    r = (1+db)*((vov - dvt)/vov)**2
    mc[k] = dict(sigma_pct=float(np.std(r)*100), three_sigma_pct=float(3*np.std(r)*100))
out['mismatch_mc'] = mc

# (c) divider stiffness vs power (alternative: make VBN with R1/R2 divider)
ratio_div = vbn/VDD
rsum = np.logspace(4, 7, 200)
rth = rsum*ratio_div*(1-ratio_div)
p = VDD**2/rsum
il = 0.2e-6
dv = il*rth
np.savetxt('modelB_divider.csv', np.column_stack([rsum, rth, p, dv]), delimiter=',', header='Rsum,Rth,P,dV_at_0p2uA', comments='')
rsum_max = 5e-3/il/(ratio_div*(1-ratio_div))
out['divider_for_5mV_at_0p2uA'] = dict(Rsum_max=rsum_max, I=VDD/rsum_max, P=VDD**2/rsum_max)
out['local_regen_5uA'] = dict(rout=vov/(2*5e-6), P=VDD*5e-6)

# (d)+(e) budget
iq = dict(ref_branch1=iref, ref_branch2=i2, startup=1.8e-6, local_regen=5e-6, A=br['A'], B=br['B'], C=br['C'])
out['budget_uA'] = {k: v*1e6 for k, v in iq.items()}
out['I_total_uA'] = sum(iq.values())*1e6
out['P_total_mW'] = sum(iq.values())*VDD*1e3

# (f) supply sensitivity: resistor reference vs beta multiplier
vdds = np.linspace(2.5, 3.6, 23)
bm = [beta_multiplier(5.24e3, vdd=v)[2] for v in vdds]
def rref(v):
    f = lambda vg: (v - vg[0])/120e3 - id_n(vg[0], vg[0], 10)
    return (v - fsolve(f, [0.9])[0])/120e3
rr = [rref(v) for v in vdds]
np.savetxt('modelB_supply.csv', np.column_stack([vdds, bm, rr]), delimiter=',', header='vdd,iref_beta,iref_resistor', comments='')
out['supply_beta_range_uA'] = [min(bm)*1e6, max(bm)*1e6]
out['supply_res_range_uA'] = [min(rr)*1e6, max(rr)*1e6]

def conv(o):
    if isinstance(o, dict): return {k: conv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [conv(v) for v in o]
    return float(o)
json.dump(conv(out), open('modelB_results.json', 'w'), indent=1)
print(json.dumps(conv(out), indent=1))
