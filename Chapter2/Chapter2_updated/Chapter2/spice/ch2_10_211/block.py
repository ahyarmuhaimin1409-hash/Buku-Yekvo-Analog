import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig,ax=plt.subplots(figsize=(8,4.2)); ax.set_xlim(0,100); ax.set_ylim(0,52); ax.axis('off')
def box(x,y,w,h,t,fc):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',fc=fc,ec='#555',lw=1))
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8.2)
def arr(x1,y1,x2,y2,t=None,dy=1.2):
    ax.annotate('',(x2,y2),(x1,y1),arrowprops=dict(arrowstyle='->',color='#333',lw=1.2))
    if t: ax.text((x1+x2)/2,(y1+y2)/2+dy,t,ha='center',fontsize=7.5,color='#333')
ax.plot([2,98],[49,49],color='#191919',lw=2); ax.text(2,50.2,'Rail VDD = 3,3 V (sumber energi semua cabang)',fontsize=8.5)
ax.plot([2,98],[1.5,1.5],color='#191919',lw=2); ax.text(2,2.6,'GND (jalur kembali arus)',fontsize=8.5)
box(3,30,17,12,'STARTUP\nMSP (1/100)\nMSN (10/1)\nMSU (2/1)\n“dorongan awal”','#fde3d6')
box(27,25,25,20,'REFERENSI self-biased\n(beta multiplier)\nM1 10/1 (diode, master)\nM2 40/1 + RS 5,24 kΩ\nM3, M4 20/1 (PMOS mirror)\nIREF = 20 µA','#dcebfb')
arr(20.8,36,26.6,36,'tarik VBP\nsaat mati',dy=1.5)
box(62,30,15,10,'MB 20/1\n(2×) → IB 40 µA','#d4f3ea'); box(81,30,15,10,'MC 50/1\n(5×) → IC 100 µA','#d4f3ea')
arr(52.6,35,61.6,35,'VBN 0,898 V')
ax.plot([77.4,80.6],[35,35],color='#333',lw=1.2)
box(27,7,25,10,'MPD 5/1 (PMOS)\nmengirim ARUS ≈ 5 µA','#dcebfb'); arr(39.5,24.6,39.5,17.6); ax.text(41,20.5,'VBP 2,404 V',fontsize=7.5)
box(57,7,13,10,'kabel panjang\n100 kΩ','#eeeeee'); arr(52.6,12,56.6,12)
box(74,7,22,10,'MLOC 2,5/1 diode lokal\n→ MA 10/1 (1×)\n→ IA 20 µA','#d4f3ea'); arr(70.6,12,73.6,12)
for x in [69.5,88.5]: ax.annotate('',(x,40.6),(x,48.6),arrowprops=dict(arrowstyle='->',color='#888',lw=1)); 
ax.text(70.5,44.5,'beban konsumen\n(RL ke VDD)',fontsize=7,color='#555'); 
ax.set_title('Arsitektur bias backbone: rail → referensi → kondisi kendali → arus cabang',fontsize=10)
fig.tight_layout(); fig.savefig('fig_211_architecture.png',dpi=170)
