# -*- coding: utf-8 -*-
"""Aéraulique : vitesses en gaine, pertes de charge par point de fonctionnement, sélection des ventilateurs, contrôles géométriques."""
import sys,json,math; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2')
import conception as C, smacna as S, reseaux as N
RHO=1.2; NU=1.5e-5; EPS=.5e-3       # air à 20 °C (essai à froid, cas le plus défavorable pour le moteur) ; rugosité plaques silico-calcaires (hypothèse)
Z_ARR=.33                           # coude d'équerre à aubes directrices
def Z_RAY(r): return .22 if r>=1.4 else .25 if r>=1.2 else .30
Z={"entree":1.0,"volet":.5,"grille":1.5,"transf":.10,"rejet":1.3,"prise":1.6,"te":.6}
MARGE=1.15
def lin(q,s):
    a,b=s[0]/1000,s[1]/1000; A=a*b; v=q/3600/A; D=2*A/(a+b); Re=v*D/NU; f=.11*(EPS/D+68/Re)**.25; return v,f/D*RHO*v*v/2,RHO*v*v/2
def chemin(col,z):
    """tronçons du point de fonctionnement (zone z, colonne col)"""
    k=z['fl']; bs=[b for b in z['v'] if b['c']==col]; q=sum(b['q'] for b in bs); T=[]; t=bs[0]['t']
    b=max(bs,key=lambda b:b['q']/(b['w']*b['h'])); vb=b['q']/3600/(b['w']*b['h']/1e6*C.TAU); pb=RHO*vb*vb/2
    T.append(("Bouche "+b['n'],b['q'],(b['w'],b['h']),0,Z["entree"]+(Z["volet"] if b['k']=='V' else Z["grille"]),vb,0,pb))
    br=[x for x in C.BR if x[0]==k and x[1]==col]; pr=None
    for lv,c,s,pts,qb,st in reversed(br):
        _,inf=S.gaine(pts,s[0]/1000,C.COL[col]['lv'].get(k) if col in C.COL and not (len(br)>1 and lv!=k) and (lv,c,s,pts,qb,st)==br[0] else None,None)
        qq=qb if len(br)>1 else q; v,j,pd=lin(qq,s); ze=sum(Z_RAY(c[1]) if c[0]=='R' else Z_ARR for c in inf['coudes'])+(Z["transf"] if pr else 0); T.append((f"Branche {k}",qq,s,inf['L'],ze,v,j,pd)); pr=s
    if col=='L': T.append(("Prise d'air",q,(750,450),0,Z["prise"],*lin(q,(750,450)))); return T
    i=C.LV.index(k); lev=C.LV[i:]; h=0
    for a,bb in zip(lev,lev[1:]):
        s=C.sec(col,a); L=C.Z[bb]-C.Z[a]-(1.9 if a==k else 0); dv=[d for d in C.DEV if d[0]==a and d[1]==col]; ze=0
        for d in dv: L+=sum(math.dist(p,p2) for p,p2 in zip(d[2],d[2][1:])); ze+=2*Z_ARR+Z_ARR*(len(d[2])-2)
        if a==k: ze+=Z["te"]
        if bb!='TT' and C.sec(col,bb)!=s: ze+=Z["transf"]
        T.append((f"Colonne {a}-{bb}",q,s,L,ze,*lin(q,s)))
    for lv,c,s,pts,qb,st in C.BR:
        if lv=='TT' and c==col: _,inf=S.gaine(pts,s[0]/1000,C.COL[col]['lv']['TT'],None); T.append(("Terrasse",q,s,inf['L'],Z_ARR+sum(Z_RAY(x[1]) if x[0]=='R' else Z_ARR for x in inf['coudes'])+.15,*lin(q,s))); ss=s
    T.append(("Rejet" if t=='EXT' else "Prise d'air",q,ss,0,Z["rejet" if t=='EXT' else "prise"],*lin(q,ss)))
    return T
def dp(T): return sum(t[3]*t[6]+t[4]*t[7] for t in T)
def points(col):
    if col=='H':
        z=dict(n='ESCALIER 3',fl='SS',v=[C.STAIR_H]); T=chemin('H',z); return [(z['n'],7200,dp(T)*MARGE,T)]
    o=[]
    for z in C.ZN:
        if any(b['c']==col for b in z['v']): T=chemin(col,z); o.append((z['n'],sum(b['q'] for b in z['v'] if b['c']==col),dp(T)*MARGE,T))
    return o
