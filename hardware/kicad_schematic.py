"""Generate a connected KiCad 8 schematic (.kicad_sch + PDF) for the Rev 1 input board from pcb/design.py.

Components are joined with real wires, junction dots and power symbols (GND, 3V3, 5V). A few net labels keep the PCB net names
(NODE1, PIN1, 12V_PROT, ...). The script proves the drawing correct: it rebuilds connectivity from the wire geometry and compares it
with the PCB netlist.

Run:  python3 kicad_schematic.py   -> kicad/met_station_input_rev1.kicad_sch, .kicad_pro, schematic_preview.png, schematic PDF
"""
import os, sys, uuid, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pcb'))
import design as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'kicad'); os.makedirs(OUT, exist_ok=True)
NAME = 'met_station_input_rev1'
ROOT = str(uuid.UUID('6b1f2d0e-5a41-4f0c-9d77-3c2e8a9b1001'))
_n = [0]
def uid():
    _n[0] += 1
    return str(uuid.uuid5(uuid.UUID(ROOT), str(_n[0])))
G = 1.27
def sn(v): return round(round(v / G) * G, 3)
def r3(v): return round(v, 3)

# ------------------------------------------------------------------ library symbols (lib coordinates, y up)
SYM = {}
def two_pin(top, bot, y=3.81, ln=1.27): return {'1': (top, 0, y, 270, ln), '2': (bot, 0, -y, 90, ln)}
def horiz(a, b, x=3.81, ln=1.27): return {'1': (a, -x, 0, 0, ln), '2': (b, x, 0, 180, ln)}
SYM['R'] = dict(ref='R', g=[('rect', -1.016, -2.54, 1.016, 2.54)], pins=two_pin('~', '~'), hide=True)
SYM['RH'] = dict(ref='R', g=[('rect', -2.54, -1.016, 2.54, 1.016)], pins=horiz('~', '~'), hide=True)
SYM['PTCH'] = dict(ref='F', g=[('rect', -2.54, -1.016, 2.54, 1.016), ('poly', [(-2.54, -1.9), (-1.27, -1.9), (1.27, 1.9), (2.54, 1.9)])], pins=horiz('~', '~'), hide=True)
SYM['C'] = dict(ref='C', g=[('poly', [(-1.905, 0.635), (1.905, 0.635)]), ('poly', [(-1.905, -0.635), (1.905, -0.635)])],
                pins={'1': ('~', 0, 3.175, 270, 2.54), '2': ('~', 0, -3.175, 90, 2.54)}, hide=True)
SYM['CP'] = dict(ref='C', g=[('rect', -1.905, 0.254, 1.905, 0.635, 1), ('poly', [(-1.905, -0.635), (1.905, -0.635)]),
                             ('poly', [(-2.8, 1.5), (-2.0, 1.5)]), ('poly', [(-2.4, 1.1), (-2.4, 1.9)])],
                 pins={'1': ('+', 0, 3.175, 270, 2.54), '2': ('-', 0, -3.175, 90, 2.54)}, hide=True)
def dgfx(kind):
    g = [('poly', [(-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)])]
    g.append(('poly', [(-1.27, -1.27), (1.27, -1.27)]) if kind == 'D' else ('poly', [(-0.762, -0.762), (-1.27, -1.27), (1.27, -1.27), (0.762, -1.778)]))
    return g
for k in ('D', 'DZ', 'TVS'):
    SYM[k] = dict(ref='D', g=dgfx(k), pins={'1': ('K', 0, -3.81, 90, 2.54), '2': ('A', 0, 3.81, 270, 2.54)}, hide=True)
SYM['DH'] = dict(ref='D', g=[('poly', [(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)]), ('poly', [(1.27, 1.27), (1.27, -1.27)])],
                 pins={'1': ('K', 3.81, 0, 180, 2.54), '2': ('A', -3.81, 0, 0, 2.54)}, hide=True)
SYM['TERM2R'] = dict(ref='J', g=[('rect', 0, -5.08, 2.54, 5.08)], pins={'1': ('1', 5.08, 2.54, 180, 2.54), '2': ('2', 5.08, -2.54, 180, 2.54)}, hide=False)
SYM['JST4'] = dict(ref='J', g=[('rect', -2.54, -10.16, 0, 10.16)],
                   pins={'1': ('GND', -5.08, 7.62, 0, 2.54), '2': ('3V3', -5.08, 2.54, 0, 2.54), '3': ('SDA', -5.08, -2.54, 0, 2.54), '4': ('SCL', -5.08, -7.62, 0, 2.54)}, hide=False)
