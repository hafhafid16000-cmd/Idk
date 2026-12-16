import sys; sys.path.insert(0,'/tmp/scripts')
import ezdxf, math
from floors import FRAMES
doc=ezdxf.readfile(sys.argv[1]); msp=doc.modelspace()
L=[]
def add(a,b,lay):
    dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy)
    if 2.0<l<5 and abs(dx)>0.8 and abs(dy)>0.8: L.append((a,b,lay))
for e in msp.query('LINE'):
    add((e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y),e.dxf.layer)
for e in msp.query('INSERT'):
    try:
        for v in e.virtual_entities():
            if v.dxftype()=='LINE': add((v.dxf.start.x,v.dxf.start.y),(v.dxf.end.x,v.dxf.end.y),e.dxf.layer+"/"+e.dxf.name)
    except Exception: pass
for k,(x0,y0,x1,y1) in FRAMES.items():
    loc=[s for s in L if x0<s[0][0]<x1 and y0<s[0][1]<y1]
    res=set()
    for i,(a,b,la) in enumerate(loc):
        ma=((a[0]+b[0])/2,(a[1]+b[1])/2)
        for (c,d,lc) in loc[i+1:]:
            mc=((c[0]+d[0])/2,(c[1]+d[1])/2)
            if math.dist(ma,mc)<0.05 and abs(math.dist(a,b)-math.dist(c,d))<0.05:
                s1=(b[1]-a[1])/(b[0]-a[0]); s2=(d[1]-c[1])/(d[0]-c[0])
                if s1*s2<0:
                    w=abs(b[0]-a[0]); h=abs(b[1]-a[1])
                    res.add((round(ma[0],3),round(ma[1],3),round(w,2),round(h,2),la))
    print(k, sorted(res))
