# -*- coding: utf-8 -*-
"""Met la page de simulation à jour : données de conception.py, contrôle, verdict par zone, fumée visible."""
import sys,json,os; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2')
import conception as C, sim_data as D, calcul as A
HERE='/home/user/Idk/desenfumage/scripts/v2/'; OUT='/home/user/Idk/desenfumage/SIMULATION_DESENFUMAGE_AUZIA_INDICE_C.html'
t=open('/tmp/sim/src/orig.html',encoding='utf8').read(); L=t.split('\n')
def R(a,b,n=1):
    global t
    if t.count(a)!=n: raise SystemExit(f'{t.count(a)} x {a[:90]!r}')
    t=t.replace(a,b)
def bloc(deb,fin,new):
    global t
    i=t.index(deb); j=t.index(fin,i); t=t[:i]+new+t[j:]
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
P,DO=D.build(); V=A.ventil(); zc=json.load(open('/tmp/work/zc.json')); camp=json.load(open('/tmp/work/camp.json'))
RES={"ZF-ES-02":("Porte de recoupement à créer","Porte PF 1/2 h asservie entre l'attente et le couloir d'imagerie nord : accord de l'architecte."),
"ZF-ES-03":("Porte de recoupement à créer","Porte PF 1/2 h asservie entre le couloir d'imagerie nord et l'attente : accord de l'architecte."),
"ZF-E1-01":("Porte de recoupement à créer","Porte PF 1/2 h asservie vers le couloir administratif : accord de l'architecte."),
"ZF-E1-02":("Porte de recoupement à créer","Porte PF 1/2 h asservie vers les consultations, et ouvrant motorisé en allège : accord de l'architecte."),
"ZF-E4-01":("Cloison R1 à créer","Cloison CF 1 h de façade à façade et porte va-et-vient PF 1/2 h : accord de l'architecte et du bureau de contrôle."),
"ZF-E4-02":("Cloisons R1 et R2 à créer","Cloisons CF 1 h et portes va-et-vient PF 1/2 h : accord de l'architecte et du bureau de contrôle."),
"ZF-E4-03":("Cloison R2 à créer","Cloison CF 1 h et porte va-et-vient PF 1/2 h : accord de l'architecte et du bureau de contrôle."),
"ZF-E5-01":("Porte R4 à créer","Porte PF 1/2 h asservie entre le hall et la zone nord : accord de l'architecte."),
"ZF-E5-02":("Cloison R3 et porte R4 à créer","Cloison CF 1 h, portes PF 1/2 h : accord de l'architecte et du bureau de contrôle."),
"ZF-E5-03":("Cloison R3 à créer","Cloison CF 1 h et porte va-et-vient PF 1/2 h : accord de l'architecte et du bureau de contrôle.")}
ZC={}
for z in C.ZN:
    n=z['n']; q=zc.get(n,{}); e=dict(S=q.get('S','340').replace('.',','),l=q.get('l','0').replace('.',','))
    if z.get('hall'): e['hall']=1
    if n in C.OUV: e['af']=C.AFU(n)
    if n in RES: e['res']=RES[n]
    ZC[n]=e
