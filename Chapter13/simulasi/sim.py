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
# CTAT plus scaled PTAT, reference buffer, two stable states
def bench(k,V,T,p,I,ramp,start=True,direct=False,ratio=0):
 dt=T-27
 net=f"""Vs d 0 dc {V} ac 1 pwl(0 0 {ramp}u {V})
Cstate q 0 10p ic=0
Rloss q 0 100k
Bloop 0 q i=(v(d)>1.05 && v(q)>.25) ? {10*p}u : 0
Bstart 0 q i=(v(d)>1.1 && v(q)<.4) ? {6*p*start}u : 0
Bct ct 0 v={.62-.0015*dt-0.0000001*dt**2+(p-1)*.003}
Bpt pt 0 v={(.18+.0015*dt)*(1+ratio)}
Braw raw 0 v=(v(q)>.25) ? v(ct)+v(pt)+.002*(v(d)-1.8) : 0
Rcore raw x 10k
Cx x 0 10p
Ebuf b 0 x 0 1
Ro b out 10
Co out 0 50p
Iload {'x' if direct else 'out'} 0 {I}u
Gb ib 0 out 0 12.5u
Rib ib 0 1k"""
 run(k,net,f'''tran 20n {ramp+15}u uic
wrdata #.dat v(d) v(q) v(x) v(out) v(ib)
''')
 t,d,q,x,y,ib=dat(k)
 return [k,V,T,p,I,ramp,q[-1],x[-1],y[-1],-ib[-1]*1000,1e3*(y[-1]-.8),int(.796<=y[-1]<=.804 and q[-1]>.4)]
for k in labels:
 rows.append(bench(k,1.8,27,1,20,10,k!='A',k=='B',.04 if k=='C' else 0))
 if len(k)==1:
  t,d,q,x,y,ib=dat(k);ax[0].plot(t*1e6,y,label=k)
head='Uji Vdd_V T_C P I_uA ramp_us Q_V X_V Vout_V Iref_uA err_mV valid'
save('hasil',head,rows)
pvt=[bench(f'P{j:03}',*a) for j,a in enumerate(product([1.6,1.8,2],[-20,27,85],[.9,1,1.1],[0,20],[1,100]))]
save('PVT',head,pvt)
run('psrr','''Vin d 0 dc 1.8 ac 1
Ein r 0 d 0 .002
Rcore r x 10k
Cx x 0 10p
Ebuf b 0 x 0 1
Ro b out 10
Co out 0 50p''','ac dec 40 10 10Meg\nwrdata #.dat v(out)')
f,a,b=dat('psrr');save('PSRR','Hz dB',zip(f,-20*np.log10(abs(a+1j*b))))
z=np.random.default_rng(1301).normal(size=5000)
mc=[];stat=[]
for k,sig in [('N',.004),('C',.02),('C_fix',.004)]:
 y=.8-.0002+.18*z*sig
 ok=abs(y-.8)<=.004
 stat.append([k,sig,np.mean(y),np.std(y)*1e3,sum(ok),ok.mean()*100])
 mc.extend([[k,j,z[j]*sig,y[j],int(ok[j])] for j in range(len(z))])
 if k!='C_fix':ax[1].hist((y-.8)*1e3,bins=55,alpha=.7,label=k)
save('stat','Uji sigma_ratio mean_V SD_mV lulus persen',stat);save('sampel','Uji indeks delta Vout valid',mc)
ax[0].set(xlabel='Waktu (µs)',ylabel='Vref (V)');ax[1].set(xlabel='Galat (mV)',ylabel='Frekuensi')
finish()
assert all(r[-1] for r in pvt) and all(r[-1] for r in rows[4:])
