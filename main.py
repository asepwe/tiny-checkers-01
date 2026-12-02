import json, os, sys, urllib.request as U, urllib.error as E
URL = os.environ.get("MAKEFUN_ENV_URL", "")
MATE = 100000
FULL = 0xFFFFFFFF
STEP = [-1]*128
JUMP = [-1]*128
for s in range(32):
    r, f = s//4, (s % 4)*2 + (s//4 % 2)
    for d, (dr, df) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
        r1, f1 = r+dr, f+df
        if 0 <= r1 < 8 and 0 <= f1 < 8:
            STEP[s*4+d] = r1*4 + (f1 >> 1)
            r2, f2 = r+2*dr, f+2*df
            if 0 <= r2 < 8 and 0 <= f2 < 8:
                JUMP[s*4+d] = r2*4 + (f2 >> 1)
BIT2SQ = {1 << i: i for i in range(32)}
JK = []
JM = [[], []]
SK = []
SM = [[], []]
NBM = [0]*32
FBM = [[0]*32, [0]*32]
for s in range(32):
    jk, sk = [], []
    jm = [[], []]
    sm = [[], []]
    for d in range(4):
        to = STEP[s*4+d]
        if to < 0: continue
        tb = 1 << to
        NBM[s] |= tb
        sk.append((tb, to))
        side = 0 if d < 2 else 1
        FBM[side][s] |= tb
        cr = 1024 if (to >= 28 if side == 0 else to < 4) else 0
        sm[side].append((tb, s | to << 5 | cr))
        land = JUMP[s*4+d]
        if land >= 0:
            jk.append((tb, 1 << land, land))
            jm[side].append((tb, 1 << land, land))
    JK.append(tuple(jk)); SK.append(tuple(sk))
    JM[0].append(tuple(jm[0])); JM[1].append(tuple(jm[1]))
    SM[0].append(tuple(sm[0])); SM[1].append(tuple(sm[1]))
CROWN = (0xF0000000, 0xF)
MPST = [0]*32
KPST = [0]*32
AHEAD = [[0]*32, [0]*32]
ADV = (0, 1, 3, 6, 10, 15, 21, 0)
RUN = (0, 0, 3, 8, 16, 28, 45)
for s in range(32):
    r, f = s//4, (s % 4)*2 + (s//4 % 2)
    m = ADV[r]
    if 2 <= r <= 5 and 2 <= f <= 5: m += 4
    if f == 0 or f == 7: m -= 2
    if r == 0: m += 8 if f in (2, 6) else 4 if f == 4 else 0
    MPST[s] = m
    KPST[s] = 4*min(f, 7-f) + 4*min(r, 7-r) - 8
    for t in range(32):
        rt, ft = t//4, (t % 4)*2 + (t//4 % 2)
        if rt > r and abs(ft-f) <= rt-r: AHEAD[0][s] |= 1 << t
        if rt < r and abs(ft-f) <= r-rt: AHEAD[1][s] |= 1 << t

def jumps(start, sq, table, occ, them, taken, crown, out, man):
    any_j = False
    for mb, lb, ls in table[sq]:
        if occ & lb or not them & mb: continue
        any_j = True
        t = taken | mb
        if man and crown & lb:
            out.append((start | ls << 5 | 1024, t))
        else:
            jumps(start, ls, table, occ & ~mb, them & ~mb, t, crown, out, man)
    if not any_j and taken:
        out.append((start | sq << 5, taken))

def gen(b, w, k, side):
    us, them = (b, w) if side == 0 else (w, b)
    occ = us | them
    crown = CROWN[side]
    out = []
    m = us
    while m:
        lsb = m & -m; m ^= lsb
        s = BIT2SQ[lsb]
        if k & lsb: jumps(s, s, JK, occ & ~lsb, them, 0, crown, out, False)
        else: jumps(s, s, JM[side], occ & ~lsb, them, 0, crown, out, True)
    if out: return out
    m = us
    while m:
        lsb = m & -m; m ^= lsb
        s = BIT2SQ[lsb]
        if k & lsb:
            for tb, to in SK[s]:
                if not occ & tb: out.append((s | to << 5, 0))
        else:
            for tb, pm in SM[side][s]:
                if not occ & tb: out.append((pm, 0))
    return out

