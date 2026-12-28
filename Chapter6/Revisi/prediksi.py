import numpy as np,csv
from itertools import product
# Model tersendiri untuk kontrak awal. Tidak membaca data simulator.
with open('model_B.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('Rin_diff Rout1 Rin2 A1 A2 Vcm1 RoutADC Cs_pF loading_pct gain margin_mV error_LSB'.split())
 for ri,r1,r2,a,v,ro,c in product([4e6,2e5],[500,2e4],[1e6,1e5],[4,20,40],[.9,1.35],[500,3000],[5,20]):
  x=np.linalg.solve([[1/2000+1/ri,0],[-a/r1,1/r1+1/r2]],[1/2000,0])
  g=x[1]*20/a
  margin=min(.3-abs(v-.9)-abs(x[1])*.011,.3-g*.01-.025)
  w.writerow([ri,r1,r2,a,20/a,v,ro,c,(1-x[0])*100,g,1000*margin,4096*np.exp(-1e-7/((ro+1000)*c*1e-12))])
