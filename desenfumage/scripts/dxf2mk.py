"""Convertit le DXF aplati (flatten.py) en fichier d'instructions pour mkdwg (DWG R2000 via API LibreDWG)."""
import sys, math, ezdxf
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); m = d.modelspace()
def enc(s):
    out = []
    for ch in s.replace('\t', ' '):
        try: ch.encode('cp1252'); out.append(ch)
        except UnicodeEncodeError: out.append('\\U+%04X' % ord(ch))
    return ''.join(out).encode('cp1252')
def f(x): return '%.5f' % x
o = open(dst, 'wb')
def w(*a): o.write(b'\t'.join(x if isinstance(x, bytes) else str(x).encode() for x in a) + b'\n')
for L in d.layers:
    w('Y', enc(L.dxf.name), abs(L.dxf.color) or 7, L.dxf.get('lineweight', -3))
cur = None; n = 0; skip = {}
for e in m:
    t = e.dxftype()
    st = (e.dxf.layer, e.dxf.get('color', 256), e.dxf.get('lineweight', -1))
    if st != cur: w('S', enc(st[0]), st[1], st[2]); cur = st
    if t == 'LINE':
        s, q = e.dxf.start, e.dxf.end; w('L', f(s.x), f(s.y), f(q.x), f(q.y))
    elif t == 'CIRCLE': c = e.dxf.center; w('C', f(c.x), f(c.y), f(e.dxf.radius))
    elif t == 'ARC': c = e.dxf.center; w('A', f(c.x), f(c.y), f(e.dxf.radius), f(e.dxf.start_angle), f(e.dxf.end_angle))
    elif t == 'SOLID':
        v = [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx2, e.dxf.get('vtx3', e.dxf.vtx2)]
        w('F', *[f(c) for p in v for c in (p.x, p.y)])
    elif t == 'LWPOLYLINE':
        pts = list(e.get_points('xyb'))
        if len(pts) < 2: continue
        w('P', 1 if e.closed else 0, len(pts), *[f(c) for p in pts for c in p])
    elif t == 'TEXT':
        ap = e.dxf.get('align_point', e.dxf.insert)
        w('T', f(e.dxf.insert.x), f(e.dxf.insert.y), f(e.dxf.height), f(e.dxf.get('rotation', 0)),
          e.dxf.get('halign', 0), e.dxf.get('valign', 0), f(ap.x), f(ap.y), enc(e.dxf.text))
    elif t == 'MTEXT':
        h = e.dxf.char_height; rot = e.get_rotation(); r = math.radians(rot)
        lines = [l for l in e.plain_text().split('\n')]
        ins = e.dxf.insert; att = e.dxf.get('attachment_point', 1)
        col = (att - 1) % 3; row = (att - 1) // 3          # 0 gauche/haut, 1 centre/milieu, 2 droite/bas
        step = 1.667 * h; tot = step * (len(lines) - 1) + h
        y0 = {0: -h, 1: tot / 2 - h, 2: tot - h}[row]       # ligne de base de la 1re ligne, repère local
        for i, txt in enumerate(lines):
            if not txt.strip(): continue
            ly = y0 - i * step
            x, y = ins.x - ly * math.sin(r), ins.y + ly * math.cos(r)
            w('T', f(x), f(y), f(h), f(rot), col, 0 if col == 0 else 1, f(x), f(y), enc(txt))
    else:
        skip[t] = skip.get(t, 0) + 1; continue
    n += 1
o.close(); print('emitted', n, 'skipped', skip)
