import json,os,sys
NB = []
for _i in range(32):
    _y = _i >> 2
    _x = 2 * (_i % 4) + (_y & 1)
    _ns = []
    for _dy in (1, -1):
        for _dx in (-1, 1):
            _nx, _ny = _x + _dx, _y + _dy
            _ns.append(_ny * 4 + (_nx >> 1) if 0 <= _nx < 8 and 0 <= _ny < 8 else -1)
    NB.append(tuple(_ns))
BIT = [1 << i for i in range(32)]
PROM = (0xF, 0xF0000000)
def gen(bm, bk, wm, wk, side):
    occ = bm | bk | wm | wk
    if side > 0:
        own, opp, prom, fwd = (bm, bk), wm | wk, PROM[1], (0, 1)
    else:
        own, opp, prom, fwd = (wm, wk), bm | bk, PROM[0], (2, 3)
    caps = []
    steps = []
    for king in (0, 1):
        p = own[king]
        dirs = (0, 1, 2, 3) if king else fwd
        while p:
            b = p & -p
            p ^= b
            i = b.bit_length() - 1
            for d in dirs:
                a = NB[i][d]
                if a < 0:
                    continue
                ab = BIT[a]
                if not (occ & ab):
                    if side > 0:
                        if king:
                            steps.append((bm, bk ^ b | ab, wm, wk, (i, a), 0))
                        elif ab & prom:
                            steps.append((bm ^ b, bk | ab, wm, wk, (i, a), 0))
                        else:
                            steps.append((bm ^ b | ab, bk, wm, wk, (i, a), 0))
                    elif king:
                        steps.append((bm, bk, wm, wk ^ b | ab, (i, a), 0))
                    elif ab & prom:
                        steps.append((bm, bk, wm ^ b, wk | ab, (i, a), 0))
                    else:
                        steps.append((bm, bk, wm ^ b | ab, wk, (i, a), 0))
                elif opp & ab:
                    c = NB[a][d]
                    if c >= 0 and not (occ & BIT[c]):
                        caps += _jump(bm, bk, wm, wk, side, i, a, c, king, (i, c))
    return caps if caps else steps
def _jump(bm, bk, wm, wk, side, i, a, c, king, path):
    if wm & BIT[a]:
        wm ^= BIT[a]
    elif wk & BIT[a]:
        wk ^= BIT[a]
    elif bm & BIT[a]:
        bm ^= BIT[a]
    else:
        bk ^= BIT[a]
    prom = PROM[1] if side > 0 else PROM[0]
    crowned = (not king) and (BIT[c] & prom)
    if side > 0:
        if king:
            bk ^= BIT[i]; bk |= BIT[c]
        elif crowned:
            bm ^= BIT[i]; bk |= BIT[c]
        else:
            bm ^= BIT[i]; bm |= BIT[c]
    else:
        if king:
            wk ^= BIT[i]; wk |= BIT[c]
        elif crowned:
            wm ^= BIT[i]; wk |= BIT[c]
        else:
            wm ^= BIT[i]; wm |= BIT[c]
    if crowned:
        return [(bm, bk, wm, wk, path, 1)]
    sub = _next(bm, bk, wm, wk, side, c, path, king)
    return sub if sub else [(bm, bk, wm, wk, path, 1)]
def _next(bm, bk, wm, wk, side, sq, path, king):
    occ = bm | bk | wm | wk
    opp = (wm | wk) if side > 0 else (bm | bk)
    prom = PROM[1] if side > 0 else PROM[0]
    out = []
    for d in (range(4) if king else ((0, 1) if side > 0 else (2, 3))):
        a = NB[sq][d]
        if a < 0 or not (opp & BIT[a]):
            continue
        c = NB[a][d]
        if c < 0 or occ & BIT[c]:
            continue
        if wm & BIT[a]:
            nwm = wm ^ BIT[a]
        else:
            nwm = wm
        if wk & BIT[a]:
            nwk = wk ^ BIT[a]
        else:
            nwk = wk
        if bm & BIT[a]:
            nbm = bm ^ BIT[a]
        else:
            nbm = bm
        if bk & BIT[a]:
            nbk = bk ^ BIT[a]
        else:
            nbk = bk
        crowned = (not king) and (BIT[c] & prom)
        if side > 0:
            if king:
                nbk ^= BIT[sq]; nbk |= BIT[c]
            elif crowned:
                nbm ^= BIT[sq]; nbk |= BIT[c]
            else:
                nbm ^= BIT[sq]; nbm |= BIT[c]
        else:
            if king:
                nwk ^= BIT[sq]; nwk |= BIT[c]
            elif crowned:
                nwm ^= BIT[sq]; nwk |= BIT[c]
            else:
                nwm ^= BIT[sq]; nwm |= BIT[c]
        if crowned:
            out.append((nbm, nbk, nwm, nwk, path + (c,), 1))
            continue
        sub = _next(nbm, nbk, nwm, nwk, side, c, path + (c,), king)
        out += sub if sub else [(nbm, nbk, nwm, nwk, path + (c,), 1)]
    return out
