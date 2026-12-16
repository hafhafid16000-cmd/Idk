import sys, pickle; sys.path.insert(0,'/tmp/scripts')
import ezdxf
from myrender import collect, WALL
from floors import FRAMES_A, ANCHOR_A, LEVELS
old=pickle.load(open('/tmp/work/geo.pkl','rb'))
doc=ezdxf.readfile('/tmp/work/archi.dxf'); msp=doc.modelspace()
db={}
for k in LEVELS:
    out={}; collect(msp, FRAMES_A[k], out); ax,ay=ANCHOR_A[k]
    walls=[[(x-ax,y-ay) for x,y in s] for l,ss in out.items() if WALL(l) for s in ss]
    db[k]=dict(walls=walls, df=old[k]['df'], texts=old[k]['texts'])
    print(k,len(walls),len(old[k]['walls']))
pickle.dump(db,open('/tmp/work/geo.pkl','wb'))
pickle.dump(old,open('/tmp/work/geo_bet.pkl','wb'))
