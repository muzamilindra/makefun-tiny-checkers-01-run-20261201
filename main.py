import os, json, sys
from http.client import HTTPConnection
from urllib.parse import urlsplit

BUDGET = int(os.environ.get("CK_BUDGET", "20000"))

XY = [((i % 4) * 2 + (i >> 2 & 1), i >> 2) for i in range(32)]
IX = {(x, y): y * 4 + (x >> 1) for y in range(8) for x in range(8) if (x + y) % 2 == 0}
NM = []
for i, (x, y) in enumerate(XY):
    NM.append(tuple((dx, dy, IX.get((x + dx, y + dy)), IX.get((x + 2 * dx, y + 2 * dy)))
                    for dx in (-1, 1) for dy in (-1, 1)))
# per-square move tables by piece kind: men up / men down / kings
TB = []
TW = []
TK = []
for i, (x, y) in enumerate(XY):
    tb, tw, tk = [], [], []
    for dx, dy, a, c in NM[i]:
        if a is None:
            continue
        tk.append((a, c))
        if dy == 1:
            tb.append((a, c))
        else:
            tw.append((a, c))
    TB.append(tuple(tb))
    TW.append(tuple(tw))
    TK.append(tuple(tk))
CROWN = [7 if XY[i][1] == 0 else 0 if XY[i][1] == 7 else -1 for i in range(32)]

def parse(pos):
    f = pos.split()
    b = [{"b": 1, "B": 2, "w": -1, "W": -2}.get(c, 0) for c in f[0]]
    return b, (1 if f[1] == "b" else -1), int(f[2])

def chain(b, i, p, path, k):
    res = []
    for a, c in TK[i] if k else (TB[i] if p > 0 else TW[i]):
        if c is None:
            continue
        if b[a] * p < 0 and b[c] == 0:
            nb = b[:]
            nb[i] = 0
            nb[a] = 0
            cr = not k and XY[c][1] == (7 if p > 0 else 0)
            nb[c] = (2 if p > 0 else -2) if cr else p
            if cr:
                res.append((nb, path + (c,), 1))
            else:
                sub = chain(nb, c, p, path + (c,), k)
                res += sub if sub else [(nb, path + (c,), 1)]
    return res

def gen(b, s):
    caps = []
    steps = []
    for i in range(32):
        p = b[i]
        if p * s <= 0:
            continue
        k = abs(p) == 2
        cr0 = 7 if p > 0 else 0
        for a, c in TK[i] if k else (TB[i] if p > 0 else TW[i]):
            if c is not None and b[a] * p < 0 and b[c] == 0:
                nb = b[:]
                nb[i] = 0
                nb[a] = 0
                cr = not k and XY[c][1] == cr0
                nb[c] = (2 if p > 0 else -2) if cr else p
                if cr:
                    caps.append((nb, (i, c), 1))
                else:
                    sub = chain(nb, c, p, (i, c), k)
                    caps += sub if sub else [(nb, (i, c), 1)]
            elif b[a] == 0:
                nb = b[:]
                nb[i] = 0
                cr = not k and XY[a][1] == cr0
                nb[a] = (2 if p > 0 else -2) if cr else p
                steps.append((nb, (i, a), 0))
    return caps or steps

ADV = (0, 2, 5, 9, 14, 20, 27, 35)

def ev(b, s):
    sc = 0
    md = 0
    tot = 0
    for i in range(32):
        p = b[i]
        if p == 0:
            continue
        x, y = XY[i]
        tot += 1
        if p > 0:
            md += 1
            if p == 2:
                v = 168
                if 1 <= x <= 6 and 1 <= y <= 6:
                    v += 8
                if x == 0 or x == 7:
                    v -= 10
            else:
                v = 100 + ADV[y]
                if y == 0:
                    v += 10
                if x == 0 or x == 7:
                    v -= 9
                elif 1 <= x <= 6 and 2 <= y <= 4:
                    v += 5
            sc += v
        else:
            md -= 1
            if p == -2:
                v = 168
                if 1 <= x <= 6 and 1 <= y <= 6:
                    v += 8
                if x == 0 or x == 7:
                    v -= 10
            else:
                v = 100 + ADV[7 - y]
                if y == 7:
                    v += 10
                if x == 0 or x == 7:
                    v -= 9
                elif 1 <= x <= 6 and 3 <= y <= 5:
                    v += 5
            sc -= v
    sc += md * (24 - tot) // 5
    return (sc + 3) * s