MIR = [(7 - (i >> 2)) * 4 + (i % 4) for i in range(32)]
START = "bbbbbbbbbbbb........wwwwwwwwwwww"
F = "abcdefgh"
def sqname(i):
    y = i >> 2
    return F[2 * (i % 4) + (y & 1)] + str(y + 1)
def parse(pos):
    f = pos.split()
    bm = bk = wm = wk = 0
    for i, c in enumerate(f[0]):
        if c == "b":
            bm |= BIT[i]
        elif c == "B":
            bk |= BIT[i]
        elif c == "w":
            wm |= BIT[i]
        elif c == "W":
            wk |= BIT[i]
    return bm, bk, wm, wk, (1 if f[1] == "b" else -1), int(f[2])
def build_eval(W):
    man = W[:32]
    king = W[32:64]
    wman = [man[MIR[i]] for i in range(32)]
    wking = [king[MIR[i]] for i in range(32)]
    MT = []
    KT = []
    WMT = []
    WKT = []
    for c in range(4):
        tm = [0] * 256
        tk = [0] * 256
        wm_ = [0] * 256
        wk_ = [0] * 256
        for m in range(1, 256):
            low = m & -m
            k = low.bit_length() - 1
            rest = m ^ low
            tm[m] = tm[rest] + man[8 * c + k]
            tk[m] = tk[rest] + king[8 * c + k]
            wm_[m] = wm_[rest] + wman[8 * c + k]
            wk_[m] = wk_[rest] + wking[8 * c + k]
        MT.append(tm); KT.append(tk); WMT.append(wm_); WKT.append(wk_)
    tempo = W[64]
    trade = W[65]
    def ev(bm, bk, wm, wk):
        v = (MT[0][bm & 255] + MT[1][(bm >> 8) & 255] + MT[2][(bm >> 16) & 255] + MT[3][bm >> 24]
             + KT[0][bk & 255] + KT[1][(bk >> 8) & 255] + KT[2][(bk >> 16) & 255] + KT[3][bk >> 24]
             - WMT[0][wm & 255] - WMT[1][(wm >> 8) & 255] - WMT[2][(wm >> 16) & 255] - WMT[3][wm >> 24]
             - WKT[0][wk & 255] - WKT[1][(wk >> 8) & 255] - WKT[2][(wk >> 16) & 255] - WKT[3][wk >> 24])
        tot = (bm | bk | wm | wk).bit_count()
        md = bm.bit_count() + bk.bit_count() - wm.bit_count() - wk.bit_count()
        return v + tempo + md * (24 - tot) // 5 * trade
    return ev
MATE = 30000
INF = 1 << 29
class Cut(Exception):
    pass
