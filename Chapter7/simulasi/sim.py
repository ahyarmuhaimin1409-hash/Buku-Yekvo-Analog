from pathlib import Path
import numpy as np, subprocess, os
from scipy import signal
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
b=7
def csv(name,header,rows):
 import csv
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def run(k,net,commands):
 Path(k+'.cir').write_text('* AFE '+k+'\n.options reltol=1e-6 vntol=1e-9\n'+net+'\n.control\nset wr_singlescale\nset numdgt=10\n'+commands.replace('@_',k+'_')+'\nquit\n.endc\n.end\n')
 with open(k+'.log','w') as f: subprocess.run(['ngspice','-n','-b',k+'.cir'],stdout=f,stderr=subprocess.STDOUT,check=True)
def get(k):return np.loadtxt(k+'.dat').T
def settle(t,y,goal,tol,start,end):
 j=(t>=start)&(t<end);x=t[j];bad=np.where(abs(y[j]-goal)>tol)[0]
 return 0 if not len(bad) else (x[bad[-1]+1]-start)*1e6 if bad[-1]+1<len(x) else -1
def cross(f,a):
 i=np.where(abs(a)<=1)[0][0]; return f[i]/1e6,180+np.angle(a[i],deg=True)
model=""".model n nmos(level=1 vto=.35 kp=200u lambda=.05)
.model p pmos(level=1 vto=-.35 kp=100u lambda=.05)
Vdd d 0 1.8"""
rows=[];calc=[]
fig,ax=plt.subplots(1,2,figsize=(10,3.4))
if b==7:
 for k,cn,cg,fc in [('N',10,.5,100),('A',1000,.5,100),('B',10,150,100),('C',10,.5,120)]+[(i+'_fix',10,.5,100) for i in 'ABC']:
  net=model+f"""
Vin in 0 dc .55 ac 1 pulse(.55 .55001 1u 1n 1n 200u 400u)
Rs in g 100k
Ci g 0 5p
Cgd g a {cg}p
M1 a g 0 0 n w=10u l=1u
Rd d a 20k
Eb b 0 a 0 1
Rn b x 20k
Cn x 0 {cn}p
Ef e 0 x 0 1
Rf e f 10k
Cf f 0 {1e-4/(2*np.pi*fc*1e3)}
Ed drv 0 f 0 1
Ro drv sw 1k
Ron sw adc 500
Cs adc 0 20p
Vtest test 0 pulse(0 1 1u .1n .1n 200u 400u)
Rt test h 1.5k
Ch h 0 20p"""
  run(k,net,'''op
wrdata @_op.dat v(a) @m1[id] @m1[gm] @m1[gds]
ac dec 500 1 100Meg
wrdata @_ac.dat v(g) v(a) v(x) v(f) v(adc)
tran 5n 161u
wrdata @_tr.dat v(adc) v(x) v(h)''')
  f,*w=get(k+'_ac');q=np.array(w[::2])+1j*np.array(w[1::2]);a=q[-1]/q[-1,0]
  mag=lambda f0:20*np.log10(abs(np.interp(f0,f,a)))
  ph=np.angle(np.interp(2000,f,a),deg=True)
  if k=='N':ref=ph
  t,y,x,h=get(k+'_tr')
  rows.append([k,cn,cg,fc,abs(q[-1,0]),mag(2000),mag(1e6),ph,abs(ph-ref),f[np.where(abs(a)<2**-.5)[0][0]],settle(t,y,y[0]-abs(q[-1,0])*1e-5,abs(q[-1,0])*1e-5*.001,1e-6,161e-6),100*(1-np.interp(1.25e-6,t,h)),abs(np.interp(2000,f,q[0]))])
  if len(k)==1:
   ax[0].semilogx(f,20*np.log10(abs(a)),label=k);ax[1].plot((t-1e-6)*1e6,(y-y[0])/(y[-1]-y[0]),label=k)
 csv('hasil','Uji Cn_pF Cgd_pF fc_kHz gain drop2k_dB dB1M fase_deg beda_deg f3_Hz t_us ADC_pct gate2k',rows)
 for rs in [50,100,200]:
  for cg in [.5,150]:
   for cn in [10,30,1000]:
    for fc in [50,100,120,200]:
     tau=np.array([rs*1e3*(5+9*cg)*1e-12,2e4*cn*1e-12,1/(2*np.pi*fc*1e3),30e-9])
     def H(freq):return np.cumprod(1/(1+2j*np.pi*freq*tau))
     a=H(2000);calc.append([rs,cg,cn,fc,*list(1/(2*np.pi*tau[:2])),abs(a[0]),np.angle(a[0],deg=True),abs(a[1]),np.angle(a[1],deg=True),20*np.log10(abs(a[-1])),np.angle(a[-1],deg=True),20*np.log10(abs(H(1e6)[-1]))])
 csv('model','Rs_kohm Cgd_pF Cn_pF fc_kHz pin_Hz px_Hz H1 phi1 H12 phi12 dB2k fase_deg dB1M',calc)
 csv('akuisisi','Ro_ohm Ron_ohm Cs_pF t_ns galat_pct',[[r,o,c,t,100*np.exp(-1000*t/((r+o)*c))] for r in [500,1000,2000] for o in [250,500] for c in [10,20,40] for t in [100,250,500]])
 ax[0].set(xlim=(100,2e6),ylim=(-70,3),xlabel='Frekuensi (Hz)',ylabel='Gain relatif (dB)');ax[1].set(xlim=(0,50),xlabel='Waktu sejak langkah (µs)',ylabel='Respons ternormalisasi')
for z in ax:z.grid(alpha=.2);z.legend(ncol=2,fontsize=8)
fig.tight_layout();fig.savefig('kurva.png',dpi=190)
assert all(np.allclose(row[1:],rows[0][1:]) for row in rows[-3:])