SYM['REG'] = dict(ref='U', g=[('rect', -5.08, -5.08, 5.08, 5.08)],
                  pins={'1': ('VIN', -7.62, 2.54, 0, 2.54), '2': ('GND', 0, -7.62, 90, 2.54), '3': ('VOUT', 7.62, 2.54, 180, 2.54)}, hide=False)
_xl = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']; _xr = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']
_xp = {}
for i, n in enumerate(_xl): _xp[str(i + 1)] = (n, -10.16, 7.62 - 2.54 * i, 0, 2.54)
for i, n in enumerate(_xr): _xp[str(14 - i)] = (n, 10.16, 7.62 - 2.54 * i, 180, 2.54)
SYM['XIAO'] = dict(ref='U', g=[('rect', -7.62, -10.16, 7.62, 10.16)], pins=_xp, hide=False)
SYM['TP'] = dict(ref='TP', g=[('poly', [(0, 1.6), (0.8, 0.8), (0, 0), (-0.8, 0.8), (0, 1.6)])], pins={'1': ('1', 0, -2.54, 90, 2.54)}, hide=True)
PWR = {'GND': dict(g=[('poly', [(0, 0), (0, -0.8)]), ('poly', [(-1.27, -0.8), (1.27, -0.8)]), ('poly', [(-0.76, -1.4), (0.76, -1.4)]), ('poly', [(-0.25, -2.0), (0.25, -2.0)])]),
       '3V3': dict(g=[('poly', [(0, 0), (0, 1.27)]), ('poly', [(-0.76, 1.27), (0.76, 1.27), (0, 2.54), (-0.76, 1.27)])]),
       '5V':  dict(g=[('poly', [(0, 0), (0, 1.27)]), ('poly', [(-0.76, 1.27), (0.76, 1.27), (0, 2.54), (-0.76, 1.27)])])}

# ------------------------------------------------------------------ placement
placed = {}
wires, junctions, labels, powers, ncs, notes, boxes = [], [], [], [], [], [], []
def place(ref, sym, x, y, rot=0, pins=None, value=None):
    p = D.parts[ref]
    placed[ref] = dict(sym=sym, x=sn(x), y=r3(y) if sym in ('C', 'CP') else sn(y), rot=rot, pins=pins, value=value or p['value'], package=p['fp'], dk='')
def pm(a='A', b='B'): return {a: '1', b: '2'}
def rot_pt(rot, px, py): return (px, py) if rot == 0 else (-px, -py)
def pin_geom(ref, num):
    pl = placed[ref]; name, px, py, ang, ln = SYM[pl['sym']]['pins'][num]
    dx, dy = rot_pt(pl['rot'], px, py)
    a = (ang + (180 if pl['rot'] == 180 else 0)) % 360
    ox, oy = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[a]
    return r3(pl['x'] + dx), r3(pl['y'] - dy), ox, oy, name
def P_(ref, pin):
    pl = placed[ref]; x, y, _, _, _ = pin_geom(ref, pl['pins'][pin]); return (x, y)
def W(*pts):
    pts = [(r3(x), r3(y)) for x, y in pts]
    for a, b in zip(pts, pts[1:]):
        if a != b: wires.append((a, b))
def J(x, y): junctions.append((r3(x), r3(y)))
def LBL(name, x, y, just='left bottom'): labels.append((name, r3(x), r3(y), just))
def PW(kind, x, y): powers.append((kind, r3(x), r3(y)))

