"""pywalk.py -- pure-Python mod-3 flip-graph walker with pluggable move-scoring policy (engine for #39, #112, #114).
State: n products (a,b,c) of 9-vectors over GF(3) summing to the matmul tensor mod 3 (hill convention).
Vectors are bit-sliced: (p, n) = 9-bit masks of entries equal to 1 and to 2.
Flip: a(x)b(x)c + a'(x)b'(x)c' with a' = mu*a -> a(x)(b+L mu b')(x)c + a'(x)b'(x)(c'-L c), any slot shared, either other slot modified.
Reduce: two products proportional in two slots merge (rank-1).  No plus moves (rank never increases).
Every candidate flip is enumerated each step with a feature vector; a policy maps features -> score; the move is sampled by
softmax(score/ptemp) and accepted by Metropolis on support delta (policy=None gives plain simulated annealing on support).
"""
import random, math, time
M = 511

def enc(v):
    p = n = 0
    for i, x in enumerate(v):
        x %= 3
        if x == 1: p |= 1 << i
        elif x == 2: n |= 1 << i
    return (p, n)

def dec(v):
    p, n = v
    return [1 if p >> i & 1 else (2 if n >> i & 1 else 0) for i in range(9)]

def add(a, b):
    pa, na = a; pb, nb = b
    r1 = (pa & ~pb & ~nb) | (~pa & ~na & pb) | (na & nb)
    r2 = (na & ~pb & ~nb) | (~pa & ~na & nb) | (pa & pb)
    return (r1 & M, r2 & M)

def neg(a):
    return (a[1], a[0])

def axpy(v, w, s):
    """v + s*w, s in {0,1,2}"""
    if s == 0: return v
    return add(v, w if s == 1 else (w[1], w[0]))

def nz(v):
    return (v[0] | v[1]).bit_count()

def canon(v):
    """(canonical vector with first nonzero = 1, mu) where v = mu * canon; mu=0 for zero vector"""
    p, n = v
    u = p | n
    if not u: return v, 0
    low = u & -u
    if p & low: return v, 1
    return (n, p), 2

def load(path):
    lines = [l for l in open(path) if l.strip()]
    k = int(lines[0].split()[0])
    prods = []
    for l in lines[1:1 + k]:
        x = [int(t) % 3 for t in l.split()]
        prods.append((enc(x[0:9]), enc(x[9:18]), enc(x[18:27])))
    return prods

def to_rows(prods):
    return [dec(a) + dec(b) + dec(c) for a, b, c in prods]

def save(path, prods):
    with open(path, "w") as fh:
        fh.write("%d\n" % len(prods))
        for row in to_rows(prods):
            fh.write(" ".join(str(x) for x in row) + "\n")

def support(prods):
    return sum(nz(a) + nz(b) + nz(c) for a, b, c in prods)

def violations(prods):
    rows = to_rows(prods); bad = 0
    for i in range(9):
        for j in range(9):
            for k in range(9):
                t = 1 if (i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3) else 0
                s = sum(r[i] * r[9 + j] * r[18 + k] for r in rows) % 3
                if s != t: bad += 1
    return bad

