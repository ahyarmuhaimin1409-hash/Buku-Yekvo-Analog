import subprocess,csv,numpy as np
from pathlib import Path
with open('regenerasi.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['C_fF','awal_uV','ke_0.9V_ns','sisa_ns','status'])
 for c in [50,500,5000]:
  for d in [10,100,586]:
   n=f'latch_{c}_{d}'
   Path(n+'.cir').write_text(f"""Regenerasi dua inverter silang, beda awal dipaksakan
.model N nmos level=1 vto=.45 kp=100u
.model P pmos level=1 vto=-.45 kp=50u
Vdd dd 0 1.8
M1 a b 0 0 N W=2u L=1u
M2 b a 0 0 N W=2u L=1u
M3 a b dd dd P W=4u L=1u
M4 b a dd dd P W=4u L=1u
Ca a 0 {c}f ic={.9+d*5e-7}
Cb b 0 {c}f ic={.9-d*5e-7}
.options reltol=1e-7
.control
tran .1n 500n uic
wrdata {n}.dat v(a,b)
quit
.endc
.end
""")
   with open(n+'.log','w') as log:subprocess.run(['ngspice','-n','-b',n+'.cir'],stdout=log,stderr=subprocess.STDOUT,check=True)
   t,v=np.loadtxt(n+'.dat').T;ns=np.interp(.9,v,t)*1e9 if v.max()>=.9 else float('inf')
   w.writerow([c,d,ns,261-ns,'OK' if ns<=261 else 'GAGAL'])
