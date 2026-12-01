"""s4lib.py -- shared engine for Phase 11 strict slice 4 (T41..T50).

Everything here is exact integer arithmetic.  A scheme is a list of products (u, v, w), each a tuple of 9 ints, in the
hill convention A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x]; it is valid when
sum_t u_t (x) v_t (x) w_t = sum_{x,y,z} e_(3x+y) (x) e_(3y+z) (x) e_(3z+x).

Contents
  io            load/save hill JSON, schoolbook, allowed starts (starts/*.json), the integer HKS collection
  checks        tensor(), valid(), support()
  FlipState     integer flip graph with a coefficient cap: flips (a (x) b (x) c + a (x) b' (x) c' ->
                a (x) (b + l b') (x) c + a (x) b' (x) (c' - l c), l = +-1), reductions (vanishing factor, or two
                products sharing two factors up to sign merge), plus transitions (split a product along another
                product's factor, rank + 1).  Every state is an exact valid scheme by construction.
  moves         enumerate_flips() for learning methods (full move list with features)
  patterns      parity admissibility of a support pattern for +-1 values, exact +-1 sign oracle (SAT)
  rebuild       exact SAT re-completion over Z with entries in {-1,0,1} of m freed products (for repair)
No file of the forbidden list (R or anything derived from R) is read anywhere in this module.
"""
import glob
import itertools
import json
import math
import os
import random
import re
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
T_ARR = np.zeros((9, 9, 9), dtype=np.int64)
for _c in TGT:
    T_ARR[_c] = 1
Z9 = (0,) * 9


# ----------------------------------------------------------------------------------------------------------- io
def load(path):
    d = json.load(open(path))
    def q(e):
        if isinstance(e, list):
            if e[1] != 1 and e[0] % e[1] != 0:
                raise ValueError("non-integer entry")
            return e[0] // e[1]
        return int(e)
    s = [(tuple(q(e) for e in d["u"][t]), tuple(q(e) for e in d["v"][t]), tuple(q(e) for e in d["w"][t]))
         for t in range(len(d["u"]))]
    return [p for p in s if any(p[0]) and any(p[1]) and any(p[2])]


def to_hill(s):
    return {"u": [list(p[0]) for p in s], "v": [list(p[1]) for p in s], "w": [list(p[2]) for p in s]}


def save(s, path):
    with open(path, "w", newline="\n") as f:
        json.dump(to_hill(s), f)


def schoolbook():
    out = []
    for x in range(3):
        for y in range(3):
            for z in range(3):
                u = [0] * 9; v = [0] * 9; w = [0] * 9
                u[3 * x + y] = 1; v[3 * y + z] = 1; w[3 * z + x] = 1
                out.append((tuple(u), tuple(v), tuple(w)))
    return out


def starts():
    """Allowed integer starts copied verbatim from P11/starts (the 139 classes and Laderman)."""
    d = {}
    for p in sorted(glob.glob(os.path.join(WS, "starts", "*.json"))):
        d[os.path.splitext(os.path.basename(p))[0]] = load(p)
    return d


def hks(max_support=None):
    """The integer collection (17,376 rank-23 schemes, entries +-1/0) as an int8 array (N, 23, 27) = u|v|w."""
    a = np.load(os.path.join(WS, "hks_all.npy"))
    if max_support is not None:
        sup = (a != 0).sum(axis=(1, 2))
        a = a[sup <= max_support]
    return a


def from_row(r):
    r = [[int(x) for x in row] for row in r]
    return [(tuple(row[0:9]), tuple(row[9:18]), tuple(row[18:27])) for row in r]


# ------------------------------------------------------------------------------------------------------- checks
def tensor(s):
    U = np.array([p[0] for p in s], dtype=np.int64)
    V = np.array([p[1] for p in s], dtype=np.int64)
    W = np.array([p[2] for p in s], dtype=np.int64)
    return np.einsum("ti,tj,tk->ijk", U, V, W)


def valid(s):
    return bool(np.array_equal(tensor(s), T_ARR))


def support(s):
    return sum(1 for p in s for f in p for e in f if e)


def nnz(f):
    return 9 - f.count(0)


def nk(f):
    """factor key up to sign (first nonzero entry positive)."""
    for x in f:
        if x:
            return f if x > 0 else tuple(-y for y in f)
    return None


