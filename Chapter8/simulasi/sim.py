from pathlib import Path
import numpy as np, subprocess, os
from scipy import signal
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
b=8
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
if b>=8:
 cases=[('N',5,3,.9,1),('A',40,3,.9,1),('B',5,15 if b==8 else .65,.9,1),('C',5,3,.9 if b==8 else .52,1)]
 if b==8: cases+=[('L'+str(l)+'G'+str(g),l,3,.9,g) for l in (3,5,7) for g in (1,2,4) if (l,g)!=(5,1)]
 if b==8: cases += [(i+'_'+n,l,c,v,g) for i in 'ABC' for n,l,c,v,g in cases[4:]]
 for k,l,c,v,g in cases+[(x+'_fix',5,3,.9,1) for x in 'ABC']:
  # AC excitation with DC feedback retained
  net=model+f"""
M1 m fb s 0 n w=9u l=1u
M2 x u s 0 n w=9u l=1u
M3 m m d d p w=18u l=1u
M4 x m d d p w=17.15u l=1u
M5 s bn 0 0 n w=18u l=1u
.model n6 nmos(level=1 vto=.65 kp=200u lambda=.05)
M6 o x 0 0 n6 w=90u l=1u
M7 o bp d d p w=180u l=1u
Vbn bn 0 .5
Vbp bp 0 1.3
Cm m 0 .1p
Cx x 0 .2p
Cc x o {c}p
Cl o 0 {l}p
Bref ret 0 v={v}+(v(o)-{v})/{g}
"""
  op=' '.join('@m%d[%s]'%(i,p) for i in range(1,8) for p in ('id','gm','gds','vds','vdsat'))
  run(k,net+f'Vin u 0 {v}\nLdc ret fb 1e6\nVprobe inj 0 ac -1\nCac fb inj 1',f'''op
wrdata @_op.dat v(m) v(s) v(x) v(o) i(vdd) {op}
ac dec 400 1 10G
wrdata @_ac.dat v(o) v(x) v(m) v(fb)''')
  _,m,s,x,o,I,*dev=get(k+'_op')
  f,r,h,*_=get(k+'_ac');a=(r+1j*h)/g;fu,pm=cross(f,a)
  # common stimulus: small step, large step, overload and release
  clamp='v(src)' if k=='C' and b==8 else f'max(v(src),{v-.22/g})' if b==8 else 'v(src)'
  run(k+'_t',net+f'''Efb fb 0 ret 0 1
Bu u 0 v={clamp}
Vin src 0 ac 1 pwl(0 {v} 1u {v} 1.001u {v+.02/g} 4u {v+.02/g} 4.001u {v} 6u {v} 6.001u {v+.2/g} 9u {v+.2/g} 9.001u {v} 12u {v} 12.001u 0.05 15u 0.05 15.001u {v} 19u {v})''','''ac dec 100 1 1G
wrdata @_closed.dat v(o)
tran 2n 19u
wrdata @_tr.dat v(o) v(x) v(s) v(u)''')
  t,y,z,ss,u=get(k+'_t_tr')
  def slew(start,sign):
   mask=(t>=start*1e-6)&(t<(start+1)*1e-6)
   yy=sign*(y[mask]-o); tt=t[mask]*1e6
   try:return .12/(tt[np.argmax(yy>=.16 if sign==1 else yy>=-.04)]-tt[np.argmax(yy>=.04 if sign==1 else yy>=-.16)])
   except:return 0
  st=settle(t,y,o+.02,.00002,1e-6,4e-6);lg=settle(t,y,o+.2,.0002,6e-6,9e-6);rec=settle(t,y,o,.00002,15e-6,19e-6)
  rows.append([k,l,c,v,g,20*np.log10(abs(a[0]*g)),fu,pm,100/abs(1+a[np.searchsorted(f,2000)]),st,lg,slew(6,1),slew(9,-1),rec,-I*1.8e6,s,dev[20]*1e6,z[np.searchsorted(t,14e-6)],y[np.searchsorted(t,14e-6)],f[np.where(abs(a)<abs(a[0])/2**.5)[0][0]]])
  if len(k)==1:
   ax[0].semilogx(f,20*np.log10(abs(a)),label=k);j=(t>=1e-6)&(t<2e-6) if b==9 else (t>=14.9e-6)&(t<16e-6)
   ax[1].plot(t[j]*1e6,(y[j]-v)*1000,label=k)
  if b==9:
   run(k+'_dc',net+'Efb fb 0 ret 0 1\nVin u 0 .9','''dc Vin .2 1.7 .005
wrdata @_dc.dat v(o) v(s) v(m) v(x)''')
   # force output by offsetting feedback level at fixed input common mode
   run(k+'_sw',net.replace('Bref ret 0','Bdummy dummy 0')+f'Vin u 0 {v}\nVset set 0 .9\nBfb fb 0 v={v}+v(o)-v(set)','''dc Vset .01 1.79 .005
wrdata @_sw.dat v(o) v(x) v(fb)''')
 csv('hasil','Uji CL_pF CC_pF VCM_V G A0_dB fc_MHz PM_deg err2k_pct kecil_us besar_us naik_Vus turun_Vus pulih_us daya_uW Vs_V I5_uA Xover_V Oover_V p1_Hz',rows)
 for l in (3,5,7,40):
  for c in (.65,3,6,15):
   for g in ([1,2,4] if b==8 else [1]):
    gm,gn=.28e-3,2.8e-3;G,H=2e-6,20e-6;X,Y,C=.2e-12,l*1e-12,c*1e-12
    den=np.array([X*Y+C*(X+Y),G*(Y+C)+H*(X+C)+gn*C,G*H]);num=np.array([0,-gm*C,gm*gn])/g
    w=2j*np.pi*f;aa=np.polyval(num,w)/np.polyval(den,w)
    tt=np.arange(0,6e-6,1e-9);_,yy=signal.step((num[1:],den+num),T=tt)
    calc.append([l,c,g,20*np.log10(gn*gm/G/H),*sorted(abs(np.roots(den))/(2*np.pi)),gn/C/2/np.pi/1e6,*cross(f,aa),settle(tt,yy,1,.001,0,6e-6),100/abs(1+aa[np.searchsorted(f,2000)])])
 csv('model','CL_pF CC_pF G A0_dB p1_Hz p2_Hz z_MHz fc_MHz PM_deg t_us err2k_pct',calc)
 ax[0].set(xlabel='Frekuensi (Hz)',ylabel='Loop gain (dB)',xlim=(10,1e9));ax[1].set(xlabel='Waktu (µs)',ylabel='Vo − VCM (mV)')
