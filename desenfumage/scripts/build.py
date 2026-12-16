# -*- coding: utf-8 -*-
import sys, math; sys.path.insert(0,'/tmp/scripts')
import ezdxf
from ezdxf.math import Vec2
from floors import ANCHOR_A, T_ARCHI, LEVELS, FRAMES_A
from myrender import WALL
import design as D

SRC_BET='/tmp/work/clean.dxf'; SRC_ARCHI='/tmp/work/archi.dxf'; OUT=sys.argv[1]
doc=ezdxf.readfile(SRC_ARCHI); msp=doc.modelspace()
bet=ezdxf.readfile(SRC_BET); bmsp=bet.modelspace()

# ---------- 1. murs bien distincts / fond attenue ----------
DIM_KEYS=('MOB','FIX','PLF','GAZ','EQUIP','FURN','ARREDI','SANIT','MEUBL','AMENAG','TREE','VEHIC','CARS','AUTO','HACH','ACHUR','OMBRE','VEJET','TOPO','家具','WARNA','ASSI','BOIS','PROIEZ','PROJECTION','A-APARATOS')
for lay in doc.layers:
    n=lay.dxf.name; u=n.upper()
    if WALL(n):
        lay.color=7; lay.dxf.lineweight=50          # murs : blanc/noir epais
    elif any(k in u for k in DIM_KEYS):
        lay.color=253; lay.dxf.lineweight=13        # mobilier/hachures : gris clair
# entites murs en couleur explicite -> DUCALQUE
for e in msp:
    if WALL(e.dxf.layer) and e.dxf.hasattr('color') and e.dxf.color not in (256,): e.dxf.color=256

# ---------- 2. report du reseau BET a l'identique (memes sections / superpositions) ----------
for n in ['A-EDF','A-SDF','A-EDF-fin','A-SDF-fin','couper']:
    if n not in doc.layers:
        src=bet.layers.get(n); doc.layers.add(n, color=src.color)
    else:
        doc.layers.get(n).color=bet.layers.get(n).color
existing=set()
for e in msp.query('*[layer=="couper"]'):
    try:
        p=e.dxf.start if e.dxftype()=='LINE' else e.dxf.insert if e.dxf.hasattr('insert') else e.dxf.center if e.dxf.hasattr('center') else None
        if p is not None: existing.add((e.dxftype(),round(p[0],2),round(p[1],2)))
    except Exception: pass
from ezdxf.addons import Importer
imp=Importer(bet,doc); n_copy=0; ins=[]
tx,ty=T_ARCHI
for e in bmsp:
    lay=e.dxf.layer
    if lay not in ('A-EDF','A-SDF','A-EDF-fin','A-SDF-fin','couper','DESENDUMAGE','A-EDF-textes','A-SDF-textes'): continue
    if lay=='couper':
        try:
            p=e.dxf.start if e.dxftype()=='LINE' else e.dxf.insert if e.dxf.hasattr('insert') else e.dxf.center if e.dxf.hasattr('center') else None
            if p is not None and (e.dxftype(),round(p[0]+tx,2),round(p[1]+ty,2)) in existing: continue
        except Exception: pass
    if e.dxftype()=='INSERT':
        ins.append(e); continue
    c=e.copy(); c.translate(tx,ty,0); msp.add_entity(c); n_copy+=1
if ins:
    before=len(msp); imp.import_entities(ins, msp); imp.finalize()
    for e in list(msp)[before:]: e.translate(tx,ty,0)
    n_copy+=len(ins)
print('entites BET reportees:',n_copy)

# ---------- 3. calques nouveaux reseaux ----------
LAY={'EXT':('N-DF-EXT-GAINES',3),'AMN':('N-DF-AMN-GAINES',6)}
def LY(base,t): return f"N-DF-{t}-{base}"
for t,col in (('EXT',3),('AMN',6)):
    for base in ('GAINES','COLONNES','VOLETS','CERCLES','VENTILATEURS','TEXTES'):
        if LY(base,t) not in doc.layers: doc.layers.add(LY(base,t),color=col,lineweight=35 if base!='TEXTES' else 18)
for nm,col in [('N-DF-REMONTEE',1),('N-DF-CONTROLE-8M',8),('N-DF-PRISES-EXIST',4),('N-DF-CARTOUCHE',2)]:
    if nm not in doc.layers: doc.layers.add(nm,color=col,lineweight=25)
if 'DASHED' not in doc.linetypes:
    doc.linetypes.add('DASHED',pattern=[0.6,0.4,-0.2],description='Tirets __ __')
