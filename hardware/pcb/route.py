import heapq, math, random
import design as D
S = D.U / 4.0           # routing grid 0.635 mm
NX, NY = int(D.BW / S) + 1, int(D.BH / S) + 1
CLR, W_SIG, W_PWR = 0.2, 0.3, 0.4
VIA_D, VIA_DR = 0.8, 0.4
EDGE = 0.75             # track centre keep-out from board edge
POWER = {'3V3', '12V_RAW', '12V_FUSED', '12V_PROT', '5V_REG', '5V'}
NETS = [n for n in D.nets if n != 'GND']

def width(n): return W_PWR if n in POWER else W_SIG
def cell(x, y): return (round(x / S), round(y / S))
def pos(i, j): return (i * S, j * S)

def build(order, seed=0):
    netid = {n: k for k, n in enumerate(D.nets)}; GND = netid['GND']
    own = [[[-1] * NY for _ in range(NX)] for _ in range(2)]   # -1 free, -2 blocked for all
    def mark(l, i, j, k):
        if not (0 <= i < NX and 0 <= j < NY): return
        o = own[l][i][j]
        own[l][i][j] = k if o in (-1, k) else -2
    # board edge
    for l in (0, 1):
        for i in range(NX):
            for j in range(NY):
                x, y = pos(i, j)
                if x < EDGE or y < EDGE or x > D.BW - EDGE or y > D.BH - EDGE: own[l][i][j] = -2
    pads = {}
    for ref, c in D.parts.items():
        for pn, g in c['pins'].items():
            nm = next((n for n, ps in D.nets.items() if f'{ref}.{pn}' in ps), None)
            x, y = D.xy(g); pads[(ref, pn)] = (x, y, nm)
            k = netid[nm] if nm else -2
            R = c['pad'][1] / 2 + CLR + 0.2
            ri = int(R / S) + 1; ci, cj = cell(x, y)
            for di in range(-ri, ri + 1):
                for dj in range(-ri, ri + 1):
                    px, py = pos(ci + di, cj + dj)
                    if math.hypot(px - x, py - y) < R - 1e-6:
                        for l in (0, 1): mark(l, ci + di, cj + dj, k)
    from shapely.geometry import LineString
    for net, a, b, w, land in D.FIXED:
        k = netid[net.split('.')[0] and next(n for n, ps in D.nets.items() if net in ps)] if net else -2
        g = LineString([a, b]).buffer(w / 2 + CLR + 0.2)
        x0, y0, x1, y1 = g.bounds
        for i in range(int(x0 / S) - 1, int(x1 / S) + 2):
            for j in range(int(y0 / S) - 1, int(y1 / S) + 2):
                if g.contains(__import__('shapely.geometry', fromlist=['Point']).Point(*pos(i, j))): mark(0, i, j, k)
    for (hx, hy) in D.HOLES:
        R = D.HOLE_D / 2 + 0.5 + 0.2; ri = int(R / S) + 1; ci, cj = cell(hx, hy)
        for di in range(-ri, ri + 1):
            for dj in range(-ri, ri + 1):
                px, py = pos(ci + di, cj + dj)
                if math.hypot(px - hx, py - hy) < R:
                    for l in (0, 1): mark(l, ci + di, cj + dj, -2)
    return netid, own, pads, mark, GND

def route_all(order, seed=0, via_cost=8, turn=0.3):
    netid, own, pads, mark, GND = build(order)
    rnd = random.Random(seed)
    tracks = {n: [] for n in NETS}; vias = {n: [] for n in NETS}
    for n in order:
        k = netid[n]; pins = [(r, p) for r, p in (s.split('.') for s in D.nets[n])]
        cells = [cell(*pads[(r, p)][:2]) for r, p in pins]
        tree = {(l, *cells[0]) for l in (0, 1)}          # through-hole pad is on both layers
        left = cells[1:]
        # nearest-first
        while left:
            left.sort(key=lambda c: min(abs(c[0] - t[1]) + abs(c[1] - t[2]) for t in tree))
            tgt = left.pop(0); targets = {(l, *tgt) for l in (0, 1)}
            path = astar(own, k, tree, targets, via_cost, turn, rnd)
            if not path: return None
            # commit
            for a, b in zip(path, path[1:]):
                if a[0] == b[0]: tracks[n].append((a[0], pos(a[1], a[2]), pos(b[1], b[2])))
                else:
                    vias[n].append(pos(a[1], a[2]))
                    for dl in (0, 1):
                        for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): mark(dl, a[1] + di, a[2] + dj, k)
            for c in path:
                tree.add(c); mark(c[0], c[1], c[2], k)
        # reserve own-net cells (already marked)
    return tracks, vias, pads

def astar(own, k, src, tgt, via_cost, turn, rnd):
    def free(l, i, j):
        if not (0 <= i < NX and 0 <= j < NY): return False
        o = own[l][i][j]; return o == -1 or o == k
    tg = {(c[1], c[2]) for c in tgt}
    def h(i, j): return min(abs(i - a) + abs(j - b) for a, b in tg) if len(tg) < 4 else min(abs(i - a) + abs(j - b) for a, b in tg)
    pq = []; best = {}; prev = {}
    for s in src:
        heapq.heappush(pq, (h(s[1], s[2]), 0.0, s, None)); best[(s, None)] = 0.0
    while pq:
        f, g, s, d = heapq.heappop(pq)
        if s in tgt: 
            path = [s]; key = (s, d)
            while key in prev: key = prev[key]; path.append(key[0])
            return path[::-1]
        if best.get((s, d), 1e18) < g - 1e-9: continue
        l, i, j = s
        for dd, (di, dj) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            ni, nj = i + di, j + dj
            if not free(l, ni, nj): continue
            ng = g + 1 + (turn if d is not None and d != dd else 0) + rnd.random() * 0.01
            ns = (l, ni, nj); key = (ns, dd)
            if ng < best.get(key, 1e18):
                best[key] = ng; prev[key] = (s, d)
                heapq.heappush(pq, (ng + h(ni, nj), ng, ns, dd))
        # via
        ol = 1 - l
        if free(ol, i, j) and all(free(x, i + di, j + dj) or True for x in (0, 1) for di, dj in ((0, 0),)):
            ok = all(free(x, i + di, j + dj) for x in (0, 1) for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
            if ok:
                ns = (ol, i, j); key = (ns, None); ng = g + via_cost
                if ng < best.get(key, 1e18):
                    best[key] = ng; prev[key] = (s, d)
                    heapq.heappush(pq, (ng + h(i, j), ng, ns, None))
    return None

def solve(tries=60):
    base = sorted(NETS, key=lambda n: (-len(D.nets[n]) if n in ('3V3',) else 0))
    rnd = random.Random(1)
    order = list(NETS)
    for t in range(tries):
        res = route_all(order, seed=t)
        if res: return res, order
        # promote unrouted-ish: shuffle
        rnd.shuffle(order)
    return None, None