XS = dict(tb=22, jn=46, rs=70, xp=92, xu=104, xd=116, xt=128)
XIAO_X, XIAO_Y = sn(250), sn(127)
place('U2', 'XIAO', XIAO_X, XIAO_Y, 0, {n: str(i + 1) for i, n in enumerate(_xl)} | {n: str(14 - i) for i, n in enumerate(_xr)})
ydl = {n: P_('U2', n)[1] for n in ('D1', 'D2', 'D3')}
xl = P_('U2', 'D1')[0]
YS = {1: sn(57), 2: ydl['D2'], 3: sn(176)}
AX = {1: sn(140), 3: sn(152)}
jn, xrs, xp, xu, xd, xt = (sn(XS[k]) for k in ('jn', 'rs', 'xp', 'xu', 'xd', 'xt'))
for n in (1, 2, 3):
    y = YS[n]; d = f'D{n}'
    place(f'TB{n}', 'TERM2R', XS['tb'], y + 2.54, 0, {'N': '1', 'G': '2'})
    place(f'R{n}', 'R', jn, y - 7.62, 0, pm())
    place(f'R{3+n}', 'RH', xrs, y, 0, pm())
    place(f'C{n}', 'C', xp, y + 3.175, 0, pm())
    place(f'CLU{n}', 'D', xu, y - 3.81, 180, {'K': '1', 'A': '2'})
    place(f'CLD{n}', 'D', xd, y + 3.81, 180, {'K': '1', 'A': '2'})
    tn, tg = P_(f'TB{n}', 'N'), P_(f'TB{n}', 'G')
    W(tn, (jn, y)); J(jn, y)
    W(P_(f'R{n}', 'B'), (jn, y)); PW('3V3', *P_(f'R{n}', 'A'))
    W((jn, y), P_(f'R{3+n}', 'A'))
    LBL(f'NODE{n}', jn + 3.81, y)
    pe = P_(f'R{3+n}', 'B')
    if n == 2: W(pe, (xl, y))
    else:      W(pe, (AX[n], y), (AX[n], ydl[d]), (xl, ydl[d]))
    LBL(f'PIN{n}', xp + 3.81, y)
    for xx in (xp, xu, xd): J(xx, y)
    PW('GND', *P_(f'C{n}', 'B')); PW('3V3', *P_(f'CLU{n}', 'K')); PW('GND', *P_(f'CLD{n}', 'A'))
    W(tg, (tg[0], tg[1] + 2.54)); PW('GND', tg[0], tg[1] + 2.54)
y1 = YS[1]
place('R7', 'R', jn, y1 + 10.16, 0, pm()); place('R8', 'R', jn, y1 + 20.32, 0, pm()); place('R9', 'R', jn, y1 + 30.48, 0, pm())
W((jn, y1), P_('R7', 'A')); W(P_('R7', 'B'), P_('R8', 'A')); W(P_('R8', 'B'), P_('R9', 'A'))
PW('GND', *P_('R9', 'B'))
LBL('VANE_A', jn, (P_('R7', 'B')[1] + P_('R8', 'A')[1]) / 2); LBL('VANE_B', jn, (P_('R8', 'B')[1] + P_('R9', 'A')[1]) / 2)
place('TP1', 'TP', xt, y1 - 2.54, 0, {'1': '1'}); J(xt, y1)

for n in ('D0', 'D6', 'D10', 'D9', 'D8', 'D7'): ncs.append(P_('U2', n))
p5, pg, p3 = P_('U2', '5V'), P_('U2', 'GND'), P_('U2', '3V3')
W(p5, (p5[0] + 5.08, p5[1])); PW('5V', p5[0] + 5.08, p5[1])
W(pg, (pg[0] + 2.54, pg[1])); PW('GND', pg[0] + 2.54, pg[1])
c11x, c12x, endx = sn(p3[0] + 12.7), sn(p3[0] + 22.86), sn(p3[0] + 33.02)
W(p3, (endx, p3[1])); PW('3V3', endx, p3[1]); J(c11x, p3[1]); J(c12x, p3[1])
place('C11', 'CP', c11x, p3[1] + 3.175, 0, pm(), value='47uF 10V'); place('C12', 'C', c12x, p3[1] + 3.175, 0, pm())
PW('GND', *P_('C11', 'B')); PW('GND', *P_('C12', 'B'))
sd, sc = P_('U2', 'D4'), P_('U2', 'D5')
W(sd, (sd[0] - 5.08, sd[1])); LBL('SDA', sd[0] - 5.08, sd[1], 'right bottom')
W(sc, (sc[0] - 5.08, sc[1])); LBL('SCL', sc[0] - 5.08, sc[1], 'right bottom')
for ref, yy in (('J2', sn(88)), ('J3', sn(150))):
    place(ref, 'JST4', sn(372), yy, 0, {'GND': '1', '3V3': '2', 'SDA': '3', 'SCL': '4'})
    g_, v_, s_, c_ = (P_(ref, k) for k in ('GND', '3V3', 'SDA', 'SCL'))
    W(g_, (g_[0] - 3.81, g_[1])); PW('GND', g_[0] - 3.81, g_[1])
    W(v_, (v_[0] - 10.16, v_[1])); PW('3V3', v_[0] - 10.16, v_[1])
    W(s_, (s_[0] - 7.62, s_[1])); LBL('SDA', s_[0] - 7.62, s_[1], 'right bottom')
    W(c_, (c_[0] - 7.62, c_[1])); LBL('SCL', c_[0] - 7.62, c_[1], 'right bottom')

