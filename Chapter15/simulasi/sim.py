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
from scipy.optimize import brentq
core=Path('ota.cir').read_text().split('Bref')[0]
bridge=Path('bridge.cir').read_text().split('.op')[0]
ring=Path('ring.cir').read_text().split('.control')[0]
def calc(i,net,v,target,unit,method='op',time=None):
 k=f'C{i:02}';run(k,net,method+'\nwrdata #.dat '+v)
 a=dat(k)
 if method=='op':meas=a[1]
 elif method.startswith('ac'):meas=abs(a[1][0]+1j*a[2][0])
 elif i==29:
  t,y=a;te=t[1:][(y[1:]>.9)&(y[:-1]<=.9)];meas=1e-6/np.diff(te[-10:]).mean()
 else:meas=np.interp(time,a[0],a[1])
 rows.append([k,unit,target,meas])
m=""".model n nmos(level=1 vto=.45 kp=200u lambda=.02)
.model p pmos(level=1 vto=-.45 kp=100u lambda=.02)
Vdd d 0 1.8
"""
mir=m+"""Iref d g 10u
M1 g g 0 0 n w=2.5u l=1u
Vo o 0 1
"""
calc(1,m+'R1 d g 115k\nM1 g g 0 0 n w=2.5u l=1u','v(g)',.45+np.sqrt(10e-6/.00025),'V')
for j,w in [(2,2.5),(3,10)]:
 calc(j,mir+'M2 o g 0 0 n w='+str(w)+'u l=1u','@m2[id]',10e-6*w/2.5,'A')
calc(4,mir+'M2 x g 0 0 n w=2.5u l=1u\nM3 o b x 0 n w=2.5u l=1u\nVb b 0 .95','v(x)',.95-.65,'V')
calc(5,m+'''Istart 0 q pulse(0 2u 1n .1n .1n 300n 20u)
Cq q 0 1p
Rq q 0 1meg
.options method=gear
Bbias 0 q i=(v(q)>.25) ? 1u : 0''','v(q)',1,'V','tran 2n 10u',9.99e-6)
ac='ac dec 30 10 100meg'
for i in (6,7,8,17,19):
 net=m+f'''Vin g 0 {.7 if i==8 else .65} ac 1
M1 {'x' if i>=17 else 'o'} g s 0 n w=25u l=1u
Rs s 0 {500 if i==8 else .01}
Co o 0 1p
'''
 net+=('M2 o b x 0 n w=25u l=1u\n'+('Bb b 0 v=.95+3*(.3-v(x))\n' if i==19 else 'Vb b 0 .95\n')) if i>=17 else ''
 net+='Mp o p d d p w=50u l=1u\nVp p 0 1.15' if i==7 else 'Rd d o 9k'
 calc(i,net,'v(o)',{6:9,7:250,8:6,17:9,19:9}[i],'V/V',ac)
calc(9,m+'Vg g 0 .95\nM1 d g o 0 n w=50u l=1u\nIin o 0 200u ac 1','v(o)',1/.002,'ohm',ac)
calc(10,m+'Vin g 0 1.15 ac 1\nM1 d g o 0 n w=50u l=1u\nR1 o 0 2.5k','v(o)',.002/.0024,'V/V',ac)
for j,G in [(11,1),(20,1),(21,1),(22,4)]:
 net=core+'Vin u 0 .9 ac 1\n'+('Vf fb 0 .9' if j==20 else f'Bf fb 0 v=.9+(v(o)-.9)/{G}')
 if j==21:net+='\nRiso o out 100\nCload out 0 100p'
 calc(j,net,'v(out)' if j==21 else 'v(o)',140**2 if j==20 else G,'V/V',ac)
calc(12,core+'Vin u 0 .9\nIphoto 0 fb dc 0 ac 1\nRf fb o 80k','v(o)',8e4,'ohm',ac)
for i in (13,15,16):
 net=m+f'''Vip a 0 .9 ac .5
Vin b 0 .9 ac .5 180
M1 l a sa 0 n w=12.5u l=1u
M2 o b sb 0 n w=12.5u l=1u
Ra sa t {500 if i==15 else .01}
Rb sb t {500 if i==15 else .01}
R1 d l {18000 if i==16 else 10000}
R2 d o {18000 if i==16 else 10000}
'''+('Bt t 0 i=100u+.001*((v(o)+v(l))/2-.9)' if i==16 else 'It t 0 100u')
 calc(i,net,'v(o,l)' if i!=16 else 'v(o)',.0005*10000/(1+.0005*(500 if i==15 else 0)) if i!=16 else .9,'V/V' if i!=16 else 'V','op' if i==16 else ac)
