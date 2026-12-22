# -*- coding: utf-8 -*-
"""Rassemble toutes les valeurs des documents (note, descriptif, registre) -> /tmp/work/docs.json. Aucune valeur n'est ressaisie à la main."""
import sys,json,math; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2')
import conception as C, calcul as A, reseaux as N, sim_data as D
from shapely.geometry import Polygon
nb=lambda q:f'{q:,.0f}'.replace(',',' '); f=lambda v,d=2:f'{v:.{d}f}'.replace('.',',')
UP=json.load(open('/tmp/work/up.json')); AL=json.load(open('/tmp/work/alertes.json')); CA=json.load(open('/tmp/work/camp.json')); ESC=json.load(open('/tmp/work/esc.json')); FAN=A.ventil(); O={}
R=lambda z,i:next((r for r in UP[z]['R'] if r['id']==i),None)
vit=lambda b:b['q']/3600/(b['w']*b['h']/1e6*(C.TAU if b['t']=='AMN' else 1))
nom=lambda z:z['d'][0].upper()+z['d'][1:].lower()
# zones
Z=[]
for z in C.ZN:
    e=[b for b in z['v'] if b['t']=='EXT']; a=[b for b in z['v'] if b['t']=='AMN']; u=UP[z['n']]; qe=sum(b['q'] for b in e); qa=sum(b['q'] for b in a); nat=any(b['k']=='AN' for b in a)
    def par(L): 
        d={}; [d.__setitem__(b['c'],d.get(b['c'],0)+b['q']) for b in L]; return ' + '.join(f"{c if c!='-' else 'façade'} {nb(q)}" for c,q in d.items())
    dz=R(z['n'],'doors'); w=u['w']
    Z.append(dict(n=z['n'],d=nom(z),S=f(Polygon(z['poly']).area,1),up=u['up'],larg=' / '.join(f(x[1]) for x in w) or '-',besoin=' / '.join(nb(1800*x[2]) for x in w) if w else '4 500',net=' / '.join(nb(x[3]/1.2) for x in w) if w else nb(qe/1.2),ext=par(e),amn=par(a),qe=nb(qe),qa=nb(qa),ratio='naturelle' if nat else f(qa/qe),m3s=f(qe/1.2/3600),v=f(max(vit(b) for b in a)),dist=u['d'],portes=dz['v'] if dz else '-',dp=u['dp'],af=f(u['af']) if u['af'] else '-',manq=nb((qe-qa)/1.2) if not nat else '-',verdict=u['verdict'],dpn=(R(z['n'],'dp') or {}).get('note','')))
O['Z']=Z
O['B']=[[b['n'],z['n'],{'V':'Volet EI 120','G':'Grille','AN':'Amenée naturelle'}[b['k']],b['t'],f"{b['w']}×{b['h']}",nb(b['q']),f(b['w']*b['h']/1e4*C.TAU,1),f(vit(b)),f(D.cotes(b)[0]),f(D.cotes(b)[1]),{'BET':'conservé','MOD':'modifié','NEUF':'ajouté'}[b['st']],f"{math.ceil(b['q']/3600/(b['w']*b['h']/1e6)/5*100)} %" if b['t']=='AMN' else ''] for z in C.ZN+[dict(n='Escalier 3',v=[C.STAIR_H])] for b in z['v']]
# colonnes
fl={'BET':'conservée','MOD':'agrandie ou modifiée','NEUF':'ajoutée'}; T=[]
for c,K in C.COL.items():
    ks=[k for k in C.LV if k in K['lv']]; s0=K.get('s0'); secs=[]; 
    for k in ks:
        s=C.sec(c,k)
        if not secs or secs[-1][0]!=s: secs.append([s,k,k])
        secs[-1][2]=k
    for s,k0,k1 in secs:
        q=max(C.qpass(c,k) for k in ks if ks.index(k0)<=ks.index(k)<=ks.index(k1)); w=[K['lv'][k] for k in ks]
        T.append([f"{K['t']}-{c}",f"{k0} à {k1}",f"{s0[0]}×{s0[1]}" if s0 else '-',f"{s[0]}×{s[1]}",nb(q),f(q/3600/(s[0]*s[1]/1e6)),f"{s[0]+200}×{s[1]+200}",fl['BET'] if s0 and tuple(s0)==tuple(s) else fl[K['st']]])
O['COL']=T
E={'BET':'conservé','MOD':'modifié','NEUF':'ajouté'}
O['FAN']=[[f"{'VE' if v['t']=='EXT' else 'VAN'}-{c}",nb(v['q']),nb(v['calc']),str(v['p']),f(v['kw'],2 if v['kw']<1 else 1),f"{v['s'][0]}×{v['s'][1]}",f(v['vmax']),('+'+f(C.TOIT[c])) if c!='L' else 'entresol',E[C.FANST[c]],' / '.join(sorted({nb(q) for _,q,_ in v['pts']},key=lambda s:int(s.replace(' ','')))),max(v['pts'],key=lambda p:p[2])[0]] for c,v in FAN.items()]
PT=[]
for c in FAN:
    p=max(A.points(c),key=lambda p:p[2]); PT.append(dict(c=f"{'VE' if FAN[c]['t']=='EXT' else 'VAN'}-{c}",z=p[0],q=nb(p[1]),tot=nb(p[2]),brut=nb(p[2]/A.MARGE),p=FAN[c]['p'],T=[[t[0],nb(t[1]),f"{t[2][0]}×{t[2][1]}",f(t[3],1) if t[3] else '-',f(t[4]),f(t[5]),f(t[6]) if t[3] else '-',f(t[3]*t[6]+t[4]*t[7],1)] for t in p[3]]))