yR = sn(247)
place('J1', 'TERM2R', 26, yR + 2.54, 0, {'+': '1', '-': '2'})
place('F1', 'PTCH', 52, yR, 0, pm()); xj_t = sn(64); place('TVS', 'TVS', xj_t, yR + 3.81, 180, {'K': '1', 'A': '2'})
place('D1', 'DH', 84, yR, 0, {'K': '1', 'A': '2'})
xj7, xj8 = sn(100), sn(112)
place('C7', 'C', xj7, yR + 3.175, 0, pm()); place('C8', 'CP', xj8, yR + 3.175, 0, pm())
place('U1', 'REG', 134, yR + 2.54, 0, {'VIN': '1', 'GND': '2', 'VOUT': '3'})
xj9, xj10, xj3 = sn(166), sn(178), sn(190)
place('C9', 'C', xj9, yR + 3.175, 0, pm()); place('C10', 'CP', xj10, yR + 3.175, 0, pm())
place('D3', 'DZ', xj3, yR + 3.81, 180, {'K': '1', 'A': '2'})
place('D2', 'DH', 212, yR, 0, {'A': '2', 'K': '1'})
jp, jm = P_('J1', '+'), P_('J1', '-')
W(jp, P_('F1', 'A')); LBL('12V_RAW', jp[0] + 3.81, yR)
W(jm, (jm[0], jm[1] + 2.54)); PW('GND', jm[0], jm[1] + 2.54)
W(P_('F1', 'B'), P_('D1', 'A')); J(xj_t, yR); LBL('12V_FUSED', xj_t - 6.35, yR)
W(P_('TVS', 'K'), (xj_t, yR)); PW('GND', *P_('TVS', 'A'))
W(P_('D1', 'K'), P_('U1', 'VIN')); J(xj7, yR); J(xj8, yR); LBL('12V_PROT', xj7 - 7.62, yR)
PW('GND', *P_('C7', 'B')); PW('GND', *P_('C8', 'B')); PW('GND', *P_('U1', 'GND'))
W(P_('U1', 'VOUT'), P_('D2', 'A')); J(xj9, yR); J(xj10, yR); J(xj3, yR); LBL('5V_REG', sn(150), yR)
PW('GND', *P_('C9', 'B')); PW('GND', *P_('C10', 'B')); PW('GND', *P_('D3', 'A'))
d2k = P_('D2', 'K'); W(d2k, (d2k[0] + 5.08, d2k[1])); PW('5V', d2k[0] + 5.08, d2k[1])

