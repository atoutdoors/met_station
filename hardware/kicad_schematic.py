"""Generate a KiCad 8 schematic (.kicad_sch) for the Rev 1 input board from pcb/design.py.

Every part pin gets a short wire stub and a net label, so connectivity is exactly the netlist in design.py.
Run:  python3 kicad_schematic.py      -> kicad/met_station_input_rev1.kicad_sch, .kicad_pro, schematic_preview.png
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

# ---------------------------------------------------------------- library symbols (lib coordinates, y up)
# each: graphics = list of ('rect',x0,y0,x1,y1) / ('poly',[(x,y)..],fill) ; pins = {number: (name, x, y, angle, length)}
def two_pin(top, bot, length=1.27, gy=3.81):
    return {'1': (top, 0, gy, 270, length), '2': (bot, 0, -gy, 90, length)}
SYM = {}
SYM['R'] = dict(ref='R', graphics=[('rect', -1.016, -2.54, 1.016, 2.54, 0)], pins=two_pin('~', '~'), hide_names=True)
SYM['PTC'] = dict(ref='F', graphics=[('rect', -1.016, -2.54, 1.016, 2.54, 0), ('poly', [(-1.78, -2.54), (-1.78, -1.27), (1.78, 1.27), (1.78, 2.54)], 0)],
                  pins=two_pin('~', '~'), hide_names=True)
SYM['C'] = dict(ref='C', graphics=[('poly', [(-1.905, 0.635), (1.905, 0.635)], 0), ('poly', [(-1.905, -0.635), (1.905, -0.635)], 0)],
                pins={'1': ('~', 0, 3.175, 270, 2.54), '2': ('~', 0, -3.175, 90, 2.54)}, hide_names=True)
SYM['CP'] = dict(ref='C', graphics=[('rect', -1.905, 0.254, 1.905, 0.635, 1), ('poly', [(-1.905, -0.635), (1.905, -0.635)], 0),
                                    ('poly', [(-2.8, 1.5), (-2.0, 1.5)], 0), ('poly', [(-2.4, 1.1), (-2.4, 1.9)], 0)],
                 pins={'1': ('+', 0, 3.175, 270, 2.54), '2': ('-', 0, -3.175, 90, 2.54)}, hide_names=True)
def diode_gfx(kind):
    g = [('poly', [(-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)], 0 if kind != 'D' else 0)]
    if kind == 'D':   g.append(('poly', [(-1.27, -1.27), (1.27, -1.27)], 0))
    else:             g.append(('poly', [(-0.762, -0.762), (-1.27, -1.27), (1.27, -1.27), (0.762, -1.778)], 0))   # zener / TVS bent bar
    return g
for k in ('D', 'DZ', 'TVS'):
    SYM[k] = dict(ref='D', graphics=diode_gfx(k), pins={'1': ('K', 0, -3.81, 90, 2.54), '2': ('A', 0, 3.81, 270, 2.54)}, hide_names=True)
SYM['TERM2'] = dict(ref='J', graphics=[('rect', -2.54, -5.08, 0, 5.08, 0)],
                    pins={'1': ('1', -5.08, 2.54, 0, 2.54), '2': ('2', -5.08, -2.54, 0, 2.54)}, hide_names=False)
SYM['JST4'] = dict(ref='J', graphics=[('rect', -2.54, -5.08, 0, 5.08, 0)],
                   pins={'1': ('GND', -5.08, 3.81, 0, 2.54), '2': ('3V3', -5.08, 1.27, 0, 2.54),
                         '3': ('SDA', -5.08, -1.27, 0, 2.54), '4': ('SCL', -5.08, -3.81, 0, 2.54)}, hide_names=False)
SYM['REG'] = dict(ref='U', graphics=[('rect', -5.08, -5.08, 5.08, 5.08, 0)],
                  pins={'1': ('VIN', -7.62, 2.54, 0, 2.54), '2': ('GND', 0, -7.62, 90, 2.54), '3': ('VOUT', 7.62, 2.54, 180, 2.54)}, hide_names=False)
_xl = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']; _xr = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']
_xp = {}
for i, n in enumerate(_xl): _xp[str(i + 1)] = (n, -10.16, 7.62 - 2.54 * i, 0, 2.54)
for i, n in enumerate(_xr): _xp[str(14 - i)] = (n, 10.16, 7.62 - 2.54 * i, 180, 2.54)
SYM['XIAO'] = dict(ref='U', graphics=[('rect', -7.62, -10.16, 7.62, 10.16, 0)], pins=_xp, hide_names=False)
SYM['TP'] = dict(ref='TP', graphics=[('poly', [(0, 0.8), (0.8, 0), (0, -0.8), (-0.8, 0), (0, 0.8)], 0)],
                 pins={'1': ('1', 0, 3.81, 270, 3.01)}, hide_names=True)

# ---------------------------------------------------------------- parts: ref -> (symbol, rotation, x, y, value, pin-name -> pin number)
P = D.parts
def pm2(a, b): return {a: '1', b: '2'}
placed = {}     # ref -> dict
def place(ref, sym, x, y, rot=0, pins=None, value=None, dk=''):
    p = P[ref]
    placed[ref] = dict(sym=sym, x=x, y=y, rot=rot, pins=pins, value=value or p['value'], package=p['fp'], dk=dk)

CH_X = dict(TB=34, Rup=62, Rs=86, C=110, CLU=132, CLD=152)
for n, y in ((1, 62), (2, 122), (3, 182)):
    place(f'TB{n}', 'TERM2', CH_X['TB'], y, 0, {'N': '1', 'G': '2'})
    place(f'R{n}', 'R', CH_X['Rup'], y, 0, pm2('A', 'B'))            # pull-up: A = 3V3, B = NODE
    place(f'R{3+n}', 'R', CH_X['Rs'], y, 0, pm2('A', 'B'))           # series: A = NODE, B = PIN
    place(f'C{n}', 'C', CH_X['C'], y, 0, pm2('A', 'B'))              # A = PIN, B = GND
    place(f'CLU{n}', 'D', CH_X['CLU'], y, 180, {'K': '1', 'A': '2'}) # K to 3V3 (top), A to PIN
    place(f'CLD{n}', 'D', CH_X['CLD'], y, 180, {'K': '1', 'A': '2'}) # K to PIN (top), A to GND
# vane divider and optional ADS pad
place('R7', 'R', 200, 62, 0, pm2('A', 'B')); place('R8', 'R', 224, 62, 0, pm2('A', 'B')); place('R9', 'R', 248, 62, 0, pm2('A', 'B'))
place('TP1', 'TP', 196, 130, 0, {'1': '1'})
# XIAO and I2C
place('U2', 'XIAO', 330, 100, 0, {n: str(i + 1) for i, n in enumerate(_xl)} | {n: str(14 - i) for i, n in enumerate(_xr)})
place('J2', 'JST4', 392, 76, 0, {'GND': '1', '3V3': '2', 'SDA': '3', 'SCL': '4'})
place('J3', 'JST4', 392, 116, 0, {'GND': '1', '3V3': '2', 'SDA': '3', 'SCL': '4'})
place('C11', 'CP', 300, 190, 0, pm2('A', 'B'), value='47uF 10V'); place('C12', 'C', 322, 190, 0, pm2('A', 'B'))
# 12 V input and 5 V supply
PY = 250
place('J1', 'TERM2', 34, PY, 0, {'+': '1', '-': '2'})
place('F1', 'PTC', 60, PY, 0, pm2('A', 'B'))
place('TVS', 'TVS', 82, PY, 180, {'K': '1', 'A': '2'})
place('D1', 'D', 104, PY, 0, {'K': '1', 'A': '2'})
place('C7', 'C', 126, PY, 0, pm2('A', 'B'))
place('C8', 'CP', 148, PY, 0, pm2('A', 'B'))
place('U1', 'REG', 188, PY, 0, {'VIN': '1', 'GND': '2', 'VOUT': '3'})
place('C9', 'C', 228, PY, 0, pm2('A', 'B'))
place('C10', 'CP', 250, PY, 0, pm2('A', 'B'))
place('D3', 'DZ', 272, PY, 180, {'K': '1', 'A': '2'})
place('D2', 'D', 294, PY, 0, {'K': '1', 'A': '2'})

DK = {'R': '13-MFR25SFBE52-10K-ND / 1.0KQBK-ND', 'U1': '945-1061-ND', 'F1': 'RXEF020HF-ND', 'TVS': 'P6KE36ALFCT-ND', 'D1': '1N5819-TPCT-ND', 'D2': '1N5819-TPCT-ND',
      'D3': '1N4734AFS-ND', 'U2': '1597-113991054-ND', 'J2': '455-SM04B-SRSS-TBCT-ND', 'J3': '455-SM04B-SRSS-TBCT-ND'}
for r in ('CLU1', 'CLD1', 'CLU2', 'CLD2', 'CLU3', 'CLD3'): DK[r] = 'BAT85S-TAPCT-ND'
for r in ('TB1', 'TB2', 'TB3', 'J1'): DK[r] = '277-1667-ND'
for r in placed: placed[r]['dk'] = DK.get(r, '')

# pin -> net
pin_net = {}
for nn, pl in D.nets.items():
    for rp in pl:
        r, p = rp.split('.', 1); pin_net[(r, p)] = nn
missing = [(r, p) for r in placed for p in (placed[r]['pins'] or {}) if (r, p) not in pin_net]
NC_OK = {('U2', n) for n in ('D0', 'D6', 'D10', 'D9', 'D8', 'D7')}

# ---------------------------------------------------------------- geometry
def rot_pt(rot, px, py):
    return (px, py) if rot == 0 else (-px, -py)
def pin_geom(ref, num):
    pl = placed[ref]; name, px, py, ang, ln = SYM[pl['sym']]['pins'][num]
    dx, dy = rot_pt(pl['rot'], px, py)
    X, Y = pl['x'] + dx, pl['y'] - dy
    a = (ang + (180 if pl['rot'] == 180 else 0)) % 360
    ox, oy = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[a]     # outward direction on screen (y down)
    return X, Y, ox, oy, name

# ---------------------------------------------------------------- s-expression output
def f(v): return ('%.3f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'
def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
FONT = '(effects (font (size 1.27 1.27)))'
def lib_symbol(key):
    s = SYM[key]; nm = f'WX:{key}'
    o = [f'(symbol {q(nm)} (pin_names (offset 0.5){" hide" if s["hide_names"] else ""}) (exclude_from_sim no) (in_bom yes) (on_board yes)']
    o.append(f'(property "Reference" {q(s["ref"])} (at 2.5 0 0) (effects (font (size 1.27 1.27)) (justify left)))')
    o.append(f'(property "Value" {q(key)} (at 2.5 -2.5 0) (effects (font (size 1.27 1.27)) (justify left)))')
    o.append('(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    o.append('(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    o.append(f'(symbol {q(key + "_0_1")}')
    for g in s['graphics']:
        if g[0] == 'rect':
            _, x0, y0, x1, y1, fl = g
            o.append(f'(rectangle (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)}) (stroke (width 0.254) (type default)) (fill (type {"outline" if fl else "none"})))')
        else:
            _, pts, fl = g
            o.append('(polyline (pts ' + ' '.join(f'(xy {f(x)} {f(y)})' for x, y in pts) + ') (stroke (width 0.254) (type default)) (fill (type none)))')
    o.append(')')
    o.append(f'(symbol {q(key + "_1_1")}')
    for num, (name, x, y, ang, ln) in s['pins'].items():
        o.append(f'(pin passive line (at {f(x)} {f(y)} {ang}) (length {f(ln)}) (name {q(name)} {FONT}) (number {q(num)} {FONT}))')
    o.append(')')
    o.append(')')
    return '\n    '.join(o)

out = []
out.append(f'(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0")\n  (uuid {q(ROOT)})\n  (paper "A3")')
out.append('  (title_block (title "Weather station input board, Rev 1") (date "2026-12-27") (rev "1")\n'
           '    (company "atoutdoors/met_station")\n'
           '    (comment 1 "XIAO ESP32-C3, SparkFun SEN-15901 wind/rain kit, I2C sensors on Qwiic ports")\n'
           '    (comment 2 "Generated from hardware/pcb/design.py. Net names match the PCB netlist."))')
out.append('  (lib_symbols\n    ' + '\n    '.join(lib_symbol(k) for k in SYM) + '\n  )')

def wire(x0, y0, x1, y1):
    return f'  (wire (pts (xy {f(x0)} {f(y0)}) (xy {f(x1)} {f(y1)})) (stroke (width 0) (type default)) (uuid {q(uid())}))'
def label(name, x, y, ox, oy):
    # text sits beyond the stub end, justified away from the wire
    if oy != 0:   ang, just = 0, 'left bottom'
    elif ox < 0:  ang, just = 0, 'right bottom'
    else:         ang, just = 0, 'left bottom'
    return f'  (label {q(name)} (at {f(x)} {f(y)} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(uid())}))'
def text(s, x, y, size=1.8, bold=False):
    return (f'  (text {q(s)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) '
            f'(effects (font (size {size} {size}){" bold" if bold else ""}) (justify left bottom)) (uuid {q(uid())}))')
def box(x0, y0, x1, y1):
    return (f'  (rectangle (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid {q(uid())}))')

body = []
labels_used = []
STUB = 3.81
for ref, pl in placed.items():
    s = SYM[pl['sym']]
    # reference / value text positions
    rx = pl['x'] + (4.5 if pl['sym'] not in ('TERM2', 'JST4', 'XIAO', 'REG') else (-7 if pl['sym'] in ('TERM2', 'JST4') else 0))
    ry = pl['y'] - (0 if pl['sym'] not in ('TERM2', 'JST4', 'XIAO', 'REG') else 0)
    if pl['sym'] in ('R', 'PTC'):         rx, ry, ja = pl['x'] + 2.5, pl['y'] - 1.3, 'left'
    elif pl['sym'] in ('C', 'CP'):        rx, ry, ja = pl['x'] + 3.5, pl['y'] - 1.3, 'left'
    elif pl['sym'] in ('D', 'DZ', 'TVS'): rx, ry, ja = pl['x'] + 3.5, pl['y'] - 1.3, 'left'
    elif pl['sym'] == 'TP':               rx, ry, ja = pl['x'] + 2.0, pl['y'] - 1.3, 'left'
    elif pl['sym'] == 'XIAO':             rx, ry, ja = pl['x'] - 7, pl['y'] - 12.5, 'left'
    elif pl['sym'] == 'REG':              rx, ry, ja = pl['x'] - 5, pl['y'] - 8.5, 'left'
    else:                                 rx, ry, ja = pl['x'] - 2.5, pl['y'] - 7.5, 'right'
    vx, vy = rx, ry + 2.6
    if pl['sym'] in ('XIAO', 'REG'): vy = pl['y'] + 12.5 if pl['sym'] == 'XIAO' else pl['y'] + 8.5
    if pl['sym'] in ('TERM2', 'JST4'): vy = ry + 2.6
    o = [f'  (symbol (lib_id {q("WX:" + pl["sym"])}) (at {f(pl["x"])} {f(pl["y"])} {pl["rot"]}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(uid())})',
         f'    (property "Reference" {q(ref)} (at {f(rx)} {f(ry)} 0) (effects (font (size 1.27 1.27)) (justify {ja})))',
         f'    (property "Value" {q(pl["value"])} (at {f(vx)} {f(vy)} 0) (effects (font (size 1.27 1.27)) (justify {ja})))',
         '    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (property "Package" {q(pl["package"])} (at 0 0 0) (effects (font (size 1.27 1.27)) hide))']
    if pl['dk']: o.append(f'    (property "DigiKey" {q(pl["dk"])} (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    for num in s['pins']: o.append(f'    (pin {q(num)} (uuid {q(uid())}))')
    o.append(f'    (instances (project {q(NAME)} (path {q("/" + ROOT)} (reference {q(ref)}) (unit 1)))))')
    body.append('\n'.join(o))
    # pin stubs + labels (only for pins that are in the design)
    inv = {v: k for k, v in (pl['pins'] or {}).items()}
    for num in s['pins']:
        X, Y, ox, oy, nm = pin_geom(ref, num)
        pn = inv.get(num)
        net_name = pin_net.get((ref, pn))
        if net_name is None:
            body.append(f'  (no_connect (at {f(X)} {f(Y)}) (uuid {q(uid())}))'); continue
        ex, ey = X + ox * STUB, Y + oy * STUB
        body.append(wire(X, Y, ex, ey)); body.append(label(net_name, ex, ey, ox, oy)); labels_used.append((ref, pn, net_name, ex, ey))

# section boxes and notes
notes = []
notes += [box(14, 28, 172, 214), text('SENSOR INPUTS (SparkFun SEN-15901)', 18, 33, 2.2, True)]
notes += [text('Each input: screw terminal, 1k series, 100 nF to GND, BAT85 clamps to 3V3 and GND.', 18, 38.5)]
notes += [text('Channels 2 (wind) and 3 (rain) are reed switches to GND with a 10k pull-up to 3V3. Channel 1 (vane) is a resistor network.', 18, 43.5)]
for n, y, nm, pin in ((1, 62, 'WIND VANE (XIAO D1 / GPIO3, ADC)', 'D1'), (2, 122, 'ANEMOMETER (XIAO D2 / GPIO4)', 'D2'), (3, 182, 'RAIN GAUGE (XIAO D3 / GPIO5)', 'D3')):
    notes.append(text(nm, 18, y - 14.5, 1.5, True))
notes += [box(180, 28, 268, 100), text('VANE DIVIDER', 184, 33, 2.2, True),
          text('R7+R8+R9 = 30k in parallel with R1 = 10k pull-up (equivalent 7.5k).', 184, 38.5),
          text('Vane resistor network is switched in at NODE1.', 184, 43.5)]
notes += [box(180, 104, 268, 140), text('OPTIONAL ADS1115 PAD', 184, 109, 2.2, True),
          text('TP1 = vane node after the 1k and 100 nF. Wire the ADS1115 A0 here.', 184, 114.5)]
notes += [box(276, 28, 410, 140), text('MICROCONTROLLER AND I2C', 280, 33, 2.2, True),
          text('XIAO ESP32-C3: D4 = SDA, D5 = SCL. J2 and J3 are Qwiic / STEMMA QT ports in parallel (cable pin order GND, 3V3, SDA, SCL).', 280, 38.5)]
notes += [box(276, 150, 410, 214), text('3V3 DECOUPLING', 280, 155, 2.2, True),
          text('Bulk and bypass capacitors on the XIAO 3V3 output.', 280, 160.5)]
notes += [box(14, 222, 410, 284), text('12 V INPUT AND 5 V SUPPLY', 18, 228, 2.2, True),
          text('J1 > F1 PTC (200 mA, 72 V) > TVS P6KE36A (30.8 V stand-off, 49.9 V clamp) > D1 reverse-polarity diode > C7/C8 > U1 R-78HB5.0-0.5 (9-72 V in, 5 V out).', 18, 233.5),
          text('D3 5.6 V zener clamps the 5 V rail if U1 fails. D2 (1N5819) isolates U1 from USB 5 V on the XIAO. Do not connect USB and 12 V without D2 fitted.', 18, 238.5)]
body += notes

# tidy up: dedupe hidden 'D0' etc. are NC
out += body
out.append(')')
sch = '\n'.join(out) + '\n'
open(os.path.join(OUT, NAME + '.kicad_sch'), 'w').write(sch)

pro = {"board": {"design_settings": {}}, "meta": {"filename": NAME + ".kicad_pro", "version": 1},
       "schematic": {"drawing": {"default_text_size": 1.27}}, "sheets": [[ROOT, "Root"]], "text_variables": {}}
open(os.path.join(OUT, NAME + '.kicad_pro'), 'w').write(json.dumps(pro, indent=2))

# ---------------------------------------------------------------- checks
errs = []
for (r, p) in missing:
    if (r, p) not in NC_OK: errs.append(f'pin without net: {r}.{p}')
# every net pin in design must appear on a placed label
got = {}
for r, pn, nn, x, y in labels_used: got.setdefault(nn, set()).add(f'{r}.{pn}')
for nn, pl in D.nets.items():
    want = {p for p in pl if p.split('.')[0] in placed}
    if want != got.get(nn, set()): errs.append(f'net {nn}: want {sorted(want)} got {sorted(got.get(nn, []))}')
skipped = [p for pl in D.nets.values() for p in pl if p.split('.')[0] not in placed]
print('parts placed', len(placed), 'labels', len(labels_used), 'unplaced net pins', skipped, 'errors', errs)
if errs: sys.exit(1)

# ---------------------------------------------------------------- round-trip parse with kiutils
try:
    from kiutils.schematic import Schematic
    s = Schematic.from_file(os.path.join(OUT, NAME + '.kicad_sch'))
    print('kiutils parsed:', len(s.schematicSymbols), 'symbols,', len(s.labels), 'labels,', len(s.graphicalItems), 'graphics')
except Exception as e:
    print('kiutils parse failed:', repr(e)); sys.exit(1)

# ---------------------------------------------------------------- preview png (simple renderer)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(21, 14.85), dpi=110)
ax.set_xlim(0, 420); ax.set_ylim(297, 0); ax.set_aspect('equal'); ax.axis('off')
ax.add_patch(plt.Rectangle((5, 5), 410, 287, fill=False, ec='#880000', lw=1))
import re
for it in s.graphicalItems:
    if type(it).__name__ == 'SchematicText' if False else False: pass
for ref, pl in placed.items():
    sy = SYM[pl['sym']]
    for g in sy['graphics']:
        if g[0] == 'rect':
            _, x0, y0, x1, y1, fl = g
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        else: pts = g[1]
        xs, ys = [], []
        for px, py in pts:
            dx, dy = rot_pt(pl['rot'], px, py); xs.append(pl['x'] + dx); ys.append(pl['y'] - dy)
        ax.plot(xs, ys, color='#800000', lw=1.3)
    for num in sy['pins']:
        X, Y, ox, oy, nm = pin_geom(ref, num)
        name, px, py, ang, ln = sy['pins'][num]
        dx, dy = rot_pt(pl['rot'], px, py)
        ax.plot([X, X - ox * ln], [Y, Y - oy * ln], color='#800000', lw=1)
        if not sy['hide_names']:
            ix, iy = X - ox * (ln + 0.8), Y - oy * (ln + 0.8)
            ax.text(ix, iy, nm, fontsize=5.5, color='#006464', ha='left' if ox < 0 else 'right' if ox > 0 else 'center', va='center')
    ax.text(pl['x'] + (3 if pl['sym'] not in ('XIAO', 'REG', 'TERM2', 'JST4') else 0), pl['y'] - (1.5 if pl['sym'] not in ('XIAO', 'REG', 'TERM2', 'JST4') else (13 if pl['sym'] == 'XIAO' else 9 if pl['sym'] == 'REG' else 7.5)),
            f"{ref}  {pl['value']}", fontsize=6.5, color='#004400', ha='left' if pl['sym'] not in ('TERM2', 'JST4') else 'right', va='bottom')
for ref, pn, nn, x, y in labels_used:
    pass
for ln in sch.split('\n'):
    m = re.match(r'\s*\(wire \(pts \(xy ([-\d.]+) ([-\d.]+)\) \(xy ([-\d.]+) ([-\d.]+)\)', ln)
    if m: ax.plot([float(m[1]), float(m[3])], [float(m[2]), float(m[4])], color='#008800', lw=1)
    m = re.match(r'\s*\(label "([^"]+)" \(at ([-\d.]+) ([-\d.]+) \d+\) .*justify ([a-z ]+)\)', ln)
    if m:
        x, y = float(m[2]), float(m[3]); right = m[4].startswith('right')
        ax.text(x + (-0.6 if right else 0.6), y, m[1], fontsize=6, color='#0000aa', ha='right' if right else 'left', va='bottom')
    m = re.match(r'\s*\(text "(.*)" \(exclude_from_sim no\) \(at ([-\d.]+) ([-\d.]+) 0\) \(effects \(font \(size ([\d.]+) ', ln)
    if m: ax.text(float(m[2]), float(m[3]), m[1], fontsize=float(m[4]) * 3.2, color='#333333', ha='left', va='bottom')
    m = re.match(r'\s*\(rectangle \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\) \(stroke \(width 0.2\)', ln)
    if m:
        x0, y0, x1, y1 = map(float, m.groups()); ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec='#999999', lw=0.8, ls='--'))
    m = re.match(r'\s*\(no_connect \(at ([-\d.]+) ([-\d.]+)\)', ln)
    if m: ax.plot([float(m[1])], [float(m[2])], 'x', color='#0000aa', ms=4)
plt.subplots_adjust(0, 0, 1, 1); plt.savefig(os.path.join(OUT, 'schematic_preview.png')); plt.savefig(os.path.join(OUT, 'Weather_station_input_board_schematic_Rev1.pdf')); plt.close()
print('done')
