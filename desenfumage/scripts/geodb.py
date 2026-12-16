import sys, pickle; sys.path.insert(0,'/tmp/scripts')
import ezdxf
from myrender import collect, WALL
from floors import FRAMES, ANCHOR, LEVELS
doc=ezdxf.readfile(sys.argv[1]); msp=doc.modelspace()
db={}
for k in LEVELS:
    out={}; collect(msp, FRAMES[k], out)
    ax,ay=ANCHOR[k]
    walls=[]; df=[]
    for l,ss in out.items():
        loc=[[(x-ax,y-ay) for x,y in s] for s in ss]
        if WALL(l): walls+=loc
        elif l.upper().startswith(('A-SDF','A-EDF','COUPER')): df+=loc
    res=[]; texts=[]
    for t in msp.query('MTEXT TEXT'):
        p=t.dxf.insert; x0,y0,x1,y1=FRAMES[k]
        if x0<=p.x<=x1 and y0<=p.y<=y1:
            s=t.plain_text() if t.dxftype()=='MTEXT' else t.dxf.text
            texts.append((p.x-ax,p.y-ay,s.strip().replace('\n',' '),t.dxf.layer))
    db[k]=dict(walls=walls,df=df,texts=texts)
    print(k,len(walls),len(df),len(texts))
pickle.dump(db,open(sys.argv[2],'wb'))
