"""Rev 1 input board: parts, placement and netlist for the PCB (all through-hole, 2 layers, 70 x 50 mm)."""
U = 2.54
BW, BH = 70.0, 50.0
OX = (BW - 26 * U) / 2.0      # lattice (0,0) in board mm
OY = 1.5
def xy(g): return (OX + g[0] * U, OY + g[1] * U)

# pad specs: (shape, size, drill)
RES  = ('c', 1.8, 0.9); DIO = ('c', 1.8, 0.9); D41 = ('c', 2.0, 1.2); D15 = ('c', 2.4, 1.3)
CAP  = ('c', 1.8, 0.9); PTC = ('c', 2.0, 1.1); TERM = ('c', 2.6, 1.4); HDR = ('c', 1.7, 1.0); SIP = ('c', 1.9, 1.0)
parts = {}   # ref -> dict(value, fp, pins{name:(gx,gy)}, pad, sq=set of square pins, body=(gx0,gy0,gx1,gy1), pol=...)
def add(ref, value, fp, pins, pad, sq=(), body=None, mark=None):
    parts[ref] = dict(value=value, fp=fp, pins=pins, pad=pad, sq=set(sq), body=body, mark=mark)

chan = [dict(n=1, nm='VANE', b=12, d='D1'), dict(n=2, nm='WIND', b=6, d='D2'), dict(n=3, nm='RAIN', b=0, d='D3')]
for c in chan:
    n, b = c['n'], c['b']
    add(f'TB{n}', f'{c["nm"]} in', 'Phoenix 1935161 2-pos 5.08', {'N': (1, b + 1), 'G': (1, b + 3)}, TERM, sq=['N'],
        body=(-0.5, b, 2.5, b + 4))
    add(f'R{3+n}', '1k', 'axial 7.62', {'A': (4, b + 1), 'B': (7, b + 1)}, RES, body=(4.6, b + .5, 6.4, b + 1.5))
    add(f'R{n}', '10k', 'axial 7.62', {'B': (4, b + 3), 'A': (7, b + 3)}, RES, body=(4.6, b + 2.5, 6.4, b + 3.5))
    add(f'C{n}', '100nF', 'radial 5.08', {'A': (9, b + 1), 'B': (9, b + 3)}, CAP, body=(8.4, b + 1.4, 9.6, b + 2.6))
    add(f'CLU{n}', 'BAT85', 'DO-35 7.62', {'A': (11, b + 1), 'K': (11, b + 4)}, DIO, sq=['K'], body=(10.6, b + 1.6, 11.4, b + 3.4))
    add(f'CLD{n}', 'BAT85', 'DO-35 7.62', {'K': (12, b + 1), 'A': (12, b + 4)}, DIO, sq=['K'], body=(11.6, b + 1.6, 12.4, b + 3.4))
