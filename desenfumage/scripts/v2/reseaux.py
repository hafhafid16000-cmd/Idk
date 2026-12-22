# -*- coding: utf-8 -*-
"""Assemble toutes les primitives de réseau d'un niveau à partir de conception.py"""
import conception as C, smacna as S
def statut_sect(c): return C.COL[c]['st']
def niveau(k):
    """liste de dict(prims, t, st, col, genre, info, lab)"""
    out=[]
    for c,K in C.COL.items():
        if k in K['lv']: out.append(dict(genre='COLONNE',col=c,t=K['t'],st=K['st'],prims=S.section(K['lv'][k],K['t']),R=K['lv'][k]))
    for lv,c,pts in C.DEV:
        if lv!=k: continue
        K=C.COL[c]; nx=C.LV[C.LV.index(k)+1]; sx=C.sec(c,k); W=sx[0]/1000
        import math
        if math.dist(pts[0],pts[-1])<1.35 and len(pts)==2:      # dévoiement court : traits de raccordement entre les deux sections
            a,b=dict(K['lv'][k]),dict(K['lv'][nx]); a.update(x=pts[0][0],y=pts[0][1]); b.update(x=pts[-1][0],y=pts[-1][1]); W=min(W,.8 if abs(pts[0][0]-pts[1][0])<abs(pts[0][1]-pts[1][1]) else a['h']-.1)
            pr,inf=S.gaine(pts,W,None,None,fin='',flux=(1 if K['t']=='EXT' else -1))
        else: pr,inf=S.gaine(pts,W,K['lv'][k],None,fin='',flux=(1 if K['t']=='EXT' else -1))
        e=dict(K['lv'][nx]); e.update(x=pts[-1][0],y=pts[-1][1]); pr+=S.section(e,K['t'])
        out.append(dict(genre='DEVOIEMENT',col=c,t=K['t'],st=K['st'] if K['st']!='MOD' or 's0' not in K else 'MOD',prims=pr,info=inf,s=sx,q=C.qpass(c,k),W=W,pts=pts))
    prev={}
    for lv,c,s,pts,q,st in C.BR:
        if lv!=k: continue
        t=C.COL[c]['t'] if c in C.COL else 'AMN'; W=s[0]/1000; R=C.COL[c]['lv'].get(k) if c in C.COL else None
        wp=prev.get((c,tuple(pts[0]))); st0=None if wp else R
        fl=(1 if t=='AMN' else -1)*(-1 if k=='TT' else 1)
        pr,inf=S.gaine(pts,W,st0,None,w_prev=wp,fin='' if k=='TT' else 'ferme',flux=fl)
        prev[(c,tuple(pts[-1]))]=W
        if k=='TT': pr+=S.ventilateur(*C.FAN[c],t,pts[-1],W)
        out.append(dict(genre='GAINE',col=c,t=t,st=st,prims=pr,info=inf,s=s,q=q,W=W,pts=pts))
    if k=='ES': out.append(dict(genre='VENT',col='L',t='AMN',st='MOD',prims=S.ventilateur(*C.FAN['L'],'AMN',(12.50,7.10),.75,1.2)))
    for z in C.ZN:
        if z['fl']==k:
            for b in z['v']: out.append(dict(genre='BOUCHE',col=b['c'],t=b['t'],st=b['st'],prims=S.bouche(b),b=b,z=z))
    if k=='SS': out.append(dict(genre='BOUCHE',col='H',t='AMN',st='MOD',prims=S.bouche(C.STAIR_H),b=C.STAIR_H,z=None))
    return out