def canon(s):
    """sign/order-normalised hashable form of a scheme (trivial-move canonical form for +-1 rescalings)."""
    out = []
    for a, b, c in s:
        ka, kb, kc = nk(a), nk(b), nk(c)
        sg = (1 if ka == a else -1) * (1 if kb == b else -1) * (1 if kc == c else -1)
        out.append((ka, kb, kc if sg > 0 else tuple(-x for x in kc)))
    return tuple(sorted(out))


# ---------------------------------------------------------------------------------------------------- FlipState
class FlipState:
    """Exact integer flip-graph state.  Products are stored under stable integer ids."""

    def __init__(self, s, cap=1):
        self.cap = cap
        self.P = {}
        self.K = {}
        self.maps = [dict(), dict(), dict()]
        self.ids = []
        self.nid = 0
        self.supp = 0
        for p in s:
            self._add(list(p))

    # -- bookkeeping
    def _add(self, p):
        i = self.nid
        self.nid += 1
        self.P[i] = p
        k = [nk(p[0]), nk(p[1]), nk(p[2])]
        self.K[i] = k
        for s in range(3):
            self.maps[s].setdefault(k[s], []).append(i)
        self.ids.append(i)
        self.supp += nnz(p[0]) + nnz(p[1]) + nnz(p[2])
        return i

    def _remove(self, i):
        p = self.P.pop(i)
        k = self.K.pop(i)
        for s in range(3):
            g = self.maps[s][k[s]]
            g.remove(i)
            if not g:
                del self.maps[s][k[s]]
        self.ids.remove(i)
        self.supp -= nnz(p[0]) + nnz(p[1]) + nnz(p[2])

    def _set(self, i, s, f):
        p = self.P[i]
        old = p[s]
        self.supp += nnz(f) - nnz(old)
        p[s] = f
        ko = self.K[i][s]
        kn = nk(f)
        if ko != kn:
            g = self.maps[s][ko]
            g.remove(i)
            if not g:
                del self.maps[s][ko]
            self.maps[s].setdefault(kn, []).append(i)
            self.K[i][s] = kn

    @property
    def rank(self):
        return len(self.ids)

    def scheme(self):
        return [tuple(self.P[i]) for i in self.ids]

    def copy(self):
        c = FlipState.__new__(FlipState)
        c.cap = self.cap
        c.P = {i: list(p) for i, p in self.P.items()}
        c.K = {i: list(k) for i, k in self.K.items()}
        c.maps = [{k: list(g) for k, g in m.items()} for m in self.maps]
        c.ids = list(self.ids)
        c.nid = self.nid
        c.supp = self.supp
        return c

    # -- flips
    def flip_pairs(self):
        """all (i, j, s) with factor s of i equal to factor s of j up to sign, i < j."""
        out = []
        for s in range(3):
            for g in self.maps[s].values():
                if len(g) > 1:
                    for a in range(len(g)):
                        for b in range(a + 1, len(g)):
                            out.append((g[a], g[b], s))
        return out

    def flip_result(self, i, j, s, p, q, lam):
        """new factors for flip (i gets y_i + lam*sig*y_j in slot p, j gets z_j - lam*z_i in slot q); None if over cap."""
        Pi, Pj = self.P[i], self.P[j]
        sig = 1 if Pi[s] == Pj[s] else -1
        ls = lam * sig
        yi = tuple(a + ls * b for a, b in zip(Pi[p], Pj[p]))
        zj = tuple(a - lam * b for a, b in zip(Pj[q], Pi[q]))
        cap = self.cap
        if max(yi) > cap or min(yi) < -cap or max(zj) > cap or min(zj) < -cap:
            return None
        return yi, zj

    def flip_delta(self, i, j, p, q, yi, zj):
        """support change of a flip (taking vanishing products into account, not merges)."""
        Pi, Pj = self.P[i], self.P[j]
        d = 0
        if yi == Z9:
            d -= nnz(Pi[0]) + nnz(Pi[1]) + nnz(Pi[2])
        else:
            d += nnz(yi) - nnz(Pi[p])
        if zj == Z9:
            d -= nnz(Pj[0]) + nnz(Pj[1]) + nnz(Pj[2])
        else:
            d += nnz(zj) - nnz(Pj[q])
        return d

    def apply_flip(self, i, j, s, p, q, yi, zj, merge=True):
        if yi == Z9:
            self._remove(i)
        else:
            self._set(i, p, yi)
        if zj == Z9:
            self._remove(j)
        else:
            self._set(j, q, zj)
        if merge:
            for m in (i, j):
                if m in self.P:
                    self.try_merge(m)

    def groups(self):
        """[(slot, ids)] for every factor shared (up to sign) by at least two products."""
        out = []
        for s in range(3):
            for g in self.maps[s].values():
                if len(g) > 1:
                    out.append((s, g))
        return out

    def random_flip(self, rng, tries=8):
        """a random flip: shared-factor group chosen uniformly, then an ordered pair, slots and lambda at random;
        returns move tuple or None."""
        G = self.groups()
        if not G:
            return None
        for _ in range(tries):
            s, g = G[int(rng.random() * len(G))]
            a = int(rng.random() * len(g))
            b = int(rng.random() * (len(g) - 1))
            if b >= a:
                b += 1
            i, j = g[a], g[b]
            if rng.random() < 0.5:
                p, q = (s + 1) % 3, (s + 2) % 3
            else:
                p, q = (s + 2) % 3, (s + 1) % 3
            lam = 1 if rng.random() < 0.5 else -1
            r = self.flip_result(i, j, s, p, q, lam)
            if r is None:
                continue
            return (i, j, s, p, q, r[0], r[1])
        return None

    # -- reductions
    def try_merge(self, m):
        """merge m with a product sharing two factors up to sign (rank - 1); returns True if merged."""
        Km = self.K[m]
        for s1, s2, s3 in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
            g1 = self.maps[s1].get(Km[s1], ())
            if len(g1) < 2:
                continue
            g2 = self.maps[s2].get(Km[s2], ())
            for k in g1:
                if k != m and k in g2:
                    Pm, Pk = self.P[m], self.P[k]
                    sg = (1 if Pm[s1] == Pk[s1] else -1) * (1 if Pm[s2] == Pk[s2] else -1)
                    c = tuple(a + sg * b for a, b in zip(Pm[s3], Pk[s3]))
                    if max(c, default=0) > self.cap or min(c, default=0) < -self.cap:
                        continue
                    self._remove(k)
                    if c == Z9:
                        self._remove(m)
                    else:
                        self._set(m, s3, c)
                        self.try_merge(m)
                    return True
        return False

    def reduce_all(self):
        changed = True
        while changed:
            changed = False
            for m in list(self.ids):
                if m in self.P and self.try_merge(m):
                    changed = True
                    break

    # -- plus transition
    def random_plus(self, rng, tries=30):
        """split product i along product k's factor in slot s: i -> (a_i - sg a_k, b_i, c_i) + (sg a_k, b_i, c_i)."""
        ids = self.ids
        n = len(ids)
        for _ in range(tries):
            i = ids[int(rng.random() * n)]
            k = ids[int(rng.random() * n)]
            if i == k:
                continue
            s = int(rng.random() * 3)
            if self.K[i][s] == self.K[k][s]:
                continue
            sg = 1 if rng.random() < 0.5 else -1
            ai = self.P[i][s]
            ak = self.P[k][s]
            r = tuple(a - sg * b for a, b in zip(ai, ak))
            if max(r) > self.cap or min(r) < -self.cap:
                continue
            return (i, k, s, sg, r)
        return None

    def apply_plus(self, mv):
        i, k, s, sg, r = mv
        newp = list(self.P[i])
        newp[s] = tuple(sg * b for b in self.P[k][s])
        self._set(i, s, r)
        self._add(newp)

    def plus_delta(self, mv):
        i, k, s, sg, r = mv
        Pi = self.P[i]
        return nnz(r) - nnz(Pi[s]) + nnz(self.P[k][s]) + nnz(Pi[(s + 1) % 3]) + nnz(Pi[(s + 2) % 3])


