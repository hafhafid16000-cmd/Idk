# -*- coding: utf-8 -*-
"""PLAN DE DESENFUMAGE indice C : planches A1 au 1/50 (unité dessin = m), conventions SMACNA, généré depuis conception.py."""
import sys,math,pickle,json; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2'); sys.path.insert(0,'/tmp/scripts')
import ezdxf
from shapely.geometry import box,Polygon,LineString,Point
from shapely.strtree import STRtree
import conception as C, smacna as S, reseaux as N, calcul as A, sim_data as D
from floors import ANCHOR_A
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/work/plan_c.dxf'
FOND=pickle.load(open('/tmp/work/fond.pkl','rb')); FAN=A.ventil()
doc=ezdxf.new('R2004',setup=False); doc.header['$INSUNITS']=6; doc.header['$MEASUREMENT']=1; doc.header['$LTSCALE']=1.0; doc.header['$LUNITS']=2; doc.header['$DIMSTYLE']='Standard'; msp=doc.modelspace()
doc.styles.add('TXT',font='arial.ttf'); doc.styles.add('TXTB',font='arialbd.ttf')
doc.linetypes.add('AXE',pattern=[.55,.35,-.08,.04,-.08],description='Axe ____ . ____'); doc.linetypes.add('TIRETE',pattern=[.30,.20,-.10],description='Tirete __ __')
def lay(n,c,lw=18,lt='Continuous'): 
    if n not in doc.layers: doc.layers.add(n,color=c,lineweight=lw,linetype=lt)
    return n
lay('ARCHI-MURS',7,35); lay('ARCHI-MENUISERIE',8,13); lay('ARCHI-MOBILIER',253,9); lay('ARCHI-TEXTES',8,13)
COULEUR={('EXT','BET'):1,('AMN','BET'):150,('EXT','NEUF'):94,('AMN','NEUF'):6}
def fam(st): return 'BET' if st=='BET' else 'NEUF'
for (t,f),c in COULEUR.items():
    n=f'DF-{t}-{"EXISTANT" if f=="BET" else "CORRIGE"}'; lay(n+'-GAINES',c,35); lay(n+'-AXES',c,9,'AXE'); lay(n+'-JOINTS',c,9); lay(n+'-COLONNES',c,50); lay(n+'-VOLETS',c,40); lay(n+'-VENTILATEURS',c,40); lay(n+'-ETIQUETTES',c,18)
lay('DF-ZONES',30,25,'TIRETE'); lay('DF-ZONES-TEXTES',30,25); lay('DF-RECOUPEMENT',10,70); lay('DF-EXUTOIRES',200,40); lay('DF-CADRE',7,50); lay('DF-CARTOUCHE',7,18); lay('DF-LEGENDE',7,13); lay('DF-TABLEAUX',7,13); lay('DF-DISTANCES',8,9,'TIRETE')
def L_(t,st,x): return f'DF-{t}-{"EXISTANT" if fam(st)=="BET" else "CORRIGE"}-{x}'
ROLE=dict(BORD='GAINES',AXE='AXES',JOINT='JOINTS',AUBE='JOINTS',FLUX='GAINES',SECT='COLONNES',HABIL='COLONNES',VOLET='VOLETS',GRILLE='VOLETS',VENT='VENTILATEURS',SOUPLE='VENTILATEURS')
class Pl:
    """planche : origine locale (0,0) placée en (ox,oy)"""
    def __init__(s,ox,oy): s.o=(ox,oy)
    def p(s,x,y): return (x+s.o[0],y+s.o[1])
    def line(s,a,b,l,**k): msp.add_line(s.p(*a),s.p(*b),dxfattribs=dict(layer=l,**k))
    def poly(s,P,l,close=False,**k): msp.add_lwpolyline([s.p(*q) for q in P],close=close,dxfattribs=dict(layer=l,**k))
    def rect(s,x0,y0,x1,y1,l,**k): s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],l,True,**k)
    def text(s,x,y,t,h=.125,l='DF-CARTOUCHE',al='LEFT',b=False,rot=0,**k):
        A_=ezdxf.enums.TextEntityAlignment; e=msp.add_text(t,height=h,dxfattribs=dict(layer=l,style='TXTB' if b else 'TXT',rotation=rot,**k)); e.set_placement(s.p(x,y),align=getattr(A_,al))
    def prims(s,P,t,st):
        for q in P:
            l=L_(t,st,ROLE[q[1]])
            if q[0]=='pl': s.poly(q[2],l,q[3])
            elif q[0]=='arc': msp.add_arc(s.p(q[2],q[3]),q[4],q[5],q[6],dxfattribs=dict(layer=l))
            elif q[0]=='ci': msp.add_circle(s.p(q[2],q[3]),q[4],dxfattribs=dict(layer=l))
            elif q[0]=='so': a,b,c=q[2]; msp.add_solid([s.p(*a),s.p(*b),s.p(*c),s.p(*c)],dxfattribs=dict(layer=l))
