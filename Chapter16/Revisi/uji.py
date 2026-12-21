import csv,math
from scipy.signal import butter,freqs
import numpy as np
def save(n,h,rows):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
def alias():
 for order in (1,2,3):
  for fc in (1900,2000,2100):
   b,a=butter(order,2*np.pi*fc,analog=True)
   for freq in (50,1000,99000,99950,100050,101000):
    h=freqs(b,a,[2*np.pi*freq])[1][0];att=-20*np.log10(abs(h))
    yield order,fc,freq,att,np.angle(h,deg=True),('OK' if att>=60 else 'GAGAL') if freq>50000 else 'PITA'
save('alias','Orde fc_Hz f_Hz redaman_dB fase_deg alias',alias())
save('sensor','ppm_per_K T_C galat_pct hasil',[(k,t,k*abs(t-25)*1e-4,'OK' if k*abs(t-25)<=2000 else 'GAGAL') for k in [20,50,100] for t in [-20,25,85]])
save('tamper','lebar_ns fase_ns jumlah_tepi deteksi_2_tepi',[(d,p,sum(p<=t<p+d for t in range(0,800,100)),int(sum(p<=t<p+d for t in range(0,800,100))>=2)) for d in [30,110,200,300] for p in range(0,100,10)])
save('trim','nilai_tujuan baca_balik checksum_ok ref_good valid',[(42,b,c,r,int(b==42 and c and r)) for b in [0,42,43] for c in [0,1] for r in [0,1]])
save('mux','R_ohm C_pF waktu_ns residu_mV hasil',[(r,c,t,1000*math.exp(-t*1000/(r*c)),'OK' if 1000*math.exp(-t*1000/(r*c))<.586 else 'GAGAL') for r in [1500,5000] for c in [5,20] for t in [100,1000,2000]])