def all_flip_moves(fs):
    """every flip move of the state: (i, j, s, p, q, lam, yi, zj, delta)."""
    out = []
    for i, j, s in fs.flip_pairs():
        for (a, b) in ((i, j), (j, i)):
            for p, q in (((s + 1) % 3, (s + 2) % 3), ((s + 2) % 3, (s + 1) % 3)):
                for lam in (1, -1):
                    r = fs.flip_result(a, b, s, p, q, lam)
                    if r is None:
                        continue
                    out.append((a, b, s, p, q, lam, r[0], r[1], fs.flip_delta(a, b, p, q, r[0], r[1])))
    return out


# ------------------------------------------------------------------------------------------------ walk utilities
def metropolis_walk(fs, rng, steps, T=0.4, p_plus=0.0, max_rank=24, target_rank=23, deadline=None, record=None):
    """Metropolis walk on E = support (+ 40 per product above target_rank).  Returns (best_support, best_scheme) over
    states of rank <= target_rank; record(fs) is called on every new best."""
    best = (10 ** 9, None)
    if fs.rank <= target_rank:
        best = (fs.supp, fs.scheme())
    rnd = rng.random
    exp = math.exp
    for it in range(steps):
        if deadline is not None and (it & 1023) == 0 and time.time() > deadline:
            break
        if p_plus > 0 and fs.rank < max_rank and rnd() < p_plus:
            mv = fs.random_plus(rng)
            if mv is not None:
                d = fs.plus_delta(mv) + 40
                if d <= 0 or rnd() < exp(-d / T):
                    fs.apply_plus(mv)
            continue
        mv = fs.random_flip(rng)
        if mv is None:
            continue
        i, j, s, p, q, yi, zj = mv
        d = fs.flip_delta(i, j, p, q, yi, zj)
        if yi == Z9 or zj == Z9:
            d -= 40 if fs.rank > target_rank else 0
        if d <= 0 or rnd() < exp(-d / T):
            r0 = fs.rank
            fs.apply_flip(i, j, s, p, q, yi, zj)
            if fs.rank <= target_rank and (fs.supp < best[0] or fs.rank < r0 and fs.rank < target_rank):
                best = (fs.supp, fs.scheme())
                if record is not None:
                    record(fs)
    return best