# vane divider 3 x 10k in series along the bottom row
add('R7', '10k', 'axial 7.62', {'A': (3, 17), 'B': (6, 17)}, RES, body=(3.6, 16.6, 5.4, 17.4))
add('R8', '10k', 'axial 7.62', {'A': (7, 17), 'B': (10, 17)}, RES, body=(7.6, 16.6, 9.4, 17.4))
add('R9', '10k', 'axial 7.62', {'A': (11, 17), 'B': (14, 17)}, RES, body=(11.6, 16.6, 13.4, 17.4))
# XIAO ESP32-C3 on two 1x7 female headers
L = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6']; R = ['5V', 'GND', '3V3', 'D10', 'D9', 'D8', 'D7']
xp = {n: (16, 17 - i) for i, n in enumerate(L)}; xp.update({n: (23, 17 - i) for i, n in enumerate(R)})
add('U2', 'XIAO ESP32-C3', '2 x 1x7 socket 2.54, 17.78 apart', xp, HDR, sq=['D0'], body=(15.4, 10.4, 23.6, 19.0))
add('J2', 'I2C out', 'header 1x4 2.54', {'3V3': (17, 9), 'GND': (18, 9), 'SDA': (19, 9), 'SCL': (20, 9)}, HDR, sq=['3V3'], body=(16.5, 8.5, 20.5, 9.5))
add('J1', '12 V in', 'Phoenix 1935161 2-pos 5.08', {'+': (15, 3), '-': (17, 3)}, TERM, sq=['+'], body=(14.4, 1.2, 18.0, 4.4))
add('F1', 'RXEF020', 'PTC radial 5.08', {'A': (15, 6), 'B': (17, 6)}, PTC, body=(14.6, 5.4, 17.4, 6.6))
add('TVS', 'P6KE18A', 'DO-15 10.16', {'K': (19, 8), 'A': (19, 4)}, D15, sq=['K'], body=(18.4, 4.4, 19.6, 7.6))
add('D1', '1N5819', 'DO-41 7.62', {'A': (20, 6), 'K': (23, 6)}, D41, sq=['K'], body=(20.6, 5.55, 22.4, 6.45))
add('C7', '100nF', 'radial 5.08', {'A': (21, 3), 'B': (21, 1)}, CAP, body=(20.4, 1.4, 21.6, 2.6))
add('C8', '47uF 25V', 'radial 2.54 d6.3', {'A': (23, 3), 'B': (24, 3)}, CAP, sq=['A'], body=(22.4, 2.0, 24.6, 4.0))
add('U1', 'R-78E5.0-0.5', 'SIP3 2.54', {'VIN': (24, 8), 'GND': (25, 8), 'VOUT': (26, 8)}, SIP, sq=['VIN'], body=(23.5, 5.5, 26.6, 8.6))
add('C9', '100nF', 'radial 2.54', {'A': (24, 10), 'B': (25, 10)}, CAP, body=(23.8, 9.7, 25.2, 10.3))
add('C10', '47uF 10V', 'radial 5.08', {'A': (26, 4), 'B': (26, 2)}, CAP, sq=['A'], body=(25.2, 1.4, 26.8, 4.6))
add('D2', '1N5819', 'DO-41 7.62', {'A': (26, 10), 'K': (26, 13)}, D41, sq=['K'], body=(25.55, 10.6, 26.45, 12.4))
add('C11', '47uF 3V3', 'radial 2.54', {'A': (25, 15), 'B': (26, 15)}, CAP, sq=['A'], body=(24.5, 14.3, 26.6, 15.7))
add('C12', '100nF', 'radial 2.54', {'A': (25, 17), 'B': (26, 17)}, CAP, body=(24.8, 16.6, 26.2, 17.4))

nets = {}
def net(n, *p): nets[n] = list(p)
for c in chan:
    n = c['n']; d = c['d']
    net(f'NODE{n}', f'TB{n}.N', f'R{3+n}.A', f'R{n}.B')
    net(f'PIN{n}', f'R{3+n}.B', f'C{n}.A', f'CLU{n}.A', f'CLD{n}.K', f'U2.{d}')
nets['NODE1'].append('R7.A')
net('VANE_A', 'R7.B', 'R8.A'); net('VANE_B', 'R8.B', 'R9.A')
net('3V3', *[f'R{n}.A' for n in (1, 2, 3)], *[f'CLU{n}.K' for n in (1, 2, 3)], 'U2.3V3', 'C11.A', 'C12.A', 'J2.3V3')
net('GND', *[f'TB{n}.G' for n in (1, 2, 3)], *[f'C{n}.B' for n in (1, 2, 3)], *[f'CLD{n}.A' for n in (1, 2, 3)], 'R9.B', 'U2.GND',
    'J1.-', 'TVS.A', 'C7.B', 'C8.B', 'U1.GND', 'C10.B', 'C9.B', 'C11.B', 'C12.B', 'J2.GND')
net('SDA', 'U2.D4', 'J2.SDA'); net('SCL', 'U2.D5', 'J2.SCL')
net('12V_RAW', 'J1.+', 'F1.A')
net('12V_FUSED', 'F1.B', 'TVS.K', 'D1.A')
net('12V_PROT', 'D1.K', 'C8.A', 'C7.A', 'U1.VIN')
net('5V_REG', 'U1.VOUT', 'C10.A', 'C9.A', 'D2.A')
net('5V', 'D2.K', 'U2.5V')

def pin_xy(ref, pin): return xy(parts[ref]['pins'][pin])

HOLES = [(4.5, 46.0), (36.3, 30.2), (58.5, 23.0)]   # #4-40 mounting holes, NPTH
HOLE_D = 3.3   # #4-40 free-fit clearance hole (0.130 in)
