/* =====================================================================
   FUMÉE EXTRAITE : filets de fumée dans la circulation, aspiration aux bouches, passage en gaine
   ===================================================================== */
const Trail = (() => {
  let T = [], GP = [], ph = 0; const MAX = 260;
  const reset = () => { T = []; GP = []; };
  function step(z, m, dt){
    if (!m || dt <= 0) return; const G = m.G, L = m.real, H = PRM.H, f = m.fan, nx = G.nx, {h, K, u, v} = L; ph += dt;
    const at = (x, y) => { const i = Math.floor((x - G.x0) / G.d), j = Math.floor((y - G.y0) / G.d), k = j * nx + i; return i > 0 && j > 0 && i < nx && G.m[k] ? k : -1; };
    const vel = k => [f * .5 * (m.bt.fx[k] + (G.m[k - 1] ? m.bt.fx[k - 1] : 0)) / H + .5 * (u[k] + (G.m[k - 1] ? u[k - 1] : 0)), f * .5 * (m.bt.fy[k] + (G.m[k - nx] ? m.bt.fy[k - nx] : 0)) / H + .5 * (v[k] + (G.m[k - nx] ? v[k - nx] : 0))];
    const want = Math.min(MAX, Math.round(L.V * 5)); let n = 0; while (T.length < want && n++ < 14){ const k = Math.random() < .35 ? m.fcells[Math.random() * m.fcells.length | 0] : G.cells[Math.random() * G.cells.length | 0]; if (h[k] < .06 || K[k] < .1) continue; T.push({x: G.cx(k) + (Math.random() - .5) * G.d, y: G.cy(k) + (Math.random() - .5) * G.d, a: 0, l: 7 + Math.random() * 9, p: [], q: 0}); }
    const ex = z.ve.filter(q => !S.flt.v[q.n] && !S.flt.f[q.c]);
    T = T.filter(p => { p.a += dt; const k = at(p.x, p.y); if (k < 0 || p.a > p.l || h[k] < .02) return false; const V = vel(k); let ax = 0, ay = 0;
      if (f > .3) for (const q of ex){ const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy); if (d < .5){ GP.push({n: q.n, x: q.x, y: q.y, a: 0}); return false; } if (d < 1.6){ const s = .9 * f * (1.6 - d); ax += dx / d * s; ay += dy / d * s; } }   // convergence vers la bouche
      const X = p.x + (V[0] + ax + (Math.random() - .5) * .12) * dt, Y = p.y + (V[1] + ay + (Math.random() - .5) * .12) * dt; if (at(X, Y) >= 0){ p.x = X; p.y = Y; } p.q += dt; if (p.q > .12){ p.q = 0; p.p.push([p.x, p.y]); if (p.p.length > 13) p.p.shift(); } return true; });
    GP = GP.filter(g => (g.a += dt) < .7);
  }
  /* gaines : segments mobiles sur l'axe, dans le sens réel de l'écoulement */
  function ducts(cx, s, dpr, z, f){ if (f < .05) return; (PLANS[S.fl].fl || []).forEach(d => { const E = d.t === "EXT"; if (!(E ? z.ce : z.ca).includes(d.c) || S.flt.f[d.c]) return; const P = d.p; cx.lineCap = "round"; cx.lineJoin = "round"; cx.beginPath(); P.forEach((q, i) => i ? cx.lineTo(q[0], q[1]) : cx.moveTo(q[0], q[1])); cx.globalAlpha = .30 * f; cx.lineWidth = .42; cx.strokeStyle = E ? "#d98a55" : "#2aa79a"; cx.stroke(); cx.globalAlpha = .95 * f; cx.lineWidth = Math.max(.10, 2.4 * dpr / s); cx.setLineDash([.28, .42]); cx.lineDashOffset = -ph * 2.4 * f; cx.strokeStyle = E ? "#ffc79a" : "#7ff5e2"; cx.stroke(); cx.setLineDash([]); }); cx.globalAlpha = 1; }
  function draw(cx, s, dpr, z, m){
    ducts(cx, s, dpr, z, m.fan); cx.lineCap = "round";
    for (const p of T){ const q = p.p; if (q.length < 2) continue; const o = Math.min(1, p.a) * Math.min(1, (p.l - p.a) * .8); for (let i = 1; i < q.length; i++){ cx.globalAlpha = o * .85 * i / q.length; cx.strokeStyle = i > q.length - 4 ? "#ffd9b8" : "#ff9a5c"; cx.lineWidth = (1 + 2.2 * i / q.length) * dpr / s; cx.beginPath(); cx.moveTo(q[i - 1][0], q[i - 1][1]); cx.lineTo(q[i][0], q[i][1]); cx.stroke(); } }
    // bouches d'extraction : cercles qui se referment tant que la fumée est aspirée
    if (m.fan > .2) z.ve.forEach(q => { if (S.flt.v[q.n] || S.flt.f[q.c]) return; for (let i = 0; i < 3; i++){ const a = (ph * .9 + i / 3) % 1; cx.globalAlpha = .75 * a * m.fan; cx.strokeStyle = "#ff9a5c"; cx.lineWidth = 1.8 * dpr / s; cx.beginPath(); cx.arc(q.x, q.y, .25 + 1.15 * (1 - a), 0, 6.3); cx.stroke(); } });
    for (const g of GP){ cx.globalAlpha = .5 * (1 - g.a / .7); cx.fillStyle = "#ffb27a"; cx.beginPath(); cx.arc(g.x, g.y, .16 + g.a * .3, 0, 6.3); cx.fill(); } cx.globalAlpha = 1; }
  function tags(cx, s, dpr, z, m){ if (m.fan < .3) return; cx.save(); cx.setTransform(1, 0, 0, 1, 0, 0); cx.font = `600 ${11 * dpr}px Consolas, monospace`; cx.textAlign = "center"; m.ext.forEach((e, i) => { const q = z.ve[i]; if (S.flt.v[q.n] || S.flt.f[q.c]) return; const x = (q.x - VB[0]) * s, y = (-q.y - VB[1]) * s + 30 * dpr, t = `extraction ${fmt(m.Ea[i] * m.fan * 3600)} m³/h`, w = cx.measureText(t).width + 12 * dpr; cx.globalAlpha = .9; cx.fillStyle = "#1c0f08"; cx.fillRect(x - w / 2, y - 11 * dpr, w, 16 * dpr); cx.globalAlpha = 1; cx.fillStyle = "#ffc79a"; cx.fillText(t, x, y + 1 * dpr); }); cx.restore(); }
  const pts = () => T;
  return {reset, step, draw, tags, pts};
})();
/* =====================================================================
   VERDICT PAR ZONE : conformité réglementaire + résultat de l'essai de fumée
   ===================================================================== */