calc(14,bridge,'v(vout)',np.sqrt(2*.0024*11e-6)/(.09*11e-6)*.001,'V @1mV',ac)
calc(18,m+'''It t 0 100u
V1 a 0 .9
V2 b 0 .9
M1 l a t 0 n w=12.5u l=1u
M2 r b t 0 n w=12.5u l=1u
Il d l 80u
Ir d r 80u
Vb bias 0 .65
M3 o bias l d p w=15u l=1u
M4 oo bias r d p w=15u l=1u
R1 o 0 30k
R2 oo 0 30k''','@m3[id]',(80-50)*1e-6,'A')
calc(23,m+'Vct a 0 .68\nVp b 0 .054\nBout o 0 v=v(a)+9.6*v(b)','v(o)',.68+9.6*.054,'V')
calc(24,m+'Vref b 0 1.2\nRout b o 100\nCdec o 0 10n\nI1 o 0 pulse(0 1m 10n .01n .01n 20n 1u)','v(o)',1.2-20e-12/1e-8,'V','tran .1n 100n',30e-9)
calc(25,m+'''Bamp g 0 v=min(1.8,max(0,.95+100*(v(f)-.6)))
Mp o g d d p w=30u l=1u
R1 o f 100k
R2 f 0 100k
Rload o 0 5k''','v(o)',.6*2,'V')
calc(26,m+'''Vsrc a 0 .9
Mn a d o 0 n w=5u l=1u
Mp a 0 o d p w=10u l=1u
Cs o 0 10p ic=0''','v(o)',.9*(1-np.exp(-50e-9/(1111*1e-11))),'V','tran .1n 100n uic',50e-9)
calc(27,m+'''M1 a b 0 0 n w=2u l=1u
M2 b a 0 0 n w=2u l=1u
M3 a b d d p w=4u l=1u
M4 b a d d p w=4u l=1u
Ca a 0 100f ic=.901
Cb b 0 100f ic=.9''','v(a,b)',1.8,'V','tran 5p 20n uic',10e-9)
calc(28,m+'''Vms a 0 pulse(0 1.2 1n .1n .1n 1u 2u)
C4 a x 4p
C2 x 0 2p
C1 x 0 1p
Cd x 0 1p
Rleak x 0 1e12''','v(x)',1.2*4/8,'V','tran .1n 30n',20e-9)
calc(29,ring,'v(a)',1e-6/(6*.833e-9),'MHz','tran 10p 100n uic')
states=[]
for delay in [-2,0,2]:
 for t in np.arange(0,40,.1):
  states.append([delay,t,int(10<=t<10+delay),int(10+delay<=t<10)])
save('PFD','delay_ns t_ns UP DOWN',states)
rows.append(['C30','ns',2,sum(r[2] for r in states if r[0]==2)*.1])
calc(31,'Icp 0 x pulse(0 20u 1n .001n .001n 2n 20n)\nCf x 0 100p\nRloss x 0 1g','v(x)',20e-6*2e-9/100e-12,'V','tran .01n 10n',5e-9)
save('hasil','ID unit model observasi',sorted(rows))
ledger=[]
for tag,c in [('N',1),('load',2),('fix',1)]:
 k='macro_'+tag
 run(k,bridge.replace('0 1p',f'0 {c}p'),'''op
wrdata #_op.dat v(vbn) v(vtail) v(vleft) v(vout) i(vdd) @mref[id] @mtail[id] @m1[id] @m2[id] @m3[id] @m4[id] @m1[gm]
ac dec 200 10 100meg
wrdata #_ac.dat v(vout)
tran 1u 5m
wrdata #_tr.dat v(inp) v(inn) v(vout)''')
 f,r,h=dat(k+'_ac');A=abs(r+1j*h)*1e3
 ledger.append([tag,c,A[0],f[np.where(A<A[0]*.7071)[0][0]]])
save('macro','test pF gain Hz',ledger)
sens=[]
for R,ratio,C in product([90,100,110],[1.9,2,2.1],[1,2]):
 v=brentq(lambda v:(1.8-v)/(R*1e3)-.00024*(v-.45)**2,.45,1.8)
 I=ratio*(1.8-v)/(R*2000);ro=1/(I*.09+1e-8)
 sens.append([R,ratio,C,v,I*1e6,np.sqrt(.0048*I)*ro,1e12/(2*np.pi*C*ro)])
save('sensitivitas','R_k ratio CL_p Vbn Ib_uA G Hz',sens)
f1=[]
for n,(fix,rail,vin) in enumerate(product([0,1],[1.22,1.4,1.8],[.8,.95,1.1])):
 k='head'+str(n)
 net=core.replace('1.8',str(rail)).replace('Vbp bp 0 1.3','Vbp bp 0 '+str(rail-(.425 if fix else .5))).replace('w=180u','w=720u' if fix else 'w=180u')
 if fix:net=net.replace('M3 m m d d p ','.model pl pmos(level=1 vto=-.30 kp=100u lambda=.05)\nM3 m m d d pl ').replace('M4 x m d d p ','M4 x m d d pl ').replace('w=17.15u','w='+str(17.15+(1.75-rail)*1.65)+'u')
 run(k,net+f'Vin u 0 {vin}\nEf fb 0 o 0 1','op\nwrdata #.dat v(o) v(s) v(x) @m7[id] @m7[vds] @m7[vdsat] @m5[id] @m5[vdsat] v(m)')
 _,o,s,x,id7,vds,sat,i5,sat5,vm=dat(k)
 f1.append([fix,rail,vin,o,id7*1e6,abs(vds)-abs(sat),i5*1e6,s-abs(sat5),x-vin+.35,vm-o+.35])
