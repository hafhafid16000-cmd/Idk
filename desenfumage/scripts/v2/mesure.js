const fs=require('fs'); const T=fs.readFileSync('/tmp/sim/src/orig.html','utf8'); const a=T.indexOf('const Core = (() => {'),b=T.indexOf('if (typeof module');
const Core=new Function(T.slice(a,b)+';return Core;')(); const {P,D}=JSON.parse(fs.readFileSync('/tmp/work/sim_new.json'));
const only=process.argv[2]; const f=(n,d=1)=>n.toFixed(d);
for(const fl in P) for(const z of P[fl].zn){ if(only&&!z.n.match(only)) continue; const all=[...P[fl].v,...P[fl].g]; const ve=z.ve.map(n=>all.find(v=>v.n===n)),va=z.va.map(n=>all.find(v=>v.n===n)); const G=Core.grid(z.p,z.nat?.4:.2);
 [...ve,...va].forEach(v=>{v.k=G.near(v.x,v.y);v.off=Math.hypot(G.cx(v.k)-v.x,G.cy(v.k)-v.y);v.g=Core.geo(G,[v.k]);});
 const S=Core.area(z.p),per=Core.perim(z.p); if(z.nat){const q=ve.reduce((s,v)=>s+v.q,0)/1.2;console.log(z.n,'S',f(S),'12 vol/h =',Math.round(12*S*2.6),'net',q);continue;}
 const ray=(X,Y,cx,cy)=>{let m=99;const Q=z.p;for(let i=0;i<Q.length;i++){const a=Q[i],b=Q[(i+1)%Q.length],ex=b[0]-a[0],ey=b[1]-a[1],E=cx*ey-cy*ex;if(Math.abs(E)<1e-9)continue;const u=((a[0]-X)*ey-(a[1]-Y)*ex)/E,w=((a[0]-X)*cy-(a[1]-Y)*cx)/E;if(u>1e-6&&w>=0&&w<=1&&u<m)m=u;}return m;};
 const chord=k=>{let b=99;for(let i=0;i<36;i++){const t=i*Math.PI/36,c=Math.cos(t),s=Math.sin(t),w=ray(G.cx(k),G.cy(k),c,s)+ray(G.cx(k),G.cy(k),-c,-s);if(w<b)b=w;}return b;};
 globalThis.ZC=globalThis.ZC||{};const pairs=[];ve.forEach(e=>va.forEach(a=>pairs.push({e,a,d:e.g.D[a.k],r:Core.los(G,e.k,a.k)})));
 let out=z.n+` S=${f(S)} per=${f(per,0)}`; 
 ve.forEach(e=>{const p=pairs.filter(q=>q.e===e).sort((x,y)=>x.d-y.d)[0];const W=[];let k=p.a.k,pa=[];while(k>=0){pa.push(k);k=e.g.prev[k];}pa.slice(2,-2).forEach(q=>W.push(chord(q)));W.sort((x,y)=>x-y);const w=W[W.length>>1]||0;e.w_=w;const up=Core.upOf(w),mx=W[Math.floor(W.length*.9)]||0;const qn=e.q/1.2;const ok=(p.d<=(p.r?15:10))&&qn>=1800*up-1;out+=`\n   ${e.n}->${p.a.n} ${f(p.d)}m ${p.r?'droit':'coude'} w=${f(w,2)} (p90 ${f(mx,2)}) ${up}UP besoin ${1800*up} net ${qn} ${ok?'ok':'<<<<<'}${e.off>.5?' OFF '+f(e.off):''}`;});
 va.forEach(a=>{const p=pairs.filter(q=>q.a===a).sort((x,y)=>x.d-y.d)[0]; if(p.d>(p.r?15:10)) out+=`\n   ${a.n} -> ${p.e.n} ${f(p.d)} ${p.r?'droit':'coude'} <<<<<`; if(a.off>.5) out+=`\n   ${a.n} OFF ${f(a.off)}`;});
 ZC[z.n]={S:S.toFixed(2),l:Math.max(...ve.map(e=>e.w_||0)).toFixed(2)};const DD=Core.geo(G,[...ve,...va].map(v=>v.k)).D;let far=0,fk=0;G.cells.forEach(k=>{if(DD[k]>far){far=DD[k];fk=k;}}); const DE=Core.geo(G,ve.map(v=>v.k)).D; out+=`\n   fond ${f(far)}m (a une extraction ${f(Math.max(...G.cells.map(k=>DE[k])))})`; const no=G.cells.filter(k=>DD[k]>1e8).length; if(no) out+=` NON CONNEXE ${no}`;
 const bad=(D[z.n]||[]).filter(q=>{const k=G.near(q[0],q[1]);const btw=pairs.some(p=>p.d<=(p.r?15:10)&&p.e.g.D[k]+p.a.g.D[k]<=p.d+1.2);q.d=DD[k];return !btw&&DD[k]>5;}); if(bad.length) out+=' portes>5: '+bad.map(q=>f(q.d)+' '+q[3]).join(', ');
 const qe=ve.reduce((s,v)=>s+v.q,0),qa=va.reduce((s,v)=>s+v.q,0),def=(qe-qa)/3600/1.2,Al=.02*Math.max(3,Math.round(per/4)); out+=` dP=${f((def/(.83*Al))**2,0)}Pa fuites ${f(Al,2)} qe ${f(qe/3600)}`; console.log(out);}

fs.writeFileSync('/tmp/work/zc.json',JSON.stringify(globalThis.ZC));
