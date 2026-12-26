import math
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import design as D
FP = FontProperties(family='DejaVu Sans', weight='bold')

def text_geom(s, x, y, h=1.0, rot=0, anchor='c'):
    tp = TextPath((0, 0), s, size=h, prop=FP)
    rings = [Polygon(p) for p in tp.to_polygons() if len(p) >= 3]
    g = Polygon()
    for r in sorted(rings, key=lambda r: -abs(r.area)):
        if not r.is_valid: r = r.buffer(0)
        g = g.symmetric_difference(r)
    minx, miny, maxx, maxy = g.bounds
    ox = {'c': (minx + maxx) / 2, 'l': minx, 'r': maxx}[anchor]
    g = affinity.translate(g, -ox, -(miny + maxy) / 2)
    g = affinity.scale(g, 1, -1, origin=(0, 0))      # board y points down
    if rot: g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)

LW = 0.15
def line(a, b, w=LW): return LineString([a, b]).buffer(w / 2, 4)
def rect(x0, y0, x1, y1, w=LW):
    return unary_union([line((x0, y0), (x1, y0), w), line((x1, y0), (x1, y1), w), line((x1, y1), (x0, y1), w), line((x0, y1), (x0, y0), w)])

def silk_geom():
    T = []; add = T.append
    def mm(ref):
        b = D.parts[ref]['body']; x0, y0 = D.xy((b[0], b[1])); x1, y1 = D.xy((b[2], b[3])); return x0, y0, x1, y1
    for ref, cc in D.CONN.items():
        cx = cc['cx']
        add(rect(cx - 3.0, 0.3, cx + 3.0, 4.5)); add(text_geom(ref + ' I2C', cx, 2.4, 0.9))
    add(text_geom('ADS', 44.45, 3.9, 0.8)); add(text_geom('A0', 44.45, 5.2, 0.8))
    for ref, c in D.parts.items():
        if not c['body']: continue
        x0, y0, x1, y1 = mm(ref); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, h = x1 - x0, y1 - y0
        if ref == 'U2':
            add(rect(x0, y0, x1, y1)); add(rect(cx - 5.5, y1 - 5.0, cx + 5.5, y1))      # USB-C shell outline at the bottom
            add(text_geom('XIAO ESP32-C3', cx, cy - 3.0, 1.0)); add(text_geom('USB-C', cx, y1 - 2.5, 0.9)); add(text_geom('U2', cx, cy - 5.5, 1.0))
            continue
        add(rect(x0, y0, x1, y1))
        if c['fp'].startswith('DO-'):          # cathode bar
            k = D.xy(c['pins']['K']); a = D.xy(c['pins']['A'])
            if abs(k[0] - a[0]) > abs(k[1] - a[1]):
                bx = x1 - 0.7 if k[0] > a[0] else x0 + 0.7; add(line((bx, y0), (bx, y1), 0.4))
            else:
                by = y1 - 0.7 if k[1] > a[1] else y0 + 0.7; add(line((x0, by), (x1, by), 0.4))
        if ref.startswith('TB'):
            add(text_geom(c['value'].split()[0], x0 + w - 1.4, cy, 1.1, rot=90))
            add(text_geom('SIG', x0 + 1.15, D.xy(c['pins']['N'])[1], 0.8)); add(text_geom('GND', x0 + 1.15, D.xy(c['pins']['G'])[1], 0.8))
            add(text_geom(ref, x0 + 1.6, cy, 0.9))
        elif ref == 'J1':
            add(text_geom('+12V', D.xy(c['pins']['+'])[0], y1 - 1.4, 0.9)); add(text_geom('GND', D.xy(c['pins']['-'])[0], y1 - 1.4, 0.9)); add(text_geom('J1', cx, y0 + 1.0, 0.9))
        elif ref == 'J2':
            for pn, g in c['pins'].items(): add(text_geom(pn, D.xy(g)[0], D.xy(g)[1] + 2.3, 0.75))
            add(text_geom('J2 I2C', x0 - 5.5, cy, 0.9))
        elif ref in ('CLU1', 'CLU2', 'CLU3', 'CLD1', 'CLD2', 'CLD3', 'TVS', 'D2'):
            o = 0.8 if ref == 'TVS' else 0.5; hh = 0.95 if ref == 'TVS' else 0.75
            dy = -0.6 if ref == 'D2' else 0.0
            add(text_geom(ref, cx - o, cy + dy, hh, rot=90)); add(text_geom(c['value'], cx + o, cy + dy, hh - 0.05, rot=90))
        elif ref in ('D1', 'D3'):
            add(text_geom(ref + ' ' + c['value'], cx, y1 + 1.1, 0.8))
        elif ref.startswith('R'):
            add(text_geom(ref + ' ' + c['value'], cx, cy, 0.85))
        elif ref.startswith('C'):
            v = c['value']
            if ref in ('C1', 'C2', 'C3', 'C7'):          # pads sit outside the body: two lines inside
                add(text_geom(ref, cx, cy - 0.85, 0.85)); add(text_geom(v, cx, cy + 0.85, 0.8))
            elif ref == 'C10':                              # one line above the outline, right aligned to the board edge
                add(text_geom(ref + ' ' + v, 69.3, y0 - 1.2, 0.8, anchor='r'))
            elif ref in ('C11', 'C12'):
                add(text_geom(ref + ' ' + v, 68.8, y1 + 1.1, 0.8, anchor='r'))
            else:                                           # C8, C9: one line below the outline
                add(text_geom(ref + ' ' + v, cx, y1 + 1.1, 0.8))
        else:
            add(text_geom(ref, cx, cy, 0.9 if len(ref) < 3 else 0.8))
        if ref in ('C8', 'C11', 'C10'):
            pxy = D.xy(c['pins']['A']); off = {'C8': (0, -2.1), 'C11': (0, -2.1), 'C10': (0, 2.0)}[ref]
            add(text_geom('+', pxy[0] + off[0], pxy[1] + off[1], 1.2))
    add(text_geom('WEATHER STATION INPUT BOARD', 44.0, 31.5, 1.0)) if False else None
    return T
