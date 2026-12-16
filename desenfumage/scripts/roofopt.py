import math, itertools
PRISES={'F_F':(-4.6,11.9),'F_G':(0.2,9.6),'F_I':(-14.8,10.5),'F_K':(-9.2,-3.7),'F_L':(2.9,-2.2)}
REJETS={'F_A':(-0.8,18.2),'F_B':(2.4,18.2),'F_C':(6.6,18.0),'F_D':(10.2,13.9),'F_E':(8.7,11.3),'F_H':(-9.6,7.5),'F_J':(-14.1,4.2)}
BOX=[(-15.28,9.1,-12.6,11.3),(-14.72,3.1,-12.59,6.26),(-10.56,2.8,-3.61,8.32),(-9.8,-4.25,-3.95,-1.96),(-8.4,11.15,-4.02,13.58),
(-1.61,13.08,-0.06,18.57),(-1.37,4.94,-0.14,10.3),(1.61,-2.82,3.56,2.26),(1.76,15.91,3.13,18.6),(5.97,14.88,7.34,18.46),(8.06,10.78,14.07,12.15),(9.56,12.82,13.22,15.51),
(-17,14,-11.2,19.2)]  # edicule NO
R3=(9.2,17.3)
def inroof(x,y): return -10.9<=x<=11.5 and 2.5<=y<=18.4
def free(x,y,s=0.9):
    return all(x+s<b[0]-0.3 or x-s>b[2]+0.3 or y+s<b[1]-0.3 or y-s>b[3]+0.3 for b in BOX)
d=math.dist
best=[]
N1=(-6.9,18.4); N2=(-8.55,18.5)
for i in range(-109,115,2):
  for j in range(25,184,2):
    x,y=i/10,j/10
    if not (inroof(x,y) and free(x,y)): continue
    # candidate as R1 (rejet)
    mp=min(d((x,y),p) for p in PRISES.values())
    if mp>=8.3 and d((x,y),R3)>2.5: best.append(('R1',round(d((x,y),N1),1),x,y,round(mp,1)))
for i in range(-109,115,2):
  for j in range(25,184,2):
    x,y=i/10,j/10
    if not (inroof(x,y) and free(x,y)): continue
    mr=min(d((x,y),p) for p in list(REJETS.values())+[R3])
    if mr>=8.3: best.append(('P2',round(d((x,y),N2),1),x,y,round(mr,1)))
for tag in ('R1','P2'):
    print(sorted([b for b in best if b[0]==tag],key=lambda t:t[1])[:8])
R=[b for b in best if b[0]=='R1']; P=[b for b in best if b[0]=='P2']
pairs=[]
for r in R:
    for p in P:
        if d((r[2],r[3]),(p[2],p[3]))>=8.3: pairs.append((r[1]+p[1],r,p))
pairs.sort(key=lambda t:t[0])
for t in pairs[:10]: print(t)
print('---')
r1=(-9.9,18.3)
c=sorted([p for p in P if d((p[2],p[3]),r1)>=8.3],key=lambda t:t[1])[:6]; print(c)