def box(x0, y0, x1, y1): boxes.append((x0, y0, x1, y1))
def note(s, x, y, size=1.8, bold=False): notes.append((s, x, y, size, bold))
box(14, 26, 176, 208); note('SENSOR INPUTS (SparkFun SEN-15901)', 18, 32, 2.2, True)
note('Each input: screw terminal, 1k series resistor, 100 nF to GND, BAT85 diodes clamp to 3V3 and GND.', 18, 36)
note('Wind and rain are reed switches to GND with a 10k pull-up. The vane is a resistor network (R7-R9, 30k, added across the vane).', 18, 40)
note('WIND VANE > XIAO D1 (GPIO3, ADC)', 18, YS[1] - 20, 1.5, True)
note('ANEMOMETER > XIAO D2 (GPIO4)', 18, YS[2] - 17, 1.5, True)
note('RAIN GAUGE > XIAO D3 (GPIO5)', 18, YS[3] - 17, 1.5, True)
note('TP1 = optional ADS1115 A0 pad', xt + 3, y1 - 5.5, 1.3)
box(184, 26, 412, 208); note('XIAO ESP32-C3 AND I2C', 188, 32, 2.2, True)
note('D4 = SDA, D5 = SCL. J2 and J3 are Qwiic / STEMMA QT ports in parallel (cable pin order GND, 3V3, SDA, SCL).', 188, 37.5)
note('3V3 decoupling (C11, C12) sits on the XIAO 3V3 pin.', 188, 42)
box(14, 216, 412, 284); note('12 V INPUT AND 5 V SUPPLY', 18, 222, 2.2, True)
note('J1 > F1 PTC (200 mA, 72 V) > TVS P6KE36A (30.8 V stand-off, 49.9 V clamp) > D1 reverse-polarity diode > C7 / C8 > U1 R-78HB5.0-0.5 (9-72 V in, 5 V out).', 18, 227.5)
note('D3 5.6 V zener clamps the 5 V rail if U1 fails. D2 (1N5819) keeps USB 5 V from backfeeding U1. Do not connect USB and 12 V together without D2 fitted.', 18, 232)

DK = {'U1': '945-1061-ND', 'F1': 'RXEF020HF-ND', 'TVS': 'P6KE36ALFCT-ND', 'D1': '1N5819-TPCT-ND', 'D2': '1N5819-TPCT-ND', 'D3': '1N4734AFS-ND',
      'U2': '1597-113991054-ND', 'J2': '455-SM04B-SRSS-TBCT-ND', 'J3': '455-SM04B-SRSS-TBCT-ND', 'C8': 'P19534CT-ND'}
for r in placed:
    if r.startswith('CL'): DK[r] = 'BAT85S-TAPCT-ND'
    if r.startswith('TB') or r == 'J1': DK[r] = '277-1667-ND'
    if r in ('R1', 'R2', 'R3', 'R7', 'R8', 'R9'): DK[r] = '13-MFR25SFBE52-10K-ND'
    if r in ('R4', 'R5', 'R6'): DK[r] = '1.0KQBK-ND'
    placed[r]['dk'] = DK.get(r, '')

# ------------------------------------------------------------------ connectivity proof (from the drawn geometry only)
pin_pos = {}
for ref, pl in placed.items():
    inv = {v: k for k, v in (pl['pins'] or {}).items()}
    for num in SYM[pl['sym']]['pins']:
        x, y, *_ = pin_geom(ref, num)
        pin_pos.setdefault((x, y), []).append((ref, inv.get(num)))
parent = {}
def find(a):
    parent.setdefault(a, a)
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
def union(a, b): parent[find(a)] = find(b)
def on_seg(pt, a, b):
    (x, y), (x0, y0), (x1, y1) = pt, a, b
    if abs(x0 - x1) < 1e-6 and abs(x - x0) < 1e-6 and min(y0, y1) - 1e-6 <= y <= max(y0, y1) + 1e-6: return True
    if abs(y0 - y1) < 1e-6 and abs(y - y0) < 1e-6 and min(x0, x1) - 1e-6 <= x <= max(x0, x1) + 1e-6: return True
    return False
for i, (a, b) in enumerate(wires):
    union(('w', i), ('p', a)); union(('w', i), ('p', b))
pts = set(pin_pos) | {(x, y) for _, x, y, _ in labels} | {(x, y) for _, x, y in powers} | set(junctions)
for pt in pts:
    for i, (a, b) in enumerate(wires):
        if on_seg(pt, a, b): union(('w', i), ('p', pt))
# wire ends lying on another wire only connect where a junction dot is drawn (as KiCad draws them)
jset = set(junctions)
for i, (a, b) in enumerate(wires):
    for j, (c, d) in enumerate(wires):
        if i == j: continue
        for pt in (a, b):
            if pt in jset and on_seg(pt, c, d): union(('w', i), ('w', j))
names = {}
for name, x, y, _ in labels: names.setdefault(name, []).append(find(('p', (x, y))))
for kind, x, y in powers: names.setdefault(kind, []).append(find(('p', (x, y))))
for nme, roots in names.items():
    for r_ in roots[1:]: union(roots[0], r_)
