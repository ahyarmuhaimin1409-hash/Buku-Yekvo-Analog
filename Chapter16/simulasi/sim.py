import numpy as np, csv, os, subprocess
from pathlib import Path
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
def save(n,h,a):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(a)
def run(k,net,ctl):
 Path(k+'.cir').write_text('* '+k+'\n.options reltol=1e-6 vntol=1e-9\n'+net+'\n.control\nset wr_singlescale\nset numdgt=10\n'+ctl.replace('#',k)+'\nquit\n.endc\n.end\n')
 with open(k+'.log','w') as f:subprocess.run(['ngspice','-n','-b',k+'.cir'],stdout=f,stderr=subprocess.STDOUT,check=True)
def dat(n):return np.loadtxt(n+'.dat').T
def finish():
 for a in ax:a.grid(alpha=.2);a.legend(fontsize=8)
 fig.tight_layout();fig.savefig('kurva.png',dpi=180)
fig,ax=plt.subplots(1,2,figsize=(10,3.5))
labels=['N','A','B','C','A_fix','B_fix','C_fix']
rows=[]
from itertools import product
# Two normalized channels, simultaneous 16-bit signed converters. 50 Hz fundamental.
def power(pf,dt,ref=1,quant=True):
 t=np.arange(2000)/100000
 v=.9*np.sin(2*np.pi*50*t)/ref;i=.8*np.sin(2*np.pi*50*(t-dt)-np.arccos(pf))/ref
 if quant:v,i=[np.clip(np.rint(y*32768),-32768,32767).astype(np.int64)/32768 for y in (v,i)]
 return 100*(np.mean(v*i)/(.36*pf)-1)
for temp,pf,us in product([-20,27,85],[.2,.5,.8,1],[0,20,1]):
 dt=us*1e-6*(1+.001*(temp-27));phi=np.arccos(pf);dp=2*np.pi*50*dt
 exact=(np.cos(phi+dp)/pf-1)*100
 rows.append([temp,pf,us,dt*1e6,np.rad2deg(dp),-100*np.tan(phi)*dp,exact,power(pf,dt),power(pf,dt,1.0002),power(pf,dt,1.0002/1.00018)])
save('hasil','T_C PF skew_us aktual_us fase_deg linear_pct eksak_pct Q16_pct drift_pct kal_pct',rows)
# Separate SPICE integration over one period, 1 V peak
for us in [0,20,1]:
 run('VI'+str(us),f'''Vv v 0 sin(0 1 50)
Vi i 0 sin(0 1 50 0 0 {-60-.018*us})
Bp p 0 v=v(v)*v(i)''','tran 2u 20m\nwrdata #.dat v(v) v(i) v(p)')
 t,v,i,p=dat('VI'+str(us));print(us,100*(np.trapezoid(p,t)/.02/.25-1))
evt=[];tests=[]
for mv in [0,140,220,300]:
 k='D'+str(mv)
 run(k,f'''Vdd d 0 pwl(0 1.8 99u 1.8 105u {1.8-mv/1000} 190u {1.8-mv/1000} 200u 1.8)
Bcore c 0 v=.8-.15*max(0,1.7-v(d))
Escale b 0 c 0 1.5
Rdist b pin 10
Cdec pin 0 100n
Iload pin 0 pulse(0 20u 102u .1u .1u 90u 1m)''','tran .1u 300u\nwrdata #.dat v(d) v(c) v(pin)')
 t,d,c,v=dat(k)
 for fix in [0,1]:
  recent=0;bad=drop=0
  for u in range(0,301,10):
   supply,core,pin=[np.interp(u*1e-6,t,z) for z in (d,c,v)]
   good=abs(pin-1.2)<=.0012;bor=supply<1.55;por=u<20;recent=recent+1 if good and not bor else 0
   valid=not por and not bor and (recent>=3 if fix else True)
   code=round(.7/pin*65536);bad+=int(valid and not good);drop+=int(not valid)
   evt.append([mv,fix,u,supply,core,pin,code,int(good),int(bor),int(por),int(valid),bad])
  tests.append(['V'+str(mv),fix,bad,drop])
save('droop','drop_mV fix us Vdd core pin code good BOR POR valid lolos_salah',evt)
ev=[]
for event in ['normal','hilang','glitch','lambat']:
 for fix in (0,1):
  tick=0;latch=False;ok=0;bad=drop=0
  for j in range(32):
   cnt=2000
   if 10<=j<15:cnt={'hilang':0,'glitch':2001 if j==10 else 2000,'lambat':1800,'normal':2000}[event]
   fault=cnt!=2000
   if fault:latch=True;ok=0
   else:ok+=1
   if ok>=3 and j>=20:latch=False
   safe=bool(fix and latch);valid=not safe
   tick+=2000 if safe else cnt
   bad+=int(fault and valid);drop+=int(not valid)
   ev.append([event,fix,j*10,cnt,int(fault),int(latch),int(safe),tick,int(valid),bad])
  tests.append([event,fix,bad,drop])