def raise_support(s, rng, target, cap=1, max_steps=20000):
    """random flips (accept all) until support >= target at rank 23; used to build positive-control states."""
    fs = FlipState(s, cap)
    for _ in range(max_steps):
        mv = fs.random_flip(rng)
        if mv is None:
            continue
        i, j, sl, p, q, yi, zj = mv
        if yi == Z9 or zj == Z9:
            continue
        if fs.flip_delta(i, j, p, q, yi, zj) < 0 and rng.random() < 0.7:
            continue
        fs.apply_flip(i, j, sl, p, q, yi, zj, merge=False)
        if fs.supp >= target:
            break
    return fs.scheme()


# ------------------------------------------------------------------------------------------------------- patterns
def pattern_of(s):
    """support pattern as a bool array (r, 27)."""
    return np.array([[e != 0 for f in p for e in f] for p in s], dtype=bool)


def cell_counts(P):
    """number of terms of each tensor cell for pattern P (r, 27) bool."""
    P = P.astype(np.int64)
    return np.einsum("ti,tj,tk->ijk", P[:, 0:9], P[:, 9:18], P[:, 18:27])


def parity_violations(P):
    """cells whose term count has the wrong parity for +-1 values (target cells need odd, zero cells even)."""
    c = cell_counts(P)
    return int(((c - T_ARR) % 2 != 0).sum())


def wasted(P):
    """entries of products that have an empty slot (they contribute nothing)."""
    u = P[:, 0:9].any(1); v = P[:, 9:18].any(1); w = P[:, 18:27].any(1)
    full = u & v & w
    return int(P[~full].sum())


def sign_oracle(P, conf_budget=200000):
    """Exact decision: is there a scheme with entries +-1 exactly on pattern P (r, 27)?  SAT over the signs.
    Returns ('sat', scheme) / ('unsat', None) / ('unknown', None) / ('parity', None)."""
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Glucose4
    r = P.shape[0]
    if parity_violations(P):
        return ("parity", None)
    pool = IDPool()
    sv = {}
    for t in range(r):
        for e in range(27):
            if P[t, e]:
                sv[(t, e)] = pool.id(("s", t, e))
    clauses = []
    terms = {}
    for t in range(r):
        U = [i for i in range(9) if P[t, i]]
        V = [j for j in range(9) if P[t, 9 + j]]
        W = [k for k in range(9) if P[t, 18 + k]]
        if not (U and V and W):
            continue
        for i in U:
            for j in V:
                for k in W:
                    terms.setdefault((i, j, k), []).append((t, i, j, k))
    for cell in itertools.product(range(9), repeat=3):
        tl = terms.get(cell, [])
        tg = int(T_ARR[cell])
        n = len(tl)
        if n == 0:
            if tg:
                return ("parity", None)
            continue
        neg = (n - tg) // 2
        xs = []
        for (t, i, j, k) in tl:
            a, b, c = sv[(t, i)], sv[(t, 9 + j)], sv[(t, 18 + k)]
            x = pool.id(("x", t, i, j, k))
            # x <-> a xor b xor c
            for sa in (0, 1):
                for sb in (0, 1):
                    for sc in (0, 1):
                        par = sa ^ sb ^ sc
                        # if (a, b, c) == (sa, sb, sc) then x == par
                        clauses.append([-(a if sa else -a), -(b if sb else -b), -(c if sc else -c), x if par else -x])
            xs.append(x)
        if n == 1:
            clauses.append([-xs[0]] if neg == 0 else [xs[0]])
        else:
            enc = CardEnc.equals(lits=xs, bound=neg, vpool=pool, encoding=EncType.seqcounter)
            clauses.extend(enc.clauses)
    # fix one sign per product and slot (rescaling symmetry): first entry of u and v positive
    for t in range(r):
        for base in (0, 9):
            es = [e for e in range(base, base + 9) if P[t, e]]
            if es:
                clauses.append([-sv[(t, es[0])]])
    with Glucose4(bootstrap_with=clauses) as S:
        S.conf_budget(conf_budget)
        res = S.solve_limited()
        if res is None:
            return ("unknown", None)
        if not res:
            return ("unsat", None)
        m = set(l for l in S.get_model() if l > 0)
    out = []
    for t in range(r):
        f = [0] * 27
        for e in range(27):
            if P[t, e]:
                f[e] = -1 if sv[(t, e)] in m else 1
        if any(f[0:9]) and any(f[9:18]) and any(f[18:27]):
            out.append((tuple(f[0:9]), tuple(f[9:18]), tuple(f[18:27])))
    return ("sat", out)


