# -*- coding: utf-8 -*-
"""Compare section et débit de chaque bouche dans : DWG relu (DXF LibreDWG), simulation (plans.json extrait par up.js), note de calcul Word."""
import sys,re,json,ezdxf,docx
dx,html,note=sys.argv[1:4]; T=[e for e in ezdxf.readfile(dx).modelspace().query('TEXT')]
P={}; ts=[(e.get_placement()[1],e.dxf.text,e.dxf.layer) for e in T if 'ETIQUETTES' in e.dxf.layer]
for p,t,l in ts:
    m=re.match(r'(?:VDF|GR|OUVRANT|PANNEAU GRILLAGE) (\d+)x(\d+) - ([\d ]+) m³/h',t)
    if m:
        n=min((q for q in ts if q[2]==l and abs(q[0].x-p.x)<.01 and .05<q[0].y-p.y<.4),key=lambda q:q[0].y-p.y); P[n[1]]=(int(m[1]),int(m[2]),int(m[3].replace(' ','')))
J=json.load(open(html)); H={k:tuple(v) for k,v in J['V'].items()}
N={}
for t in docx.Document(note).tables:
    c=[x.text for x in t.rows[0].cells]
    if c[0]=='Repère' and 'Section mm' in c and 'Zone' in c:
        for r in t.rows[1:]: v=[x.text.replace('\xa0','').replace(' ','') if i else x.text for i,x in enumerate(r.cells)]; w,hh=v[c.index('Section mm')].split('×'); N[v[0]]=(int(w),int(hh),int(v[c.index('Débit m³/h')]))
print('bouches : DWG',len(P),'simulation',len(H),'note',len(N)); K=set(P)|set(H)|set(N); bad=[(k,P.get(k),H.get(k),N.get(k)) for k in sorted(K) if not(P.get(k)==H.get(k)==N.get(k))]; print('ECARTS',bad if bad else 'aucun')

FV={}
for p,t,l in ts:
    m=re.match(r'([\d ]+) m³/h - (\d+) Pa',t)
    if m:
        n=min((q for q in ts if q[2]==l and abs(q[0].x-p.x)<.01 and .05<q[0].y-p.y<.4),key=lambda q:q[0].y-p.y); FV[re.search(r'-([A-Z])\b',n[1])[1]]=[int(m[1].replace(' ','')),int(m[2])]
bf=[(k,FV.get(k),J['F'].get(k)) for k in sorted(set(FV)|set(J['F'])) if FV.get(k)!=J['F'].get(k)]; print('ventilateurs :',len(FV),len(J['F']),'ECARTS',bf or 'aucun')