const VT = {ok: ["✔ CONFORME", "Tous les critères calculés sont respectés."], just: ["▲ CONFORME SOUS RÉSERVE", "Aucun écart de calcul. Une condition reste à lever."], ko: ["✘ NON CONFORME", "Au moins un critère n'est pas respecté."]};
const PF = p => p >= 90 ? ["BON", "ok"] : p >= 60 ? ["ACCEPTABLE", "just"] : ["INSUFFISANT", "ko"];
const perfOf = z => CAMP && CAMP.find(c => c.n === z.n);
function verdictCard(){
  const b = $("#verd"), sc = S.sc; if (!sc || sc.type !== "zone" || S.fl !== sc.fl){ b.style.display = "none"; return; } const z = sc.z, m = S.sim; if (!m) return; const R = z._chk || (z._chk = checkZone(z)), t = tally(R), v = verdict(R), a = m.real.stats(), pr = 100 * (1 - a.frac), end = m.t >= 300, cap = m.real.sum.prod > 0 ? 100 * m.real.sum.ext / m.real.sum.prod : 0, get = id => R.find(r => r.id === id), res = R.filter(r => r.st === "just" || r.st === "ko");
  if (end && !sc.final) { sc.final = {pr, cap, z: a.zmoy}; log(`Verdict ${z.n} : ${VT[v][0].slice(2)} · essai ${PF(pr)[0].toLowerCase()} (${Math.round(pr)} % praticable)`); } const F = sc.final || {pr, cap, z: a.zmoy}, pf = PF(F.pr); b.style.display = "block"; b.className = "v-" + v;
  b.innerHTML = `<div class="vz">${z.n}</div><div class="vt s-${v}">${VT[v][0]}</div><div class="vs">${t.ok || 0} critères respectés · ${t.rec || 0} à mesurer · ${t.ko || 0} écart</div>${res.map(r => `<div class="vr s-${r.st}">${STX[r.st][0]} ${r.l} : ${r.v}</div>`).join("")}
   <div class="vl">${sc.final ? "Résultat de l'essai à 5 min" : m.fan > .9 ? "Essai en cours · balayage établi" : m.t0 !== null ? "Essai en cours · mise en sécurité" : "Essai en cours · avant détection"}</div>${sc.final || m.fan > .9 ? `<div class="vp">Fumée : <b class="s-${sc.final ? pf[1] : "info"}">${sc.final ? pf[0] : "calcul"}</b></div>` : ""}
   <div class="vg"><span>Surface praticable</span><b>${Math.round(F.pr)} %</b><span>Hauteur libre</span><b>${f2(F.z)} m</b><span>Fumée extraite</span><b>${Math.round(F.cap)} %</b><span>Débit extrait</span><b>${fmt(m.Qe * m.fan * 3600)} m³/h</b><span>Vitesse amenée</span><b>${get("v").v}</b></div><button class="lnk" data-dos="${z.n}">Voir tous les critères</button>`;
}
