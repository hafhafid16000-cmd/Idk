import sys,pickle; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2'); sys.path.insert(0,'/tmp/scripts')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from multiprocessing import Pool
from myrender import WALL
import conception as C, smacna as S, reseaux as N
COL={('EXT','BET'):'#d00000',('AMN','BET'):'#0040ff',('EXT','X'):'#00a040',('AMN','X'):'#c000c0'}
def go(k):
    db=pickle.load(open('/tmp/work/archi_loc.pkl','rb'))['TOIT' if k=='TT' else k]
    fig=plt.figure(figsize=(21,16)); a=fig.add_axes([.02,.02,.97,.97])
    for l,ss in db['l'].items(): a.add_collection(LineCollection(ss,colors='k' if WALL(l) else '#bbb',linewidths=1.1 if WALL(l) else .35))
    for z in C.ZN:
        if z['fl']==k: a.add_patch(plt.Polygon(z['poly'],fc='#ffe08a',alpha=.35))
    for lv,p,t in C.CLOI:
        if lv==k: a.plot(*zip(*p),color='#ff7f00',lw=5)
    for g in N.niveau(k):
        c=COL[(g['t'],'BET' if g['st']=='BET' else 'X')]
        for role,p in S.en_segments(g['prims']): a.plot(*zip(*p),color=c,lw=.5 if role in('AXE','JOINT','AUBE') else 1.3,ls='-.' if role=='AXE' else '-')
        if g['genre']=='BOUCHE': a.text(g['b']['x'],g['b']['y'],g['b']['n'],fontsize=9)
        if g['genre']=='COLONNE': a.text(g['R']['x'],g['R']['y'],g['col'],fontsize=13,weight='bold')
    a.set_xlim(-18,18); a.set_ylim(-6,20); a.set_aspect('equal'); a.set_xticks(range(-18,19)); a.set_yticks(range(-6,21)); a.grid(alpha=.25)
    fig.savefig(f'/tmp/sim/a_{k}.png',dpi=70); plt.close()
if __name__=='__main__':
    with Pool(4) as p: p.map(go,sys.argv[1:] or C.LV)
