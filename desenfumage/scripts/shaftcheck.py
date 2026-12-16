import pickle, math, sys
from floors import LEVELS
DB=pickle.load(open('/tmp/work/geo.pkl','rb'))
def segs(polys):
    for p in polys:
        for a,b in zip(p[:-1],p[1:]): yield a,b
def seg_rect_inter(a,b,r):
    # Liang-Barsky clip
    x0,y0,x1,y1=r; dx=b[0]-a[0]; dy=b[1]-a[1]; t0,t1=0,1
    for p,q in ((-dx,a[0]-x0),(dx,x1-a[0]),(-dy,a[1]-y0),(dy,y1-a[1])):
        if p==0:
            if q<0: return False
        else:
            t=q/p
            if p<0: t0=max(t0,t)
            else: t1=min(t1,t)
            if t0>t1: return False
    return True
CACHE={}
def wall_segs(k):
    if k not in CACHE:
        W=list(segs(DB[k]['walls']))
        D=[]
        for p in DB[k]['df']:
            xs=[q[0] for q in p]; ys=[q[1] for q in p]
            if math.hypot(max(xs)-min(xs),max(ys)-min(ys))<6: D+=list(zip(p[:-1],p[1:]))
        CACHE[k]=(W,D)
    return CACHE[k]
REGION=None
def _clip(S,reg):
    x0,y0,x1,y1=reg
    return [(a,b) for a,b in S if not (max(a[0],b[0])<x0 or min(a[0],b[0])>x1 or max(a[1],b[1])<y0 or min(a[1],b[1])>y1)]
SUB={}
def set_region(reg):
    global REGION; REGION=reg; SUB.clear()
def check(k,cx,cy,w,h,tol=0.12):
    if REGION is not None:
        if k not in SUB:
            W0,D0=wall_segs(k); SUB[k]=(_clip(W0,REGION),_clip(D0,REGION))
        W,D=SUB[k]
    else:
        W,D=wall_segs(k)
    r=(cx-w/2+0.02,cy-h/2+0.02,cx+w/2-0.02,cy+h/2-0.02)
    if any(seg_rect_inter(a,b,r) for a,b in W): return 'WALL'
    rr=(cx-w/2-0.15,cy-h/2-0.15,cx+w/2+0.15,cy+h/2+0.15)
    if any(seg_rect_inter(a,b,rr) for a,b in D): return 'DF'
    sides=0
    for side in [(cx-w/2-tol,cy-h/2+0.05,cx-w/2,cy+h/2-0.05),(cx+w/2,cy-h/2+0.05,cx+w/2+tol,cy+h/2-0.05),
                 (cx-w/2+0.05,cy-h/2-tol,cx+w/2-0.05,cy-h/2),(cx-w/2+0.05,cy+h/2,cx+w/2-0.05,cy+h/2+tol)]:
        if any(seg_rect_inter(a,b,side) for a,b in W): sides+=1
    return sides
def check_all(levels,cx,cy,w,h):
    return {k:check(k,cx,cy,w,h) for k in levels}