def nb(q): return f'{q:,.0f}'.replace(',',' ')
def f1(v,d=1): return f'{v:.{d}f}'.replace('.',',')
from PIL import ImageFont      # largeur réelle des textes : hauteur DXF = hauteur de capitale (0,716 em en Arial)
_F=[ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%n,200) for n in ('Regular','Bold')]
LW=lambda s,h,b=False: _F[bool(b)].getlength(s)/200/.716*h
# ================================================================ étiquettes : placement sans chevauchement
class Etiq:
    def __init__(s,pl,obst,murs,zone=(-16.75,-5.15,16.55,19.75)): s.pl=pl; s.pris=[]; s.obst=STRtree(obst) if obst else None; s.ob=obst; s.murs=STRtree(murs) if murs else None; s.mu=murs; s.txt=[]; s.z=zone; s.lead=[]
    def cout(s,b,an):
        c=0
        if b.bounds[0]<s.z[0] or b.bounds[2]>s.z[2] or b.bounds[1]<s.z[1] or b.bounds[3]>s.z[3]: c+=60
        for q in s.pris: a=q.intersection(b).area; c+=0 if a==0 else 40+80*a
        if s.obst is not None:
            for i in s.obst.query(b): c+=26*s.ob[i].intersection(b).area
        if s.murs is not None: c+=sum(1.1*s.mu[i].intersection(b).length for i in s.murs.query(b))
        for q in s.lead: c+=6 if q.intersects(b) else 0
        for q in s.txt: c+=3 if q.intersects(b) else 0
        l=LineString([an,b.centroid.coords[0]]); c+=sum(6 for q in s.pris if q.intersects(l))+sum(3 for q in s.lead if q.crosses(l)); return c
    def pose(s,an,lig,l,h=.125,cadre=True,rayons=(.55,.75,1.0,1.3,1.7,2.2,2.8,3.4)):
        w=max(LW(t,h,i==0) for i,t in enumerate(lig))+.14; H=len(lig)*h*1.55+.08; best=None
        for r in rayons:
            for k in range(24):
                a=2*math.pi*k/24; x=an[0]+math.cos(a)*(r+w/2); y=an[1]+math.sin(a)*(r+H/2); b=box(x-w/2,y-H/2,x+w/2,y+H/2); c=s.cout(b,an)+.9*r+(.0 if abs(math.sin(a))<.9 else .1)
                if best is None or c<best[0]: best=(c,b,x,y)
            if best[0]<1.1: break
        c,b,x,y=best; s.pris.append(b.buffer(.04)); x0,y0,x1,y1=b.bounds
        ex=x0 if an[0]<x0 else x1 if an[0]>x1 else an[0]; ey=y0 if an[1]<y0 else y1 if an[1]>y1 else an[1]
        if (an[0]<x0 or an[0]>x1): ey=(y0+y1)/2 if not y0<=an[1]<=y1 else an[1]
        g=LineString([an,(ex,ey)]); s.lead.append(g); s.pl.line(an,(ex,ey),l); msp.add_circle(s.pl.p(*an),.045,dxfattribs=dict(layer=l))
        if cadre: s.pl.rect(x0,y0,x1,y1,l)
        for i,t in enumerate(lig): s.pl.text(x,y1-.04-(i+.5)*h*1.55,t,h,l,'MIDDLE_CENTER',i==0)
        return c
# ================================================================ cadre, cartouche, légende
X0,Y1=-17.4,20.2; X1=X0+42.05; Y0=Y1-29.7; XC=16.95; XR=X1-.5
TITRE={"SS":"SOUS-SOL (-7,48)","ES":"ENTRESOL (-4,08)","RDC":"REZ-DE-CHAUSSEE (+0,00)","E1":"1er ETAGE (+4,08)","E2":"2e ETAGE (+7,31)","E3":"3e ETAGE (+11,39)","E4":"4e ETAGE (+14,62)","E5":"5e ETAGE (+18,70)","E6":"6e ETAGE (+21,93)","TT":"TERRASSES (+18,70 / +21,93 / +24,99)"}
def cadre(pl,titre,num,ech='1/50'):
    pl.rect(X0,Y0,X1,Y1,'DF-CADRE'); pl.rect(X0+.5,Y0+.5,X1-.5,Y1-.5,'DF-CADRE'); pl.line((XC,Y0+.5),(XC,Y1-.5),'DF-CADRE')
    y=Y0+.5; pl.rect(XC,y,XR,y+6.15,'DF-CADRE'); W=XR-XC; xm=(XC+XR)/2
    def ln(h): pl.line((XC,y+h),(XR,y+h),'DF-CARTOUCHE')
    pl.text(xm,y+5.72,'CLINIQUE AUZIA - SOUR EL GHOZLANE',.20,al='MIDDLE_CENTER',b=True); pl.text(xm,y+5.38,'ERP type U - désenfumage mécanique selon IT 246',.125,al='MIDDLE_CENTER'); ln(5.15)
    pl.text(xm,y+4.80,'PLAN DE DESENFUMAGE',.25,al='MIDDLE_CENTER',b=True); pl.text(xm,y+4.36,titre,.20,al='MIDDLE_CENTER',b=True); ln(4.05)
    for i,(a,b,c) in enumerate((('C','22-12-2026','Corrections IT 246 : sections, vitesses, zones, dessin SMACNA'),('B','16-12-2026','Zones non traitées ajoutées au plan du BET'),('A','11-11-2026','Plan initial du BET'))):
        yy=y+3.82-i*.30; pl.text(XC+.15,yy,a,.12,al='MIDDLE_LEFT',b=True); pl.text(XC+.45,yy,b,.11,al='MIDDLE_LEFT'); pl.text(XC+1.55,yy,c,.105,al='MIDDLE_LEFT')
    ln(3.02)
    for i,t in enumerate(('Dessiné','Vérifié','Visa bureau de contrôle')): pl.text(XC+.12+i*W/3,y+2.84,t,.11,al='MIDDLE_LEFT'); 
    for i in (1,2): pl.line((XC+i*W/3,y+1.25),(XC+i*W/3,y+3.02),'DF-CARTOUCHE')
    ln(1.25)
    for i,(a,b) in enumerate((('Echelle',ech),('Format','A1'),('Indice','C'),('Planche',num))): 
        pl.text(XC+.12+i*W/4,y+1.02,a,.11,al='MIDDLE_LEFT'); pl.text(XC+W/8+i*W/4,y+.50,b,.24,al='MIDDLE_CENTER',b=True)
        if i: pl.line((XC+i*W/4,y),(XC+i*W/4,y+1.25),'DF-CARTOUCHE')
