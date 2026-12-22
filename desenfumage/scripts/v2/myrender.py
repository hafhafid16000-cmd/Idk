import sys, math, ezdxf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from ezdxf import path as zpath
WALL = lambda l: any(k in l.upper() for k in ["MUR","MAÇON","MACON","BATI","POTEAU","STRUC","CLOISON","MURO","CCCC"]) 
def color(l):
    u=l.upper()
    if u.startswith("N-DF-AMN"): return ("#d000d0",1.6)
    if u=="N-DF-CONTROLE-8M": return ("#a0a0a0",0.8)
    if u=="N-DF-PRISES-EXIST": return ("#00a0c0",1.0)
    if u=="N-DF-REMONTEE": return ("#ff0000",1.4)
    if u=="N-DF-ZONES": return ("#00a0c0",1.0)
    if u=="N-DF-CARTOUCHE": return ("#806000",1.0)
    if u.startswith("N-DF"): return ("#00b050", 1.6)  # new
    if u.startswith("A-SDF"): return ("#e00000",1.2)
    if u.startswith("A-EDF"): return ("#0050ff",1.2)
    if u=="DESENDUMAGE": return ("#ff00ff",1.2)
    if u=="COUPER": return ("#ff8000",1.0)
    if WALL(l): return ("#000000",0.9)
    return ("#b0b0b0",0.3)
def segs_of(e):
    t=e.dxftype()
    try:
        if t=='LINE': return [[(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)]]
        if t in ('LWPOLYLINE','POLYLINE','ARC','CIRCLE','SPLINE','ELLIPSE'):
            p=zpath.make_path(e); pts=[(v.x,v.y) for v in p.flattening(0.02)]
            return [pts] if len(pts)>1 else []
        if t=='SOLID':
            v=[e.dxf.vtx0,e.dxf.vtx1,e.dxf.vtx3,e.dxf.vtx2,e.dxf.vtx0]; return [[(p.x,p.y) for p in v]]
    except Exception: return []
    return []
def collect(layout, box, out, depth=0, inh=None):
    x0,y0,x1,y1=box
    for e in layout:
        t=e.dxftype()
        if t=='INSERT' and depth<4:
            try:
                ip=e.dxf.insert
                if depth==0 and not (x0-30<ip.x<x1+30 and y0-30<ip.y<y1+30): continue
                collect(e.virtual_entities(), box, out, depth+1, e.dxf.layer)
            except Exception: pass
            continue
        lay=e.dxf.layer
        if lay=='0' and inh: lay=inh
        for s in segs_of(e):
            if any(x0<=x<=x1 and y0<=y<=y1 for x,y in s[::max(1,len(s)//4)]):
                out.setdefault(lay,[]).append(s)
def text_items(msp, box):
    x0,y0,x1,y1=box; r=[]
    for t in msp.query('MTEXT TEXT'):
        p=t.dxf.insert
        if x0<=p.x<=x1 and y0<=p.y<=y1:
            s=t.plain_text() if t.dxftype()=='MTEXT' else t.dxf.text
            h=t.dxf.char_height if t.dxftype()=='MTEXT' else t.dxf.height
            r.append((p.x,p.y,s.strip(),h,t.dxf.layer))
    return r
def render(doc, box, fname, w=30, dpi=120, texts=True, grid=None, extra=None):
    msp=doc.modelspace(); out={}
    collect(msp, box, out)
    x0,y0,x1,y1=box
    h=w*(y1-y0)/(x1-x0)
    fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([0,0,1,1])
    order=sorted(out, key=lambda l:(color(l)[1]))
    for l in order:
        c,lw=color(l)
        ax.add_collection(LineCollection(out[l], colors=c, linewidths=lw))
    if texts:
        for x,y,s,hh,l in text_items(msp, box):
            c=color(l)[0] if color(l)[0]!="#b0b0b0" else "#555555"
            ax.text(x,y,s[:60],fontsize=max(3,min(9,hh*30*w/ (x1-x0)*1.5)),color=c)
    if grid:
        import numpy as np
        for gx in np.arange(math.ceil(x0/grid)*grid,x1,grid):
            ax.axvline(gx,color='orange',lw=0.3); ax.text(gx,y0+0.2,f"{gx:.0f}",fontsize=6,color='orange')
        for gy in np.arange(math.ceil(y0/grid)*grid,y1,grid):
            ax.axhline(gy,color='orange',lw=0.3); ax.text(x0+0.2,gy,f"{gy:.0f}",fontsize=6,color='orange')
    if extra: extra(ax)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(fname,dpi=dpi); plt.close(fig)
if __name__=='__main__':
    doc=ezdxf.readfile(sys.argv[1])
    box=tuple(map(float,sys.argv[3].split(',')))
    render(doc, box, sys.argv[2], w=float(sys.argv[4]), dpi=int(sys.argv[5]), texts=sys.argv[6]=='1', grid=float(sys.argv[7]) if len(sys.argv)>7 else None)