# ---- données
i=[k for k,l in enumerate(L) if l.startswith('const PLANS')][0]; R(L[i],'const PLANS='+J(P)+';'); R(L[i+2],'const DOORS='+J(DO)+';'); R(L[i+3],'const ZC='+J(ZC)+';')
FN={c:dict(t=f['t'],q=f['q'],p=f['p'],s=f"{f['s'][0]}x{f['s'][1]}",kw=f['kw']) for c,f in V.items()}; FN['L']['loc']='ES'
bloc('const FANS = {','const COLS = [','const FANS = '+J(FN)+';   // débit maximal (m³/h), pression disponible (Pa), section : note de calcul indice C\n')
R('const COLS = ["A","D","F","G","I","J","B","C","E","K","H"];','const COLS = ["A","D","F","G","I","J","N","P","B","C","E","K","H"];')
bloc('for (const fl of LEVELS){\n  const P = PLANS[fl]; ZONES[fl] = [];','/* =====================================================================\n   ÉTAT DE LA SIMULATION','''for (const fl of LEVELS){
  const P = PLANS[fl]; ZONES[fl] = []; const all = [...P.v, ...(P.g || [])], by = n => all.find(v => v.n === n);
  (P.zn || []).forEach(d => { const ve = d.ve.map(by), va = d.va.map(by), u = L => [...new Set(L.map(v => v.c))].filter(c => c !== "-"), sum = L => L.reduce((s, v) => s + v.q, 0);
    ZONES[fl].push({fl, n: d.n, d: d.d, poly: d.p, doors: DOORS[d.n] || [], bb: bboxOf(d.p), ve, va, ce: u(ve), ca: u(va), qe: sum(ve), qa: sum(va), nat: !!d.nat}); });
}

''')
R('veh: null','veh: 5'); R('"Vide : non renseigné"','"4 places au plan, plus un véhicule en circulation"'); R('"Vide : 0,02 m² par porte, une porte tous les 4 m de paroi"','"Vide : portes comptées sur le plan, valeurs NF EN 12101-6"')
R('const leakArea = z => PRM.Aleak || +(.02','const leakArea = z => PRM.Aleak || (ZC[z.n] || {}).af || +(.02')
FT=D.FIT
def pos(k,x,y,w,h): t=FT[k]; return [round(x+t[0],2),round(y+t[1],2),w,h]
def exu(i): return pos('TT',C.EXU[i][1]-.8,C.EXU[i][2]-.8,1.6,1.6)
ST=[dict(id='S1',name='Escalier Nord-Ouest',short='ESC. 1',air='door',levels=['RDC','E1','E2','E3','E4','E5'],pos={**{k:pos(k,-14.6,15.8,5.3,3.0) for k in ('RDC','E1','E2','E3','E4','E5')},'TT':exu(0)}),
dict(id='S2',name='Escalier Sud-Ouest',short='ESC. 2',air='door',levels=['ES','RDC','E1','E2','E3','E4'],pos={**{k:pos(k,-14.7,1.0,4.4,3.0) for k in ('ES','RDC','E1','E2','E3','E4')},'TT':exu(1)}),
dict(id='S3',name='Escalier central (colonne H)',short='ESC. 3',air='fan',levels=['SS','ES','RDC','E1','E2','E3','E4','E5','E6'],pos={**{k:pos(k,-4.5,-2.9 if k not in('SS','ES','RDC') else -1.6,3.2,5.9 if k not in('SS','ES','RDC') else 4.8) for k in C.LV[:-1]},'TT':exu(2)}),
dict(id='S4',name='Escalier 5e - 6e étage',short='ESC. 4',air='door',levels=['E5','E6'],pos=dict(E5=pos('E5',-8.95,15.85,4.1,2.95),E6=pos('E6',-9.1,15.85,4.4,2.95),TT=exu(3)))]
i=t.index('const STAIRS = ['); j=t.index('\n',i); t=t[:i]+'const STAIRS = '+J(ST)+';'+t[j:]
R('return S.flt.v[v.n] ? 0 : sc.open; return S.test.v[v.n] || 0;','return S.flt.v[v.n] ? 0 : sc.open; if (sc && sc.type === "stair" && sc.st.air === "fan" && v.c === "H") return sc.airOn; return S.test.v[v.n] || 0;')
# ---- contrôle
bloc('function checkZone(z){','const tally = R',open(HERE+'sim_controle.js',encoding='utf8').read())
R('info: ["i", "Information"]};','info: ["i", "Information"], rec: ["◷", "À mesurer à la réception"]};')
R('return {x: q[0], y: q[1], d: D[k], btw,','return {x: q[0], y: q[1], use: q[3] || "Local", pub: q[4] !== 0, d: D[k], btw,')
R('fill: d.ok ? "#2ee59d" : "#ff4d5e"','fill: d.ok ? "#2ee59d" : d.pub ? "#ff4d5e" : "#7f93b5"')
R('</i>porte hors balayage à plus de 5 m</div>','</i>porte publique à plus de 5 m <i style="background:#7f93b5"></i>local non public</div>')
R('ord = {ko: 0, just: 1, ok: 2, info: 3}','ord = {ko: 0, just: 1, rec: 2, ok: 3, info: 4}')
R('nd = z.nat ? 0 : c.hall ? 5400 : 1800 * Core.upOf(num(c.l));','nd = z.nat ? 0 : 1800 * Core.upOf(num(c.l));')
R('.b-ko,.s-ko{color:#ff6b7a}.s-info{color:#8cc8ff}','.b-ko,.s-ko{color:#ff6b7a}.s-info,.s-rec,.b-rec{color:#8cc8ff}.c-rec{background:#0d2740;color:#8cc8ff}')
# ---- verdict
R('</style>\n</head>','''#verd{position:absolute;right:52px;top:12px;width:262px;z-index:5;display:none;background:#080d18ee;border:1px solid var(--line2);border-left:4px solid #8cc8ff;border-radius:10px;padding:10px 13px;font-size:12px;line-height:1.4}#verd.v-ok{border-left-color:#2ee59d}#verd.v-just{border-left-color:#ffd23f}#verd.v-ko{border-left-color:#ff4d5e}#verd .vz{font:700 11px var(--mono);color:var(--mut)}#verd .vt{font-size:15px;white-space:nowrap;font-weight:700;letter-spacing:.01em}#verd .vs{color:var(--mut);font-size:11.5px}#verd .vr{margin-top:4px}#verd .vl{margin-top:8px;padding-top:7px;border-top:1px solid var(--line);color:#c8d6ec}#verd .vp{font-size:14px;margin:2px 0}#verd .vg{display:grid;grid-template-columns:1fr auto;gap:1px 10px;margin:5px 0 6px;color:var(--mut)}#verd .vg b{color:#fff;font-variant-numeric:tabular-nums}
.vchip{display:inline-block;font-weight:700;font-size:11.5px;margin:4px 0 2px}.vchip small{font-weight:600;font-size:11px;color:var(--mut)}
</style>
</head>''')
R('  <div id="tip"></div>','  <div id="verd"></div>\n  <div id="tip"></div>')
R('${badge(checkZone(z), z.n)}\n','${chip(z)}${badge(checkZone(z), z.n)}\n')
R('function buildLevels(){\n','const chip = z => { const v = verdict(checkZone(z)), p = perfOf(z); return `<div class="vchip s-${v}">${VT[v][0]}${p ? ` <small>· fumée : <span class="s-${PF(p.pa)[1]}">${PF(p.pa)[0].toLowerCase()}</span>, ${Math.round(p.pa)} % praticable</small>` : ""}</div>`; };\nfunction buildLevels(){\n')
R('<span class="b-just">▲ ${t.just || 0}</span><span class="b-ko">✘ ${t.ko || 0}</span><span class="muted">vérification</span>','<span class="b-rec">◷ ${t.rec || 0}</span><span class="b-just">▲ ${t.just || 0}</span><span class="b-ko">✘ ${t.ko || 0}</span><span class="muted">critères</span>')
R('fill: "#f5a524", "font-family": "Consolas"}, T); t.textContent = z.n; });','fill: {ok: "#2ee59d", just: "#ffd23f", ko: "#ff6b7a"}[verdict(checkZone(z))], stroke: "#060a12", "stroke-width": .08, "paint-order": "stroke", "font-family": "Consolas"}, T); t.textContent = `${STX[verdict(checkZone(z))][0]} ${z.n}`; });')
R('const Viz = (() => {\n','const VTRAIL = 0;\nconst Viz = (() => {\n'); t=t.replace('const VTRAIL = 0;\n',open(HERE+'sim_fumee.js',encoding='utf8').read())
R('let CAMP = null; const allZ','CAMP = '+J([dict(n=c['n'],t0=round(c['t0'],1),pa=round(c['pa'],1),pb=round(c['pb'],1),za=round(c['za'],2),zb=round(c['zb'],2),ta=round(c['ta']),cap=round(c['cap'],1)) for c in camp])+'; const allZ')
R('const LOG = [];','let CAMP = null;   // campagne : calculée d\'avance avec les hypothèses par défaut, effacée dès qu\'une hypothèse change\nconst LOG = [];')
R('reset(); fit(); Viz.size(); requestAnimationFrame(tick);','S.fl = "E3"; reset(); fit(); Viz.size(); requestAnimationFrame(tick);')
# ---- fumée visible
R("const t = K[k] * h[k], a = .94 * (1 - Math.exp(-.75 * t)); let c = mix([188, 196, 210], [86, 92, 104], cl01(K[k] / 11));","const t = K[k] * h[k], a = .96 * (1 - Math.exp(-2.1 * t)); let c = mix([206, 200, 196], [112, 106, 106], cl01(K[k] / 11));")
R('* .3; if (o > .01)','* .42; if (o > .01)')
R('if (live){ particles(S.sc.z, m, dt, s);','if (live){ particles(S.sc.z, m, dt, s); if (S.view === "smoke"){ Trail.step(S.sc.z, m, dt); Trail.draw(cx, s, dpr, S.sc.z, m); Trail.tags(cx, cv.width / VB[2], dpr, S.sc.z, m); world(); }')
R('S.puffs = []; S.streaks = []; G.fireEl = null;','S.puffs = []; S.streaks = []; Trail.reset(); G.fireEl = null;')
R("gl.bindBuffer(gl.ARRAY_BUFFER, sc.pt); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p)","Trail.step(z, m, dt); Trail.pts().forEach(q => q.p.forEach((o, i) => { if (i % 2) pt(o[0] - sc.ox, o[1] - sc.oy, H - .12 - .25 * ((q.l * 7) % 1), [1, .62, .36], .10 + .12 * i / 13); })); gl.bindBuffer(gl.ARRAY_BUFFER, sc.pt); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p)")
R('<span><i style="background:#5eead4"></i>Air neuf</span>','<span><i style="background:#ff9a5c"></i>Fumée aspirée</span>\n    <span><i style="background:#5eead4"></i>Air neuf</span>')
R("  const now = performance.now();","  const now = performance.now();",t.count("  const now = performance.now();"))
R('  gauges(sc, Qe, Qa, nf, nfT, nv, nvT, smokePct);\n  requestAnimationFrame(tick);','  gauges(sc, Qe, Qa, nf, nfT, nv, nvT, smokePct); if ((S._vT = (S._vT || 0) + dt) > .3){ S._vT = 0; verdictCard(); }\n  requestAnimationFrame(tick);')
R('z.gm = z.ss = null; CAMP = null; }','z.gm = z.ss = z._chk = null; CAMP = null; }')
R('$("#manual").onclick','$("#hypOk").addEventListener("click", () => setTimeout(() => allZ().forEach(z => z._chk = null)));\n$("#manual").onclick')
# ---- plan : gaines SMACNA, grilles, amenées naturelles
R('stroke: "#4aa8ff", "stroke-width": .9, "vector-effect": "non-scaling-stroke", fill: "none", opacity: .9}, W);','stroke: "#4aa8ff", "stroke-width": .9, "vector-effect": "non-scaling-stroke", fill: "none", opacity: .9}, W);\n  el("path", {d: (P.gx || []).join(""), stroke: "#8fa3c4", "stroke-width": .5, "vector-effect": "non-scaling-stroke", fill: "none", opacity: .7}, W);')
R('vert = z.n === "ZF-ES-02"','vert = !!v.vert, HV = v.nat || v.n === "GR-ES-L"'); R('w = (vert ? v.h : v.w) / 1000','w = (HV ? 200 : vert ? v.h : v.w) / 1000')
R('(z.n === "ZF-ES-02" ? .5 : 0)','(v.vert || v.nat ? .5 : 0)'); R('(z.n === "ZF-ES-02" ? .1 : -.4)','(v.vert || v.nat ? .1 : -.4)'); R('z.n === "ZF-ES-02" ? "start" : "middle"','v.vert || v.nat ? "start" : "middle"')
R('"800x400 · col. " + v.c','`${v.w}x${v.h} · col. ${v.c}`'); R('"EI 120 (ve i↔o) S · 800x400 · paroi','"EI 120 (ve i↔o) S · " + v.w + "x" + v.h + " · paroi')
R('"11 VENTILATEURS DE DÉSENFUMAGE','"13 VENTILATEURS DE DÉSENFUMAGE'); R('"11 vent."','"13 vent."'); R('contrôle des 15 zones','contrôle des 20 zones'); R('et des 3 escaliers','et des 4 escaliers'); R('c === "P" ? "caisson parking" : c','c')
R('ÉTUDE DU 20-12-2026 · VÉRIFIÉE LE 22-12-2026','ÉTUDE INDICE C · 22-12-2026')
R('...(lv === "ES" ? ["L"] : lv === "SS" ? ["P"] : [])','...(lv === "ES" ? ["L"] : [])'); R('[...COLS, "L", "P"]','[...COLS, "L"]',2); R('c === "L" ? "local" : c === "P" ? "park." : c','c === "L" ? "local" : c')
R('avec les corrections proposées','avec le verdict de chaque zone')
R('const w = r.width / sc, h = r.height / sc;\n','const w = r.width / sc, h = r.height / sc, rp = S.fl === "TT" ? -240 : S.sc && S.sc.type === "zone" ? 300 : 0;\n')
R('sc = Math.min(r.width / (b[2] + 1.2)','sc = Math.min((r.width - (S.fl === "TT" ? 240 : S.sc && S.sc.type === "zone" ? 300 : 0)) / (b[2] + 1.2)')
R('VB = [b[0] + b[2] / 2 - w / 2,','VB = [b[0] + b[2] / 2 - w / 2 + rp / 2 / sc,')
# ---- dossier
FIX=[("ok","Vitesse aux amenées d'air","Volets d'air neuf portés à 800 × 600 (800 × 700 pour les plus chargés) au lieu de 800 × 400 : la vitesse la plus élevée passe de 6,67 à 4,82 m/s, sur surface libre."),
("ok","Attente radiologie (ZF-ES-02)","Grille d'air neuf en plafond de 1200 × 300 (6,25 m/s) remplacée par une grille basse de 1400 × 500 entre les portes des sanitaires (3,21 m/s)."),
("ok","Parking (ZF-SS-01)","Amenée d'air portée de 27 à 225 dm² bruts, réseau d'extraction tracé, colonne P et ventilateur F400-120 dédiés, 10 800 m³/h aux bouches."),
("ok","Urgences (ZF-RDC-02)","Extraction portée de 8 640 à 12 960 m³/h, gaine D portée à 800 × 500."),
("ok","Sections de gaines","Colonnes D, I et J : 700 × 400 devient 800 × 500. Colonne C : 800 × 500 à partir du 3e étage. Colonne E : 800 × 400. Vitesse maximale en gaine : 9 m/s."),
("ok","Circulations non traitées","Quatre zones ajoutées ou séparées : imagerie nord (ES-03), couloir administratif (E1-02), hall et néonatalogie (E4-02), hospitalisation sud (E5-03), avec les colonnes N et P."),
("ok","Zones protégées","4e et 5e étages recoupés par les cloisons R1 à R4 : deux zones protégées au moins par niveau d'hospitalisation."),
("ok","Terrasse","Rejets et prises d'air simultanés éloignés de 8,6 m au moins ; aucune gaine ne se croise."),
("ok","Portes","Relevé refait sur le plan d'architecte, avec le local desservi : la règle des 5 m ne vise que les locaux ouverts au public."),
("ok","Escaliers","La cage qui relie le 5e au 6e étage n'était pas traitée : exutoire de 1 m² en tête et ouvrant de façade en pied ajoutés. Niveaux desservis par les escaliers 1 et 2 corrigés d'après le plan d'architecte."),
("ok","Fumée visible","Filets orange : fumée aspirée dans la circulation jusqu'aux bouches, puis dans la gaine. Filets turquoise : air neuf.")]
bloc('const FIXES = [','function dossier(){','const FIXES = '+J(FIX)+';\n')
R('« À justifier » signale une donnée absente du plan ou une interprétation qui revient au bureau de contrôle.</p>','<b class="s-rec">${T.rec || 0} à mesurer à la réception</b>. « À justifier » signale une condition qui dépend de l\'architecte ou du bureau de contrôle.</p>${verdTable(A)}')
R('<h3>Points non conformes à corriger</h3><ol class="kl">${KO.map','${KO.length ? "<h3>Points non conformes à corriger</h3>" : ""}<ol class="kl">${KO.map')
R('function dossier(){\n','const verdTable = A => `<h3>Verdict par zone</h3><div class="scr"><table class="dt"><tr><th></th><th>Zone</th><th>Conformité</th><th>Essai de fumée à 5 min</th><th>Réserve ou mesure restante</th></tr>${A.map(a => { const v = verdict(a.R), p = perfOf(a.z), pf = p && PF(p.pa); return `<tr><td class="s-${v}">${STX[v][0]}</td><td><a data-goto="${a.z.n}">${a.z.n}</a> · ${a.z.d.toLowerCase()}</td><td class="s-${v}"><b>${VT[v][0].slice(2)}</b></td><td>${p ? `<b class="s-${pf[1]}">${pf[0]}</b> · ${Math.round(p.pa)} % praticable (${Math.round(p.pb)} % sans désenfumage)` : "à relancer"}</td><td>${a.R.filter(r => ["just", "ko", "rec"].includes(r.st)).map(r => r.st === "rec" ? "Mesure de la dépression à la réception" : `${r.v}. ${r.note}`).join("<br>")}</td></tr>`; }).join("")}</table></div>`;\nfunction dossier(){\n')
bloc("  <section><h2>Pistes testées sur les deux zones les plus faibles</h2>","  <section><h2>Tableau de mise en sécurité</h2>","")
R('Corrections apportées à la simulation le 22-12-2026','Corrections du projet, indice C du 22-12-2026')
R('<span>– sans objet</span>','<span class="s-rec">◷ à mesurer à la réception</span><span>– sans objet</span>')
R('["rej", "Rejet"]','["zp", "Recoup."], ["rej", "Rejet"]'); R('["sec", "Section"], ','')
open(OUT,'w',encoding='utf8').write(t); print(len(t)//1024,'Ko')