def symb(pl,x,y,kind):
    if kind=='g': pr,_=S.gaine([(x,y),(x+1.5,y)],.36,fin='',joint=.6); pl.prims(pr,'EXT','BET')
    if kind=='gn': pr,_=S.gaine([(x,y),(x+.7,y)],.30,fin='',joint=9); pl.prims(pr,'EXT','NEUF'); pr,_=S.gaine([(x+.85,y),(x+1.5,y)],.30,fin='',joint=9); pl.prims(pr,'AMN','NEUF')
    if kind=='cE': pl.prims(S.section(C.r(x+.40,y,.6,.4),'EXT'),'EXT','BET'); pl.prims(S.section(C.r(x+1.15,y,.6,.4),'AMN'),'AMN','BET')
    if kind=='cr': pr,_=S.gaine([(x+.2,y-.16),(x+.2+.6,y-.16),(x+.8,y+.36)],.24,fin='',joint=9,flux=1); pl.prims([q for q in pr if q[1]!='FLUX'],'EXT','BET')
    if kind=='ca': pr,_=S.gaine([(x+.35,y-.06),(x+.85,y-.06),(x+.85,y+.36)],.50,fin='',joint=9); pl.prims([q for q in pr if q[1]!='FLUX'],'EXT','BET')
    if kind=='tr': pr,_=S.gaine([(x+.1,y),(x+1.4,y)],.22,w_prev=.42,fin='',joint=9); pl.prims([q for q in pr if q[1]!='FLUX'],'EXT','BET')
    if kind=='v': pl.prims(S.bouche(dict(n='',t='EXT',x=x+.75,y=y+.10,w=800,h=400,face='S',k='V')),'EXT','BET')
    if kind=='va': pl.prims(S.bouche(dict(n='',t='AMN',x=x+.75,y=y+.12,w=800,h=400,face='S',k='V')),'AMN','BET')
    if kind=='gr': pl.prims(S.bouche(dict(n='',t='EXT',x=x+.75,y=y,w=600,h=300,face='D',k='G')),'EXT','NEUF')
    if kind=='f': pl.prims(S.ventilateur(x+1.05,y,'EXT',(x+.25,y),.3,.62),'EXT','BET')
    if kind=='z': pl.rect(x+.1,y-.18,x+1.4,y+.18,'DF-ZONES')
    if kind=='c': pl.line((x+.1,y),(x+1.4,y),'DF-RECOUPEMENT')
    if kind=='e': pl.rect(x+.5,y-.25,x+1.0,y+.25,'DF-EXUTOIRES'); pl.line((x+.5,y-.25),(x+1.0,y+.25),'DF-EXUTOIRES'); pl.line((x+.5,y+.25),(x+1.0,y-.25),'DF-EXUTOIRES')
LEG=[('g','Gaine à l\'échelle, axe et joints : réseau du BET conservé'),('gn','Réseau ajouté ou modifié : extraction / air neuf'),('cE','Conduit vertical : extraction (1 diagonale) / air neuf (2)'),('cr','Coude à rayon, R axe de 1 à 1,5 fois la largeur'),('ca','Coude d\'équerre à aubes directrices'),('tr','Transformation, pente 1:4 par face'),('v','Volet d\'extraction EI 120 motorisé (télécommandé)'),('va','Volet d\'amenée d\'air EI 120 motorisé'),('gr','Grille ou volet en sous-face de gaine'),('f','Ventilateur et manchette souple'),('z','Zone de désenfumage'),('c','Cloison ou porte de recoupement à créer'),('e','Exutoire d\'escalier 1 m²')]
def legende(pl,y):
    pl.text(XC+.2,y,'LEGENDE',.18,'DF-LEGENDE',b=True); y-=.55
    for k,t in LEG:
        symb(pl,XC+.15,y,k)
        m=t if LW(t,.125)<=XR-XC-2.1 else t[:t.rfind(' ',0,44)]; pl.text(XC+1.95,y+(.0 if m==t else .1),m,.125,'DF-LEGENDE','MIDDLE_LEFT')
        if m!=t: pl.text(XC+1.95,y-.1,t[len(m)+1:],.125,'DF-LEGENDE','MIDDLE_LEFT')
        y-=.80 if k in('ca','cr','tr','va') else .74
    return y
def notes(pl,y,L):
    pl.text(XC+.2,y,'NOTES',.18,'DF-LEGENDE',b=True); y-=.32
    for i,t in enumerate(L):
        mots=t.split(); li=''; out=[]
        for m in mots:
            if LW(li+' '+m,.115)>XR-XC-.75: out.append(li); li=m
            else: li=(li+' '+m).strip()
        out.append(li); pl.text(XC+.2,y,f'{i+1}.',.115,'DF-LEGENDE','MIDDLE_LEFT')
        for o in out: pl.text(XC+.52,y,o,.115,'DF-LEGENDE','MIDDLE_LEFT'); y-=.205
        y-=.05
    return y
def table(pl,x,y,cols,rows,h=.27,ht=.12,titre=None,lay_='DF-TABLEAUX'):
    """cols : (titre, largeur, alignement)"""
    W=sum(c[1] for c in cols)
    if titre: pl.text(x,y+.12,titre,.15,lay_,b=True)
    n=len(rows)+1
    for i in range(n+1): pl.line((x,y-i*h),(x+W,y-i*h),lay_)
    xx=x
    for j,(t,w,al) in enumerate(cols+[('',0,'C')]):
        pl.line((xx,y),(xx,y-n*h),lay_)
        if w:
            pl.text(xx+w/2,y-h/2,t,ht,lay_,'MIDDLE_CENTER',True)
            for i,r in enumerate(rows):
                v=str(r[j]); 
                if al=='G': pl.text(xx+.07,y-(i+1.5)*h,v,ht,lay_,'MIDDLE_LEFT')
                else: pl.text(xx+w/2,y-(i+1.5)*h,v,ht,lay_,'MIDDLE_CENTER')
        xx+=w
    return y-n*h