COLOR={'EXT':3,'AMN':6}
def G(k,x,y): ax,ay=ANCHOR_A[k]; return (x+ax,y+ay)
def text(k,x,y,s,h=0.14,layer='N-DF-TEXTES',color=None):
    t=msp.add_mtext(s,dxfattribs=dict(layer=layer,char_height=h,style='Standard'))
    t.set_location(G(k,x,y)); 
    if color: t.dxf.color=color
    return t
def rect(k,x0,y0,x1,y1,layer,color=None):
    pts=[G(k,x0,y0),G(k,x1,y0),G(k,x1,y1),G(k,x0,y1)]
    p=msp.add_lwpolyline(pts,close=True,dxfattribs=dict(layer=layer)); 
    if color: p.dxf.color=color
    return p
def line(k,a,b,layer,color=None):
    l=msp.add_line(G(k,*a),G(k,*b),dxfattribs=dict(layer=layer))
    if color: l.dxf.color=color
def circle(k,x,y,r,layer,color=None,dashed=False):
    c=msp.add_circle(G(k,x,y),r,dxfattribs=dict(layer=layer))
    if color: c.dxf.color=color
    if dashed: c.dxf.linetype='DASHED'; c.dxf.ltscale=1.0
def arrow(k,a,b,layer,color):
    ax_,ay_=a; bx,by=b; L=math.hypot(bx-ax_,by-ay_); ux,uy=(bx-ax_)/L,(by-ay_)/L
    line(k,a,b,layer,color)
    for s in (1,-1):
        line(k,b,(bx-0.25*ux+s*0.12*uy, by-0.25*uy-s*0.12*ux),layer,color)

# conduits : rectangles par troncon + axe flèche
for k,t,w,pts,lab in D.DUCTS:
    lay,col=LAY[t]
    for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
        h=w/2
        if abs(x1-x0)<1e-9: rect(k,x0-h,min(y0,y1)-(h if (x0,y0)!=pts[0] else 0),x0+h,max(y0,y1)+(h if (x1,y1)!=pts[-1] else 0),lay,col)
        else: rect(k,min(x0,x1)-(h if (x0,y0)!=pts[0] else 0),y0-h,max(x0,x1)+(h if (x1,y1)!=pts[-1] else 0),y0+h,lay,col)
    # fleche de sens d'air au milieu du plus long troncon
    segs=list(zip(pts[:-1],pts[1:])); a,b=max(segs,key=lambda s:math.dist(*s))
    m=((a[0]+b[0])/2,(a[1]+b[1])/2); L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L)
    if t=='EXT': a,b=b,a; u=(-u[0],-u[1])   # extraction : air vers la colonne (debut de polyligne)
    arrow(k,(m[0]-0.6*u[0],m[1]-0.6*u[1]),(m[0]+0.6*u[0],m[1]+0.6*u[1]),lay,col)
    if lab:
        text(k,m[0]+0.4,m[1]+w/2+0.35,lab,0.12,lay,col)

# colonnes montantes : rectangle + croix + cercle "remontee" sur chaque niveau traverse
for S in D.SHAFTS:
    lay,col=LAY[S['type']]; x0,y0,x1,y1=S['rect']; cx,cy=(x0+x1)/2,(y0+y1)/2
    for i,k in enumerate(S['levels']):
        rect(k,x0,y0,x1,y1,LY('COLONNES',S['type']),col); line(k,(x0,y0),(x1,y1),LY('COLONNES',S['type']),col); line(k,(x0,y1),(x1,y0),LY('COLONNES',S['type']),col)
        circle(k,cx,cy,max(x1-x0,y1-y0)*0.75,LY('CERCLES',S['type']),col)
        top = (k==S['levels'][-1]); bot=(i==0)
        etat = "DEPART" if bot else ("ARRIVEE / SORTIE" if top else "TRAVERSEE")
        text(k,cx-1.6,cy-0.75,f"{S['id']} - {etat}\n"+(("REMONTEE VERS "+("ES" if S["id"]=="N2" else "TERRASSE")) if not top else ("ARRIVEE ES - CAISSON VN2" if S["id"]=="N2" else "EN TERRASSE")),0.12,LY('TEXTES',S['type']),col)
    text(S['levels'][0],cx-2.0,cy-1.6,S['txt'],0.12,LY('TEXTES',S['type']),col)

