lines=[]
import ctypes as c, os, numpy as np, csv, shutil, subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def log(s,i,p):
    lines.append(s.decode(errors='replace'))
    return 0
if not shutil.which('ngspice'):
    lib=c.CDLL('libngspice.so.0')
    lib.ngSpice_Init(log,None,None,None,None,None,None)
def run(name,body,cmd,cols):
    lines.clear()
    dat=Path(name+'.dat')
    dat.unlink(missing_ok=True)
    deck=f'{name}\n{body}\n.options reltol=1e-7 abstol=1e-13\n.control\nset wr_singlescale\nset numdgt=12\n{cmd}\nwrdata {dat} {cols}\n.endc\n.end\n'
    Path(name+'.cir').write_text(deck)
    if shutil.which('ngspice'):
        r=subprocess.run(['ngspice','-b',name+'.cir'],capture_output=True,text=True)
        lines.extend([r.stdout,r.stderr])
    else:
        lib.ngSpice_Command(b'destroy all')
        lib.ngSpice_Command(('source '+name+'.cir').encode())
    Path(name+'.log').write_text('\n'.join(lines))
    if not dat.exists():raise RuntimeError(lines[-12:])
    return np.loadtxt(dat,ndmin=2)
lines=[]
inc=next(Path('../Chapter2').rglob('dc_op_v2.cir')).parent
core='VDD vdd 0 3.3\n.param RSV=5.24k\n'+'\n'.join((inc/(s+'.inc')).read_text() for s in ['models','backbone_core','startup','bank_remoteA_current','loads'])+'\n.nodeset v(vbn)=.9 v(vbp)=2.4'
def pair(kind,ac=1,rd=10000,w=50):
    main=f"""V5 rail 0 5
Vcm cm 0 dc 2 ac {1-ac}
Vd vd 0 dc 0 ac {ac}
Ep p cm vd 0 .5
En n cm vd 0 -.5
R1 rail a 10k
R2 rail b {rd}
Vs1 a d1 0
Vs2 b d2 0
Mx d1 p t 0 nx w=10u l=1u
My d2 n t 0 ny w=10u l=1u
.model nx nmos level=1 vto=.8 kp=100u lambda=.02
.model ny nmos level=1 vto={.81 if kind=='B' else .8} kp=100u lambda=.02
"""
    return main+{'A':'It t 0 91u\nRt t 0 100k','B':'It t 0 100u','fix':'It t 0 100u','C':'Vg bias 0 1.1134\nMt t bias 0 0 nx w=20u l=1u','final':core+f'\nMt t vbn 0 0 NMOS_MODEL w={w}u l=1u'}[kind]
