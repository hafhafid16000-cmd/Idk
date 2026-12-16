import ezdxf, collections
def T(f):
    m=ezdxf.readfile(f).modelspace(); r=collections.defaultdict(list)
    for t in m.query('MTEXT TEXT'):
        s=(t.plain_text() if t.dxftype()=='MTEXT' else t.dxf.text).strip()
        if len(s)>3: r[s].append((t.dxf.insert.x,t.dxf.insert.y))
    return r
a=T('/tmp/work/clean.dxf'); b=T('/tmp/work/archi.dxf')
d=collections.Counter(); ex=collections.defaultdict(list)
for s in a:
    if s in b and len(a[s])==1 and len(b[s])==1:
        (x1,y1),(x2,y2)=a[s][0],b[s][0]
        k=(round(x2-x1,2),round(y2-y1,2)); d[k]+=1; ex[k].append((s[:25],round(x1)))
for k,n in d.most_common(8): print(k,n,ex[k][:4])