def apply(b, w, k, side, mv, caps):
    frm, to = mv & 31, mv >> 5 & 31
    fb, tb = 1 << frm, 1 << to
    if side == 0: b = b ^ fb | tb; w &= ~caps
    else: w = w ^ fb | tb; b &= ~caps
    k &= ~caps
    if k & fb: k = k & ~fb | tb
    elif mv & 1024: k |= tb
    return b, w, k

def ev(b, w, k, side):
    bm, wm = b & ~k, w & ~k
    bk, wk = b & k, w & k
    mat = 100*(bm.bit_count() - wm.bit_count()) + 300*(bk.bit_count() - wk.bit_count())
    score = mat
    pieces = (b | w).bit_count()
    amp = mat*(24-pieces)
    score += amp//64 if amp >= 0 else -((-amp)//64)
    occ = b | w
    free = ~occ
    m = bm
    while m:
        lsb = m & -m; m ^= lsb; s = BIT2SQ[lsb]
        score += MPST[s] + (FBM[0][s] & free).bit_count()
        if not AHEAD[0][s] & w: score += RUN[s//4] >> (1 if wk else 0)
    m = wm
    while m:
        lsb = m & -m; m ^= lsb; s = BIT2SQ[lsb]
        score -= MPST[31-s] + (FBM[1][s] & free).bit_count()
        if not AHEAD[1][s] & b: score -= RUN[7-s//4] >> (1 if bk else 0)
    m = bk
    while m:
        lsb = m & -m; m ^= lsb; s = BIT2SQ[lsb]
        score += KPST[s] + 2*(NBM[s] & free).bit_count()
    m = wk
    while m:
        lsb = m & -m; m ^= lsb; s = BIT2SQ[lsb]
        score -= KPST[31-s] + 2*(NBM[s] & free).bit_count()
    return score if side == 0 else -score

TT = {}
KIL = [[0, 0] for _ in range(128)]
HIS = [0]*2048
nodes = 0
budget = 0
class Abort(Exception): pass

def order(moves, k, side, ply, ttmv):
    def key(mv):
        p, caps = mv
        if mv == ttmv: return 1 << 30
        if caps:
            return (1 << 28) + 100*caps.bit_count() + 200*(caps & k).bit_count() + (64 if p & 1024 else 0)
        if p & 1024: return 1 << 26
        if mv == KIL[ply][0]: return (1 << 24) + 1
        if mv == KIL[ply][1]: return 1 << 24
        return HIS[side*1024 + (p & 1023)]
    moves.sort(key=key, reverse=True)

def neg(b, w, k, side, quiet, gply, depth, alpha, beta, ply):
    global nodes
    nodes += 1
    if nodes > budget: raise Abort
    if quiet >= 40: return 0
    moves = gen(b, w, k, side)
    if not moves: return -MATE + ply
    if gply >= 400: return 0
    capture = moves[0][1] != 0
    if depth <= 0 and not capture: return ev(b, w, k, side)
    if ply >= 120: return ev(b, w, k, side)
    if depth < 0: depth = 0
    capleft = 400 - gply
    key = b | w << 32 | k << 64 | side << 96 | quiet << 97 | (capleft if capleft < 99 else 99) << 103
    ttmv = None
    ent = TT.get(key)
    if ent is not None:
        ed, flag, es, ttmv = ent
        if ed >= depth:
            s = es + ply if es > MATE-128 else es - ply if es < -MATE+128 else es
            if flag == 0 or flag == 1 and s >= beta or flag == 2 and s <= alpha: return s
    order(moves, k, side, ply, ttmv)
    a0 = alpha
    best = -MATE - 1
    bestmv = moves[0]
    for i, (mv, caps) in enumerate(moves):
        fb, tb = 1 << (mv & 31), 1 << (mv >> 5 & 31)
        if side == 0: b2 = b ^ fb | tb; w2 = w & ~caps
        else: w2 = w ^ fb | tb; b2 = b & ~caps
        k2 = k & ~caps
        if k2 & fb: k2 = k2 & ~fb | tb
        elif mv & 1024: k2 |= tb
        nq = 0 if caps else quiet + 1
        if i == 0:
            s = -neg(b2, w2, k2, side ^ 1, nq, gply+1, depth-1, -beta, -alpha, ply+1)
        else:
            red = 1 if depth >= 3 and i >= 3 and not caps and not mv & 1024 else 0
            s = -neg(b2, w2, k2, side ^ 1, nq, gply+1, depth-1-red, -alpha-1, -alpha, ply+1)
            if s > alpha and (red or s < beta):
                s = -neg(b2, w2, k2, side ^ 1, nq, gply+1, depth-1, -beta, -alpha, ply+1)
        if s > best: best, bestmv = s, (mv, caps)
        if s > alpha: alpha = s
        if alpha >= beta:
            if not caps and not mv & 1024:
                if KIL[ply][0] != (mv, caps): KIL[ply][1] = KIL[ply][0]; KIL[ply][0] = (mv, caps)
                HIS[side*1024 + (mv & 1023)] += depth*depth + 1
            break
    flag = 2 if best <= a0 else 1 if best >= beta else 0
    st = best - ply if best > MATE-128 else best + ply if best < -MATE+128 else best
    TT[key] = (depth, flag, st, bestmv)
    return best

def search(b, w, k, side, quiet, gply):
    global nodes, budget
    moves = gen(b, w, k, side)
    if len(moves) == 1: return moves[0]
    pieces = (b | w).bit_count()
    budget = 15000 if pieces > 12 else 22000 if pieces > 8 else 32000
    order(moves, k, side, 0, None)
    scored = [(0, mv) for mv in moves]
    best = moves[0]
    nodes = 0
    for depth in range(1, 65):
        try:
            alpha = -MATE - 1
            res = []
            for _, (mv, caps) in scored:
                b2, w2, k2 = apply(b, w, k, side, mv, caps)
                s = -neg(b2, w2, k2, side ^ 1, 0 if caps else quiet+1, gply+1, depth-1, -MATE-1, -alpha, 1)
                res.append((s, (mv, caps)))
                if s > alpha: alpha = s
        except Abort:
            break
        res.sort(key=lambda x: -x[0])
        scored = res
        best = res[0][1]
        if res[0][0] >= MATE - 128: break
        if nodes > budget: break
    if len(TT) > 400000: TT.clear()
    return best

def sq_of(name):
    return (int(name[1])-1)*4 + ((ord(name[0])-97) >> 1)

def choose(g):
    parts = g["position"].split()
    b = w = k = 0
    for i, ch in enumerate(parts[0]):
        if ch == "b": b |= 1 << i
        elif ch == "B": b |= 1 << i; k |= 1 << i
        elif ch == "w": w |= 1 << i
        elif ch == "W": w |= 1 << i; k |= 1 << i
    side = 0 if parts[1] == "b" else 1
    mv, caps = search(b, w, k, side, int(parts[2]), g["plies"])
    frm, to = mv & 31, mv >> 5 & 31
    for lm in g["legal_moves"]:
        sqs = [sq_of(lm[i:i+2]) for i in range(0, len(lm), 2)]
        if sqs[0] != frm or sqs[-1] != to: continue
        c = 0
        for x, y in zip(sqs, sqs[1:]):
            rx, fx = x//4, (x % 4)*2 + (x//4 % 2)
            ry, fy = y//4, (y % 4)*2 + (y//4 % 2)
            if abs(ry-rx) == 2: c |= 1 << ((rx+ry)//2*4 + ((fx+fy)//2 >> 1))
        if c == caps: return lm
    return g["legal_moves"][0]

def post(path, body):
    req = U.Request(URL+path, data=json.dumps(body).encode(), headers={"content-type": "application/json"})
    return json.load(U.urlopen(req))

if __name__ == "__main__":
    while True:
        g = post("/game", {})
        if g["status"] == "done": break
        while g["status"] == "your_move":
            try:
                mv = choose(g)
            except Exception:
                mv = g["legal_moves"][0]
            try:
                g = post("/move", {"game": g["game"], "move": mv})
            except E.HTTPError:
                g = post("/game", {})
                if g["status"] == "your_move":
                    g = post("/move", {"game": g["game"], "move": g["legal_moves"][0]})
