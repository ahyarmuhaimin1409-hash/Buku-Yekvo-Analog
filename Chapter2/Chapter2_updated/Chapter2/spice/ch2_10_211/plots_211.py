import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
B,O,A,Y,G='#257de0','#f47230','#00b894','#f2a600','#666666'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':0.6,'lines.linewidth':2,'axes.edgecolor':'#999','figure.dpi':150})
def L(f): return np.genfromtxt(f,names=True)
def save(fig,n): fig.tight_layout(); fig.savefig(n,dpi=170); plt.close(fig)

# --- Rail / headroom map
fig,ax=plt.subplots(figsize=(6.6,3.6)); ax.grid(False)
ax.axhspan(0,0.25,color='#fde3d6'); ax.axhspan(0.25,2.95,color='#dcebfb'); ax.axhspan(2.95,3.3,color='#fde3d6')
ax.text(0.02,0.12,'Low-side compliance sink (kontrak ≥ 0,25 V; fisik VDSAT ≈ 0,20 V)',va='center',fontsize=8.5)
ax.text(0.02,1.25,'Jendela node output yang boleh dipakai: 0,25 V – 2,95 V',va='center',fontsize=9,weight='bold')
ax.text(0.02,3.12,'High-side headroom konsumen (0,35 V di bawah VDD)',va='center',fontsize=8.5)
for y,lab,c in [(0.898,'VBN = 0,898 V (gate NMOS)',B),(1.624,'VOA = VOB = VOC ≈ 1,62 V (titik diam)',A),(2.404,'VBP = 2,404 V (gate PMOS)',O)]:
    ax.axhline(y,color=c,lw=2,xmin=0.55,xmax=0.98); ax.text(0.54,y,lab,ha='right',va='center',fontsize=8.5)
ax.set_ylim(0,3.3); ax.set_xlim(0,1); ax.set_xticks([]); ax.set_ylabel('Tegangan (V)'); ax.set_title('Peta rail / headroom bias backbone (VDD = 3,3 V)',fontsize=10.5)
save(fig,'fig_rail_map.png')

# --- 2.10A
d=L('compl_C.csv'); fig,ax=plt.subplots(figsize=(6.6,3.6))
ax.plot(d['vo'],d['io']*1e6,color=B,label='IC (SPICE sweep)')
ax.axhspan(95,105,color=B,alpha=0.08,label='Jendela terima 100 µA ±5%')
ax.axvline(0.25,color=O,ls='--',lw=1.5,label='Batas kontrak 0,25 V'); ax.axvline(0.198,color=G,ls=':',lw=1.5,label='VDSAT = 0,198 V')
ax.plot([0.149],[92.67],'o',color=O,ms=8); ax.annotate('Fault: RLC = 34 kΩ\nVO = 0,149 V, IC = 92,7 µA (−7,3%)',(0.149,92.67),(0.6,72),fontsize=8.5,arrowprops=dict(arrowstyle='->',color='#444'))
ax.plot([1.624],[101.6],'s',color=A,ms=8); ax.annotate('Repair: RLC = 16,5 kΩ\nVO = 1,62 V, IC = 101,6 µA',(1.624,101.6),(1.9,80),fontsize=8.5,arrowprops=dict(arrowstyle='->',color='#444'))
ax.set_xlim(0,3.3); ax.set_ylim(0,110); ax.set_xlabel('Tegangan output cabang C, VO (V)'); ax.set_ylabel('IC (µA)'); ax.set_title('2.10A — Break compliance (cabang C, target 100 µA)',fontsize=10.5); ax.legend(fontsize=7.5,loc='lower right')
save(fig,'fig_210A_compliance.png')

# --- 2.10B
fig,axs=plt.subplots(1,2,figsize=(7.4,3.4))
for v,c,lab in [('voltage',O,'v1: distribusi tegangan (RDIST 100 kΩ)'),('current',B,'v2: distribusi arus + regenerasi lokal')]:
    d=L(f'f2b_{v}.csv'); il=d[d.dtype.names[0]]*1e6
    axs[0].plot(il,(d['vlocal'][0]-d['vlocal'])*1e3,color=c,label=lab)
    axs[1].plot(il,d['ib']*1e6,color=c,label=lab)
axs[0].axhline(5,color=G,ls='--',lw=1.2); axs[0].text(0.62,6.5,'batas 5 mV',fontsize=8)
axs[0].axvline(0.2,color=G,ls=':',lw=1.2); axs[0].text(0.17,26,'spek IL = 0,2 µA',fontsize=8,rotation=90)
axs[0].set_xlim(0,1); axs[0].set_ylim(0,50); axs[0].set_xlabel('Beban DC pada node bias A, IL (µA)'); axs[0].set_ylabel('Pergeseran bias lokal (mV)'); axs[0].set_title('Bias yang diterima konsumen A',fontsize=9.5)
axs[1].set_xlim(0,1); axs[1].set_xlabel('IL (µA)'); axs[1].set_ylabel('IB (µA)'); axs[1].set_title('Efek ke cabang lain (IB)',fontsize=9.5); axs[1].axhspan(38,42,color=B,alpha=0.08)
axs[0].legend(fontsize=7,loc='upper right'); fig.suptitle('2.10B — Break the bias port',fontsize=10.5)
save(fig,'fig_210B_biasport.png')

