import sys; sys.path.insert(0,'/tmp/scripts')
from shaftcheck import check_all, set_region
from floors import LEVELS
import numpy as np
lv=sys.argv[1].split(','); x0,x1,y0,y1=map(float,sys.argv[2].split(',')); w,h=map(float,sys.argv[3].split(','))
set_region((x0-2,y0-2,x1+2,y1+2))
res=[]
for cx in np.arange(x0,x1,0.1):
    for cy in np.arange(y0,y1,0.1):
        r=check_all(lv,cx,cy,w,h)
        if all(isinstance(v,int) and (v>=1 or k=='TOIT') for k,v in r.items()):
            score=sum(min(v,2) for v in r.values())
            res.append((score,round(cx,2),round(cy,2),r))
res.sort(key=lambda t:-t[0])
for t in res[:15]: print(t)
print(len(res))
