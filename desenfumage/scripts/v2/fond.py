# -*- coding: utf-8 -*-
"""Fond d'architecte par niveau -> primitives simples (LINE, ARC, CIRCLE, LWPOLYLINE, TEXT) en coordonnées locales, calques regroupés."""
import sys,pickle,math,re; sys.path.insert(0,'/tmp/scripts')
import ezdxf
from ezdxf.disassemble import recursive_decompose
from floors import ANCHOR_A,LEVELS
from myrender import WALL
BOX=(-17.0,-5.6,17.0,19.9)
def cat(l):
    u=l.upper()
    if WALL(l): return 'MURS'
    if any(k in u for k in ('COT','DIM','AXE')) or l.lower()=='trait' or any(k in u for k in ('DEFPOINT',)): return None
    if any(k in u for k in ('MENUIS','PORTE','FENET','BAIE','COUPER','DOOR','WIND')): return 'MENUISERIE'
    return 'MOBILIER'
def main():
    doc=ezdxf.readfile('/tmp/work/archi.dxf'); m=doc.modelspace(); off={l.dxf.name for l in doc.layers if l.is_off() or l.is_frozen()}
    R={k:[] for k in LEVELS}; A=[(k,*ANCHOR_A[k]) for k in LEVELS]; seen=set(); cnt={}
    def put(x0,y0,x1,y1,f,l0=''):
        for k,ax,ay in A:
            if l0=='0' and any(a<x0-ax and x1-ax<b and c<y0-ay and y1-ay<d for a,b,c,d in ((-18,-16.4,-6,21),(11.8,13.2,2.8,4.1),(-2.75,-1.85,-4.1,-2.6),(-18,18,19.2,21),(15.7,18,15.8,17.4))): return
            if x0-ax<BOX[2] and x1-ax>BOX[0] and y0-ay<BOX[3] and y1-ay>BOX[1]:
                if x0-ax<BOX[0]-.2 or x1-ax>BOX[2]-.15 or y0-ay<BOX[1]-.6 or y1-ay>BOX[3]+.6: return
                if x0-ax>13.3 and y1-ay<9.6: return        # mitoyen hors projet
                if x0-ax>14.6 and y1-ay<11: return
                p=f(ax,ay)
                if p: R[k].append(p)
                return
    for e in recursive_decompose(m):
        t=e.dxftype(); l=e.dxf.layer
        if l in off or e.dxf.get('invisible',0): continue
        cnt[t]=cnt.get(t,0)+1
        try:
            if t in('TEXT','MTEXT','ATTRIB'):
                s=(e.plain_text() if t=='MTEXT' else e.dxf.text).replace('\n',' ').strip(); s=re.sub(r'\s+',' ',s.replace('%%178','²').replace('%%c','Ø').replace('%%C','Ø'))
                if not re.search(r'[A-Za-zÀ-ÿ]{2}|S\s*=',s): continue
                if re.search(r'NIVEAU|VUE EN PLAN|^"',s): continue
                h=e.dxf.char_height if t=='MTEXT' else e.dxf.height
                if t=='MTEXT': ap=e.dxf.attachment_point; p=e.dxf.insert; w0=e.dxf.get('width',0) or 0; raw=e.plain_text().split('\n'); nt=len(raw); q0=next(i for i,z in enumerate(raw) if z.strip()); q1=nt-next(i for i,z in enumerate(raw[::-1]) if z.strip()); mil=(q0+q1)/2; fx=((ap-1)%3)/2; fy=((ap-1)//3)/2; larg=min(w0,len(s)*h*.85) if fx else len(s)*h*.85; cx=p.x+larg*(.5-fx); cy=p.y+h*1.6*(nt*fy-mil)
                else:
                    al=e.dxf.halign or e.dxf.valign; p=e.dxf.align_point if al and e.dxf.hasattr('align_point') and e.dxf.halign in(1,4) else e.dxf.insert; cx=p.x+(0 if al and e.dxf.halign in(1,4) else len(s)*h*.42); cy=p.y+h/2
                put(cx,cy,cx,cy,lambda ax,ay:('T','TEXTES',cx-ax,cy-ay,h,s[:46])); continue
            c=cat(l)
            if c is None: continue
            if t=='LINE':
                a,b=e.dxf.start,e.dxf.end
                if math.dist((a.x,a.y),(b.x,b.y))<.005: continue
                put(min(a.x,b.x),min(a.y,b.y),max(a.x,b.x),max(a.y,b.y),lambda ax,ay:('L',c,a.x-ax,a.y-ay,b.x-ax,b.y-ay),l)
            elif t=='ARC' and e.dxf.extrusion.z>0:
                q=e.dxf.center; r=e.dxf.radius; P=list(e.flattening(.02)); put(min(p.x for p in P),min(p.y for p in P),max(p.x for p in P),max(p.y for p in P),lambda ax,ay:('A',c,q.x-ax,q.y-ay,r,e.dxf.start_angle,e.dxf.end_angle))
            elif t=='CIRCLE': 
                q=e.ocs().to_wcs(e.dxf.center); r=e.dxf.radius; put(q.x-r,q.y-r,q.x+r,q.y+r,lambda ax,ay:('C',c,q.x-ax,q.y-ay,r))
            elif t in('LWPOLYLINE','POLYLINE','SPLINE','ELLIPSE','ARC'):
                P=[(p.x,p.y) for p in ezdxf.path.make_path(e).flattening(.012)]
                if len(P)<2: continue
                X=[p[0] for p in P]; Y=[p[1] for p in P]; put(min(X),min(Y),max(X),max(Y),lambda ax,ay:('P',c,[(round(x-ax,4),round(y-ay,4)) for x,y in P]),l)
        except Exception as ex: cnt['err']=cnt.get('err',0)+1
    for k in R:     # doublons exacts
        u=[]; s=set()
        for p in R[k]:
            q=repr([round(v,3) if isinstance(v,float) else v for v in p])
            if q not in s: s.add(q); u.append(p)
        R[k]=u
    pickle.dump(R,open('/tmp/work/fond.pkl','wb')); print(cnt); print({k:(len(v),sum(p[1]=='MURS' for p in v),sum(p[0]=='T' for p in v)) for k,v in R.items()})
if __name__=='__main__': import ezdxf.path; main()