groups = {}
for pt, lst in pin_pos.items():
    for ref, pn in lst: groups.setdefault(find(('p', pt)), set()).add(f'{ref}.{pn}')
errs = []
nc_pins = {f'U2.{n}' for n in ('D0', 'D6', 'D10', 'D9', 'D8', 'D7')}
want = {nn: set(pl) for nn, pl in D.nets.items()}
allwant = {p for w in want.values() for p in w}
for nn, w in want.items():
    hits = [s for s in groups.values() if w & s]
    if len(hits) != 1 or hits[0] != w: errs.append(f'net {nn}: want {sorted(w)}; got {[sorted(h) for h in hits]}')
for s in groups.values():
    extra = s - allwant - nc_pins
    if extra: errs.append(f'unexpected pins {sorted(extra)}')
# each label / power name must sit on the net with that name
rootname = {}
for nme, roots in names.items():
    for r_ in roots: rootname.setdefault(find(r_), set()).add(nme)
for nn, w in want.items():
    for root, s in groups.items():
        if w & s and rootname.get(root) and rootname[root] != {nn}: errs.append(f'net {nn} labelled {sorted(rootname[root])}')
print('parts', len(placed), 'wires', len(wires), 'junctions', len(set(junctions)), 'power symbols', len(powers), 'labels', len(labels), 'no-connects', len(ncs))
print('connectivity check vs PCB netlist:', 'OK, all', len(want), 'nets match' if not errs else errs)
if errs: sys.exit(1)