for z in ax:z.grid(alpha=.2);z.legend(ncol=2,fontsize=8)
fig.tight_layout();fig.savefig('kurva.png',dpi=190)
assert all(np.allclose(row[1:],rows[0][1:]) for row in rows[-3:])
import csv, numpy as np
from pathlib import Path
from scipy.signal import step
def write(n,h,a):
 with open(n+'.csv','w') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(a)
if b==8:
 vals=[]
 for A in [10000,19600,30000]:
  for p in [500,750,1000]:
   for q in [40e6,80e6,120e6]:
    for G in [1,2,4]:
     for delta in [.22,.55]:
      f=np.geomspace(1,1e9,6000);T=A/G/(1+1j*f/p)/(1+1j*f/q);i=np.where(abs(T)<1)[0][0]
      t=np.arange(0,3e-6,1e-9);_,yy=step(([A/G],[1/(4*np.pi**2*p*q),(1/p+1/q)/(2*np.pi),1+A/G]),T=t)
      vals.append([A,p,q,G,delta,f[i],180+np.angle(T[i],deg=True),settle(t,yy,1,.001,0,3e-6),delta/10+np.log(delta/20e-6)*1e6/(2*np.pi*f[i])])
 write('variasi','A0 p1_Hz p2_Hz G delta_V fc_Hz PM_deg t_us pulih_est_us',vals)
if b>=8:
 ar=[]
 for row in rows:
  k=row[0];f,r,h=get(k+'_t_closed');v=abs(r+1j*h)
  ar.append([k,v[0],v.max(),v[np.searchsorted(f,2000)],f[np.where(v<v[0]/2**.5)[0][0]]])
  if '_' in k:
   base=next(t for t in rows if t[0]==(k.split('_')[1] if not k.endswith('fix') else 'N'))
   assert np.allclose(row[1:],base[1:])
 write('tertutup','Uji Gdc Gmax G2k BW_Hz',ar)
if b==9:
 ar=[]
 for k in ['N','A','B','C','A_fix','B_fix','C_fix']:
  for i,a in enumerate(get(k+'_op')[6:].reshape(7,5)):
   ar.append([k,'M'+str(i+1),*a,abs(a[3])-abs(a[4])])
 write('transistor','Uji MOS Id_A gm_S gds_S Vds_V Vdsat_V margin_V',ar)
 for n in ['dc','sw']:
  a=get('N_'+n+'_'+n)
  j=(a[2]>.15)&(a[4]-a[0]+.35>0) if n=='dc' else (a[1]>a[2]-.65)&(a[1]<1.65)
  write(n,('Vin_V Vo_V Vs_V Vm_V Vx_V' if n=='dc' else 'Target_V Vo_V Vx_V Fb_V')+' zona',np.vstack((a,j.astype(int))).T)
