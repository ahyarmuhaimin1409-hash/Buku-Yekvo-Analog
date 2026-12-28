from pathlib import Path
import subprocess,numpy as np,csv,math
def run(n,r1,r2,rb=2e6,ib=90,ro=500,corner='tt',rd=20000):
 s=f"""AFE diferensial 2 tahap, buffer terisolasi dan uji langkah terpisah
.option scale=1u reltol=1e-6
.include sky/nom.inc
.include sky/{corner}.spice
.temp 27
Vdd dd 0 1.8
Vcm cm 0 .9
Vd d 0 dc 0 ac 1
Ep p cm d 0 .5
En n cm d 0 -.5
Rsp p gp 1k
Rsn n gn 1k
Rbp gp cm {rb}
Rbn gn cm {rb}
"""
 for j,g,h,x,y,r,b in [(1,'gp','gn','ap','an',r1,ib),(2,'ap','an','op','on',r2,90)]:
  s+=f"""I{j} dd ref{j} {b}u
Xref{j} ref{j} ref{j} 0 0 sky130_fd_pr__nfet_01v8 w=100 l=1
Xt{j} t{j} ref{j} 0 0 sky130_fd_pr__nfet_01v8 w=100 l=1
Xm{j}a {y} {g} sa{j} 0 sky130_fd_pr__nfet_01v8 w=36 l=1
Xm{j}b {x} {h} sb{j} 0 sky130_fd_pr__nfet_01v8 w=36 l=1
Ra{j} sa{j} t{j} {r}
Rb{j} sb{j} t{j} {r}
Rp{j} dd {x} {rd}
Rn{j} dd {y} {rd}
"""
 s+=f"""Vstep drv 0 pulse(0 1.2 10n 1p 1p 1u 2u)
Ro drv a {ro}
Ron a sh 1k
Cs sh 0 5p
.control
set wr_singlescale
set numdgt=10
dc Vd -20m 20m 1m
wrdata {n}_dc.dat v(gp,gn) v(ap) v(an) v(op) v(on) v(t1) v(t2)
ac lin 1 50 50
wrdata {n}_ac.dat mag(v(ap,an)) mag(v(op,on))
tran .1n 120n
wrdata {n}_tran.dat v(sh)
quit
.endc
.end
"""
 Path(n+'.cir').write_text(s)
 with open(n+'.log','w') as log:subprocess.run(['ngspice','-n','-b',n+'.cir'],stdout=log,stderr=subprocess.STDOUT,check=True)
 a=np.loadtxt(n+'_dc.dat'); _,g1,g=np.loadtxt(n+'_ac.dat'); t,v=np.loadtxt(n+'_tran.dat').T
 loss=100*(1-a[-1,1]/.02); margin=min(.3-abs(a[:,2:4]-.9).max()-.005,.3-abs(a[:,4:6]-.9).max()-.025)*1000
 err=(1-np.interp(110e-9,t,v)/1.2)*4096
 full=(a[-1,4]-a[-1,5])/.02
 return [n,corner,r1,r2,rb,ib,ro,rd,a[20,2],a[20,4],g1,g,full,loss,margin,err,*['OK' if k else 'GAGAL' for k in [loss<=.1,margin>=50,err<=.5,max(abs(g-20),abs(full-20))<=.2]]]
if __name__=='__main__':
 with open('validasi.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('Uji Corner Rs1_Ohm Rs2_Ohm Rbias_Ohm Iref1_uA Rout_Ohm Rd_Ohm Vcm1_V Vcm2_V A1_AC A_AC A_20mV Loss_pct Margin_mV Error_LSB C1 C2 C3 C4'.split())
  for n,kw in [('N',{}),('A',dict(rb=1e5)),('A_fix',{}),('B',dict(ib=45)),('B_fix',{}),('C',dict(ro=3000)),('C_fix',{}),('SS',dict(corner='ss')),('FF',dict(corner='ff'))]:
   w.writerow(run(n,3100,2250,rd=21200,**kw))
  for c,r in [('ss',2120),('ff',2370)]:
   w.writerow(run(c.upper()+'_trim',3100,r,rd=21200,corner=c))
