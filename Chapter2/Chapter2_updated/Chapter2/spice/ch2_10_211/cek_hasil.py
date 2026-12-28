# cek_hasil.py - ringkasan angka penting dari semua hasil simulasi (bandingkan dengan dokumen)
import re, numpy as np
def log(f, key):
    m = re.search(r'^%s\s*=\s*(\S+)' % re.escape(key), open(f).read(), re.M)
    return float(m.group(1)) if m else float('nan')
def settle(f, k, target):
    d = np.genfromtxt(f, names=True); t = d['time']; ok = abs(d[k]/target - 1) <= 0.05
    if not ok[-1]: return 'TIDAK PERNAH'
    bad = np.where(~ok)[0]; return '%.3f us' % (t[bad[-1]+1]*1e6 if len(bad) else 0)
u = 1e6
print('=== DC backbone v1 (dc_op) ===')
print('IREF %.2f | IA %.2f | IB %.2f | IC %.2f uA | Itot %.1f uA' % tuple(log('dc_op_log.txt', k)*u for k in ['iref','ia','ib','ic','itot']))
print('=== DC backbone v2 (dc_op_v2) ===')
print('IA %.2f | IB %.2f | IC %.2f uA | Itot %.1f uA | P %.3f mW' % (log('dc_op_v2_log.txt','ia')*u, log('dc_op_v2_log.txt','ib')*u, log('dc_op_v2_log.txt','ic')*u, log('dc_op_v2_log.txt','itot')*u, log('dc_op_v2_log.txt','ptot')*1e3))
print('=== 2A compliance ===')
print('FAULT  : VO %.3f V, IC %.2f uA' % (log('f2a_fault_log.txt','v(oc)'), log('f2a_fault_log.txt','ic')*u))
print('REPAIR : VO %.3f V, IC %.2f uA' % (log('f2a_repaired_log.txt','v(oc)'), log('f2a_repaired_log.txt','ic')*u))
print('=== 2B bias port (IL = 0.2 uA) ===')
for v in ['voltage', 'current']:
    d = np.genfromtxt('f2b_%s.csv' % v, names=True); il = d[d.dtype.names[0]]; j = np.argmin(abs(il-0.2e-6))
    print('%-8s: geser lokal %.2f mV, IA %.2f uA, IB %.2f uA' % (v, (d['vlocal'][0]-d['vlocal'][j])*1e3, d['ia'][j]*u, d['ib'][j]*u))
print('=== 2C startup (masuk +-5%) ===')
for f in ['startup_removed', 'startup_ok', 'startup_v2']:
    print('%-16s: IREF %s, IC %s' % (f, settle(f+'.csv','iref',20e-6), settle(f+'.csv','ic',100e-6)))