# --- 2.10C
fig,ax=plt.subplots(figsize=(6.6,3.5))
a=L('startup_removed.csv'); b=L('startup_ok.csv')
ax.plot(a['time']*1e6,a['iref']*1e6,color=O,label='Startup DIHAPUS (fault)')
ax.plot(b['time']*1e6,b['iref']*1e6,color=B,label='Startup dipasang lagi (repair)')
ax.plot(b['time']*1e6,b['vdd_']*6,color=G,lw=1,ls='--',label='VDD (skala ×6, dalam V)')
ax.axhspan(19,21,color=B,alpha=0.08); ax.axvline(20,color='#191919',lw=1,ls=':'); ax.text(20.3,10,'batas waktu\n20 µs',fontsize=8)
ax.annotate('IREF masuk ±5% pada 0,905 µs',(0.905,19.5),(4,14),fontsize=8.5,arrowprops=dict(arrowstyle='->',color='#444'))
ax.annotate('IREF tetap ≈ 0 sampai 50 µs',(30,0.2),(26,5),fontsize=8.5,arrowprops=dict(arrowstyle='->',color='#444'))
ax.set_xlim(0,50); ax.set_ylim(-0.5,23); ax.set_xlabel('Waktu (µs)'); ax.set_ylabel('IREF (µA)'); ax.set_title('2.10C — Break startup (beta-multiplier self-biased)',fontsize=10.5); ax.legend(fontsize=7.5,loc='center right')
save(fig,'fig_210C_startup.png')

# zoom startup v2 all branches
d=L('startup_v2.csv'); fig,ax=plt.subplots(figsize=(6.6,3.3))
for k,c,lab in [('ia',B,'IA (target 20 µA)'),('ib',O,'IB (target 40 µA)'),('ic',A,'IC (target 100 µA)')]:
    ax.plot(d['time']*1e6,d[k]*1e6,color=c,label=lab)
ax.set_xlim(0,3); ax.set_xlabel('Waktu (µs)'); ax.set_ylabel('Arus cabang (µA)'); ax.set_title('Regression startup backbone v2 (0–3 µs; semua masuk ±5% < 1,1 µs)',fontsize=10); ax.legend(fontsize=8)
save(fig,'fig_211_startup_v2.png')

# --- View B vs C
fig,axs=plt.subplots(1,3,figsize=(9.6,3.3))
m=np.genfromtxt('modelB_vo_sweep.csv',delimiter=',',names=True); s=L('compl_C.csv')
axs[0].plot(m['vo'],m['errC']*100,color=B,label='Model Python')
axs[0].plot(s['vo'][::12],(s['io'][::12]/100e-6-1)*100,'o',color=O,ms=3.5,label='SPICE')
axs[0].axhspan(-5,5,color=B,alpha=0.08); axs[0].set_ylim(-30,8); axs[0].set_xlim(0,3.3)
axs[0].set_xlabel('VO (V)'); axs[0].set_ylabel('Error arus cabang (%)'); axs[0].set_title('(a) VO vs error',fontsize=9.5); axs[0].legend(fontsize=7)
sp=np.genfromtxt('modelB_supply.csv',delimiter=',',names=True)
axs[1].plot(sp['vdd'],sp['iref_beta']*1e6,color=B,label='Beta multiplier')
axs[1].plot(sp['vdd'],sp['iref_resistor']*1e6,color=O,label='Resistor 120 kΩ (2.9)')
axs[1].set_xlabel('VDD (V)'); axs[1].set_ylabel('IREF (µA)'); axs[1].set_title('(b) Sensitivitas suplai',fontsize=9.5); axs[1].legend(fontsize=7)
dv=np.genfromtxt('modelB_divider.csv',delimiter=',',names=True)
axs[2].loglog(dv['P']*1e6,dv['dV_at_0p2uA']*1e3,color=B,label='Pembagi resistor')
axs[2].plot([16.5],[0.2e-6*19.84e3*1e3],'s',color=A,ms=7,label='Regenerasi lokal 5 µA')
axs[2].axhline(5,color=G,ls='--',lw=1.2); axs[2].set_xlabel('Daya pembagi (µW)'); axs[2].set_ylabel('ΔV bias @ IL=0,2 µA (mV)'); axs[2].set_title('(c) Kekakuan vs daya',fontsize=9.5); axs[2].legend(fontsize=7)
save(fig,'fig_211_modelB.png')

# --- corrected 2.9 supply
d=L('../supply_fix_29.csv'); fig,ax=plt.subplots(figsize=(6.6,3.4))
ax.plot(d['vdd_data'],d['iref_data']*1e6,color=B,label='IREF (diukur dengan ammeter 0 V)')
ax.plot(d['vdd_data'],d['iout_data']*1e6,color=O,ls='--',label='IOUT (VOUT = 1,5 V)')
ax.set_xlabel('VDD (V)'); ax.set_ylabel('Arus (µA)'); ax.set_title('2.9 Supply Variation — hasil terkoreksi: IOUT mengikuti IREF',fontsize=10.5); ax.legend(fontsize=8)
save(fig,'../supply_variation_29_corrected.png')
print('ok')