# volets + cercles (meme convention que le BET)
for k,t,x,y,lab in D.VOLETS:
    col=COLOR[t]
    rect(k,x-0.4,y-0.2,x+0.4,y+0.2,LY('VOLETS',t),col)
    for dx in (-0.2,0,0.2):
        if t=='EXT': arrow(k,(x+dx,y-0.15),(x+dx,y+0.35),LY('VOLETS',t),col)
        else: arrow(k,(x+dx,y+0.15),(x+dx,y-0.35),LY('VOLETS',t),col)
    circle(k,x,y,1.0,LY('CERCLES',t),col)
    text(k,x+1.05,y+0.35,lab,0.12,LY('TEXTES',t),col)

# ventilateurs / caissons
for F in D.FANS:
    k=F['level']; (cx,cy)=F['c']; s=F['s']; col=COLOR[F['type']]
    rect(k,cx-s/2,cy-s/2,cx+s/2,cy+s/2,LY('VENTILATEURS',F['type']),col)
    circle(k,cx,cy,s*0.32,LY('VENTILATEURS',F['type']),col)
    line(k,(cx-s*0.32,cy),(cx+s*0.32,cy+s*0.25),LY('VENTILATEURS',F['type']),col); line(k,(cx-s*0.32,cy),(cx+s*0.32,cy-s*0.25),LY('VENTILATEURS',F['type']),col)
    text(k,cx-s/2,cy-s/2-0.25,F['txt'],0.13,LY('TEXTES',F['type']),col)
    if F['type']=='EXT':
        circle(k,cx,cy,D.DMIN,LY('CERCLES','EXT'),col,dashed=True)
for k,x,y,lab in D.FACADE_GRILLES:
    rect(k,x-0.3,y-0.1,x+0.3,y+0.1,LY('VOLETS','AMN'),6); text(k,x-0.3,y+0.45,lab,0.11,LY('TEXTES','AMN'),6)

# ---------- 4. terrasse : controle distances rejet / prise ----------
prises=dict(D.EXIST_PRISES); rejets=dict(D.EXIST_REJETS); rejets.update(D.NEW_REJETS)
report=[]
for rn,r in rejets.items():
    near=[(pn,math.dist(r,p)) for pn,p in prises.items() if math.dist(r,p)<D.DMIN]
    report.append((rn,r,near))
    new = rn in D.NEW_REJETS
    if not new:
        circle('TOIT',r[0],r[1],D.DMIN,'N-DF-REMONTEE' if near else 'N-DF-CONTROLE-8M',1 if near else 8,dashed=True)
        if near:
            circle('TOIT',r[0],r[1],0.9,'N-DF-REMONTEE',1)
            text('TOIT',r[0]+0.9,r[1]-0.9,f"{rn} : A REMONTER\nrejet vertical rehausse >= 2,00 m\nau-dessus de la prise la plus proche\n("+", ".join(f"{pn} a {dd:.1f} m" for pn,dd in near)+")",0.13,'N-DF-REMONTEE',1)
for pn,p in prises.items():
    rect('TOIT',p[0]-0.35,p[1]-0.35,p[0]+0.35,p[1]+0.35,'N-DF-PRISES-EXIST',4)
    text('TOIT',p[0]-0.35,p[1]+0.75,f"{pn} (prise d'air existante)",0.11,'N-DF-PRISES-EXIST',4)
for rn,r in rejets.items():
    text('TOIT',r[0]-0.4,r[1]+1.05,rn,0.12,'N-DF-REMONTEE' if any(x[0]==rn and x[2] for x in report) else 'N-DF-CONTROLE-8M',1 if any(x[0]==rn and x[2] for x in report) else 8)

# ---------- 5. legende (sur chaque niveau concerne) ----------
LEG=("LEGENDE COMPLEMENT DESENFUMAGE (IT 246 - ERP type U clinique privee)\n"
     "- Reseaux BET existants : conserves a l'identique (calques A-EDF / A-SDF / couper)\n"
     "- VERT  (N-DF-EXT-*) : nouveaux conduits d'extraction de fumees\n"
     "- MAGENTA (N-DF-AMN-*) : nouveaux conduits d'amenee d'air\n"
     "- Colonne : rectangle barre + cercle = remontee (N1 / N2 / N3)\n"
     "- Volet : rectangle + fleches + cercle r=1,00 m\n"
     "- Cercle tirete r=8,00 m : distance mini rejet de fumees / prise d'air\n"
     "- ROUGE (N-DF-REMONTEE) : rejet existant a rehausser")
for k in ['SS','ES','TOIT']:
    text(k,-17.5,-5.2 if k!='TOIT' else -6.8,LEG,0.16,'N-DF-CARTOUCHE',2)
doc.saveas(OUT)
for rn,r,near in report: print(rn, r, near)
