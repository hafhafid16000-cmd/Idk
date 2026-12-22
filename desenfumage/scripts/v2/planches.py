# -*- coding: utf-8 -*-
"""Rendu des planches A1 (PDF vectoriel + PNG) à partir du DXF/DWG relu. usage : planches.py plan.dxf dossier [numéros] [dpi]"""
import sys,math,os; sys.path.insert(0,'/tmp/scripts')
import ezdxf,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.colors import aci2rgb
from floors import ANCHOR_A
SRC,DST=sys.argv[1:3]; SEL=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3]!='-' else list(range(1,13)); DPI=int(sys.argv[4]) if len(sys.argv)>4 else 110
NOMS=['SOUS-SOL','ENTRESOL','RDC','ETAGE1','ETAGE2','ETAGE3','ETAGE4','ETAGE5','ETAGE6','TERRASSES','SCHEMA_COLONNES','DETAILS']
K=['SS','ES','RDC','E1','E2','E3','E4','E5','E6','TOIT']; O=[ANCHOR_A[k] for k in K]; t=ANCHOR_A['TOIT']; O+=[(t[0]+47,t[1]),(t[0]+94,t[1])]
plt.rcParams['font.family']=['Liberation Sans','Arial','DejaVu Sans']; plt.rcParams['pdf.fonttype']=42
doc=ezdxf.readfile(SRC); msp=doc.modelspace()
LY={l.dxf.name:(l.color,max(l.dxf.lineweight,5),l.dxf.linetype) for l in doc.layers}
def rgb(l,e):
    c=e.dxf.get('color',256); c=LY[l][0] if c in(256,0) else c
    if c==7: return (0,0,0)
    r=[v/255 for v in aci2rgb(c)]
    if c==253: return (.70,.70,.70)
    if c==8: return (.42,.42,.42)
    return tuple(v*.82 if sum(r)>1.6 else v for v in r)
F=[([],[]) for _ in O]; TX=[[] for _ in O]; SO=[[] for _ in O]; LINES=[{} for _ in O]
X0,Y1,W,H=-17.4,20.2,42.05,29.7
def idx(x,y):
    for i,(a,b) in enumerate(O):
        if a+X0-.05<=x<=a+X0+W+.05 and b+Y1-H-.05<=y<=b+Y1+.05: return i
hors=0
def xy(v): return (v.x,v.y)
for e in msp:
    T=e.dxftype(); l=e.dxf.layer
    if T=='LINE': P=[xy(e.dxf.start),xy(e.dxf.end)]
    elif T=='LWPOLYLINE': P=[p[:2] for p in e.get_points('xy')]; P=P+[P[0]] if e.closed else P
    elif T=='ARC':
        c,r=e.dxf.center,e.dxf.radius; a0,a1=e.dxf.start_angle,e.dxf.end_angle; a1+=360*(a1<=a0); n=max(3,int((a1-a0)/8)); P=[(c.x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c.y+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    elif T=='CIRCLE': c,r=e.dxf.center,e.dxf.radius; P=[(c.x+r*math.cos(i*math.pi/14),c.y+r*math.sin(i*math.pi/14)) for i in range(29)]
    elif T=='SOLID': P=[xy(e.dxf.vtx0),xy(e.dxf.vtx1),xy(e.dxf.vtx2)]
    elif T=='TEXT': P=[xy(e.dxf.insert)]
    else: continue
    i=idx(*P[0])
    if i is None: hors+=1; continue
    if T=='TEXT': TX[i].append((e,l)); continue
    if T=='SOLID': SO[i].append((P,rgb(l,e))); continue
    lw=e.dxf.get('lineweight',-1); lw=LY[l][1] if lw<0 else lw; LINES[i].setdefault((rgb(l,e),lw,LY[l][2],l.startswith('ARCHI')),[]).append(P)
print('hors planche',hors)
pdf=PdfPages(os.path.join(DST,'PLANCHES_DESENFUMAGE_INDICE_C.pdf')) if len(SEL)==12 else None; PT=72/25.4
for n in SEL:
    i=n-1; ox,oy=O[i]; fig=plt.figure(figsize=(841/25.4,594/25.4)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(ox+X0,ox+X0+W); ax.set_ylim(oy+Y1-H,oy+Y1); ax.axis('off')
    for (c,lw,lt,ar),S in sorted(LINES[i].items(),key=lambda q:(not q[0][3],q[0][1])):
        ax.add_collection(LineCollection(S,colors=[c],linewidths=lw/100*PT*1.0,linestyles='-' if lt=='Continuous' else (0,(9,2.5,1.5,2.5)) if lt=='AXE' else (0,(6,4)),zorder=1 if ar else 2))
    if SO[i]: ax.add_collection(PolyCollection([s[0] for s in SO[i]],facecolors=[s[1] for s in SO[i]],zorder=3))
    for e,l in TX[i]:
        h=e.dxf.height*20*PT*10/7.16/1.0; al,p,_=e.get_placement(); al=al.name; ha='center' if 'CENTER' in al else 'left'; va='center' if 'MIDDLE' in al else 'baseline'
        ax.text(p[0],p[1],e.dxf.text,fontsize=h,ha=ha,va='center_baseline' if va=='center' else va,rotation=e.dxf.rotation,color=rgb(l,e),fontweight='bold' if e.dxf.style=='TXTB' else 'normal',zorder=5,clip_on=False,rotation_mode='anchor')
    if pdf: pdf.savefig(fig)
    fig.savefig(os.path.join(DST,f'{n:02d}_{NOMS[i]}.png'),dpi=DPI); plt.close(fig)
if pdf: pdf.close()
