import csv,gdstk,math
from pathlib import Path
with open('audit_GDS.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('Uji Jalur L_um W_um Jarak_min_um R_ohm C_fF DeltaR_ohm DeltaC_fF Geometri'.split())
 for a in sorted(Path('../simulasi').glob('*.gds')):
  polys=sorted([p.bounding_box() for p in gdstk.read_gds(str(a)).cells[0].polygons],key=lambda b:b[0][1])
  assert len(polys)==4
  for j,((x,y),(xx,yy)) in enumerate(polys):
   net='XABG'[j];l=xx-x;b=yy-y
   gap=min(max(y-q[1][1],q[0][1]-yy) for k,q in enumerate(polys) if j!=k)
   r=.1*l/b;c=.2*l*b
   ref=next(u for u in csv.DictReader(open('../simulasi/geometri.csv')) if u['Uji']==a.stem and u['net']==net)
   w.writerow([a.stem,net,l,b,gap,r,c,r-float(ref['R_ohm']),c-float(ref['C_fF']),'OK' if min(gap,b)>=1 else 'GAGAL'])
