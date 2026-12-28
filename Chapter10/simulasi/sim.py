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
core=""" 
.model n nmos(level=1 vto=.35 kp=200u lambda=.0125)
.model p pmos(level=1 vto=-.35 kp=100u lambda=.0125)
Vdd d 0 1.8
M1 m fb s 0 n w=9u l=1u
M2 x u s 0 n w=9u l=1u
M3 m m d d p w=18u l=1u
M4 x m d d p w=17.78u l=1u
M5 s bn 0 0 n w=18u l=1u
.model n6 nmos(level=1 vto=.65 kp=200u lambda=.0125)
M6 o x 0 0 n6 w=90u l=1u
M7 o bp d d p w=180u l=1u
Vbn bn 0 .5
Vbp bp 0 1.3
Cm m 0 .1p
Cx x 0 .2p
Cc x o .8p
"""
for k in labels+['L15','L25','Rs0']:
 rs=5000 if k=='C' or k=='C_fix' else .01 if k=='Rs0' else 10
 r4=510000 if k=='A' else 500000
 ri=100000 if k=='B' else 1000
 cl={'L15':10,'L25':20}.get(k,15)
 buf='Ebp bp1 0 p 0 1\nEbn bn1 0 n1 0 1' if k=='C_fix' else 'Rbp bp1 p .01\nRbn bn1 n1 .01'
 net=core+f"""
Vcm cm 0 .9
Vin in 0 dc .01 ac 1 pwl(0 0 1u 0 1.001u .02 7u .02 7.001u 0 12u 0 12.001u .03 16u .03 16.001u .01 22u .01)
Vp0 ref 0 .2
Ep sp cm in 0 .5
En sn cm in 0 -.5
Rp sp p {rs}
Rn sn n1 {rs}
{buf}
R1 bn1 v 10k
R2 o v 500k
R3 bp1 u 10k
R4 u ref {r4}
Riso o pad {ri}
Cboard pad 0 {cl}p
Cs hold 0 5p
"""
 link='Efb fb 0 v 0 1'
 run(k,net+f"""Rsw pad hold 500
{link}""",'''op
wrdata #_op.dat v(u) v(v) v(s) v(x) v(o) i(vdd) @m5[id] @m6[id]
dc Vin 0 .02 .0001
wrdata #_dc.dat v(p) v(sp) v(o) v(x) v(s)
dc Vcm .85 .95 .005
wrdata #_cm.dat v(u) v(v) v(o) v(s)
ac dec 120 1 100Meg
wrdata #_ac.dat v(hold)
noise v(hold) Vin dec 50 1 1000
setplot previous
display
wrdata #_noise.dat onoise_spectrum inoise_spectrum''')
 run(k+'loop',net.replace('ac 1','ac 0')+'''Rsw pad hold 500
Ldc v fb 1e8
Vt inj 0 ac -1
Cac inj fb 1''','''ac dec 180 1 1G
wrdata #.dat v(v)''')
 run(k+'tran',net+link+'''
.model sw1 sw(ron=500 roff=1e12 vt=.5)
S1 pad hold clk 0 sw1
Vclk clk 0 pulse(0 1 4u .1n .1n 2u 6u)
Vpre pre 0 .2
S2 pre hold inv 0 sw1
Einv inv 0 value={1-v(clk)}
''','''tran 2n 22u
wrdata #.dat v(o) v(pad) v(hold) v(clk) v(s)''')
 d,p,sp,o,x,s=dat(k+'_dc');cm,u,v,y,ss=dat(k+'_cm');f,r,h=dat(k+'loop');a=r+1j*h;i=np.where(abs(a)<1)[0][0]
 t,z,pad,hold,clk,_=dat(k+'tran');fr,no,ni=dat(k+'_noise');ff,r,h=dat(k+'_ac');ac=abs(r+1j*h)
 def st(t0,t1,goal):
  j=t[(t>=t0*1e-6)&(t<t1*1e-6)&(abs(z-goal)>.001)]
  return (max(j)*1e6-t0) if len(j) and j[-1]<(t1-.005)*1e-6 else -1
 rows.append([k,*o[[0,100,200]],max(abs(o-.2-50*d))*1000,(o[-1]-o[0])*50,(y[-1]-y[0])*10,max(abs(sp-p))*1e6,f[i]/1e3,180+np.angle(a[i],deg=True),np.trapezoid(ni**2,fr)**.5*1e6,np.trapezoid(no**2,fr)**.5*1e6,st(1,4,o[-1]),1e3*(o[-1]-np.interp(5.9999e-6,t,hold)),st(7,10,o[0]),st(16,22,o[100]),20*np.log10(ac[np.searchsorted(ff,1e6)]/ac[0]),ac[360]])
 if len(k)==1:
  ax[0].plot(d*1e3,(o-.2-50*d)*1e3,label=k);ax[1].plot(t*1e6,hold,label=k)
save('hasil','Uji V0 V10 V20 Max_mV G Acm Beban_uV fc_kHz PM_deg NI_uV NO_uV naik_us residu_mV turun_us pulih_us dB1M G1k',rows)
ax[0].set(xlabel='Vid (mV)',ylabel='Galat DC (mV)');ax[1].set(xlim=(3.9,6.1),xlabel='Waktu (µs)',ylabel='Tegangan sampel (V)');finish()
model=[]
for source in (0,10,5000):
 for R4 in (500000,510000):
  for A in (1000,19316,300000):
   for vid in (0,.01,.02):
    K=500000/(10000+source);Kp=R4/(10000+source)
    u=(Kp*(.9+vid/2)+.2)/(1+Kp);y=((1+K)*u-K*(.9-vid/2))/(1+(1+K)/A)
    model.append([source,R4,A,vid,y,1e3*(y-.2-50*vid)])
save('model','Rs_ohm R4_ohm A0 Vid_V Vo_V err_mV',model)
for j in [0,4,5,6,7,8,9]:
 r=rows[j];assert r[4]<5 and r[9]>60 and r[10]<50 and abs(r[13])<.586 and 0<r[12]<2 and 0<r[14]<2
margin=[]
for r in rows:
 k=r[0];freq,real,imag=dat(k+'loop');T=real+1j*imag;phase=np.unwrap(np.angle(T));j=np.where(phase<=-np.pi)[0]
 margin.append([k,abs(T[0]),-20*np.log10(abs(T[j[0]])) if len(j) else -1,20*np.log10(abs(r[5]/r[6]))])
save('margin','Uji T0 GM_dB CMRR_dB',margin)