class Eng:
    def __init__(self, W):
        self.ev = build_eval(W)
        self.TT = {}
        self.KILL = {}
        self.HIST = {}
        self.nodes = 0
        self.limit = 0
    def ab(self, bm, bk, wm, wk, s, d, a, be, nc, ply):
        self.nodes += 1
        if self.nodes > self.limit:
            raise Cut
        if nc >= 40:
            return 0
        key = (bm, bk, wm, wk, s, nc)
        e = self.TT.get(key)
        ttm = None
        if e is not None:
            ttm = e[3]
            if e[0] >= d:
                f, v = e[1], e[2]
                if f == 0 or (f == 1 and v >= be) or (f == 2 and v <= a):
                    return v
        mvs = gen(bm, bk, wm, wk, s)
        if not mvs:
            return -MATE + ply
        if d <= 0 and not mvs[0][5]:
            return self.ev(bm, bk, wm, wk) * s
        if len(mvs) == 1:
            nbm, nbk, nwm, nwk, path, c = mvs[0]
            v = -self.ab(nbm, nbk, nwm, nwk, -s, d if c else d - 1, -be, -a,
                         0 if c else nc + 1, ply + 1)
            self.TT[key] = (d, 0, v, path)
            return v
        km = self.KILL.get(ply)
        hm = self.HIST
        order = []
        for m in mvs:
            nbm, nbk, nwm, nwk, path, c = m
            sc = 1000 * c + (len(path) if c else 0)
            if path == ttm:
                sc += 100000
            elif path == km:
                sc += 5000
            elif not c:
                sc += hm.get((s, path), 0)
            order.append((sc, m))
        order.sort(key=lambda z: -z[0])
        best = -INF
        bm_ = None
        a0 = a
        first = True
        for i, (sc, m) in enumerate(order):
            nbm, nbk, nwm, nwk, path, c = m
            q = 0 if c else nc + 1
            nd = d if c else d - 1
            if first:
                v = -self.ab(nbm, nbk, nwm, nwk, -s, nd, -be, -a, q, ply + 1)
                first = False
            else:
                r = 0
                if not c and d >= 3 and i >= 3 and path != km:
                    r = 1 if i < 8 else 2
                v = -self.ab(nbm, nbk, nwm, nwk, -s, nd - r, -a - 1, -a, q, ply + 1)
                if a < v < be:
                    v = -self.ab(nbm, nbk, nwm, nwk, -s, nd, -be, -a, q, ply + 1)
            if v > best:
                best = v
                bm_ = path
                if v > a:
                    a = v
                    if a >= be:
                        if not c:
                            self.KILL[ply] = path
                            hm[(s, path)] = hm.get((s, path), 0) + d * d
                        break
        flag = 0 if a0 < best < be else (1 if best >= be else 2)
        self.TT[key] = (d, flag, best, bm_)
        return best
    def best(self, bm, bk, wm, wk, s, budget, nc):
        self.nodes = 0
        self.limit = budget
        mvs = gen(bm, bk, wm, wk, s)
        if not mvs:
            return None
        if len(mvs) == 1:
            return mvs[0][4]
        e = self.TT.get((bm, bk, wm, wk, s, nc if nc else 0))
        if e is not None and e[3] is not None:
            mvs.sort(key=lambda m: 0 if m[4] == e[3] else 1)
        out = mvs[0][4]
        for d in range(1, 48):
            try:
                a = -INF
                cur = None
                for m in mvs:
                    self.nodes += 1
                    if self.nodes > self.limit:
                        raise Cut
                    nbm, nbk, nwm, nwk, path, c = m
                    v = -self.ab(nbm, nbk, nwm, nwk, -s, d - 1, -INF, -a,
                                 0 if c else nc + 1, 1)
                    if v > a:
                        a = v
                        cur = m
                if cur is None:
                    break
                out = cur[4]
                mvs = [cur] + [m for m in mvs if m != cur]
                if a > MATE - 200 or a < -MATE + 200:
                    break
            except Cut:
                break
        return out
import os, sys, json
from http.client import HTTPConnection
from urllib.parse import urlsplit
def main():
    u = urlsplit(os.environ["MAKEFUN_ENV_URL"])
    c = HTTPConnection(u.hostname, u.port, timeout=60)
    H = {"content-type": "application/json"}
    def post(p, o):
        c.request("POST", p, json.dumps(o), H)
        r = c.getresponse()
        return json.loads(r.read())
    budget = int(os.environ.get("CK_BUDGET", "24000"))
    E = Eng([101, 110, 110, 110, 102, 102, 102, 93, 96, 110, 110, 110, 114, 114, 114, 100, 105, 119, 119, 119, 120, 120, 120, 111, 118, 127, 127, 127, 135, 135, 135, 126, 158, 168, 168, 168, 176, 176, 176, 158, 158, 176, 176, 176, 176, 176, 176, 158, 158, 176, 176, 176, 176, 176, 176, 158, 158, 176, 176, 176, 168, 168, 168, 158, 3, 1])
    while True:
        g = post("/game", {})
        if g.get("status") == "done":
            print("done %s/%s/%s stop=%s" % (g.get("wins"), g.get("draws"), g.get("losses"), g.get("stop")), file=sys.stderr)
            break
        while g.get("status") == "your_move":
            bm, bk, wm, wk, s, nc = parse(g["position"])
            E.TT.clear(); E.KILL.clear(); E.HIST.clear()
            try:
                path = E.best(bm, bk, wm, wk, s, budget, nc)
            except Exception:
                path = None
            mv = "".join(sqname(i) for i in path) if path else g["legal_moves"][0]
            if mv not in g["legal_moves"]:
                mv = g["legal_moves"][0]
            g = post("/move", {"game": g["game"], "move": mv})
        print("game %s lvl %s %s %s clk_left %s" % (g.get("game"), g.get("level"),
              g.get("outcome"), g.get("reason"), g.get("clock_left_ms")), file=sys.stderr)
if os.environ.get("MAKEFUN_ENV_URL"):
    main()