# -------------------------------------------------------------------------------------------------------- rebuild
def sat_rebuild(kept, m, budget=None, conf_budget=300000, seed=0):
    """Exact re-completion over Z: find m products with entries in {-1,0,1} with sum = T - sum(kept), total support of
    kept + new <= budget.  Returns ('sat', scheme) / ('unsat', None) / ('unknown', None)."""
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Glucose4
    R = T_ARR - (tensor(kept) if kept else 0)
    if np.abs(R).max() > m:
        return ("unsat", None)
    pool = IDPool()
    NZ = {(t, e): pool.id(("z", t, e)) for t in range(m) for e in range(27)}
    SG = {(t, e): pool.id(("g", t, e)) for t in range(m) for e in range(27)}
    cl = []
    for key in NZ:
        cl.append([NZ[key], -SG[key]])          # sign false when zero
    tz = {}
    tn = {}
    for t in range(m):
        for i in range(9):
            for j in range(9):
                for k in range(9):
                    a, b, c = NZ[(t, i)], NZ[(t, 9 + j)], NZ[(t, 18 + k)]
                    z = pool.id(("tz", t, i, j, k))
                    cl += [[-z, a], [-z, b], [-z, c], [z, -a, -b, -c]]
                    ga, gb, gc = SG[(t, i)], SG[(t, 9 + j)], SG[(t, 18 + k)]
                    x = pool.id(("tx", t, i, j, k))
                    for sa in (0, 1):
                        for sb in (0, 1):
                            for sc in (0, 1):
                                par = sa ^ sb ^ sc
                                cl.append([-ga if sa else ga, -gb if sb else gb, -gc if sc else gc, x if par else -x])
                    n = pool.id(("tn", t, i, j, k))
                    cl += [[-n, z], [-n, x], [n, -z, -x]]
                    tz[(t, i, j, k)] = z
                    tn[(t, i, j, k)] = n
    for i in range(9):
        for j in range(9):
            for k in range(9):
                rv = int(R[i, j, k])
                for combo in itertools.product((0, 1, -1), repeat=m):
                    if sum(combo) == rv:
                        continue
                    c = []
                    for t, val in enumerate(combo):
                        z, n = tz[(t, i, j, k)], tn[(t, i, j, k)]
                        if val == 0:
                            c.append(z)
                        elif val == 1:
                            c += [-z, n]
                        else:
                            c += [-z, -n]
                    cl.append(c)
    # each new product nonzero in every slot
    for t in range(m):
        for base in (0, 9, 18):
            cl.append([NZ[(t, e)] for e in range(base, base + 9)])
    if budget is not None:
        left = budget - (support(kept) if kept else 0)
        if left < 3 * m:
            return ("unsat", None)
        enc = CardEnc.atmost(lits=list(NZ.values()), bound=left, vpool=pool, encoding=EncType.seqcounter)
        cl += enc.clauses
    with Glucose4(bootstrap_with=cl) as S:
        S.conf_budget(conf_budget)
        res = S.solve_limited()
        if res is None:
            return ("unknown", None)
        if not res:
            return ("unsat", None)
        mod = set(l for l in S.get_model() if l > 0)
    new = []
    for t in range(m):
        f = [0] * 27
        for e in range(27):
            if NZ[(t, e)] in mod:
                f[e] = -1 if SG[(t, e)] in mod else 1
        new.append((tuple(f[0:9]), tuple(f[9:18]), tuple(f[18:27])))
    return ("sat", list(kept) + new)