MATE = 8000
INF = 99999

class Cut(Exception):
    pass

TT = {}
KILL = {}
HIST = {}
N = [0, 0]

def ab(b, s, d, a, be, quiet, ply):
    N[0] += 1
    if N[0] > N[1]:
        raise Cut
    if quiet >= 40:
        return 0
    key = (tuple(b), s)
    e = TT.get(key)
    ttm = None
    if e is not None:
        ttm = e[3]
        if e[0] >= d:
            f, v = e[1], e[2]
            if f == 0:
                return v
            if f == 1 and v >= be:
                return v
            if f == 2 and v <= a:
                return v
    ms = gen(b, s)
    if not ms:
        return -MATE + ply
    cap = ms[0][2]
    if d <= 0 and not cap:
        return ev(b, s)
    if len(ms) == 1:
        nb, path, c = ms[0]
        if c:
            return -ab(nb, -s, d, -be, -a, 1, ply + 1)
        return -ab(nb, -s, d - 1, -be, -a, quiet + 1, ply + 1)
    km = KILL.get(ply)
    ordm = []
    for nb, path, c in ms:
        v = 100 * c + (len(path) if c else 0)
        if path == ttm:
            v += 5000
        elif path == km:
            v += 400
        else:
            v += HIST.get(path, 0)
        ordm.append((v, nb, path, c))
    ordm.sort(key=lambda t: -t[0])
    best = -INF
    bm = None
    alpha0 = a
    first = True
    for v0, nb, path, c in ordm:
        q = 0 if c else quiet + 1
        if first:
            v = -ab(nb, -s, d - 1, -be, -a, q, ply + 1)
            first = False
        else:
            v = -ab(nb, -s, d - 1, -a - 1, -a, q, ply + 1)
            if a < v < be:
                v = -ab(nb, -s, d - 1, -be, -a, q, ply + 1)
        if v > best:
            best = v
            bm = path
            if v > a:
                a = v
                if a >= be:
                    if not c:
                        KILL[ply] = path
                        HIST[path] = HIST.get(path, 0) + d * d
                    break
    f = 0 if alpha0 < best < be else (1 if best >= be else 2)
    TT[key] = (d, f, best, bm)
    return best

def best(b, s, budget, nc):
    N[1] = budget
    N[0] = 0
    bst = None
    ms = gen(b, s)
    if len(ms) == 1:
        return ms[0][1]
    e = TT.get((tuple(b), s))
    if e is not None and e[3] is not None:
        ms = [m for m in ms if m[1] == e[3]] + [m for m in ms if m[1] != e[3]]
    for d in range(1, 40):
        try:
            a = -INF
            cur = None
            for nb, path, c in ms:
                N[0] += 1
                if N[0] > N[1]:
                    raise Cut
                v = -ab(nb, -s, d - 1, -INF, -a, 1 if c else nc + 1, 1)
                if v > a:
                    a = v
                    cur = (nb, path, c)
            bst = cur[1]
            ms = [cur] + [m for m in ms if m[1] != cur[1]]
        except Cut:
            break
    return bst

F = "abcdefgh"

def name(i):
    x, y = XY[i]
    return F[x] + str(y + 1)

def main():
    u = urlsplit(os.environ["MAKEFUN_ENV_URL"])
    c = HTTPConnection(u.hostname, u.port, timeout=60)
    H = {"content-type": "application/json"}
    def post(p, o):
        c.request("POST", p, json.dumps(o), H)
        r = c.getresponse()
        return json.loads(r.read())
    while True:
        g = post("/game", {})
        if g.get("status") == "done":
            break
        while g.get("status") == "your_move":
            b, s, nc = parse(g["position"])
            TT.clear(); KILL.clear(); HIST.clear()
            path = best(b, s, BUDGET, nc)
            mv = "".join(name(i) for i in path)
            if mv not in g["legal_moves"]:
                mv = g["legal_moves"][0]
            g = post("/move", {"game": g["game"], "move": mv})
        print("game %s: %s %s" % (g.get("game"), g.get("outcome"), g.get("reason")), file=sys.stderr)
    print("done %s/%s/%s" % (g.get("wins"), g.get("draws"), g.get("losses")), file=sys.stderr)

if __name__ == "__main__":
    main()
