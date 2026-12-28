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
import gdstk
from matplotlib.patches import Rectangle
# Four independent route coupons, terminal labels define the expected port graph.
routes={'X':('core','buf'),'A':('refA','loadA'),'B':('refB','loadB'),'G':('agnd','star')}
geo=[]
for k in ['PRE']+labels:
 lib=gdstk.Library();cell=lib.new_cell('REF_'+k);pic,view=plt.subplots(figsize=(9,3.4))
 for j,(name,terms) in enumerate(routes.items()):
  y=6*j;L,W=[(3000 if k=='A' else 80,2),(500 if k=='B' else 60,1),(60,1),(500 if k=='C' else 20,1 if k=='C' else 4)][j]
  cell.add(gdstk.rectangle((0,y),(L,y+W),layer=1))
  for x,lab in zip([.25,L-.25],terms):cell.add(gdstk.Label(lab,(x,y+W/2),layer=1))
  view.add_patch(Rectangle((0,y),L,W,color=['#185272','#129589','#129589','#aa532a'][j]))
  view.text(L+max(1,.012*max(80,L)),y+W/2,f'{name}   {L} × {W} µm',va='center')
 lib.write_gds(k+'.gds');cell=gdstk.read_gds(k+'.gds').top_level()[0];polys=cell.polygons
 view.set(xlim=(-1,max(p.bounding_box()[1][0] for p in polys)*1.42),ylim=(-1,24),xlabel='Panjang jalur (µm)',ylabel='Posisi (µm)')
 pic.tight_layout();pic.savefig(k+'_jalur.png',dpi=140);plt.close(pic)
 values={}
 for poly in polys:
  (x0,y0),(x1,y1)=poly.bounding_box();L=x1-x0;W=y1-y0
  terms=tuple(a.text for a in sorted(cell.labels,key=lambda a:a.origin[0]) if poly.contain(a.origin))
  name=next(n for n,t in routes.items() if t==terms)
  space=min(max(other.bounding_box()[0][1]-y1,y0-other.bounding_box()[1][1]) for other in polys if other!=poly)
  R=.1*L/W;C=.2*L*W
  assert min(W,space)>=1
  geo.append([k,name,*terms,L,W,space,R,C,'OK','OK']);values[name]=(R,C)
 assert set(values)==set(routes) and len(polys)==4
 if k=='PRE':values={n:(.0001,.0001) for n in routes}
 rx,cx=values['X'];ra,ca=values['A'];rb,cb=values['B'];rg,cg=values['G']
 run(k,f'''Vcore core g pulse(.79 .8 1u .1n .1n 10u 20u) ac 1
Rcore core raw 100k
Rx raw x {rx}
Cx x g {100+cx}f
Ea a g x g 1
Eb b g x g 1
Ra a va {ra}
Rb b vb {rb}
Ca va g {ca}f
Cb vb g {cb}f
Rla va g 8k
Rlb vb g 8k
Rg g 0 {rg}
Cg g 0 {cg}f
Isw 0 g pulse(0 2m 3u 5n 5n 100n 500n)''','''ac dec 100 1k 10G
wrdata #_ac.dat v(x,g) v(va)
tran 1n 4u
wrdata #.dat v(x,g) v(va) v(vb) v(g)''')
 t,x,a,b,g=dat(k);f,r,h,*_=dat(k+'_ac');j=np.searchsorted(t,2.99e-6)
 pole=f[np.where(abs(r+1j*h)<.7071)[0][0]]/1e6;res=1e3*(.8-np.interp(1.15e-6,t,x));off=1e3*abs(a[j]-b[j]);pk=1e3*max(g)
 rows.append([k,pole,res,a[j]*125,b[j]*125,off,pk,pk/1.171875,int(res<.1 and off<1 and pk<2)])
 if k in ('PRE','N','A'):ax[0].plot((t-1e-6)*1e9,x*1000,label=k)
 if k in ('N','C','C_fix'):ax[1].plot(t*1e6,g*1000,label=k)
save('hasil','Uji pole_MHz sisa_mV Ia_uA Ib_uA delta_mV gnd_mV LSB valid',rows)
save('geometri','Uji net awal akhir L_um W_um spasi_um R_ohm C_fF DRC_demo LVS_demo',geo)
ax[0].set(xlim=(-10,500),xlabel='Sejak langkah (ns)',ylabel='Vx (mV)');ax[1].set(xlim=(2.95,3.25),xlabel='Waktu (µs)',ylabel='Return (mV)');finish()
assert [r[-1] for r in rows]==[1,1,0,0,0,1,1,1]
