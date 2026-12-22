# -*- coding: utf-8 -*-
"""Bibliothèque de dessin de gaines aux conventions SMACNA (double trait à l'échelle).
Primitives : ('pl',role,pts,ferme) ('arc',role,cx,cy,r,a0,a1) ('ci',role,cx,cy,r) ('so',role,pts)  - rôles : BORD, AXE, JOINT, AUBE, FLUX, SECT, HABIL, VOLET, GRILLE, VENT, SOUPLE"""
import math
def _u(a,b):
    d=math.dist(a,b); return ((b[0]-a[0])/d,(b[1]-a[1])/d)
def _n(u): return (-u[1],u[0])
def P(p,u,t,n=(0,0),s=0): return (p[0]+u[0]*t+n[0]*s,p[1]+u[1]*t+n[1]*s)
def rectc(x,y,w,h,ang=0):
    c,s=math.cos(ang),math.sin(ang); return [(x+a*c-b*s,y+a*s+b*c) for a,b in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
def bord_rect(R,u):
    """distance du centre au bord du rectangle R dans la direction u"""
    t=[]
    if abs(u[0])>1e-6: t.append(R['w']/2/abs(u[0]))
    if abs(u[1])>1e-6: t.append(R['h']/2/abs(u[1]))
    return min(t)
def gaine(pts,W,start=None,end=None,w_prev=None,fin='ferme',flux=1,joint=1.20):
    """pts : axe ; W : largeur en plan ; start/end : rectangle de colonne au départ/arrivée ; w_prev : largeur amont (transformation 1:4) ; flux=+1 vers la fin, -1 vers le début"""
    out=[]; info=dict(coudes=[],L=0,trans=0); pts=[tuple(p) for p in pts]
    if start: pts[0]=P(pts[0],_u(pts[0],pts[1]),bord_rect(start,_u(pts[0],pts[1])))
    if end: pts[-1]=P(pts[-1],_u(pts[-1],pts[-2]),bord_rect(end,_u(pts[-1],pts[-2])))
    n=len(pts); L=[math.dist(pts[i],pts[i+1]) for i in range(n-1)]; info['L']=sum(L)
    U=[_u(pts[i],pts[i+1]) for i in range(n-1)]; cut0=[0]*(n-1); cut1=[0]*(n-1)
    for i in range(1,n-1):
        a,b=U[i-1],U[i]; cr=a[0]*b[1]-a[1]*b[0]; dt=a[0]*b[0]+a[1]*b[1]; th=math.atan2(cr,dt)
        if abs(th)<1e-3: continue
        k=math.tan(abs(th)/2); av=min(L[i-1]*(1 if i==1 else .5)-cut0[i-1]*(i==1),L[i]*(1 if i==n-2 else .5)); R=min(1.5*W,(av-.02)/k); sg=1 if th>0 else -1
        if R>=.99*W:       # coude à rayon : R axe 1,0 à 1,5 W
            T=R*k; c=P(pts[i],a,-T,_n(a),sg*R); a0=math.atan2(*(P(pts[i],a,-T)[j]-c[j] for j in (1,0))); a1=a0+th
            for rr,ro in ((R-W/2,'BORD'),(R+W/2,'BORD'),(R,'AXE')): out.append(('arc',ro,c[0],c[1],rr,*(math.degrees(x) for x in ((a0,a1) if sg>0 else (a1,a0)))))
            info['coudes'].append(('R',round(R/W,2),abs(math.degrees(th))))
        else:              # coude d'équerre à aubes directrices
            T=W/2*k; ni,no=_n(a),_n(b)
            inn=P(pts[i],a,-T,ni,sg*W/2); ou=P(pts[i],a,T,ni,-sg*W/2)
            out.append(('pl','BORD',[P(pts[i],a,-T,ni,-sg*W/2),ou,P(pts[i],b,T,no,-sg*W/2)],False))
            m=max(3,round(W/.15)); rv=.06
            for q in range(1,m):  # aubes le long de la diagonale
                f=q/m; c=(inn[0]+(ou[0]-inn[0])*f,inn[1]+(ou[1]-inn[1])*f); cc=P(c,a,-rv,ni,sg*rv); s0=math.atan2(-ni[1]*sg,-ni[0]*sg)
                s1=s0+th; out.append(('arc','AUBE',cc[0],cc[1],rv,*(math.degrees(x) for x in ((s0,s1) if sg>0 else (s1,s0)))))
            info['coudes'].append(('A',0,abs(math.degrees(th)))); out.append(('pl','AXE',[P(pts[i],a,-T),pts[i],P(pts[i],b,T)],False))
        cut1[i-1]=T; cut0[i]=T
        for p,nn in ((P(pts[i],a,-T),_n(a)),(P(pts[i],b,T),_n(b))): out.append(('pl','JOINT',[P(p,nn,W/2),P(p,nn,-W/2)],False))
    for i in range(n-1):
        u=U[i]; nn=_n(u); s=cut0[i]; e=L[i]-cut1[i]; t0=s
        if i==0 and w_prev and abs(w_prev-W)>1e-6:    # transformation concentrique, pente 1:4
            lt=min(abs(w_prev-W)/2*4,.6*(e-s)); 
            for sg in (1,-1): out.append(('pl','BORD',[P(pts[0],u,0,nn,sg*w_prev/2),P(pts[0],u,lt,nn,sg*W/2)],False))
            for t,ww in ((0,w_prev),(lt,W)): out.append(('pl','JOINT',[P(pts[0],u,t,nn,ww/2),P(pts[0],u,t,nn,-ww/2)],False))
            t0=lt; info['trans']+=1
        if e-t0>.01:
            for sg in (1,-1): out.append(('pl','BORD',[P(pts[i],u,t0,nn,sg*W/2),P(pts[i],u,e,nn,sg*W/2)],False))
            out.append(('pl','AXE',[P(pts[i],u,s),P(pts[i],u,e)],False))
            m=int((e-t0)/joint)
            for q in range(1,m+1):
                t=t0+q*joint
                if t<e-.35: out.append(('pl','JOINT',[P(pts[i],u,t,nn,W/2),P(pts[i],u,t,nn,-W/2)],False))
    if fin=='ferme': u=U[-1]; nn=_n(u); out.append(('pl','BORD',[P(pts[-1],nn,W/2),P(pts[-1],nn,-W/2)],False))
    j=max(range(n-1),key=lambda i:L[i]-cut0[i]-cut1[i]); u=U[j]; mid=P(pts[j],u,(cut0[j]+L[j]-cut1[j])/2); d=(u[0]*flux,u[1]*flux)
    l=min(.55,.35*(L[j]-cut0[j]-cut1[j])); a,b=P(mid,d,-l),P(mid,d,l); nn=_n(d)
    if l>.12: out+=[('pl','FLUX',[a,P(b,d,-.18)],False),('so','FLUX',[b,P(b,d,-.24,nn,.07),P(b,d,-.24,nn,-.07)])]
    info['mid']=mid; info['u']=u; info['end']=pts[-1]; info['pts']=pts
    return out,info
def section(R,t,ep=.05,haut=True):
    """conduit vertical coupé : soufflage = deux diagonales ; extraction = une diagonale ; habillage EI autour"""
    x,y,w,h=R['x'],R['y'],R['w'],R['h']; o=[('pl','HABIL',rectc(x,y,w,h),True)]; q=rectc(x,y,w-2*ep,h-2*ep); o+=[('pl','SECT',q,True),('pl','SECT',[q[0],q[2]],False)]
    if t=='AMN': o.append(('pl','SECT',[q[1],q[3]],False))
    else: o.append(('so','SECT',[q[0],q[1],q[2]]) if False else ('pl','SECT',[q[0],q[2]],False))
    return o
FACE={'E':(1,0),'O':(-1,0),'N':(0,1),'S':(0,-1),'D':(0,0)}
def fleche(p,d,l=.34,w=.055):
    n=_n(d); a=p; b=P(p,d,l); return [('pl','FLUX',[a,P(b,d,-.12)],False),('so','FLUX',[b,P(b,d,-.15,n,w),P(b,d,-.15,n,-w)])]
def bouche(b):
    """volet / grille / amenée naturelle ; face = sens vers la circulation, D = en plafond"""
    f=FACE[b['face']]; W=b['w']/1000; H=b['h']/1000; x,y=b['x'],b['y']; ext=b['t']=='EXT'; o=[]
    if b['face']=='D':
        if b['n']=='GR-ES-G': W,H=H,W
        q=rectc(x,y,W,H); o.append(('pl','GRILLE' if b['k']=='G' else 'VOLET',q,True))
        if b['k']=='G':
            m=max(3,int(max(W,H)/.12))
            for i in range(1,m):
                s=i/m; o.append(('pl','GRILLE',[(x-W/2+W*s,y-H/2),(x-W/2+W*s,y+H/2)] if W>H else [(x-W/2,y-H/2+H*s),(x+W/2,y-H/2+H*s)],False))
        else: o+=[('pl','VOLET',[q[0],q[2]],False)]
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            s=(W/2 if dx else H/2)+.40
            o+=fleche((x+dx*s,y+dy*s),(-dx,-dy)) if ext else fleche((x+dx*(s-.34),y+dy*(s-.34)),(dx,dy))
        return o
    n=_n(f); D=.20; q=[P((x,y),n,W/2,f,-D/2),P((x,y),n,W/2,f,D/2),P((x,y),n,-W/2,f,D/2),P((x,y),n,-W/2,f,-D/2)]
    o.append(('pl','VOLET',q,True))
    if b['k']=='V': o+=[('pl','VOLET',[q[0],q[2]],False)]+[('pl','VOLET',rectc(*P((x,y),n,W/2+.09,f,0),.14,.14),True)]      # lame + coffret moteur
    else:
        m=max(4,int(W/.12))
        for i in range(1,m): s=-W/2+W*i/m; o.append(('pl','GRILLE',[P((x,y),n,s-.03,f,-D/2),P((x,y),n,s+.03,f,D/2)],False))
    for s in (-.28,0,.28):
        s*=W/.8; o+=fleche(P((x,y),n,s,f,D/2+.40),(-f[0],-f[1])) if ext else fleche(P((x,y),n,s,f,D/2+.04),f)
    return o
def ventilateur(x,y,t,depuis,W,s=1.30):
    """caisson + manchettes souples + turbine ; depuis = dernier point de la gaine de raccordement"""
    u=_u(depuis,(x,y)); n=_n(u); e=(x-u[0]*s/2,y-u[1]*s/2); L=math.dist(depuis,e); o=[('pl','VENT',rectc(x,y,s,s,math.atan2(u[1],u[0])),True),('ci','VENT',x,y,s*.33),('ci','VENT',x,y,s*.07)]
    for k in range(6):
        a=math.radians(60*k); o.append(('pl','VENT',[(x+s*.07*math.cos(a),y+s*.07*math.sin(a)),(x+s*.31*math.cos(a+.45),y+s*.31*math.sin(a+.45))],False))
    fs=max(0,L-.20)
    for sg in (1,-1): o.append(('pl','BORD',[P(depuis,n,sg*W/2),P(depuis,u,fs,n,sg*s*.36)],False))
    a=[P(depuis,u,fs,n,s*.36),P(depuis,u,L,n,s*.36),P(depuis,u,L,n,-s*.36),P(depuis,u,fs,n,-s*.36)]; o.append(('pl','SOUPLE',a,True)); m=5
    for i in range(m): f0=-s*.36+s*.72*i/m; f1=f0+s*.72/m; o.append(('pl','SOUPLE',[P(depuis,u,fs if i%2 else L,n,f0),P(depuis,u,L if i%2 else fs,n,f1)],False))
    return o
def en_segments(prims,pas=12):
    """aplatissement en polylignes (contrôles, rendu, simulation)"""
    o=[]
    for p in prims:
        if p[0]=='pl': o.append((p[1],list(p[2])+([p[2][0]] if p[3] else [])))
        elif p[0]=='so': o.append((p[1],list(p[2])+[p[2][0]]))
        elif p[0]=='ci': o.append((p[1],[(p[2]+p[4]*math.cos(i*math.pi/12),p[3]+p[4]*math.sin(i*math.pi/12)) for i in range(25)]))
        elif p[0]=='arc':
            a0,a1=p[5],p[6]
            while a1<a0: a1+=360
            k=max(3,int((a1-a0)/pas)); o.append((p[1],[(p[2]+p[4]*math.cos(math.radians(a0+(a1-a0)*i/k)),p[3]+p[4]*math.sin(math.radians(a0+(a1-a0)*i/k))) for i in range(k+1)]))
    return o