save('F1','fix Vdd Vin Vo I7_uA M7_V I5_uA M5_V M2_V M1_V',f1)
f2=[]
for name,c in [('N',5),('rusak',40),('pulih',5)]:
 k='driver_'+name;net=core.replace('5p',str(c)+'p')
 run(k,net+'''Vin u 0 .9 ac 1 pulse(.9 1.1 1u 1n 1n 1u 4u)
Ef fb 0 o 0 1''','''ac dec 100 1 1G
wrdata #_ac.dat v(o)
noise v(o) Vin dec 40 1 1k
setplot previous
wrdata #_noise.dat onoise_spectrum
tran .5n 3u
wrdata #.dat v(o) v(x)''')
 run(k+'L',net+'''Vin u 0 .9
Ldc o fb 1e6
Vinj inj 0 ac -1
Cac inj fb 1''','ac dec 300 1 1G\nwrdata #.dat v(o)')
 f,r,h=dat(k+'L');a=r+1j*h;j=np.where(abs(a)<1)[0][0]
 t,y,x=dat(k);fr,n=dat(k+'_noise');f2.append([name,c,180+np.angle(a[j],deg=True),abs(np.interp(1.1e-6,t,y)-1.1)*1e3,abs(np.interp(2.1e-6,t,y)-.9)*1e3,np.trapezoid(n*n,fr)**.5*1e6,max(abs(np.gradient(y,t)))*c*1e-6])
 ax[0].plot(t*1e6,y,label=name)
save('F2','uji CL_pF PM_deg err_mV recovery_mV noise_uV Ipk_uA',f2)
f3=[]
for k,(r,I) in enumerate(product([5,5000,5],[0,200])):
 name='ref'+str(k)
 run(name,f'Vref d 0 1.2\nR1 d v {r}\nC1 v 0 100p\nI1 v 0 pulse(0 {I}u 100n .1n .1n 20n 1u)','tran .5n 4u\nwrdata #.dat v(v)')
 t,v=dat(name);samp=np.interp(3.2e-6,t,v);f3.append([k,r,I,min(v),samp,int(.7*1024/samp)])
 if I:ax[1].plot(t*1e6,v,label=str(k)+' / '+str(r)+' Ω')
save('F3','uji Rref arus_uA min_V sampel_V kode',f3)
ax[0].set(xlim=(.98,1.4),xlabel='Waktu (µs)',ylabel='Vo (V)');ax[1].set(xlabel='Waktu (µs)',ylabel='Vref (V)');finish()
# Independent sensitivity screening of nine families
deep=[]
for id,gm,R,C in [(1,.0001,115e3,1),(6,.001,9000,1),(10,.002,2500,2),(13,.0005,10000,1),(17,.001,9000,1),(20,.00028,500000,3),(24,0,100,10000),(26,0,1111,10),(31,0,1e6,100)]:
 for P,V,T,load in product([.9,1,1.1],[1.6,1.8,2],[-20,27,85],[1,2]):
  g=gm*P*(V/1.8)*(300/(273+T))**.75
  rout=1/(1/R+g) if id in (1,10) else R
  pole=1/(2*np.pi*rout*C*load*1e-12)
  noise=np.sqrt(4*1.38e-23*(273+T)*rout*pole*np.arctan(1000/pole))
  deep.append([id,P,V,T,load,g,rout,pole,noise*1e6])
save('keluarga','C P Vdd T_C beban gm Rlokal pole_Hz derau_uV',deep)
save('fase','Hz filter_deg skew_deg jitter_rms_deg',[[f,np.degrees(np.arctan(f/1800)-np.arctan(f/2000)),360*f*20e-6,360*f*10e-12] for f in range(50,1001,50)])
run('filter','''V1 in 0 ac 1
R1 in a 1k
C1 a 0 79.57747n
R2 in b 1k
C2 b 0 88.41941n''','ac lin 20 50 1000\nwrdata #.dat v(a) v(b)')
f,r,h,x,y=dat('filter')
fig,aa=plt.subplots(1,2,figsize=(10,3.5))
aa[0].plot(f,np.angle((r+1j*h)/(x+1j*y),deg=True),'o',label='RC ngspice')
aa[0].plot(f,np.degrees(np.arctan(f/1800)-np.arctan(f/2000)),label='RC analitik')
aa[0].plot(f,360*f*20e-6,label='Skew 20 µs')
aa[1].plot(f,360*f*10e-12,label='Jitter RMS 10 ps')
for a in aa:a.set(xlabel='Frekuensi (Hz)',ylabel='Sudut (°)');a.grid(alpha=.2);a.legend()
fig.tight_layout();fig.savefig('fase.png',dpi=170)