class Walker:
    def __init__(self, prods, seed=0):
        self.p = [list(x) for x in prods]
        self.rng = random.Random(seed)
        self.sup = support(prods)
        self.best = self.sup
        self.best_state = [tuple(x) for x in self.p]
        self.steps = 0
        self.rank_drops = 0
        self.build_index()

    def build_index(self):
        self.idx = [dict(), dict(), dict()]
        for t, pr in enumerate(self.p):
            for k in range(3):
                cv, mu = canon(pr[k])
                self.idx[k].setdefault(cv, []).append((t, mu))

    def local_reduce(self, ts):
        merged = 0; changed = True
        while changed:
            changed = False; n = len(self.p)
            for t in list(ts):
                if t >= n: continue
                for u in range(n):
                    if u == t: continue
                    for k in range(3):
                        k1, k2 = (k + 1) % 3, (k + 2) % 3
                        c1, m1 = canon(self.p[t][k1]); d1, n1 = canon(self.p[u][k1])
                        if c1 != d1 or m1 == 0: continue
                        c2, m2 = canon(self.p[t][k2]); d2, n2 = canon(self.p[u][k2])
                        if c2 != d2 or m2 == 0: continue
                        s = (n1 * m1 * n2 * m2) % 3
                        self.p[t][k] = axpy(self.p[t][k], self.p[u][k], s)
                        del self.p[u]; merged += 1
                        if nz(self.p[t][k]) == 0:
                            del self.p[t]; merged += 1
                        changed = True; break
                    if changed: break
                if changed: break
            if changed: ts = range(len(self.p))
        if merged:
            self.sup = support(self.p); self.rank_drops += merged; self.build_index()
        return merged

    def candidates(self):
        idx = self.idx; p = self.p; cands = []
        for k in range(3):
            k1 = (k + 1) % 3; k2 = (k + 2) % 3
            for cv, lst in idx[k].items():
                if len(lst) < 2: continue
                for (t, mt) in lst:
                    pt1 = p[t][k1]; pt2 = p[t][k2]; n1 = nz(pt1); n2 = nz(pt2)
                    for (u, mu_u) in lst:
                        if u == t: continue
                        mu = (mu_u * mt) % 3
                        pu1 = p[u][k1]; pu2 = p[u][k2]; m1 = nz(pu1); m2 = nz(pu2)
                        for L in (1, 2):
                            Lm = (L * mu) % 3; nL = 3 - L
                            # modify slot k1 of t, slot k2 of u
                            nb = axpy(pt1, pu1, Lm); nc = axpy(pu2, pt2, nL)
                            cands.append((t, u, k, k1, k2, L, nb, nc, nz(nb) - n1 + nz(nc) - m2))
                            # modify slot k2 of t, slot k1 of u
                            nb = axpy(pt2, pu2, Lm); nc = axpy(pu1, pt1, nL)
                            cands.append((t, u, k, k2, k1, L, nb, nc, nz(nb) - n2 + nz(nc) - m1))
        return cands

    def features(self, cand):
        t, u, k, kmod, kother, L, nb, nc, d = cand
        nzb, nzc = nz(nb), nz(nc)
        colb = len(self.idx[kmod].get(canon(nb)[0], [])) if nzb else 0
        colc = len(self.idx[kother].get(canon(nc)[0], [])) if nzc else 0
        return [1.0, float(d), float(nzb), float(nzc), float(nzb == 0 or nzc == 0), float(colb), float(colc),
                float(nz(self.p[t][kmod])), float(nz(self.p[u][kother])), float(k == 0), float(k == 1), self.sup - 138.0]

    def apply(self, c):
        t, u, k, kmod, kother, L, nb, nc, d = c
        for (tt, kk, old, newv) in ((t, kmod, self.p[t][kmod], nb), (u, kother, self.p[u][kother], nc)):
            co, _ = canon(old); lst = self.idx[kk][co]
            lst[:] = [e for e in lst if e[0] != tt]
            if not lst: del self.idx[kk][co]
            cn, mu_n = canon(newv)
            if mu_n: self.idx[kk].setdefault(cn, []).append((tt, mu_n))
        self.p[t][kmod] = nb; self.p[u][kother] = nc
        self.sup += d
        if nz(nb) == 0 or nz(nc) == 0:
            self.p = [pr for pr in self.p if all(nz(v) for v in pr)]
            self.sup = support(self.p); self.rank_drops += 1; self.build_index()
            self.local_reduce(range(len(self.p)))
        else:
            self.local_reduce((t, u))
        if self.sup < self.best or len(self.p) < len(self.best_state):
            self.best = self.sup; self.best_state = [tuple(x) for x in self.p]

    def step(self, policy=None, temp=1.0, ptemp=1.0):
        cands = self.candidates()
        if not cands: return None
        feats = None
        if policy is None:
            c = self.rng.choice(cands)
        else:
            feats = [self.features(c) for c in cands]
            scores = [policy(f) / ptemp for f in feats]
            m = max(scores); w = [math.exp(s - m) for s in scores]
            r = self.rng.random() * sum(w); acc = 0.0
            for i, wi in enumerate(w):
                acc += wi
                if acc >= r: break
            c = cands[i]; feats = feats[i]
        d = c[8]
        self.steps += 1
        if d <= 0 or self.rng.random() < math.exp(-d / temp):
            self.apply(c)
            return (feats, d, True)
        return (feats, d, False)

def anneal(prods, steps, T0, T1, seed, policy=None, ptemp=1.0, hit_cb=None, hit_thresh=138, deadline=None):
    w = Walker(prods, seed)
    for i in range(steps):
        T = T0 * (T1 / T0) ** (i / max(1, steps - 1))
        w.step(policy, T, ptemp)
        if (w.sup <= hit_thresh and len(w.p) <= 23) or len(w.p) <= 22:
            if hit_cb: hit_cb(w)
        if deadline and (i & 255) == 0 and time.time() > deadline: break
    return w
