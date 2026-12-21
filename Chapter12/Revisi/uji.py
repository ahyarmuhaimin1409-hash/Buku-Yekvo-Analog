from itertools import product
import csv,math
with open('variasi_loop.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('F0_MHz K_MHz_V R_ohm C_pF I_uA Vctrl_V zeta wn_rad_s t2pct_us tuning margin_200mV redaman'.split())
 for f0,k,r,c,i in product([165,200,235],[40,50,60],[11250,12500,13750],[90,100,110],[45,50,55]):
  v=.9+(200-f0)/k;wn=math.sqrt(i*k/(20*c*1e-12));z=r*c*1e-12*wn/2
  w.writerow([f0,k,r,c,i,v,z,wn,4e6/(wn*z),'OK' if .2-1e-8<=v<=1.6+1e-8 else 'GAGAL','OK' if .4<=v<=1.4 else 'KURANG','OK' if .5<=z<=1 else 'TINJAU'])
