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
from scipy.linalg import expm
lsb=1.2/1024
def sar(v,refs,off=0,mis=0):
 c=np.zeros_like(v,dtype=int)
 for j in range(10):
  test=c+2**(9-j)
  c=np.where(v+off>=refs[j]*(test+mis*(test>=512))/(1024+mis),test,c)
 return c
def reference(R,period=10e-6):
 d=0;ts=R*1e-10
 for n in range(12):
  a=[]
  for j in range(10):
   d=d*np.exp(-20e-9/ts)+150e-6*R/2**j*(1-np.exp(-20e-9/ts))
   a.append(1.2-d*np.exp(-380e-9/ts));d*=np.exp(-480e-9/ts)
  d*=np.exp(-(period-5e-6)/ts)
 return np.array(a)
def sample(v,old,t):
 A=np.array([[-.003,.002],[.002,-.002]])/np.array([[15e-12],[5e-12]])
 return v+(expm(A*t)@np.array([0,old-v]))[1]
detail=[];sweep=[];vin=.598
for k in labels:
 ta=20 if k=='A' else 2000;R=10000 if k=='B' else 5;off=.003 if k=='C' else 0
 net=f'''Vdrv d 0 {vin}
Riso d pad 1k
Cf pad 0 15p ic={vin}
S1 pad h clk 0 sw
.model sw sw(ron=500 roff=1e14 vt=.5)
Cs h 0 5p ic=.2
Vclk clk 0 pulse(0 1 10n .01n .01n {ta}n 10u)
Vref r 0 1.2
Rref r ref {R}
Cref ref 0 100p ic=1.2
Iload ref 0 pwl(0 0
'''
 times=[];pts=[]
 for j in range(10):
  x=2100+j*500;times.append((x+400)*1e-9)
  net+=f'+ {x}n 0 {x+.01}n {150/2**j}u {x+20}n {150/2**j}u {x+20.01}n 0\n'
 net+='+ )\n'
 prev='0'
 for j in range(10):
  x=2100+j*500;wt=2**(9-j)
  net+=f'''Btarget{j} t{j} 0 v=v(ref)*({prev}+{wt})/1024
Rda{j} t{j} da{j} 10k
Cda{j} da{j} 0 2p
Bc{j} q{j} 0 v=(v(h)+{off}>=v(da{j})) ? 1 : 0
Vg{j} g{j} 0 pulse(0 1 {x+390}n .01n .01n 10n 10u)
Sl{j} q{j} l{j} g{j} 0 lat
Cl{j} l{j} 0 1p
Bcode{j} c{j} 0 v={prev}+{wt}*(v(l{j})>.5)
'''
  prev=f'v(c{j})'
 net+='.model lat sw(ron=50 roff=1e14 vt=.5)\n'
 run(k,net,'tran 1n 7.2u uic\nwrdata #.dat v(d) v(pad) v(h) v(clk) v(ref) i(Vref) v(c9) '+' '.join(f'v(da{j}) v(l{j})' for j in range(10)))
 t,d,p,h,clk,ref,cur,c,*bits=dat(k);held=sample(vin,.2,ta*1e-9);refs=reference(R);pred=int(sar(held,refs,off));code=round(c[-1])
 rows.append([k,ta,R,off*1e3,held,h[-1],1e3*(vin-h[-1]),min(ref),pred,code,code-int(vin/lsb),((code+.5)*lsb-.2)*20])
 for j,T in enumerate(times):
  v=lambda a:np.interp(T,t,a)
  detail.append([k,9-j,T*1e6,v(ref),v(bits[j*2]),(v(h)+off-v(bits[j*2]))*1e3,round(bits[j*2+1][-1]),refs[j]])
 for rate in (50000,100000,125000):
  for val in [.201,.4,.598,.699204,.9,1.198581]:
   for old in (.2,1.2):
    y=sample(val,old,ta*1e-9);z=int(sar(y,reference(R,1/rate),off));sweep.append([k,rate,val,old,y,z,z-int(val/lsb)])
 if k in ('N','A'):ax[0].plot(t*1e9,h,label=k)
 if k in ('N','B'):ax[1].plot(t*1e6,ref,label=k)
save('hasil','Uji ta_ns Rref_ohm Vos_mV Python_V SPICE_V residu_mV Vmin_V Python_code SPICE_code galat_LSB Sensor_mV',rows)
save('bit','Uji bit t_us Vref_V DAC_V beda_mV keputusan Vref_model',detail)
save('sweep','Uji fs_Hz Vin_V awal_V hold_V kode galat_LSB',sweep)
ax[0].set(xlim=(0,120),xlabel='Waktu (ns)',ylabel='Tegangan Cs (V)');ax[1].set(xlim=(2,7),xlabel='Waktu (µs)',ylabel='Referensi lokal (V)');finish()
save('transisi','k ideal_V C_V geser_LSB',[[i,i*lsb,i*lsb-.003,-.003/lsb] for i in range(1,1024)])
rng=np.random.default_rng(42);n=4096;x=.7+.49*np.sin(2*np.pi*37*np.arange(n)/n)
out=[]
for name,off,mis,ref,noise in [('ideal',0,0,1.2,0),('batas',.0001,.25,1.20012,.00005)]:
 z=sar(x+rng.normal(0,noise,n),np.full(10,ref),off,mis)
 P=abs(np.fft.rfft(z-z.mean()))**2;sn=10*np.log10(P[37]/(P.sum()-P[37]));out.append([name,sn,(sn-1.76)/6.02])
save('spektrum','model SINAD_dB ENOB_raw',out)
assert all(r[8]==r[9] for r in rows)
assert all(r[1:]==rows[0][1:] for r in rows[4:])
tim=[]
for dt in [0,5e-12,100e-12,1e-9,10e-9,40e-9,100e-9]:
 t=np.arange(10000)/1e7
 def code(t):return np.clip(np.floor((.7+.5*np.sin(2*np.pi*1000*t))/lsb),0,1023)
 tim.append([dt*1e9,dt*np.pi*1000*1e6,np.count_nonzero(code(t+dt)-code(t))])
save('apertur','dt_ns batas_uV beda_dari_10000',tim)