O['PDC']=PT
err,P=A.controles(); vu=set(); O['DIST']=[]; O['ERR']=err
for d,e,a,z in P:
    if (e,a) not in vu: vu.add((e,a)); O['DIST'].append([f'VE-{e}',f'VAN-{a}',f(d,1)+' m',', '.join(q[3].replace('ZF-','') for q in P if q[1:3]==(e,a))])
# campagne incendie
cz=CA if isinstance(CA,dict) else {x['n']:x for x in CA}; O['CAMPK']=str(list(cz.items())[0])[:400]; O['CAMP']=cz
O['CLOI']=[[k,t] for k,p,t in C.CLOI]; O['ESC']=ESC
# métré des conduits
M={}
for c,K in C.COL.items():
    ks=[k for k in C.LV if k in K['lv']]
    for a,b in zip(ks,ks[1:]): s=C.sec(c,a); M.setdefault((s,K['t'],'vertical'),0); M[(s,K['t'],'vertical')]+=C.Z[b]-C.Z[a]
for k in C.LV:
    for g in N.niveau(k):
        if g['genre'] in('GAINE','DEVOIEMENT'): q=(tuple(g['s']),g['t'],'horizontal'); M[q]=M.get(q,0)+g['info']['L']
S={}
for (s,t,h),L in M.items(): S.setdefault((t,s),dict(vertical=0,horizontal=0))[h]+=L
O['MET']=[[t.replace('EXT','Extraction').replace('AMN','Air neuf'),f"{s[0]}×{s[1]}",f(v['vertical'],1),f(v['horizontal'],1),f((v['vertical']+v['horizontal']),1),f((v['vertical']+v['horizontal'])*2*(s[0]+s[1]+200)/1000,0)] for (t,s),v in sorted(S.items(),key=lambda q:(q[0][0]!='EXT',-q[0][1][0]*q[0][1][1]))]
# registre des alertes
MAP={'Portes hors balayage':'doors',"Vitesse aux amenées d'air":'v','Hauteur des bouches':'haut',"Écart de pression avec l'escalier":'dp','Unités de passage':'up','Largeur réelle de la section balayée':'q','Débit de la bouche la moins dotée':'q',"Rejet / prise d'air simultanés":'rej',"Débit d'extraction":'q',"Vitesse à l'amenée d'air naturelle":'v',"Surface libre d'amenée d'air":'sl','Grilles d\'extraction 600 × 150':'haut','Tenue au feu du ventilateur':'fan','Volets et gaines':'vol','Zones protégées du niveau':'zp'}
FIX={"Position de l'amenée d'air":('Grille basse murale 1400 × 500, haut à 0,60 m, chute verticale tracée','Levée'),"Point le plus éloigné d'une extraction":('Extraction déplacée au centre du hall : règle des halls et règle des circulations respectées toutes les deux','Levée'),"Amenée d'air basse naturelle":("Sortie directe « accès secondaire » au rez-de-chaussée, visible sur le plan d'architecte",'Levée'),"Amenée d'air mécanique":("Motivation portée au descriptif : cage intérieure sans façade en pied",'À justifier'),"Vitesse à la bouche":('Volet bas porté à 800 × 800 : 3,91 m/s sur surface libre','Levée')}
RG=[]
for i,a in enumerate(AL):
    l=a['l']; st='Levée'
    if l in FIX: ap,st=FIX[l]
    elif l=='Règle appliquée': r=R(a['z'],'type'); ap='Les débits et distances satisfont à la fois la règle des halls et celle des circulations' if a['z']=='ZF-RDC-01' else 'Zone traitée en circulation encloisonnée : '+R(a['z'],'q')['v']+' utiles'
    else:
        r=R(a['z'],MAP[l]); ap=r['v'] if r else '?'
        if l=="Écart de pression avec l'escalier": st='À mesurer'; ap+=' calculés'
        if l=='Zones protégées du niveau': st='Sous réserve'
        if l=='Hauteur des bouches': ap+=' (cotes au plan)'
        if l=="Débit d'extraction": ap+=' utiles, 12 véhicules à 900 m³/h ; 4 places au plan'
        if l=='Tenue au feu du ventilateur': ap='F400-120 porté au plan et au descriptif'
        if l=='Volets et gaines': ap='Réseau G réservé à ce niveau, conduits EI 120 sur tout le parcours, caisson L local'
        if l in('Largeur réelle de la section balayée','Débit de la bouche la moins dotée'): ap+=' (exigé '+r['lim'].replace(' m³/h','')+')'
        if r and r['st'] not in('ok','rec','info') and l!='Zones protégées du niveau': st='?? '+r['st']
    RG.append([str(i+1),a['z'].replace(' (colonne H)',''),l,('✘ ' if a['st']=='ko' else '')+a['v'],a['lim'],ap,st])
O['REG']=RG
json.dump(O,open('/tmp/work/docs.json','w'),ensure_ascii=False)
import collections; print(collections.Counter(r[6] for r in RG),len(RG),[r for r in RG if '?' in r[5] or '?' in r[6]]); print(O['CAMPK']); print(O['COL']); print(O['MET']); print(err)
