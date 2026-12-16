"""Aplatit le DXF final en R2000 simple (LINE/LWPOLYLINE/ARC/CIRCLE/TEXT/MTEXT/SOLID) pour conversion DWG LibreDWG."""
import sys, ezdxf, math
from ezdxf.math import Vec3
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); m = d.modelspace()
n = ezdxf.new('R2000', setup=False); nm = n.modelspace()
for L in d.layers:
    if L.dxf.name not in n.layers:
        try:
            nl = n.layers.add(L.dxf.name, color=abs(L.dxf.color) or 7)
            nl.dxf.lineweight = L.dxf.get('lineweight', -3)
        except Exception: pass
for lt in ('DASHED','CENTER','HIDDEN'):
    if lt in d.linetypes and lt not in n.linetypes:
        n.linetypes.add(lt, pattern=[0.5,0.25,-0.25] if lt!='CENTER' else [1.0,0.6,-0.1,0.2,-0.1])
cnt = {'ok':0,'skip':0}
def attrs(e, layer, color):
    a = {'layer': layer}
    c = e.dxf.get('color', 256)
    if c == 0: c = color            # BYBLOCK -> couleur de l'insert
    if c not in (256,): a['color'] = c
    lw = e.dxf.get('lineweight', -1)
    if lw >= 0: a['lineweight'] = lw
    lt = e.dxf.get('linetype', 'BYLAYER')
    if lt in n.linetypes and lt.upper() not in ('BYLAYER','BYBLOCK','CONTINUOUS'): a['linetype'] = lt
    return a
def emit(e, layer=None, color=256, depth=0):
    t = e.dxftype()
    ly = e.dxf.get('layer','0')
    if ly == '0' and layer: ly = layer
    if ly not in n.layers: n.layers.add(ly)
    a = attrs(e, ly, color)
    try:
        if t == 'LINE': nm.add_line(e.dxf.start, e.dxf.end, dxfattribs=a)
        elif t == 'CIRCLE': nm.add_circle(e.dxf.center, e.dxf.radius, dxfattribs=a)
        elif t == 'ARC': nm.add_arc(e.dxf.center, e.dxf.radius, e.dxf.start_angle, e.dxf.end_angle, dxfattribs=a)
        elif t in ('LWPOLYLINE','POLYLINE'):
            if t == 'POLYLINE' and not e.is_2d_polyline:
                pts=[v.dxf.location for v in e.vertices]; nm.add_lwpolyline([(p.x,p.y) for p in pts], dxfattribs=a)
            else:
                pts = list(e.get_points('xyb')) if t=='LWPOLYLINE' else [(v.dxf.location.x,v.dxf.location.y,v.dxf.get('bulge',0)) for v in e.vertices]
                p = nm.add_lwpolyline(pts, format='xyb', close=e.closed if t=='LWPOLYLINE' else e.is_closed, dxfattribs=a)
                if t=='LWPOLYLINE' and e.dxf.get('const_width',0): p.dxf.const_width = e.dxf.const_width
        elif t in ('SPLINE','ELLIPSE'):
            pts = list(e.flattening(0.01)) if t=='SPLINE' else list(e.flattening(0.01))
            if len(pts) > 1: nm.add_lwpolyline([(p.x,p.y) for p in pts], dxfattribs=a)
        elif t == 'TEXT':
            x = nm.add_text(e.dxf.text, dxfattribs={**a, 'height': e.dxf.height, 'rotation': e.dxf.get('rotation',0),
                     'insert': e.dxf.insert, 'halign': e.dxf.get('halign',0), 'valign': e.dxf.get('valign',0),
                     'align_point': e.dxf.get('align_point', e.dxf.insert), 'width': e.dxf.get('width',1)})
        elif t == 'ATTRIB':
            nm.add_text(e.dxf.text, dxfattribs={**a,'height':e.dxf.height,'rotation':e.dxf.get('rotation',0),'insert':e.dxf.insert})
        elif t == 'MTEXT':
            mt = nm.add_mtext(e.text, dxfattribs={**a, 'char_height': e.dxf.char_height, 'insert': e.dxf.insert,
                     'attachment_point': e.dxf.get('attachment_point',1),
                     'width': e.dxf.get('width', 0) or 0})
            r = math.radians(e.get_rotation())
            if abs(r) > 1e-6: mt.dxf.text_direction = (math.cos(r), math.sin(r), 0)
        elif t == 'SOLID':
            nm.add_solid([e.dxf.vtx0,e.dxf.vtx1,e.dxf.vtx2,e.dxf.vtx3], dxfattribs=a)
        elif t == 'HATCH':
            if e.dxf.solid_fill:  # remplissage plein -> contours seuls (allège), sinon motif explosé
                for path in e.paths.rendering_paths(e.dxf.hatch_style):
                    pts=[(p.x,p.y) for p in path.flattening(0.01)]
                    if len(pts)>1: nm.add_lwpolyline(pts, dxfattribs=a)
            else:
                for v in e.render_pattern_lines() if hasattr(e,'render_pattern_lines') else []:
                    nm.add_line(v[0], v[1], dxfattribs=a)
                for path in e.paths.rendering_paths(e.dxf.hatch_style):
                    pts=[(p.x,p.y) for p in path.flattening(0.01)]
                    if len(pts)>1: nm.add_lwpolyline(pts, dxfattribs=a)
        elif t in ('INSERT','DIMENSION','LEADER','MLEADER','MULTILEADER','ACAD_TABLE'):
            if depth > 8: cnt['skip'] += 1; return
            col = e.dxf.get('color',256)
            if col in (0,256): col = color
            lay = ly
            for v in e.virtual_entities():
                emit(v, lay, col, depth+1)
            if t == 'INSERT':
                for at in e.attribs: emit(at, lay, col, depth+1)
            return
        else:
            cnt['skip'] += 1; return
        cnt['ok'] += 1
    except Exception as ex:
        cnt['skip'] += 1
for e in m: emit(e)
n.header['$INSUNITS'] = 6; n.header['$LUNITS'] = 2
n.saveas(dst)
print(cnt)
