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
from scipy.signal import welch
from scipy.integrate import solve_ivp
def lock(t,f,e,target):
 bad=np.where((abs(f-target)>20000)|(abs(e)>.002))[0]
 if len(bad)==0:return 0
 return t[bad[-1]+1]*1e6 if t[bad[-1]]<t[-1]-2e-6 else -1
spec=[];tune=[];shape=[];adc=[]
for k in labels+['Low','High','Near']:
 R=1500 if k=='A' else 12500;center=150e6 if k=='B' else 200e6
 ripple=.04 if k=='C' else .001
 target={'Low':180e6,'High':220e6}.get(k,200e6)
 init=.899 if k=='Near' else .55
 # e in divided cycles. Positive error means reference ahead.
 net=f'''Vdd supply 0 1.8
Ce e 0 1 ic=0
Be 0 e i=({target}-v(freq))/20
Bcp 0 ctrl i=50u*max(-1,min(1,v(e)))
Rf ctrl state {R}
Cf state 0 100p ic={init}
Brail state 0 i=1m*(max(0,v(state)-1.6)+min(0,v(state)-.2))
Blim u 0 v=max(.2,min(1.6,v(ctrl)))
Bvco freq 0 v={center}+50Meg*(v(u)-.9)
Bdiv fb 0 v=v(freq)/20'''
 run(k,net,'tran 2n 45u uic\nwrdata #.dat v(e) v(state) v(u) v(freq) v(fb)')
 t,e,s,u,f,fb=dat(k)
 def ode(t,y):
  er,vc=y;i=50e-6*max(-1,min(1,er));v=max(.2,min(1.6,vc+i*R))
  return [(target-center-50e6*(v-.9))/20,(i-.001*(max(0,vc-1.6)+min(0,vc-.2)))/1e-10]
 tt=np.arange(0,45e-6,1e-8);ee,vv=solve_ivp(ode,[0,45e-6],[0,init],t_eval=tt,max_step=20e-9,rtol=1e-8,atol=1e-12).y
 ff=center+50e6*(np.clip(vv+R*50e-6*np.clip(ee,-1,1),.2,1.6)-.9)
 wn=np.sqrt(50e-6*50e6/20/1e-10);z=R*1e-10*wn/2
 freq=np.geomspace(1e3,1e7,501);w=2j*np.pi*freq;L=wn**2*(1+w*R*1e-10)/w**2
 for x,H in zip(freq,L):shape.append([k,x,abs(H),abs(H/(1+H)),abs(1/(1+H))])
 for x in np.linspace(.2,1.6,15):tune.append([k,x,(center+50e6*(x-.9))/1e6])
 if k in ['N','A','B']:ax[0].plot(t*1e6,f/1e6,label=k)
 # locked 200 MHz timing observation only
 metrics=[-1]*5
 if target==200e6 and lock(t,f,e,target)>=0:
  n=40000;fs=200e6;fm=10e6;T=np.arange(n)/fs
  g=1j*2*np.pi*fm;H=1/(1+wn**2*(1+g*R*1e-10)/g**2)
  beta=50e6*ripple/fm
  phi=beta*np.real(H*np.exp(2j*np.pi*fm*T))
  noise=np.random.default_rng(20).normal(0,3e-12,n)
  tie=noise-phi/(2*np.pi*fs)
  spur=20*np.log10(abs(np.fft.fft(np.exp(1j*phi))[2000]/np.fft.fft(np.exp(1j*phi))[0]))
  off,P=welch(noise*2*np.pi*fs,fs,nperseg=4000)
  for x,q in zip(off[1:],P[1:]):spec.append([k,x,10*np.log10(q/2)])
  sample=tie[::2000];time=T[::2000];dy=.5*(np.sin(2*np.pi*1000*(time+sample))-np.sin(2*np.pi*1000*time))
  metrics=[np.std(tie)*1e12,spur,np.max(abs(dy))*1e6,np.std(np.diff(tie))*1e12,np.trapezoid(P[1:],off[1:])**.5/(2*np.pi*fs)*1e12]
  if k in ['N','C']:
   ax[1].plot(T[:101]*1e9,tie[:101]*1e12,label=k)
   save(k+'_tepi','t_ns TIE_ps',zip(T[:1000]*1e9,tie[:1000]*1e12))
  for tm,err,de in zip(time,sample,dy):adc.append([k,tm*1e6,err*1e12,de*1e6,de*1024/1.2])
 rows.append([k,R,center/1e6,target/1e6,z,lock(tt,ff,ee,target),lock(t,f,e,target),u[-1],f[-1]/1e6,max(f)/1e6,max(abs(e)),*metrics])
save('hasil','Uji R_ohm F0_MHz target_MHz zeta Py_us Spice_us Vctrl akhir_MHz maks_MHz e_cycles TIE_ps spur_dBc ADC_uV periode_ps RJ_ps',rows)
save('spektrum','Uji offset_Hz L_dBcHz',spec);save('tuning','Uji Vctrl MHz',tune);save('loop','Uji f_Hz L Href_norm Hvco',shape);save('adc','Uji t_us err_ps err_uV LSB',adc)
ax[0].set(xlabel='Waktu (µs)',ylabel='Frekuensi (MHz)',xlim=(0,25));ax[1].set(xlabel='Waktu (ns)',ylabel='Galat tepi (ps)');finish()
# Separate three-stage ring oscillator. Effective load depends on DC tuning voltage.
ring=[]
for k,V in enumerate([.2,.5,.9,1.3,1.6]):
 net=f'''Vdd d 0 1.8
Vcontrol u 0 {V}
.model mn nmos(level=1 kp=200u vto=.4 lambda=.025)
.model mp pmos(level=1 kp=100u vto=-.4 lambda=.025)
.ic v(a)=.901 v(b)=.9 v(c)=.9
'''
 for node,prev in zip('abc','cab'):
  net+=f'''Mn{node} {node} {prev} 0 0 mn w=2u l=1u
Mp{node} {node} {prev} d d mp w=4u l=1u
C{node} {node} 0 {197.45*200/(200+50*(V-.9))}f
'''
 run('ring'+str(k),net,'tran 10p 100n uic\nwrdata #.dat v(a) v(b) v(c)')
 t,a,b,c=dat('ring'+str(k));idx=np.where((a[1:]>.9)&(a[:-1]<=.9))[0];te=t[idx]+(.9-a[idx])*(t[idx+1]-t[idx])/(a[idx+1]-a[idx])
 ring.append([V,1e-6/np.diff(te[-10:]).mean(),t[np.where(abs(a-.9)>.6)[0][0]]*1e9,min(a),max(a)])
save('ring','Vctrl_V MHz mulai_ns Vmin Vmax',ring)
assert np.allclose(np.array([r[1:] for r in rows[4:7]]),rows[0][1:])
