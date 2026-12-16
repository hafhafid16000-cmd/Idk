# Calcul simplifie des pertes de charge (air 20 C, rho=1.2, galva lambda~0.02)
import math
RHO=1.2
def dh(a,b): return 2*a*b/(a+b)
def seg(Q,a,b,L):
    v=Q/3600/(a*b); return 0.02*L/dh(a,b)*RHO*v*v/2, v
def sing(Q,a,b,zeta):
    v=Q/3600/(a*b); return zeta*RHO*v*v/2
LEAK=1.20   # fuites conduits + volets fermes (+20 %)
def net(name,parts,Qfan_nom):
    tot=0; lines=[]
    for p in parts:
        kind=p[0]
        if kind=='L': _,Q,a,b,L=p; dp,v=seg(Q*LEAK,a,b,L); lines.append(f"  conduit {int(a*1000)}x{int(b*1000)} L={L:.1f} m v={v:.1f} m/s : {dp:.0f} Pa")
        else: _,Q,a,b,z,lab=p; dp=sing(Q*LEAK,a,b,z); lines.append(f"  {lab} (zeta={z}) : {dp:.0f} Pa")
        tot+=dp
    tot*=1.10  # marge 10 %
    print(f"{name}: Qnom={Qfan_nom} m3/h, Qventilateur={Qfan_nom*LEAK:.0f} m3/h, Pdc totale (marge 10 %) = {tot:.0f} Pa")
    print("\n".join(lines)); return tot
# N1 - cas parking (le plus defavorable en debit)
net("VN1 (N1) cas parking",[
 ('S',6480,0.6,0.8,2.5,'grille+volet VP2 600x800'),
 ('L',6480,0.7,0.4,1.9),('S',6480,0.7,0.4,0.6,'te de raccordement'),
 ('L',12960,1.0,0.5,11.1+7.85),('S',12960,1.0,0.5,0.3*3,'3 coudes'),
 ('L',12960,1.0,0.5,30.5),('S',12960,1.0,0.5,0.3*2,'2 coudes terrasse'),('L',12960,1.0,0.5,2.1),
 ('S',12960,1.0,0.5,1.0,'rejet / sortie caisson')],12960)
net("VN1 (N1) cas hall SS",[
 ('S',5400,0.4,0.8,2.5,'volet VH1 400x800'),('L',5400,0.6,0.4,6.9),('S',5400,0.6,0.4,0.6,'te'),
 ('L',5400,1.0,0.5,7.5+7.85+30.5+2.1),('S',5400,1.0,0.5,0.3*5,'5 coudes'),('S',5400,1.0,0.5,1.0,'rejet')],5400)
net("VN1 (N1) cas couloir E1",[
 ('S',3600,0.4,0.8,2.5,'volet VE-E1 400x800'),('L',3600,0.5,0.4,2.6),('S',3600,0.5,0.4,0.6,'te'),
 ('L',3600,1.0,0.5,19.0),('S',3600,1.0,0.5,0.3*2,'2 coudes'),('S',3600,1.0,0.5,1.0,'rejet')],3600)
net("VN3 (N3) couloir nord ES",[
 ('S',2700,0.4,0.8,2.5,'volet VE1 400x800'),('L',5400,0.6,0.4,13.0+3.6),('S',5400,0.6,0.4,0.3*2,'2 coudes'),
 ('L',5400,0.6,0.4,27.0),('S',5400,0.6,0.4,0.3,'coude terrasse'),('S',5400,0.6,0.4,1.0,'rejet')],5400)
net("VN2 (N2) amenee hall SS",[
 ('S',3240,0.6,0.4,1.5,'grille prise facade'),('L',3240,0.4,0.3,0.7+4.0+11.65+8.15+7.2),
 ('S',3240,0.4,0.3,0.3*5,'5 coudes'),('S',3240,0.4,0.8,2.0,'volet + bouche VH2')],3240)
v=3240/3600/(0.6*0.4); print(f"Amenee naturelle ES : v conduit={v:.2f} m/s ; Pdc ~ {sing(3240,0.6,0.4,1.5+2.0+0.3)+seg(3240,0.6,0.4,3.6)[0]:.0f} Pa (doit rester < depression creee par l'extraction)")