# ------------------------------------------------------------------ s-expression output
def f(v): return ('%.3f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'
def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
FONT = '(effects (font (size 1.27 1.27)))'
def gfx_lines(gl):
    o = []
    for g in gl:
        if g[0] == 'rect':
            fl = g[5] if len(g) > 5 else 0
            o.append(f'(rectangle (start {f(g[1])} {f(g[2])}) (end {f(g[3])} {f(g[4])}) (stroke (width 0.254) (type default)) (fill (type {"outline" if fl else "none"})))')
        else:
            o.append('(polyline (pts ' + ' '.join(f'(xy {f(x)} {f(y)})' for x, y in g[1]) + ') (stroke (width 0.254) (type default)) (fill (type none)))')
    return o
def lib_symbol(key):
    s = SYM[key]
    o = [f'(symbol {q("WX:" + key)} (pin_names (offset 0.5){" hide" if s["hide"] else ""}) (exclude_from_sim no) (in_bom yes) (on_board yes)',
         f'(property "Reference" {q(s["ref"])} (at 2.5 0 0) (effects (font (size 1.27 1.27)) (justify left)))',
         f'(property "Value" {q(key)} (at 2.5 -2.5 0) (effects (font (size 1.27 1.27)) (justify left)))',
         '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'(symbol {q(key + "_0_1")}'] + gfx_lines(s['g']) + [')', f'(symbol {q(key + "_1_1")}']
    for num, (name, x, y, ang, ln) in s['pins'].items():
        o.append(f'(pin passive line (at {f(x)} {f(y)} {ang}) (length {f(ln)}) (name {q(name)} {FONT}) (number {q(num)} {FONT}))')
    o += [')', ')']
    return '\n    '.join(o)
def lib_power(key):
    o = [f'(symbol {q("WX:" + key)} (power) (pin_names (offset 0) hide) (exclude_from_sim no) (in_bom no) (on_board no)',
         '(property "Reference" "#PWR" (at 0 -3.8 0) (effects (font (size 1.27 1.27)) hide))',
         f'(property "Value" {q(key)} (at 0 3.8 0) (effects (font (size 1.27 1.27))))',
         '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'(symbol {q(key + "_0_1")}'] + gfx_lines(PWR[key]['g']) + [')', f'(symbol {q(key + "_1_1")}',
         f'(pin power_in line (at 0 0 {270 if key == "GND" else 90}) (length 0) hide (name {q(key)} {FONT}) (number "1" {FONT}))', ')', ')']
    return '\n    '.join(o)

def txtpos(ref, pl):
    x, y, s = pl['x'], pl['y'], pl['sym']
    if s in ('R', 'C', 'CP', 'D', 'DZ', 'TVS'): return (x + 3.2, y - 1.4, 'left'), (x + 3.2, y + 1.4, 'left')
    if s in ('RH', 'PTCH'):                      return (x, y - 3.4, 'center'), (x, y + 4.6, 'center')
    if s == 'DH':                                return (x, y - 3.6, 'center'), (x, y + 4.8, 'center')
    if s == 'TERM2R':                            return (x - 2.5, y - 7.4, 'left'), (x - 2.5, y + 12.0, 'left')
    if s == 'JST4':                              return (x - 2.54, y - 12.7, 'left'), (x - 2.54, y + 13.6, 'left')
    if s == 'REG':                               return (x - 5.08, y - 8.0, 'left'), (x - 5.08, y + 10.5, 'left')
    if s == 'XIAO':                              return (x - 7.62, y - 12.7, 'left'), (x - 7.62, y + 13.6, 'left')
    return (x + 2.5, y - 1.5, 'left'), (x + 2.5, y + 1.5, 'left')

out = [f'(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0")\n  (uuid {q(ROOT)})\n  (paper "A3")',
       '  (title_block (title "Weather station input board, Rev 1") (date "2026-12-27") (rev "1")\n'
       '    (company "atoutdoors/met_station")\n'
       '    (comment 1 "XIAO ESP32-C3, SparkFun SEN-15901 wind/rain kit, I2C sensors on Qwiic ports")\n'
       '    (comment 2 "Generated from hardware/pcb/design.py. Net names match the PCB netlist."))',
       '  (lib_symbols\n    ' + '\n    '.join([lib_symbol(k) for k in SYM] + [lib_power(k) for k in PWR]) + '\n  )']
for ref, pl in placed.items():
    s = SYM[pl['sym']]
    (rx, ry, rj), (vx, vy, vj) = txtpos(ref, pl)
    jf = lambda j: '' if j == 'center' else f' (justify {j})'
    o = [f'  (symbol (lib_id {q("WX:" + pl["sym"])}) (at {f(pl["x"])} {f(pl["y"])} {pl["rot"]}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(uid())})',
         f'    (property "Reference" {q(ref)} (at {f(rx)} {f(ry)} 0) (effects (font (size 1.27 1.27)){jf(rj)}))',
         f'    (property "Value" {q(pl["value"])} (at {f(vx)} {f(vy)} 0) (effects (font (size 1.27 1.27)){jf(vj)}))',
         '    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (property "Package" {q(pl["package"])} (at 0 0 0) (effects (font (size 1.27 1.27)) hide))']
    if pl['dk']: o.append(f'    (property "DigiKey" {q(pl["dk"])} (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    for num in s['pins']: o.append(f'    (pin {q(num)} (uuid {q(uid())}))')
    o.append(f'    (instances (project {q(NAME)} (path {q("/" + ROOT)} (reference {q(ref)}) (unit 1)))))')
    out.append('\n'.join(o))
for i, (kind, x, y) in enumerate(powers):
    ty = y + 3.4 if kind == 'GND' else y - 3.2
    out.append(f'  (symbol (lib_id {q("WX:" + kind)}) (at {f(x)} {f(y)} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid {q(uid())})\n'
               f'    (property "Reference" {q("#PWR%03d" % (i + 1))} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
               f'    (property "Value" {q(kind)} (at {f(x)} {f(ty)} 0) (effects (font (size 1.27 1.27))))\n'
               '    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
               '    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
               f'    (pin "1" (uuid {q(uid())}))\n'
               f'    (instances (project {q(NAME)} (path {q("/" + ROOT)} (reference {q("#PWR%03d" % (i + 1))}) (unit 1)))))')
for (a, b) in wires:
    out.append(f'  (wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid {q(uid())}))')
for (x, y) in sorted(set(junctions)):
    out.append(f'  (junction (at {f(x)} {f(y)}) (diameter 0) (color 0 0 0 0) (uuid {q(uid())}))')
for (x, y) in ncs:
    out.append(f'  (no_connect (at {f(x)} {f(y)}) (uuid {q(uid())}))')
for name, x, y, just in labels:
    out.append(f'  (label {q(name)} (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(uid())}))')
for (x0, y0, x1, y1) in boxes:
    out.append(f'  (rectangle (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid {q(uid())}))')
for (s, x, y, size, bold) in notes:
    out.append(f'  (text {q(s)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" bold" if bold else ""}) (justify left bottom)) (uuid {q(uid())}))')
out.append('  (sheet_instances (path "/" (page "1")))')
out.append(')')
open(os.path.join(OUT, NAME + '.kicad_sch'), 'w').write('\n'.join(out) + '\n')
pro = {"meta": {"filename": NAME + ".kicad_pro", "version": 1}, "schematic": {"drawing": {"default_text_size": 1.27}}, "sheets": [[ROOT, "Root"]], "text_variables": {}}
open(os.path.join(OUT, NAME + '.kicad_pro'), 'w').write(json.dumps(pro, indent=2))
try:
    from kiutils.schematic import Schematic
    s_ = Schematic.from_file(os.path.join(OUT, NAME + '.kicad_sch'))
    print('kiutils parsed:', len(s_.schematicSymbols), 'symbols,', len(s_.labels), 'labels,', len(s_.junctions), 'junctions,', len(s_.graphicalItems), 'wires')
except Exception as e:
    print('kiutils parse failed:', repr(e)); sys.exit(1)

# ------------------------------------------------------------------ preview PNG / PDF
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(16.54, 11.69), dpi=130)
ax.set_xlim(0, 420); ax.set_ylim(297, 0); ax.set_aspect('equal'); ax.axis('off')
ax.add_patch(plt.Rectangle((5, 5), 410, 287, fill=False, ec='#880000', lw=1))
RED, GRN, BLU, TXT = '#8a0000', '#008000', '#0000b4', '#005050'
for (x0, y0, x1, y1) in boxes: ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec='#999999', lw=0.8, ls='--'))
for (s, x, y, size, bold) in notes: ax.text(x, y, s, fontsize=size * 3.6, color='#222222', ha='left', va='bottom', fontweight='bold' if bold else 'normal')
for (a, b) in wires: ax.plot([a[0], b[0]], [a[1], b[1]], color=GRN, lw=1.2, solid_capstyle='round')
for (x, y) in set(junctions): ax.plot([x], [y], 'o', color=GRN, ms=3.2)
for ref, pl in placed.items():
    sy = SYM[pl['sym']]
    for g in sy['g']:
        pts_ = [(g[1], g[2]), (g[3], g[2]), (g[3], g[4]), (g[1], g[4]), (g[1], g[2])] if g[0] == 'rect' else g[1]
        xs, ys = zip(*[(pl['x'] + rot_pt(pl['rot'], px, py)[0], pl['y'] - rot_pt(pl['rot'], px, py)[1]) for px, py in pts_])
        ax.plot(xs, ys, color=RED, lw=1.4)
    for num in sy['pins']:
        X, Y, ox, oy, nm = pin_geom(ref, num); ln = sy['pins'][num][4]
        ax.plot([X, X - ox * ln], [Y, Y - oy * ln], color=RED, lw=1.1)
        if not sy['hide']:
            ax.text(X - ox * (ln + 0.9), Y - oy * (ln + 0.9), nm, fontsize=5.5, color=TXT, ha='left' if ox < 0 else 'right' if ox > 0 else 'center', va='center')
    (rx, ry, rj), (vx, vy, vj) = txtpos(ref, pl)
    ax.text(rx, ry, ref, fontsize=6.8, color='#004400', ha=rj, va='center'); ax.text(vx, vy, pl['value'], fontsize=6.8, color='#004400', ha=vj, va='center')
for kind, x, y in powers:
    for g in PWR[kind]['g']:
        ax.plot([x + px for px, py in g[1]], [y - py for px, py in g[1]], color=RED, lw=1.3)
    ax.text(x, y + 3.6 if kind == 'GND' else y - 3.4, kind, fontsize=6.5, color='#004400', ha='center', va='center')
for name, x, y, just in labels:
    ax.text(x + (-0.5 if just.startswith('right') else 0.5), y - 0.3, name, fontsize=6.3, color=BLU, ha='right' if just.startswith('right') else 'left', va='bottom')
for (x, y) in ncs: ax.plot([x], [y], 'x', color=BLU, ms=4)
plt.subplots_adjust(0, 0, 1, 1)
plt.savefig(os.path.join(OUT, 'schematic_preview.png')); plt.savefig(os.path.join(OUT, 'Weather_station_input_board_schematic_Rev1.pdf')); plt.close()
print('done')