save('clock','event fix us edge alarm latch safe tick valid lolos_salah',ev)
save('regresi','kasus fix salah_diterima ditolak',tests)
assert all(r[2]==0 for r in tests if r[1])
plt.close(fig);fig,aa=plt.subplots(2,2,figsize=(10,6));ax=aa.flatten()
f=np.linspace(50,1000,100);pf=np.linspace(.2,1,100);tol=np.linspace(-.1,.1,101)
for us in [20,1]:
 ax[0].plot(f,360*f*us*1e-6,label=f'{us} µs')
 ax[1].plot(pf,[power(p,us*1e-6) for p in pf],label=f'{us} µs')
delta=np.arctan(50/(2000*(1+tol)))-np.arctan(50/2000)
ax[2].plot(tol*100,100*(np.cos(np.pi/3+delta)/.5-1),label='Pole 2 kHz')
T=np.arange(-20,86)
for corr in [0,19]:
 ax[3].plot(T,[power(.5,(20-corr)*1e-6*(1+.001*(x-27)),1.0002/(1.00018 if corr else 1)) for x in T],label=['Awal','Koreksi'][int(corr>0)])
for a,x,y in zip(ax,['Frekuensi (Hz)','Faktor daya','Deviasi pole I (%)','Suhu (°C)'],['Beda fase (°)']+['Galat daya (%)']*3):a.set(xlabel=x,ylabel=y)
finish()
# Paired trials with common drift held within both channels
rng=np.random.default_rng(1616)
save('variasi','id skew_us ref_ppm err_pct',[[j,s,r,power(.5,s*1e-6,1+r*1e-6)] for j,(s,r) in enumerate(zip(rng.normal(1,.25,1000),rng.normal(0,100,1000)))])
# Additional regression checks on a behavioral receiver and scaled digital pairs
reg=[]
for amp in [.001,.01,.1,.8]:
 for phi in [0,60,120,180]:
  for harm in [0,.02]:
   t=np.arange(2000)/1e5
   v=.9*(np.sin(2*np.pi*50*t)+harm*np.sin(2*np.pi*1000*t))
   i=amp*(np.sin(2*np.pi*50*t-np.radians(phi))+harm*np.sin(2*np.pi*1000*t))
   P=np.mean(v*i);acc=np.dot(np.rint(v*32768).astype('int64'),np.rint(i*32768).astype('int64'))
   reg.append([amp,phi,harm,P,acc,100*(acc/(2**30*len(t))/P-1)])
save('DSP','Ipk deg H20 true_P accumulator err_pct',reg)
# Level-1 inverter chain models fault-flag reception with a 1.8 V rail
run('penerima','''Vdd d 0 1.8
Vp in 0 pulse(0 1.8 100n 1n 1n 200n 1u)
.model n nmos(level=1 kp=200u vto=.4 lambda=.02)
.model p pmos(level=1 kp=100u vto=-.4 lambda=.02)
M1 x in 0 0 n w=2u l=1u
M2 x in d d p w=4u l=1u
M3 out x 0 0 n w=2u l=1u
M4 out x d d p w=4u l=1u
Cx x 0 50f
Co out 0 200f''','tran .1n 500n\nwrdata #.dat v(in) v(x) v(out)')
t,v,x,y=dat('penerima')
save('penerima','trise_ns min_V max_V',[[(t[np.argmax(y>.9)]-t[np.argmax(v>.9)])*1e9,min(y),max(y)]])
again=[]
for amp,phi,harm,P,acc,err in reg:
 g=16 if amp<.05 else 1
 t=np.arange(2000)/1e5;v=.9*(np.sin(2*np.pi*50*t)+harm*np.sin(2*np.pi*1000*t))
 i=amp*(np.sin(2*np.pi*50*t-np.radians(phi))+harm*np.sin(2*np.pi*1000*t))
 ac=np.dot(np.rint(v*32768).astype('int64'),np.rint(i*g*32768).astype('int64'))
 again.append([amp,phi,harm,g,err,100*(ac/(g*2**30*len(t))/P-1)])
save('PGA','Ipk deg H20 gain awal_pct baru_pct',again)