# ----------------------------------------------------------------------------------------------------- start pools
def scored_pool(max_support=150, include=("smirnov139", "laneA139", "c235e139", "classD139"), laderman=False):
    """allowed scored-run starts: the named files of starts/ plus integer-collection schemes with support <= max."""
    st = starts()
    out = [(k, st[k]) for k in include if k in st]
    if laderman:
        out.append(("laderman", st["laderman"]))
    a = hks(max_support)
    for n, r in enumerate(a):
        out.append(("hks%d" % n, from_row(r)))
    return out


def control_states(rng, k, base="laneA139", target=150):
    """k support-raised copies (random exact flips, rank 23) of an allowed 139 scheme, for positive controls."""
    st = starts()
    return [raise_support(st[base], rng, target) for _ in range(k)]


def move_features(fs, mv):
    """features of a flip move (i, j, s, p, q, lam, yi, zj, delta) for the learning methods."""
    i, j, s, p, q, lam, yi, zj, d = mv
    van = 1.0 if (yi == Z9 or zj == Z9) else 0.0
    ky = nk(yi) if yi != Z9 else None
    kz = nk(zj) if zj != Z9 else None
    sh_y = 1.0 if (ky is not None and ky in fs.maps[p] and ky != fs.K[i][p]) else 0.0
    sh_z = 1.0 if (kz is not None and kz in fs.maps[q] and kz != fs.K[j][q]) else 0.0
    w = (nnz(yi) + nnz(zj)) / 9.0
    return [d / 4.0, 1.0 if d < 0 else 0.0, 1.0 if d == 0 else 0.0, 1.0 if d > 0 else 0.0, van, w, sh_y, sh_z,
            1.0 if d >= 3 else 0.0, (fs.supp - 139) / 20.0 * (1.0 if d > 0 else 0.0)]


NFEAT = 10


# ---------------------------------------------------------------------------------------------------- reporting
class Recorder:
    """collects candidates (support <= 139 or rank <= 22) as files cand/<mid>_<tag>_<n>.json, deduplicated."""

    def __init__(self, mid, tag, thresh=139, max_files=400, exclude=()):
        self.mid, self.tag, self.thresh, self.max_files = mid, tag, thresh, max_files
        self.seen = set(canon(s) for s in exclude)     # the start schemes themselves are not candidates
        self.files = []
        self.extra = 0
        self.best = (10 ** 9, 10 ** 9)
        self.best_new = (10 ** 9, 10 ** 9)
        self.hist = {}
        self.t0 = time.time()
        self.c0 = time.process_time()
        os.makedirs(os.path.join(WS, "cand"), exist_ok=True)

    def note(self, rank, sp):
        if rank <= 23 and (rank, sp) < self.best:
            self.best = (rank, sp)

    def offer(self, s):
        r, sp = len(s), support(s)
        self.note(r, sp)
        if (sp <= self.thresh and r <= 23) or r <= 22:
            key = canon(s)
            if key in self.seen:
                return None
            if not valid(s):
                return None
            self.seen.add(key)
            if (r, sp) < self.best_new:
                self.best_new = (r, sp)
            self.hist[sp] = self.hist.get(sp, 0) + 1
            if len(self.files) >= self.max_files and r == 23 and sp >= 138:
                self.extra += 1
                return None
            fn = os.path.join(WS, "cand", "%s_%s_%d.json" % (self.mid, self.tag, len(self.files) + 1))
            save(s, fn)
            self.files.append(fn)
            return fn
        return None

    def summary(self, **kw):
        d = dict(method=self.mid, tag=self.tag, best_rank=self.best[0], best_support=self.best[1],
                 best_new_rank=self.best_new[0], best_new_support=self.best_new[1], new_hist=self.hist,
                 n_candidates=len(self.files), candidates=self.files, unsaved_extra=self.extra,
                 wall=time.time() - self.t0, cpu_seconds=time.process_time() - self.c0)
        d.update(kw)
        return d


def write_json(obj, path):
    with open(path, "w", newline="\n") as f:
        json.dump(obj, f, indent=1)
