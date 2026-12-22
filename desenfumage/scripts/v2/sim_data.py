# -*- coding: utf-8 -*-
"""Données de la simulation générées depuis conception.py (repère de la simulation = local + décalage par niveau)"""
import sys,json,math; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2')
import conception as C, smacna as S, reseaux as N
FIT=json.load(open('/tmp/sim/fit.json')); src=open('/tmp/sim/src/orig.html',encoding='utf8').read().split('\n')
i=[k for k,l in enumerate(src) if l.startswith('const PLANS')][0]; P0=json.loads(src[i][len('const PLANS='):].strip().rstrip(';'))
DOORS=json.load(open('/tmp/work/portes.json')); USE=json.load(open('/tmp/work/usages.json')) if __import__('os').path.exists('/tmp/work/usages.json') else {}
FIN=('AXE','JOINT','AUBE')
def path(p,t): return 'M'+'L'.join(f'{x+t[0]:.2f} {y+t[1]:.2f}' for x,y in p)
def build(pres=None):
    P={}
    for k in C.LV:
        o=P0[k]; t=FIT[k]; q=dict(w=o['w'],W=o['W'],d=o['d'],gE=[],gA=[],gx=[],z=[],zt=[],zn=[],v=[],g=[],r=[],fl=[],vb=o['vb'])
        q['vb']=[round(-17+t[0],2),round(-5.4+t[1],2),34,25]
        for g in N.niveau(k):
            if g['genre']=='BOUCHE' and g['b']['k']=='V' : pass
            for role,p in S.en_segments(g['prims']):
                if g['genre']=='BOUCHE' and role=='FLUX': continue
                (q['gx'] if role in FIN else q['gE'] if g['t']=='EXT' else q['gA']).append(path(p,t))
            if g['genre'] in('GAINE','DEVOIEMENT'):        # axe orienté dans le sens de l'écoulement (animation)
                pts=[(round(x+t[0],2),round(y+t[1],2)) for x,y in g['info']['pts']]; 
                rev=(g['t']=='EXT')==(k!='TT' and g['genre']=='GAINE')
                q['fl'].append(dict(c=g['col'],t=g['t'],g=g['genre'][0],p=pts[::-1] if rev else pts))
        for c,K in C.COL.items():
            if k in K['lv']: R=K['lv'][k]; q['r'].append(dict(c=c,x=round(R['x']+t[0],2),y=round(R['y']+t[1],2),w=R['w'],h=R['h']))
        for z in C.ZN:
            if z['fl']!=k: continue
            poly=[[round(x+t[0],2),round(y+t[1],2)] for x,y in z['poly']]; q['z'].append(dict(p=poly))
            for b in z['v']:
                hb,ht=cotes(b); e=dict(n=b['n'],c=b['c'],t=b['t'],q=b['q'],v=f"{b['q']/3600/(b['w']*b['h']/1e6):.2f}".replace('.',','),x=round(b['x']+t[0],2),y=round(b['y']+t[1],2),w=b['w'],h=b['h'],hb=hb,ht=ht,st=b['st'],fa=b['face'])
                if b['k']!='V': e['grille']=1
                if b['k']=='AN': e['nat']=1
                if b['n']=='GR-ES-G': e['r']=1.1; e['vert']=1
                if b['n']=='GR-ES-L': e['vert']=1; e['r']=.6
                if b['n']=='AN-SS': e['vert']=1; e['r']=1.2
                (q['v'] if b['k']=='V' else q['g']).append(e)
            q['zn'].append(dict(n=z['n'],d=z['d'],p=poly,ve=[b['n'] for b in z['v'] if b['t']=='EXT'],va=[b['n'] for b in z['v'] if b['t']=='AMN'],nat=z.get('nat',0)))
        if k=='SS': b=C.STAIR_H; q['v'].append(dict(n=b['n'],c='H',t='AMN',q=b['q'],v=f"{b['q']/3600/.64:.2f}".replace('.',','),x=round(b['x']+t[0],2),y=round(b['y']+t[1],2),w=800,h=800,hb=.15,ht=.95,st='MOD',fa='N'))
        if k=='TT': q['f']=[dict(c=c,x=round(x+t[0],2),y=round(y+t[1],2)) for c,(x,y) in C.FAN.items() if c!='L']
        P[k]=q
    D={}
    for z in C.ZN:
        t=FIT[z['fl']]; D[z['n']]=[[round(q['m'][0]+t[0],2),round(q['m'][1]+t[1],2),q['r'],*USE.get(z['n'],{}).get(str(q['m'][0])+','+str(q['m'][1]),['', 1])] for q in DOORS.get(z['n'],[])]
    return P,D
def cotes(b):
    """bas / haut de la bouche au-dessus du sol fini (m)"""
    if b['t']=='AMN': return (.10,round(.10+b['h']/1000,2)) if b['k']!='AN' or b['n']!='AN-SS' else (.10,.85)
    if b['face']=='D' and b['k']=='V': return 2.10,2.20      # volet de plafond en sous-face de gaine
    if b['k']=='G': return 2.10,2.20
    return (2.10,2.50) if b['h']==400 else (1.90,2.50)