cols='v(cm) v(vd) v(t) i(Vs1) i(Vs2) v(a,b)'
for k in ['A','B']:
    for m in [k,'fix']:
        d=run(k+'_'+m,pair(m),'dc Vcm 1.5 3 .001' if k=='A' else 'dc Vd -.02 .02 .0001',cols)
        print(k,m,d[len(d)//2],(d[:,4]+d[:,5]).min(),(d[:,4]+d[:,5]).max())
for k in ['C','final']:
    d=run(k,pair(k),'alter Vd=0.001\ndc Vcm 0 6 .001',cols+(' v(vbn) i(VM1)' if k=='final' else ''))
    print(k,d[2000])
def table(name,header,data):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(header.split());out.writerows(data)
for name in ['A_A','C','final']:
    d=np.loadtxt(name+'.dat')
    it=1e6*(d[:,4]+d[:,5])
    ok=(it>=99)&(it<=101)
    print(name,'window',d[ok,0][[0,-1]], 'it',it[ok][[0,-1]])
    if name=='C':
        print('sat',d[d[:,3]>=.3134,0][0],d[5-1e4*d[:,4]>=d[:,1]+.0005-.8,0][-1])
for w in [50,49.925]:
    d=run('grid'+str(int(w)),pair('final',w=w),'dc Vd -.02 .02 .001 Vcm 1.55 2.45 .01',cols+' v(vbn)')
    cm,v,t,i,j,o,b=d[:,1:].T
    g=np.gradient(o.reshape(-1,41),.001,axis=1).ravel()
    it=(i+j)*1e6
    margin=np.minimum.reduce([t-b+.7,5-i*1e4-cm-v/2+.8,5-j*1e4-cm+v/2+.8])
    ok=(abs(it-100)<=1)&(abs(g+3.162)<=.1581)&(margin>=0)
    print(w,len(d),it.min(),it.max(),g.min(),g.max(),margin.min(),ok.sum(),abs(o).max(),abs(o[20::41]).max())
    table('kontrak'+str(int(w)),'Vcm_V vd_V IT_uA vod_V Ad_lokal margin_V lolos',zip(cm,v,it,o,g,margin,ok))
for rd in [10000,10100]:
    for mode in [1,0]:
        d=run('ac%d_%d'%(rd,mode),pair('final',mode,rd,49.925)+'\nCp a 0 10p\nCn b 0 10p','ac dec 10 10 10meg','mag(v(a,b)) mag(v(a))')
        print(rd,mode,d[20],d[-1])
        if mode:ad=d[:,1]
    table('cmrr'+str(rd),'Hz Ad Acm CMRR_dB',zip(d[:,0],ad,d[:,1],[20*np.log10(a/b) if b>1e-12 else 'simetris' for a,b in zip(ad,d[:,1])]))
# Uji integrasi AFE
base='* '+Path('../Chapter6/Revisi/N.cir').read_text().split('Vstep')[0].replace('.include sky/','.include ../Chapter6/Revisi/sky/').replace('Vd d 0 dc 0 ac 1','Vd d 0 pulse(-20m 20m 1u 1n 1n 4u 8u)')
for k,r in [('nom',500),('rusak',3000),('pulih',500)]:
    d=run('afe_'+k,base+f"""
Epbuf bp 0 op 0 1
Enbuf bn 0 on 0 1
Rp bp sp {1000+r}
Rn bn sn {1000+r}
Csp sp 0 5p
Csn sn 0 5p""",'tran .1n 1.6u .99u','v(op,on) v(sp,sn) v(sp) v(sn)')
    print(k,d[0],d[-1],(d[-1,1]-np.interp(1.101e-6,d[:,0],d[:,2]))*4096/1.2)
# Pembanding dinamis StrongARM dengan beban dan kopling eksplisit
rows=[]
for v in [10,100,1000,-1000]:
 for mismatch in [0,500,-500]:
    for cf in [0,2]:
        d=run(f'sa_{v}_{mismatch}_{cf}',f"""Vdd dd 0 1.8
Vclk ck 0 pulse(0 1.8 10n .2n .2n 300n 600n)
Vp p 0 {1+v*.5e-6}
Vn n 0 {1-v*.5e-6}
Rp p gp 5k
Rn n gn 5k
Cp gp 0 2p
Cn gn 0 2p
Ckp x gp {cf}f
Ckn y gn {cf}f
.model N nmos level=1 vto=.45 kp=100u lambda=.02
.model Np nmos level=1 vto={.45+mismatch*1e-6} kp=100u lambda=.02
.model P pmos level=1 vto=-.45 kp=50u lambda=.02
Mtail t ck 0 0 N w=12u l=1u
M1 x gp t 0 Np w=10u l=1u
M2 y gn t 0 N w=10u l=1u
M3 a b x 0 N w=4u l=1u
M4 b a y 0 N w=4u l=1u
M5 a b dd dd P w=8u l=1u
M6 b a dd dd P w=8u l=1u
M7 a ck dd dd P w=6u l=1u
M8 b ck dd dd P w=6u l=1u
M9 x ck dd dd P w=6u l=1u
M10 y ck dd dd P w=6u l=1u
Cx x 0 50f
Cy y 0 50f
Ca a 0 500f
Cb b 0 500f""",'tran .1n 271n','v(b,a) v(gp,gn) v(gp) v(gn)')
        t,o,di,gp,gn=d.T
        ix=np.where(abs(o)>.9)[0]
        rows.append([v,mismatch,cf,round(t[ix[0]]*1e9-10,3) if len(ix) else '',o[-1],max(abs(di-v*1e-6))*1e6,max(abs(gp-1-v*.5e-6))*1e3,int(o[-1]*np.sign(v)>.9)])
table('komparator','Vin_uV dVth_uV Cgd_fF ns_0.9V Vout_V kick_diff_uV kick_p_mV benar',rows)
# Model diskret orde dua. Fref=10 MHz, N=20. Kondisi awal kapasitor 0.2 V.
from itertools import product
rows=[]
for kv,dead,mis,cp in product([40,50,60],[0,200],[-.05,0,.05],[0,20]):
    cap=.2;phi=0;T=1e-7;freq=[]
    for n in range(2000):
        e=phi/(2*np.pi)
        cur=np.sign(e)*50e-6*(1+mis if e>0 else 1)*min(1,max(abs(e)-dead*1e-12/T,0))
        cap=np.clip(cap+cur*T/((100+cp)*1e-12),.2,1.6)
        f=200e6+kv*1e6*(np.clip(cap+12500*cur,.2,1.6)-.9)
        phi+=2*np.pi*(1e7-f/20)*T
        freq.append(f)
    fail=np.where(abs(np.array(freq)-2e8)>2e5)[0]
    rows.append([kv,dead,mis,cp,(fail[-1]+1)*.1 if len(fail) else 0,phi*T/2/np.pi*1e12,cap,max(abs(np.array(freq[-100:])-2e8))])
table('pll','K_MHz_V dead_ps UP_rel Cp_pF awal_dalam_0.1pct_us galat_fase_ps Vcap_V maks_akhir_Hz',rows)
# REG-03, 04, 05, 06, 09, 10, 11, 12. Percobaan sensitivitas deterministik.
rows=[]
for temp,drift,off,signal in product([-20,25,85],[20,50],[-.1,0,.1],[20,20000]):
    error=100*((temp-25)*drift*1e-6+off/signal)
    rows.append([temp,drift,off,signal,error,int(abs(error)<=.2)])
table('reg03','T_C ppm_K offset_uV input_uV error_pct ok',rows)
rows=[]
for fc1,fc2 in [(1900,2100),(1990,2010),(2000,2000)]:
 for f in [50,1000,99000]:
    def h(fc):
        s=1j*f/fc
        return 1/((1+s)*(1+s+s*s))
    delta=np.angle(h(fc2)/h(fc1))
    rows.append([fc1,fc2,f,np.degrees(delta),100*(np.cos(np.pi/3+delta)/.5-1),-20*np.log10(abs(h(fc1))),-20*np.log10(abs(h(fc2)))])
table('reg04_06','fc1 fc2 Hz beda_derajat galat_daya_fase_pct redam1_dB redam2_dB',rows)
rows=[]
for gain,noise in [(1,0),(4,.10),(8,.10),(8,.18)]:
    total=np.hypot(.712/gain,noise)
    rows.append([gain,noise,total,20/gain, int(total<=.2)])
table('reg05','G_pra noise_pra_uVrms total_uVrms batas_input_mV lolos_noise',rows)
rows=[]
for width,amp,threshold in product([30,100,160,250],[.05,.3,.8],[.2,.4]):
    hits=[sum((np.arange(5)*100+delay)<width)>=2 and amp>=threshold for delay in range(100)]
    rows.append([width,amp,threshold,sum(hits),100-sum(hits)])
table('reg09','lebar_ns amplitudo_V ambang_V deteksi_dari_100 tidak_terdeteksi',rows)
rows=[]
for code,crc,ref,reset in product([0,41,42],[0,1],[0,1],[0,1]):
    rows.append([code,crc,ref,reset,int(code==42 and crc and ref and not reset)])
table('reg10','kode crc_ok ref_ok reset valid',rows)
rows=[]
for temp,r,cx,err in product([-20,25,85],[.9,1,1.1],[0,5,10],[0,.005,.05]):
    fc=2000/(r*(1+cx/100)*(1+100e-6*(temp-25)))
    def phase(f):
        s=50j/f
        return np.angle(1/((1+s)*(1+s+s*s)))
    bias=(np.cos(np.pi/3+phase(fc*(1+err))-phase(fc))/.5-1)*100
    rows.append([temp,r,cx,err,fc,bias,int(abs(bias)<=.15)])
table('reg11','T R_rel Cextra_pF delta_fc_rel fc_Hz phase_error_pct ok',rows)
rows=[]
for R,C,Q in product([500,5000],[20,30],[0,100]):
    residue=lambda ns:(1+Q*1e-3/C)*np.exp(-ns*1000/(R*C))*1000
    rows.append([R,C,Q,residue(100),residue(1000),residue(2000)])
table('reg12','R_ohm C_pF Q_fC mV_100ns mV_1us mV_2us',rows)
# Model mandiri, bias VBN dihitung dari KCL inti Bab 2. Startup dianggap sudah padam.
from scipy.optimize import root
def bias(z):
    bn,bp,ns=z
    i1=.0005*(bn-.7)**2*(1+.02*bn)
    i2=.002*(bn-.7-ns)**2*(1+.02*(bp-ns))
    ip=lambda d:.0005*(3.3-bp-.7)**2*(1+.02*(3.3-d))
    return np.array([ip(bn)-i1,ip(bp)-i2,i2-ns/5240])*1e6
sol=root(bias,[.9,2.4,.1]);assert sol.success
bn=sol.x[0]
cm=np.repeat(np.linspace(1.55,2.45,91),41)
vd=np.tile(np.linspace(-.02,.02,41),91)
lo=np.zeros_like(cm);hi=cm-.82
def curr(x,sign):
    k=.0005*np.maximum(cm+sign*vd/2-x-.8,0)**2
    return k*(1+.02*(5-x))/(1+200*k)
for _ in range(55):
    x=(lo+hi)/2
    test=curr(x,1)+curr(x,-1)>.5*49.925e-4*(bn-.7)**2*(1+.02*x)
    lo=np.where(test,x,lo);hi=np.where(test,hi,x)
ii=curr(x,1);jj=curr(x,-1)
table('mandiri','Vcm vd Vbn IT_uA vod',zip(cm,vd,np.full(len(cm),bn),(ii+jj)*1e6,(jj-ii)*1e4))
grid=np.loadtxt('grid49.dat')
print('KCL',bn,max(abs((ii+jj-grid[:,4]-grid[:,5])*1e6)),max(abs((jj-ii)*1e4-grid[:,6])))
# Layout usulan, koordinat pusat dalam um. D = dummy.
rows=[]
for typ,pattern in [('pair',['DABBA D'.replace(' ',''),'DBAABD']),('mirror',['DABBAD','DBAABD'])]:
    for y,line in enumerate(pattern):
        for x,ch in enumerate(line):rows.append([typ,ch,x*6,y*12])
table('unit14','sel grup x_um y_um',rows)
for typ in ['pair','mirror']:
    for ch in 'AB':
        print(typ,ch,np.mean([r[2:] for r in rows if r[:2]==[typ,ch]],axis=0))
# Sensibilitas tahap keluaran, delta R dan delta C pada dua jalur.
rows=[]
for dr,dc in [(0,0),(20,50),(2,5)]:
    h=lambda r,c:1/(1+2j*np.pi*1e6*r*c)
    rows.append([dr,dc,50e-6*dr*1e3,abs(h(1e4,1e-11)-h(1e4+dr,1e-11+dc*1e-15))*100,100*.02*.1/(1+.02*1)])
table('parasit14','dR_ohm dC_fF dV_DC_mV residu_AC_pct mirror_dVDS_100mV_pct',rows)
