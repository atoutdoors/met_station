import math, os, sys, json, zipfile
from shapely.geometry import Point, LineString, box, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
import route, design as D
from route import W_SIG, W_PWR, POWER, VIA_D, VIA_DR, CLR
BW, BH = D.BW, D.BH
MASK_EXP = 0.05
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gerber')

def pad_geom(ref, pn, x, y, extra=0.0):
    c = D.parts[ref]; shape, size, drill = c['pad']
    if pn in c['sq']: return box(x - size / 2 - extra, y - size / 2 - extra, x + size / 2 + extra, y + size / 2 + extra)
    return Point(x, y).buffer(size / 2 + extra, 32)

def get_route():
    res, order = route.solve(80)
    assert res, 'routing failed'
    tracks, vias, pads = res
    # drop vias sitting on a through-hole pad of the same net
    for n in list(vias):
        keep = []
        for v in vias[n]:
            if any(nm == n and math.hypot(v[0] - x, v[1] - y) < 0.2 for (x, y, nm) in pads.values()): continue
            keep.append(v)
        vias[n] = sorted(set(keep))
    return tracks, vias, pads

def stitch_vias(tracks, vias, pads):
    return []

def build_geom(tracks, vias, pads):
    G = {'pads': [], 'tracks': [], 'vias': [], 'pour': {}}
    for (ref, pn), (x, y, nm) in pads.items():
        G['pads'].append(dict(ref=ref, pin=pn, net=nm, x=x, y=y, geom=pad_geom(ref, pn, x, y), drill=D.parts[ref]['pad'][2]))
    for n, tl in tracks.items():
        # merge collinear continuous segments
        for l, a, b in tl:
            G['tracks'].append(dict(net=n, layer=l, a=a, b=b, w=route.width(n), geom=LineString([a, b]).buffer(route.width(n) / 2, 16)))
    for net, a, bb, w, land in D.FIXED:
        n = next((n for n, ps in D.nets.items() if net in ps), None) if net else None
        G['tracks'].append(dict(net=n, layer=0, a=a, b=bb, w=w, land=land, geom=LineString([a, bb]).buffer(w / 2, 16)))
    for n, vl in vias.items():
        for v in vl: G['vias'].append(dict(net=n, x=v[0], y=v[1], geom=Point(*v).buffer(VIA_D / 2, 24)))
    return G

def make_pour(G, extra_gnd_vias=()):
    board = box(0.5, 0.5, BW - 0.5, BH - 0.5)
    pours = {}
    for l in (0, 1):
        obst = []
        for p in G['pads']:
            if p['net'] != 'GND' and p['net'] is not None: obst.append(p['geom'].buffer(0.3, 16))
            elif p['net'] is None: obst.append(p['geom'].buffer(0.3, 16))
        for t in G['tracks']:
            if t['layer'] == l: obst.append(t['geom'].buffer(0.3, 16))
        for v in G['vias']: obst.append(v['geom'].buffer(0.3, 16))
        for (hx, hy) in D.HOLES: obst.append(Point(hx, hy).buffer(D.HOLE_D / 2 + 0.5, 32))
        # thermal reliefs on GND pads: clear a ring, then add spokes
        therm = []; spokes = []
        for p in G['pads']:
            if p['net'] == 'GND':
                r = D.parts[p['ref']]['pad'][1] / 2
                therm.append(Point(p['x'], p['y']).buffer(r + 0.3, 24))
                for ang in (0, 90, 180, 270):
                    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                    spokes.append(LineString([(p['x'], p['y']), (p['x'] + dx * (r + 0.45), p['y'] + dy * (r + 0.45))]).buffer(0.25, cap_style=2))
        for v in G['vias']:
            pass
        pour = board.difference(unary_union(obst + therm)).union(unary_union(spokes) if spokes else Polygon()).difference(unary_union(obst))
        pour = pour.intersection(board)
        # drop slivers < 0.25 mm wide (open/close)
        pour = pour.buffer(-0.12, 8).buffer(0.12, 8)
        pours[l] = pour
    return pours

def parts_of(g):
    if g.is_empty: return []
    return list(g.geoms) if hasattr(g, 'geoms') else [g]

def connectivity(G, pours):
    objs = []   # (net, layer(s), geom)
    for i, p in enumerate(G['pads']): objs.append(dict(net=p['net'], layers=(0, 1), geom=p['geom'], tag=f"pad {p['ref']}.{p['pin']}"))
    for v in G['vias']: objs.append(dict(net=v['net'], layers=(0, 1), geom=v['geom'], tag='via'))
    for t in G['tracks']: objs.append(dict(net=t['net'], layers=(t['layer'],), geom=t['geom'], tag='track'))
    for l, pr in pours.items():
        for pg in parts_of(pr): objs.append(dict(net='GND?', layers=(l,), geom=pg, tag='pour'))
    par = list(range(len(objs)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for l in (0, 1):
        idx = [i for i, o in enumerate(objs) if l in o['layers']]
        tree = STRtree([objs[i]['geom'] for i in idx])
        for a_i, i in enumerate(idx):
            for b_i in tree.query(objs[i]['geom']):
                j = idx[int(b_i)]
                if j > i and objs[i]['geom'].intersects(objs[j]['geom']): par[f(i)] = f(j)
    comps = {}
    for i, o in enumerate(objs): comps.setdefault(f(i), []).append(i)
    issues = []
    for c, mem in comps.items():
        nets = {objs[i]['net'] for i in mem if objs[i]['tag'].startswith('pad') or objs[i]['tag'] in ('via', 'track')}
        nets.discard(None)
        if len(nets) > 1: issues.append(('SHORT', sorted(nets), [objs[i]['tag'] for i in mem if objs[i]['tag'].startswith('pad')]))
    # each net: all pads in one component
    byref = {}
    for i, o in enumerate(objs):
        if o['tag'].startswith('pad'): byref[o['tag'][4:]] = f(i)
    for n, ps in D.nets.items():
        comp = {byref[p] for p in ps}
        if len(comp) > 1:
            groups = {}
            for p in ps: groups.setdefault(byref[p], []).append(p)
            issues.append(('OPEN', n, list(groups.values())))
    return issues

def drc(G, pours):
    """different-net clearance on each layer (copper-to-copper, no pour: pour is built with its own clearance)"""
    bad = []
    items = []
    for p in G['pads']: items.append((p['net'] or p['ref'] + p['pin'], (0, 1), p['geom'], f"pad {p['ref']}.{p['pin']}"))
    for v in G['vias']: items.append((v['net'], (0, 1), v['geom'], 'via'))
    for t in G['tracks']: items.append((t['net'], (t['layer'],), t['geom'], 'track'))
    for l in (0, 1):
        idx = [it for it in items if l in it[1]]
        geoms = [it[2] for it in idx]; tree = STRtree(geoms)
        for i, it in enumerate(idx):
            for j in tree.query(it[2].buffer(CLR - 1e-3)):
                j = int(j)
                if j <= i: continue
                o = idx[j]
                if o[0] == it[0]: continue
                d = it[2].distance(o[2])
                if d < CLR - 2e-3: bad.append((l, it[3], o[3], round(d, 3), it[0], o[0]))
    for (hx, hy) in D.HOLES:
        hg = Point(hx, hy).buffer(D.HOLE_D / 2 + 0.45)
        for it in items:
            if it[2].intersects(hg): bad.append(('HOLE', it[3]))
    # edge clearance
    edge = box(0.3, 0.3, BW - 0.3, BH - 0.3)
    for it in items:
        if not edge.contains(it[2]): bad.append(('EDGE', it[3]))
    return bad