def ventil():
    F={}
    for c in sorted(C.FAN):
        P=points(c); q=max(p[1] for p in P); m=max(p[2] for p in P); pn=int(math.ceil(m/50)*50); vm=max(t[5] for p in P for t in p[3] if t[3]>0)
        pw=max(p[1]/3600*p[2]/.55 for p in P)/1000; pm=next(x for x in (.75,1.1,1.5,2.2,3,4,5.5,7.5,9,11,15) if x>=pw*1.15)
        F[c]=dict(t=C.COL[c]['t'] if c in C.COL else 'AMN',q=q,p=pn,calc=m,vmax=vm,kw=pm,pts=[(p[0],p[1],round(p[2])) for p in P],s=C.sec(c,'TT') if c in C.COL else (750,450))
    return F
def controles():
    from shapely.geometry import LineString,Polygon,box
    err=[]
    for k in C.LV:      # aucun croisement entre réseaux d'un même niveau
        G=[]
        for g in N.niveau(k):
            if g['genre'] in('GAINE','DEVOIEMENT'): G.append((g['col'],g['genre'],LineString(g['info']['pts']).buffer(g['W']/2,cap_style=2)))
            if g['genre']=='COLONNE': R=g['R']; G.append((g['col'],'COL',box(R['x']-R['w']/2,R['y']-R['h']/2,R['x']+R['w']/2,R['y']+R['h']/2)))
            if g['genre']=='DEVOIEMENT': R=C.COL[g['col']]['lv'][C.LV[C.LV.index(k)+1]]; x,y=g['pts'][-1]; G.append((g['col'],'ARR',box(x-R['w']/2,y-R['h']/2,x+R['w']/2,y+R['h']/2)))
        if k=='TT': G+=[(c,'VENT',box(x-.65,y-.65,x+.65,y+.65)) for c,(x,y) in C.FAN.items() if c!='L']
        for i,a in enumerate(G):
            for b in G[i+1:]:
                if a[0]!=b[0] and a[2].intersection(b[2]).area>1e-3: err.append(f"{k}: {a[0]}/{a[1]} x {b[0]}/{b[1]} ({a[2].intersection(b[2]).area:.2f} m2)")
    P=[]
    for z in C.ZN:
        E={b['c'] for b in z['v'] if b['t']=='EXT'}; A={b['c'] for b in z['v'] if b['t']=='AMN' and b['c'] not in '-L'}
        for e in E:
            for a in A: P.append((math.dist(C.FAN[e],C.FAN[a]),e,a,z['n']))
    for c in 'ADFGIJNP': P.append((math.dist(C.FAN[c],C.FAN['H']),c,'H','ESC. 3'))
    P.sort()
    # deux zones d'un même niveau ne partagent aucun réseau
    for k in C.LV:
        U={}
        for z in C.ZN:
            if z['fl']==k:
                for c in {b['c'] for b in z['v']}-{'-'}:
                    if c in U: err.append(f"{k}: réseau {c} commun {U[c]} / {z['n']}")
                    U[c]=z['n']
    # écart en plan d'un niveau à l'autre non couvert par un dévoiement
    for c,K in C.COL.items():
        L=[l for l in C.LV if l in K['lv']]
        for a,b in zip(L,L[1:]):
            d=math.dist((K['lv'][a]['x'],K['lv'][a]['y']),(K['lv'][b]['x'],K['lv'][b]['y'])); 
            if d>.25 and not any(x[0]==a and x[1]==c for x in C.DEV): err.append(f"{c}: écart {d:.2f} m entre {a} et {b} sans dévoiement")
    return err,P
if __name__=="__main__":
    F=ventil()
    for c,f in F.items(): print(c,f['t'],f['q'],f"{f['s'][0]}x{f['s'][1]} Vmax {f['vmax']:.2f} m/s  calcul {f['calc']:.0f} Pa -> {f['p']} Pa  {f['kw']} kW",f['pts'])
    e,P=controles(); print('\n'.join(e) or 'aucun croisement'); print([ (round(p[0],1),)+p[1:] for p in P[:10]])
    json.dump(F,open('/tmp/work/ventil.json','w'))