NOTES=["Débits indiqués au ventilateur ; débit utile aux bouches = débit / 1,20 (20 % de fuites admises).","Sections intérieures libres en mm : largeur vue en plan x hauteur. Parois EI 120, épaisseur 50 mm.","V : vitesse sur section brute en gaine et à l'extraction, sur surface libre (80 % de la section) à l'amenée d'air.","Bouches : bas de l'extraction à 1,80 m au moins, haut de l'amenée d'air à 1,00 m au plus du sol fini.","Trémies : section extérieure du conduit + 50 mm par côté, calfeutrement CF au degré du plancher. Position à valider avec l'ingénieur structure.","Deux sections de même repère à un niveau : position du conduit en bas et en haut du niveau, reliées par un dévoiement au plafond.","Volets fermés en attente, ouverture automatique par la détection de la circulation, doublée en manuel.","Dessin des gaines selon les conventions SMACNA ; débits, vitesses et distances selon IT 246."]
FL={'BET':'conservé','MOD':'modifié','NEUF':'ajouté'}
def vit(b): return b['q']/3600/(b['w']*b['h']/1e6*(C.TAU if b['t']=='AMN' else 1))
def niveau(k,num):
    key='TOIT' if k=='TT' else k; pl=Pl(*ANCHOR_A[key]); murs=[]
    for p in FOND[key]:
        if p[0]=='T': continue
        l='ARCHI-'+p[1]
        if p[0]=='L': pl.line((p[2],p[3]),(p[4],p[5]),l); 
        elif p[0]=='A': msp.add_arc(pl.p(p[2],p[3]),p[4],p[5],p[6],dxfattribs=dict(layer=l))
        elif p[0]=='C': msp.add_circle(pl.p(p[2],p[3]),p[4],dxfattribs=dict(layer=l))
        elif p[0]=='P': pl.poly(p[2],l)
        if p[1]=='MURS' and p[0] in 'LP': murs.append(LineString([(p[2],p[3]),(p[4],p[5])] if p[0]=='L' else p[2]))
    TA=[]; 
    for p in sorted((p for p in FOND[key] if p[0]=='T' and -16.6<p[2]<16.5 and -4.9<p[3]<19.4),key=lambda p:p[5].startswith(('S','Mur','porte'))*(1+p[5].startswith(('Mur','porte')))):
        h=.075 if p[5].startswith(('Mur','porte')) else .095 if p[5].startswith('S =') or p[5].startswith('S=') else .115; w=LW(p[5],h)
        for dx,dy in ((0,0),(0,-.2),(0,.2),(0,-.36),(0,.36),(.6,0),(-.6,0),(0,-.55),(0,.55)):
            b=box(p[2]+dx-w/2,p[3]+dy-h*.6,p[2]+dx+w/2,p[3]+dy+h*.6)
            if not any(b.intersects(q) for q in TA): break
        else: continue
        TA.append(b); pl.text(p[2]+dx,p[3]+dy,p[5],h,'ARCHI-TEXTES','MIDDLE_CENTER')
    cadre(pl,TITRE[k],f'DES-{num:02d}'); G=N.niveau(k); ob=[]
    for z in C.ZN:
        if z['fl']==k: pl.poly(z['poly'],'DF-ZONES',True)
    for g in G:
        pl.prims(g['prims'],g['t'],g['st'])
        if g['genre'] in('GAINE','DEVOIEMENT'): ob.append(LineString(g['info']['pts']).buffer(g['W']/2+.03,cap_style=2))
        elif g['genre']=='COLONNE': R=g['R']; ob.append(box(R['x']-R['w']/2-.05,R['y']-R['h']/2-.05,R['x']+R['w']/2+.05,R['y']+R['h']/2+.05))
        elif g['genre']=='BOUCHE': b=g['b']; ob.append(Point(b['x'],b['y']).buffer(.5))
        elif g['genre']=='VENT': ob.append(Point(*C.FAN['L']).buffer(.8))
    if k=='TT': ob+=[box(x-.7,y-.7,x+.7,y+.7) for c,(x,y) in C.FAN.items() if c!='L']+[box(x-.65,y-.65,x+.65,y+.65) for n,x,y in C.EXU]
    for lv,pts,t in C.CLOI:
        if lv==k:
            a,b=pts; u=(b[0]-a[0],b[1]-a[1]); d=math.hypot(*u); n=(-u[1]/d*.05,u[0]/d*.05); pl.poly([(a[0]+n[0],a[1]+n[1]),(b[0]+n[0],b[1]+n[1]),(b[0]-n[0],b[1]-n[1]),(a[0]-n[0],a[1]-n[1])],'DF-RECOUPEMENT',True)
            m=((a[0]+b[0])/2,(a[1]+b[1])/2); r=.70 if d>1.45 else d/2; v=(u[0]/d,u[1]/d)
            for sg in (-1,1): h=(m[0]+v[0]*sg*r,m[1]+v[1]*sg*r); a0=math.degrees(math.atan2(-v[1]*sg,-v[0]*sg)); q0,q1=(a0,a0+90) if sg<0 else (a0-90,a0); msp.add_arc(pl.p(*h),r,q0,q1,dxfattribs=dict(layer='DF-RECOUPEMENT',lineweight=18)); w=(math.cos(math.radians(a0+(90 if sg<0 else -90))),math.sin(math.radians(a0+(90 if sg<0 else -90)))); pl.line(h,(h[0]+w[0]*r,h[1]+w[1]*r),'DF-RECOUPEMENT',lineweight=18)
            ob.append(LineString(pts).buffer(.3))
    E=Etiq(pl,ob,murs); E.txt=TA
    # colonnes
    for g in G:
        if g['genre']=='COLONNE':
            c=g['col']; s=C.sec(c,k); E.pose((g['R']['x'],g['R']['y']),[f"{g['t']}-{c}",f"{s[0]}x{s[1]}"],L_(g['t'],g['st'],'ETIQUETTES'),.13)
    if k!='TT':
        for g in G:
            if g['genre']=='BOUCHE':
                b=g['b']; hb,ht=D.cotes(b); h_=f"bas +{f1(hb,2)}" if b['t']=='EXT' else f"haut +{f1(ht,2)}"; ty='GR' if b['k']=='G' else ('OUVRANT' if k!='SS' else 'PANNEAU GRILLAGE') if b['k']=='AN' else 'VDF'
                E.pose((b['x'],b['y']),[b['n'],f"{ty} {b['w']}x{b['h']} - {nb(b['q'])} m³/h",f"V = {f1(vit(b),2)} m/s - {h_}"],L_(b['t'],b['st'],'ETIQUETTES'),.115)
        if k=='ES': f=FAN['L']; E.pose(C.FAN['L'],['AMN-L (caisson local)',f"{nb(f['q'])} m³/h - {f['p']} Pa"],L_('AMN','MOD','ETIQUETTES'))
    for g in G:
        if g['genre'] in('GAINE','DEVOIEMENT'):
            s=g['s']; v=g['q']/3600/(s[0]*s[1]/1e6); m=g['info']['mid']; L=g['info']['L']
            if g['genre']=='GAINE' and L<.9: continue
            T=[f"{s[0]}x{s[1]}",f"{nb(g['q'])} m³/h - {f1(v)} m/s"] if g['genre']=='GAINE' else [f"{g['col']} : dévoiement au plafond",f"{s[0]}x{s[1]} - {nb(g['q'])} m³/h max"]
            E.pose(m,T,L_(g['t'],g['st'],'ETIQUETTES'),.115)
    if k=='TT':
        for c,(x,y) in C.FAN.items():
            if c=='L': continue
            f=FAN[c]; E.pose((x,y),[f"{'VE' if f['t']=='EXT' else 'VAN'}-{c}{'  F400-120' if f['t']=='EXT' else ''}",f"{nb(f['q'])} m³/h - {f['p']} Pa - {f1(f['kw'],2 if f['kw']<1 else 1)} kW",f"toiture +{f1(C.TOIT[c],2)}"],L_(f['t'],C.FANST[c],'ETIQUETTES'),.125,rayons=(.8,1.1,1.5,2.0,2.7,3.4))
        for n,x,y in C.EXU:
            pl.rect(x-.6,y-.6,x+.6,y+.6,'DF-EXUTOIRES'); pl.line((x-.6,y-.6),(x+.6,y+.6),'DF-EXUTOIRES'); pl.line((x-.6,y+.6),(x+.6,y-.6),'DF-EXUTOIRES'); E.pose((x,y),['EXUTOIRE 1 m²',n],'DF-EXUTOIRES',.12,rayons=(.75,1.0,1.4,1.9,2.5))
        _,P=A.controles(); vu=set()
        for d,e,a,z in P:
            if d<10.8 and (e,a) not in vu: vu.add((e,a)); p,q=C.FAN[e],C.FAN[a]; pl.line(p,q,'DF-DISTANCES'); m=((p[0]+q[0])/2,(p[1]+q[1])/2); E.pose(m,[f"{f1(d)} m"],'DF-DISTANCES',.12,rayons=(.05,.3,.6))
    if k=='E5': q=C.AN_ESC4; pl.rect(q['x']-.8,q['y']-.1,q['x']+.8,q['y']+.1,'DF-EXUTOIRES'); E.pose((q['x'],q['y']),['OUVRANT ESC. 4',f"{q['w']}x{q['h']} en allège - 1 m² libre"],'DF-EXUTOIRES',.115)
    for lv,pts,t in C.CLOI:
        if lv==k: a,b=t.split(' - ')[:2] if t.startswith('R') else (t.split(' asservie')[0],t.split(' - ')[-1]+' - asservie (DAS)'); E.pose(((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2),[a,b],'DF-RECOUPEMENT',.115)
    Z=[z for z in C.ZN if z['fl']==k]
    for z in Z:
        e=sum(b['q'] for b in z['v'] if b['t']=='EXT'); a=sum(b['q'] for b in z['v'] if b['t']=='AMN'); P=Polygon(z['poly']); m=P.representative_point()
        E.pose((m.x,m.y),[z['n'],z['d'].capitalize(),f"S = {f1(P.area)} m² - EXT {nb(e)} / AMN {nb(a)} m³/h"],'DF-ZONES-TEXTES',.13)
    # tableaux
    yb=Y0+.5+3.5
    if k!='TT':
        B=[b for z in Z for b in z['v']]+([C.STAIR_H] if k=='SS' else []); R=[]
        for b in B: hb,ht=D.cotes(b); R.append([b['n'],b['c'] if b['c']!='-' else 'façade',{'V':'Volet EI 120','G':'Grille','AN':'Ouvrant' if k!='SS' else 'Panneau grillagé'}[b['k']],f"{b['w']}x{b['h']}",nb(b['q']),nb(b['q']/1.2) if b['k']!='AN' else '-',f1(vit(b),2),f1(hb,2),f1(ht,2),FL[b['st']]])
        table(pl,X0+.75,yb,[('Repère',1.5,'G'),('Col.',.75,'C'),('Type',1.75,'G'),('Section mm',1.25,'C'),('Débit m³/h',1.2,'C'),('Net m³/h',1.1,'C'),('V m/s',.8,'C'),('Bas m',.75,'C'),('Haut m',.8,'C'),('Etat',1.05,'C')],R,titre='BOUCHES ET VOLETS')
        U={c:sum(b['q'] for b in B if b['c']==c) for c in C.COL if k in C.COL[c]['lv']}; R=[]
        for c,q in U.items(): s=C.sec(c,k); w=C.COL[c]['lv'][k]; R.append([f"{C.COL[c]['t']}-{c}",f"{s[0]}x{s[1]}",f"{round(w['w']*1000)+100}x{round(w['h']*1000)+100}",nb(q) if q else 'transit',nb(C.qpass(c,k)),f1(C.qpass(c,k)/3600/(s[0]*s[1]/1e6)),FL[C.COL[c]['st']]])
        h=.27 if len(R)<=12 else .245
        table(pl,X0+12.6,yb,[('Colonne',1.05,'C'),('Section mm',1.25,'C'),('Trémie mm',1.3,'C'),('Débit niveau',1.3,'C'),('Débit max',1.15,'C'),('V max m/s',1.1,'C'),('Etat',1.0,'C')],R,h=h,titre='COLONNES MONTANTES')
        UP=json.load(open('/tmp/work/up.json')); R=[]
        for z in Z:
            u=UP.get(z['n'],{}); va=max(vit(b) for b in z['v'] if b['t']=='AMN'); R.append([z['n'],u.get('up','-'),u.get('d','-'),f1(va,2),u.get('dp','-'),u.get('verdict','')])
        table(pl,X0+21.75,yb,[('Zone',1.25,'G'),('UP par bouche',1.6,'C'),('Amenée-extraction',1.95,'C'),('V amenée m/s',1.4,'C'),('dP calculée',1.25,'C'),('Conformité IT 246',4.0,'G')],R,titre='CONTROLE DES ZONES')
    else:
        R=[[f"{'VE' if f['t']=='EXT' else 'VAN'}-{c}",nb(f['q']),f"{f['p']}",f"{f1(f['kw'],2 if f['kw']<1 else 1)}",f"{f['s'][0]}x{f['s'][1]}",f1(f['q']/3600/(f['s'][0]*f['s'][1]/1e6)),'F400-120' if f['t']=='EXT' else 'caisson air neuf',f"+{f1(C.TOIT[c],2)}" if c!='L' else 'entresol',FL[C.FANST[c]]] for c,f in FAN.items()]
        co=[('Repère',1.05,'C'),('Débit m³/h',1.2,'C'),('Pression Pa',1.2,'C'),('Moteur kW',1.15,'C'),('Gaine mm',1.15,'C'),('V m/s',.8,'C'),('Classement',1.65,'C'),('Toiture',1.0,'C'),('Etat',1.0,'C')]
        table(pl,X0+.75,yb,co,R[:7],titre='VENTILATEURS'); table(pl,X0+12.0,yb,co,R[7:],titre='VENTILATEURS (suite)')
        _,P=A.controles(); vu=[]; RR=[]
        for d,e,a,z in P:
            if (e,a) not in vu: vu.append((e,a)); RR.append([f'VE-{e}',f'VAN-{a}',f'{f1(d)} m'])
        table(pl,X0+23.4,yb,[('Rejet',1.0,'C'),('Prise d\'air',1.2,'C'),('Distance',1.1,'C')],RR[:8],titre='REJETS / PRISES SIMULTANES'); 
        for i,t in enumerate(('Distance minimale retenue : 8 m entre axes.','Rejets verticaux, prises d\'air horizontales grillagées.','VE-A : rejet prolongé à 1 m au-dessus de +24,99.','Aucune gaine ne se croise en terrasse.','Caissons sur plots antivibratiles et longrines.')): pl.text(X0+27.2,yb-.2-i*.3,t,.12,'DF-TABLEAUX')
    y=legende(pl,Y1-.95); notes(pl,y-.15,NOTES)
    return pl
def schema(num):
    """schéma de principe des colonnes"""
    ax,ay=ANCHOR_A['TOIT']; pl=Pl(ax+47,ay); cadre(pl,'SCHEMA DE PRINCIPE DES COLONNES',f'DES-{num:02d}','sans'); cs=list('ADFGIJNP')+list('BCEKH'); xs={c:X0+4.2+i*2.35 for i,c in enumerate(cs)}
    yv={k:-8.2+(C.Z[k]+7.48)*.725 for k in C.LV}
    for k in C.LV: pl.line((X0+.9,yv[k]),(XC-.4,yv[k]),'ARCHI-MURS'); pl.text(X0+1.0,yv[k]+.12,C.LNAME[k].capitalize().replace('etage','étage').replace('chaussee','chaussée'),.16,'ARCHI-TEXTES',b=True); z_=C.Z[k]; pl.text(X0+1.0,yv[k]-.26,('+' if z_>=0 else '-')+f1(abs(z_),2),.13,'ARCHI-TEXTES')
    for c in cs:
        K=C.COL[c]; t=K['t']; st=K['st']; x=xs[c]; w=.36; L=[k for k in C.LV if k in K['lv']]; U=[(z,b) for z in C.ZN for b in z['v'] if b['c']==c]; f=FAN[c]
        lo=min(C.LV.index(z['fl']) for z,b in U) if U else 0; y0=yv[C.LV[lo]]+.35 if c!='H' else yv['SS']+.25; y1=yv['TT']+.75; g=L_(t,st,'GAINES')
        for s_ in (-1,1): pl.line((x+s_*w/2,y0),(x+s_*w/2,y1),g)
        pl.line((x-w/2,y0),(x+w/2,y0),g); pl.line((x,y0),(x,y1),L_(t,st,'AXES'))
        pl.prims(S.ventilateur(x,y1+.75,t,(x,y1),w,.95),t,C.FANST[c]); e=L_(t,st,'ETIQUETTES'); pl.text(x,y1+2.05,f"{'VE' if t=='EXT' else 'VAN'}-{c}",.20,e,'MIDDLE_CENTER',True); pl.text(x,y1+1.77,f"{nb(f['q'])} m³/h",.13,e,'MIDDLE_CENTER'); pl.text(x,y1+1.55,f"{f['p']} Pa",.13,e,'MIDDLE_CENTER')
        for k in L:
            s=C.sec(c,k)
            if k==C.LV[lo] or C.sec(c,C.LV[max(0,C.LV.index(k)-1)])!=s and C.LV.index(k)>lo: pl.text(x-.26,yv[k]+1.02 if k!='TT' else yv[k]-.6,f"{s[0]}x{s[1]}",.13,e,'MIDDLE_CENTER',rot=90)
        by={}
        for z,b in U: by.setdefault(z['fl'],[]).append(b)
        if c=='H': by={'SS':[C.STAIR_H]}
        for k,B in by.items():
            for i,b in enumerate(B[:2] if k!='SS' or c=='H' else B[:1]):
                yy=yv[k]+(.95 if t=='EXT' else .32)+i*.42; l=L_(t,b['st'],'VOLETS'); pl.rect(x+w/2,yy-.10,x+w/2+.16,yy+.10,l); pl.line((x+w/2,yy-.10),(x+w/2+.16,yy+.10),l); lt=L_(t,b['st'],'ETIQUETTES')
                pl.text(x+w/2+.22,yy+.09,b['n'].replace('VD-','').replace('GR-','') if not(k=='SS' and c=='P') else '5 grilles SS',.115,lt,'MIDDLE_LEFT',True); pl.text(x+w/2+.22,yy-.09,nb(b['q'] if not(k=='SS' and c=='P') else 12960),.115,lt,'MIDDLE_LEFT')
    pl.text(xs['A']-.6,Y1-1.0,'EXTRACTION',.25,'DF-CARTOUCHE',b=True); pl.text(xs['B']-.6,Y1-1.0,'AIR NEUF',.25,'DF-CARTOUCHE',b=True)
    R=[]
    for z in C.ZN:
        E={}; AA={}
        for b in z['v']: (E if b['t']=='EXT' else AA)[b['c']]=(E if b['t']=='EXT' else AA).get(b['c'],0)+b['q']
        R.append([z['n'],' + '.join(f'{c} {nb(q)}' for c,q in E.items()),' + '.join(f"{c if c!='-' else 'façade'} {nb(q)}" for c,q in AA.items())])
    y=Y1-1.2; y=table(pl,XC+.12,y,[('Zone',1.2,'G'),('Extraction (m³/h)',2.95,'C'),('Air neuf (m³/h)',2.85,'C')],R,h=.30,ht=.098,titre='VENTILATEURS EN MARCHE PAR ZONE')
    notes(pl,y-.45,["Une seule zone est désenfumée à la fois ; les ventilateurs desservant plusieurs niveaux ont une vitesse préréglée par zone (variateur sélectionné par le CMSI, avec secours à vitesse nominale).","Colonne P réservée au parc de stationnement. Colonne G réservée à l'entresol.","Caisson AMN-L local à l'entresol (attente radiologie), non représenté.","Démarrage des ventilateurs 15 s après l'ordre d'ouverture des volets, 30 s au plus."])
def details(num):
    ax,ay=ANCHOR_A['TOIT']; pl=Pl(ax+94,ay); cadre(pl,'DETAILS DE POSE',f'DES-{num:02d}','1/20 env.'); d='DF-LEGENDE'; T=pl.text; K=2.0   # facteur de dessin
    def titre(x,y,s): T(x,y,s,.22,d,b=True); pl.line((x,y-.12),(x+LW(s,.22,True),y-.12),d)
    def cote(x,y0,y1,s): pl.line((x,y0),(x,y1),d); [pl.line((x-.08,y-.08),(x+.08,y+.08),d) for y in (y0,y1)]; T(x-.12,(y0+y1)/2,s,.14,d,'MIDDLE_CENTER',rot=90)
    # 1 et 2 : volets muraux
    for x0,t,st,hb,ht,W,nm,txt in ((X0+1.6,'EXT','NEUF',1.90,2.50,.8,'1. VOLET D\'EXTRACTION MURAL','800x600 : bas à 1,90 m, haut à 2,50 m'),(X0+9.6,'AMN','NEUF',.10,.80,.8,'2. VOLET D\'AMENEE D\'AIR MURAL','800x700 : bas à 0,10 m, haut à 0,80 m')):
        y0=11.3; titre(x0-.6,18.4,nm); pl.line((x0-.8,y0),(x0+5.2,y0),'ARCHI-MURS'); pl.line((x0-.8,y0+2.6*K),(x0+5.2,y0+2.6*K),'ARCHI-MURS'); T(x0+3.3,y0+2.6*K+.12,'Sous-face du plafond (HSP 2,60 m)',.12,d); T(x0+4.0,y0-.22,'Sol fini',.12,d)
        X=x0+.5; v=L_(t,st,'VOLETS'); pl.rect(X,y0+hb*K,X+W*K,y0+ht*K,v); 
        for i in range(1,5): yy=y0+(hb+(ht-hb)*i/5)*K; pl.line((X,yy),(X+W*K,yy),v)
        pl.rect(X+W*K,y0+(hb+.1)*K,X+W*K+.35,y0+(hb+.4)*K,v); T(X+W*K+.45,y0+(hb+.25)*K,'Moteur 24/48 V + FC',.12,d,'MIDDLE_LEFT'); T(X+W*K/2+.4,y0+ht*K+.18 if t=='AMN' else y0+hb*K-.25,txt,.14,d,'MIDDLE_CENTER',True)
        if t=='EXT': cote(x0+.1,y0,y0+hb*K,'bas 1,90 (>= 1,80)'); cote(x0+5.0,y0+hb*K,y0+ht*K,'0,60')
        else: cote(x0+.1,y0,y0+ht*K,'0,80 <= 1,00'); cote(x0+5.0,y0+hb*K,y0+ht*K,'0,70')
    # 3 : volet en sous-face de gaine
    x0,y0=X0+18.6,11.3; titre(x0-.6,18.4,'3. VOLET OU GRILLE EN SOUS-FACE DE GAINE'); pl.line((x0-.8,y0),(x0+6.6,y0),'ARCHI-MURS'); pl.line((x0-.8,y0+2.95*K),(x0+6.6,y0+2.95*K),'ARCHI-MURS'); T(x0+3.6,y0+2.95*K+.12,'Sous-face de dalle',.12,d); g=L_('EXT','NEUF','GAINES'); pl.rect(x0,y0+2.2*K,x0+5.6,y0+2.7*K,g); pl.rect(x0+.05,y0+2.25*K,x0+5.55,y0+2.65*K,g); pl.rect(x0+3.4,y0+2.1*K,x0+5.0,y0+2.2*K,L_('EXT','NEUF','VOLETS'))
    for i in range(6): pl.prims(S.fleche((x0+3.55+i*.26,y0+1.72*K),(0,1),.6,.05),'EXT','NEUF')
    cote(x0-.4,y0,y0+2.1*K,'bas 2,10 (>= 1,80)'); T(x0+.3,y0+2.42*K,'Conduit EI 120, 40 cm intérieur, suspentes M10 protégées',.12,d); T(x0+.2,y0+1.2*K,'Cas : GR-SS-1 à 5, GR-ES-G, VD-ES-D, VD-RDC-A, VD-E1-N,',.12,d); T(x0+.2,y0+1.08*K,'VD-E3-D, VD-E4-I, VD-E5-N, VD-E5-I, VD-E6-I, VD-E6-N',.12,d)
    # 4 : coudes SMACNA
    x0,y0=X0+1.6,4.6; titre(x0-.6,9.4,'4. COUDES (SMACNA)'); pr,_=S.gaine([(x0,y0),(x0+3.4,y0),(x0+3.4,y0+3.9)],1.3,joint=9); pl.prims(pr,'EXT','BET'); T(x0-.2,y0-1.0,'A rayon : R axe = 1,5 W (1,0 W au moins)',.14,d); pr,_=S.gaine([(x0+5.0,y0+.3),(x0+7.6,y0+.3),(x0+7.6,y0+2.4)],2.2,joint=9); pl.prims(pr,'EXT','BET'); T(x0+4.8,y0-1.15,'D\'équerre : aubes directrices obligatoires',.14,d); T(x0+4.8,y0-1.4,'(rayon 50 à 60 mm, pas 150 mm au plus)',.12,d)
    # 5 : transformation
    x0,y0=X0+12.6,5.6; titre(x0-.6,9.4,'5. TRANSFORMATION'); pr,_=S.gaine([(x0,y0),(x0+4.6,y0)],1.0,w_prev=2.0,joint=9); pl.prims(pr,'EXT','NEUF'); T(x0-.2,y0-1.5,'Pente 1:4 par face, soit 14° (15° au plus)',.14,d); T(x0-.2,y0-1.75,'Collecteur du parc : 1000 / 800 / 600 / 450 / 300 x 400',.12,d)
    # 6 : traversée de plancher
    x0,y0=X0+19.4,4.0; titre(x0-1.4,9.4,'6. TRAVERSEE DE PLANCHER'); 
    for s_ in (-1,1):
        pl.rect(x0+1.8+s_*1.15-(1.6 if s_<0 else 0),y0+1.2,x0+1.8+s_*1.15+(0 if s_<0 else 1.6),y0+1.9,'ARCHI-MURS'); pl.line((x0+1.8+s_*1.05,y0-.6),(x0+1.8+s_*1.05,y0+4.2),g); pl.line((x0+1.8+s_*.95,y0-.6),(x0+1.8+s_*.95,y0+4.2),g)
        pl.line((x0+1.8+s_*1.15,y0+1.2),(x0+1.8+s_*1.05,y0+1.9),d); pl.line((x0+1.8+s_*1.15,y0+1.9),(x0+1.8+s_*1.05,y0+1.2),d)
    pl.line((x0+1.8,y0-.7),(x0+1.8,y0+4.3),L_('EXT','NEUF','AXES')); T(x0+4.7,y0+1.5,'Dalle',.13,d); T(x0+3.0,y0+2.5,'Conduit EI 120 : plaques 50 mm',.13,d); T(x0+3.0,y0+2.2,'Jeu 50 mm calfeutré au mortier CF',.13,d); T(x0+3.0,y0+.7,'Trémie = extérieur du conduit + 100 mm',.13,d); T(x0+3.0,y0+.4,'Chevêtre selon étude de structure',.13,d)
    # 7 : ventilateur en terrasse
    x0,y0=X0+1.6,-3.6; titre(x0-.6,1.6,'7. VENTILATEUR D\'EXTRACTION EN TERRASSE'); pl.line((x0-.8,y0),(x0+10.6,y0),'ARCHI-MURS'); ve=L_('EXT','BET','VENTILATEURS'); pl.rect(x0+4.6,y0+.5,x0+7.2,y0+3.0,ve); msp.add_circle(pl.p(x0+5.9,y0+1.75),.95,dxfattribs=dict(layer=ve)); 
    for i in (4.8,6.7): pl.rect(x0+i,y0,x0+i+.35,y0+.5,ve)
    ge=L_('EXT','BET','GAINES'); pl.rect(x0+1.0,y0+1.1,x0+4.2,y0+2.4,ge); pl.rect(x0+4.2,y0+1.1,x0+4.6,y0+2.4,ve); [pl.line((x0+4.2+.1*i,y0+1.1),(x0+4.2+.1*i,y0+2.4),ve) for i in range(1,4)]; pl.rect(x0,y0-.6,x0+1.0,y0+2.4,ge); pl.poly([(x0+5.3,y0+3.0),(x0+5.3,y0+4.2),(x0+6.5,y0+4.2),(x0+6.5,y0+3.0)],ge)
    for i in (5.6,6.2): pl.prims(S.fleche((x0+i,y0+3.6),(0,1),1.0,.08),'EXT','BET')
    for yy,t in ((4.1,'Rejet vertical grillagé, 1 m au-dessus de l\'acrotère voisin'),(2.7,'Ventilateur F400-120, moteur hors flux, pressostat'),(1.9,'Manchette souple M0 (400 °C / 2 h)'),(.35,'Plots antivibratiles sur longrines, relevé d\'étanchéité')): T(x0+7.6,y0+yy,t,.13,d)
    # tableau ventilateurs points de fonctionnement
    R=[]
    for c,f in FAN.items(): R.append([f"{'VE' if f['t']=='EXT' else 'VAN'}-{c}",' / '.join(sorted({nb(q) for _,q,_ in f['pts']},key=lambda s:int(s.replace(' ','')))),nb(f['calc']),f['p'],f1(f['kw'],2 if f['kw']<1 else 1)])
    table(pl,X0+18.0,1.4,[('Repère',1.1,'C'),('Débits préréglés m³/h',5.6,'C'),('Calcul Pa',1.1,'C'),('Retenu Pa',1.2,'C'),('Moteur kW',1.25,'C')],R,h=.36,ht=.13,titre='POINTS DE FONCTIONNEMENT DES VENTILATEURS')
    y=legende(pl,Y1-.95); notes(pl,y-.15,NOTES)
if __name__=='__main__':
    NUM={k:i+1 for i,k in enumerate(C.LV)}
    for k in C.LV: niveau(k,NUM[k])
    schema(11); details(12)
    ax,ay=ANCHOR_A['SS']; doc.set_modelspace_vport(height=40,center=(ax+3.6,ay+5.3))
    from ezdxf import bbox; b=bbox.extents(msp,fast=True); lo,hi=(b.extmin.x,b.extmin.y,0),(b.extmax.x,b.extmax.y,0)   # limites valides : sans elles, l'en-tete porte 1e20
    msp.dxf.extmin,msp.dxf.extmax=lo,hi; msp.dxf.limmin,msp.dxf.limmax=lo[:2],hi[:2]
    for k,v in(('$EXTMIN',lo),('$EXTMAX',hi),('$LIMMIN',lo[:2]),('$LIMMAX',hi[:2])): doc.header[k]=v
    doc.saveas(OUT); print(OUT,len(msp),'entites')
