# -*- coding: utf-8 -*-
"""Relevé des portes battantes donnant sur chaque zone + local desservi (textes archi) + usage (public / non public)."""
import sys,json,pickle,math,re; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2'); sys.path.insert(0,'/tmp/scripts')
import conception as C
from myrender import WALL
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from multiprocessing import Pool
PUB=('CHAMBRE','WC','CONSULT','SOINS','EXAMEN','ATTENTE','SALLE','RADIO','SCANNER','ECHO','MAMMO','PRELEV','ACCUEIL','SANIT','BUREAU MED','RECEPTION','URGENCE','OBSERV','SDB','NEONAT','DECHOC','PANSEM','IRM','VEST')
NON=('TECHNIQUE','LOCAL','STOCK','DEPOT','PHARM','BUREAU','ARCHIVE','LINGE','CUISINE','OFFICE','REPOS','GARDE','DECONT','ADMIN','LABO','BLOC','STERIL','SOUS','TGBT','GAINE','ECONOMAT','DIRECT','COMPTA','PREPAR','REUNION','PERSONNEL','ARSENAL','VIDOIR','INTERPRET','SAS')
def arcs(ss):
    """arcs de cercle de rayon 0,55-1,45 m, ouverture 60-100 degrés, à partir des polylignes aplaties"""
    o=[]
    for s in ss:
        if len(s)<5: continue
        a,b,c=s[0],s[len(s)//2],s[-1]; d=2*(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])+c[0]*(a[1]-b[1]))
        if abs(d)<1e-6: continue
        ux=((a[0]**2+a[1]**2)*(b[1]-c[1])+(b[0]**2+b[1]**2)*(c[1]-a[1])+(c[0]**2+c[1]**2)*(a[1]-b[1]))/d; uy=((a[0]**2+a[1]**2)*(c[0]-b[0])+(b[0]**2+b[1]**2)*(a[0]-c[0])+(c[0]**2+c[1]**2)*(b[0]-a[0]))/d
        r=math.dist((ux,uy),a); th=2*math.degrees(math.asin(min(1,math.dist(a,c)/2/r)))
        if .5<r<1.5 and 55<th<100 and max(abs(math.dist((ux,uy),p)-r) for p in s)<.03: o.append(((ux,uy),a,c,r))
    return o
def go(k):
    db=pickle.load(open('/tmp/work/archi_loc.pkl','rb'))[k]; W=[LineString(s) for l,ss in db['l'].items() if WALL(l) for s in ss if len(s)>1]; T=STRtree(W)
    txt=[(x,y,s.replace('\n',' ').strip()) for x,y,s,h,l in db['t'] if len(re.sub(r'[^A-Za-zÀ-ÿ]','',s))>1 and not re.match(r'^\s*(S\s*=|H\s*=|VUE)',s)]
    A=[]
    for l,ss in db['l'].items(): A+=arcs(ss)
    seen=[]; res={}
    for z in C.ZN:
        if z['fl']!=k or z.get('nat'): continue
        P=Polygon(z['poly']); out=[]
        for h,a,c,r in A:
            best=None
            for e in (a,c):     # extrémité fermée = la plus proche d'un mur
                q=Point(e); d=min((W[i].distance(q) for i in T.query(q.buffer(.5))),default=9); best=min(best,(d,e)) if best else (d,e)
            e=best[1]; m=((h[0]+e[0])/2,(h[1]+e[1])/2)
            if P.distance(Point(m))>.55 or any(math.dist(m,q['m'])<.35 for q in out): continue
            u=((e[0]-h[0])/r,(e[1]-h[1])/r); n=(-u[1],u[0]); s1=Point(m[0]+n[0]*.7,m[1]+n[1]*.7)
            if P.contains(s1) and P.contains(Point(m[0]-n[0]*.7,m[1]-n[1]*.7)): lab=['(porte dans la circulation)']; 
            else:
                if P.distance(s1)<P.distance(Point(m[0]-n[0]*.7,m[1]-n[1]*.7)): n=(-n[0],-n[1])
                p=(m[0]+n[0]*.7,m[1]+n[1]*.7); c2=[]
                for x,y,s in txt:
                    d=math.dist(p,(x,y))
                    if d<6:
                        L=LineString([p,(x+.3,y-.1)]); nb=sum(1 for i in T.query(L) if W[i].intersects(L)); c2.append((nb*2+d,s))
                c2.sort(); lab=[s for _,s in c2[:2]]
            out.append(dict(m=(round(m[0],2),round(m[1],2)),r=round(r,2),loc=lab))
        res[z['n']]=out
    return res
if __name__=='__main__':
    R={}
    with Pool(4) as p:
        for r in p.map(go,C.LV[:-1]): R.update(r)
    json.dump(R,open('/tmp/work/portes.json','w'),ensure_ascii=False)
    MAN={('ZF-ES-01',-6.74):('Vestiaire du personnel',0),('ZF-ES-01',-9.41):('Sas technique',0),('ZF-ES-01',-8.18):('Local technique',0),('ZF-RDC-02',2.17):('WC H',1)}
    U={}
    for n,L in R.items():
        U[n]={}
        for q in L:
            s=q['loc'][0] if q['loc'] else 'Local'; pub=0 if any(w in s.upper() for w in NON) and not any(w in s.upper() for w in PUB) else 1
            U[n][f"{q['m'][0]},{q['m'][1]}"]=MAN.get((n,q['m'][0]),(s.capitalize(),pub))
    json.dump(U,open('/tmp/work/usages.json','w'),ensure_ascii=False)
    # distance de parcours aux bouches : grille 0,1 m
    import numpy as np
    for z in C.ZN:
        L=R.get(z['n'],[]); print(z['n'],len(L)); 
        for q in L:
            d=min((math.dist(q['m'],(b['x'],b['y'])),b['n']) for b in z['v'])
            if d[0]>4.2: print('   ',q['m'],round(d[0],1),d[1],q['loc'])
