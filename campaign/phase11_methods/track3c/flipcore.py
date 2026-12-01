"""flipcore.py (track3c) -- configurable flip engine for the sub-method track of T31-T40 (strict track).

API-compatible with slice3/flipcore.py, so the parent method scripts in slice3/ run unchanged on it (the runner puts this
module into sys.modules['flipcore'] before importing a parent script).  configure(cfg) selects the coefficient ring and the
move set:
  ring "Z"  : exactly the parent engine (integer factors, pairs equal up to sign), plus integer multipliers t in TSET
              (e.g. [1,-1,2,-2]) and coefficient cap CMAX;
  ring "Q"  : projective rational engine.  Every factor is a primitive integer vector (first nonzero positive), every product
              carries a rational scalar L, term = L a(x)b(x)c.  A flip pairs products whose factors in one slot are
              proportional and uses t = beta/alpha from TSET given as pairs [alpha, beta] (e.g. +-1, +-2, +-1/2 over Z[1/2]);
              cap CMAX on the primitive vectors;
  ring "F"  : the same projective engine over F_p (p = P), all p-1 multipliers; end states are lifted to Z (symmetric
              representatives) and, if that fails, the support pattern is handed to the exact pattern solver.
  PPLUS > 0 : plus-transition macro moves (rank 23 -> 24 -> 23): with probability PPLUS a proposed move is a plus transition
              a(x)b(x)c + a'(x)b'(x)c' = (a-a')(x)b(x)c + a'(x)b(x)c + a'(x)b'(x)c' followed by up to PLUS_K random flips at rank 24
              (support <= current + PLUS_W) until a reduction returns to a rank-23 state different from the current one.
Every move preserves the tensor exactly over the ring, so validity over Z/Q is inherited from the (verified) start; over F_p
validity holds mod p only, and only lifted, verify.py-checked schemes are saved.
Inputs used: only P11/starts/*.json and the integer collection hks_all.npy (allowed starts of the strict track).
"""
import json
import math
import os
import random
import subprocess
import sys
import time
from fractions import Fraction as Fr

ROOT = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes"
P11 = os.path.join(ROOT, "campaign", "phase11_methods")
S3 = os.path.join(P11, "slice3")
T3C = os.path.join(P11, "track3c")
STARTS = os.path.join(P11, "starts")
SCHEMES = os.environ.get("T3C_SCHEMES") or os.path.join(P11, "schemes")
HKS = os.path.join(ROOT, "campaign", "phase5", "S5_ml_reformulations_process", "hks", "hks_all.npy")
VERIFY = os.path.join(P11, "verify.py")
PATTERN_JOB = os.path.join(ROOT, "campaign", "phase10_search", "pattern_job.py")
PY = sys.executable
CLASSES139 = ["smirnov139", "laneA139", "c235e139", "classD139"]
OTHER_STARTS = ["hks142_C01", "hks142_nonperfect", "bilr_addtlone", "bilr_addtlthree", "bilr_addtltwo", "bilr_lad",
                "bilr_twofix", "bilr_zfzt", "laderman", "schoolbook"]

CFG = dict(ring="Z", cmax=2, tset=None, p=3, pplus=0.0, plus_k=60, plus_w=12, lcap=1 << 12)
RING, CMAX, TSET, PP, PPLUS, PLUS_K, PLUS_W, LCAP = "Z", 2, [1, -1], 3, 0.0, 60, 12, 1 << 12
STATS = dict(plus_tried=0, plus_ok=0, plus_rank22=0)


def configure(cfg):
    global RING, CMAX, TSET, PP, PPLUS, PLUS_K, PLUS_W, LCAP, State
    CFG.update(cfg or {})
    RING = CFG["ring"]
    CMAX = int(CFG["cmax"])
    PP = int(CFG["p"])
    PPLUS = float(CFG["pplus"])
    PLUS_K = int(CFG["plus_k"])
    PLUS_W = int(CFG["plus_w"])
    LCAP = int(CFG["lcap"])
    if RING == "Z":
        TSET = list(CFG["tset"] or [1, -1])
        State = ZState
    elif RING == "Q":
        TSET = [tuple(x) for x in (CFG["tset"] or [[1, 1], [1, -1]])]
        State = PState
    elif RING == "F":
        TSET = list(range(1, PP))
        State = PState
    else:
        raise ValueError(RING)


# ----------------------------------------------------------------------------------------------------------- I/O
def load_start(name):
    d = json.load(open(os.path.join(STARTS, name + ".json")))
    out = []
    for t in range(len(d["u"])):
        p = []
        for k in ("u", "v", "w"):
            row = d[k][t]
            if any(isinstance(e, list) for e in row):
                raise ValueError("non-integer start " + name)
            p.append(tuple(int(e) for e in row))
        out.append(p)
    return out


_HKS = None


def hks():
    global _HKS
    if _HKS is None:
        import numpy as np
        _HKS = np.load(HKS)
    return _HKS


def hks_scheme(idx):
    H = hks()[idx]
    return [[tuple(int(e) for e in H[t, 0:9]), tuple(int(e) for e in H[t, 9:18]), tuple(int(e) for e in H[t, 18:27])]
            for t in range(H.shape[0])]


def hks_supports():
    H = hks()
    return (H != 0).reshape(len(H), -1).sum(1)


def _ent(e):
    if isinstance(e, Fr):
        return e.numerator if e.denominator == 1 else [e.numerator, e.denominator]
    return int(e)


def to_hill(prods):
    return {"u": [[_ent(e) for e in p[0]] for p in prods], "v": [[_ent(e) for e in p[1]] for p in prods],
            "w": [[_ent(e) for e in p[2]] for p in prods]}


TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}


def valid_int(prods, mod=None):
    """exact check of the 729 identities (ints or Fractions; mod p when mod is given)."""
    T = {}
    for a, b, c in prods:
        ia = [(i, e) for i, e in enumerate(a) if e]
        ib = [(j, e) for j, e in enumerate(b) if e]
        ic = [(k, e) for k, e in enumerate(c) if e]
        for i, x in ia:
            for j, y in ib:
                xy = x * y
                for k, z in ic:
                    T[(i, j, k)] = T.get((i, j, k), 0) + xy * z
    if mod:
        T = {k: v % mod for k, v in T.items()}
    for key, v in T.items():
        if v != (1 if key in TGT else 0):
            return False
    return all(T.get(key, 0) == 1 for key in TGT)


# ----------------------------------------------------------------------------------------------------------- helpers
def nnz(f):
    return 9 - f.count(0)


def norm(f):
    for e in f:
        if e:
            if e > 0:
                return f, 1
            return tuple(-x for x in f), -1
    return f, 0


OTHER = {0: (1, 2), 1: (0, 2), 2: (0, 1)}


def _prim_int(v):
    """v integer vector -> (primitive tuple with first nonzero > 0, scale s) with v = s * prim; zero -> (v, 0)."""
    g = 0
    for e in v:
        if e:
            g = math.gcd(g, e)
    if g == 0:
        return tuple(v), 0
    for e in v:
        if e:
            if e < 0:
                g = -g
            break
    return tuple(e // g for e in v), g


def _prim_mod(v):
    p = PP
    for e in v:
        if e:
            inv = pow(e, p - 2, p)
            return tuple((x * inv) % p for x in v), e
    return tuple(v), 0


def find_reduction(prods, ring=None):
    """full scan: a zero factor, or two products sharing two factors up to scalars.  Returns reduced product list or None.
    prods are explicit (scalars absorbed); works for Z/Q (rationals) and F (mod p)."""
    ring = ring or RING
    keep = [p for p in prods if all(any(f) for f in p)]
    if len(keep) < len(prods):
        return keep
    if ring == "F":
        nf = [[_prim_mod(f) for f in p] for p in prods]
    else:
        nf = [[_prim_q(f) for f in p] for p in prods]
    n = len(prods)
    for i in range(n):
        for k in range(i + 1, n):
            same = [m for m in range(3) if nf[i][m][0] == nf[k][m][0]]
            if len(same) >= 2:
                m1, m2 = same[0], same[1]
                m3 = 3 - m1 - m2
                # term_i = s_i1 s_i2 x (x) y (x) c_i ; term_k = s_k1 s_k2 x (x) y (x) c_k
                if ring == "F":
                    p = PP
                    li = nf[i][m1][1] * nf[i][m2][1] % p
                    lk = nf[k][m1][1] * nf[k][m2][1] % p
                    h = tuple((li * a + lk * b) % p for a, b in zip(prods[i][m3], prods[k][m3]))
                else:
                    li = nf[i][m1][1] * nf[i][m2][1]
                    lk = nf[k][m1][1] * nf[k][m2][1]
                    h = tuple(li * a + lk * b for a, b in zip(prods[i][m3], prods[k][m3]))
                newp = [None, None, None]
                newp[m1] = nf[i][m1][0]
                newp[m2] = nf[i][m2][0]
                newp[m3] = h
                out = [q for t, q in enumerate(prods) if t not in (i, k)]
                if any(h):
                    out.append(tuple(newp))
                return out
    return None


def _prim_q(f):
    """rational vector -> (primitive integer tuple, rational scale)."""
    den = 1
    for e in f:
        if isinstance(e, Fr):
            den = den * e.denominator // math.gcd(den, e.denominator)
    v = [int(e * den) for e in f]
    pr, s = _prim_int(v)
    return pr, Fr(s, den)


# ----------------------------------------------------------------------------------------------------------- Z engine
class ZState:
    """the parent engine (integer factors, pairs equal up to sign), with integer multipliers TSET and plus macros."""
    __slots__ = ("P", "nz", "supp", "grp", "sg", "cmax", "red")

    def __init__(self, prods, cmax=None):
        self.cmax = CMAX if cmax is None else cmax
        self.P = [[tuple(int(e) for e in f) for f in p] for p in prods]
        self.red = None
        self._index()

    def _index(self):
        self.nz = [[nnz(f) for f in p] for p in self.P]
        self.supp = sum(map(sum, self.nz))
        self.grp = [dict(), dict(), dict()]
        self.sg = [[0, 0, 0] for _ in self.P]
        for i, p in enumerate(self.P):
            for m in range(3):
                k, s = norm(p[m])
                self.sg[i][m] = s
                self.grp[m].setdefault(k, set()).add(i)

    def become(self, other):
        self.P = other.P
        self.nz = other.nz
        self.supp = other.supp
        self.grp = other.grp
        self.sg = other.sg
        self.red = None

    def copy(self):
        s = ZState.__new__(ZState)
        s.cmax = self.cmax
        s.P = [list(p) for p in self.P]
        s.nz = [list(x) for x in self.nz]
        s.supp = self.supp
        s.grp = [{k: set(v) for k, v in g.items()} for g in self.grp]
        s.sg = [list(x) for x in self.sg]
        s.red = None
        return s

    def prods(self):
        return [tuple(p) for p in self.P]

    def explicit(self):
        return [tuple(p) for p in self.P]

    def pairs(self):
        out = []
        for m in range(3):
            for s in self.grp[m].values():
                if len(s) > 1:
                    l = sorted(s)
                    n = len(l)
                    for a in range(n):
                        for b in range(a + 1, n):
                            out.append((l[a], l[b], m))
        return out

    def moves(self):
        out = []
        for p, q, m in self.pairs():
            o0, o1 = OTHER[m]
            for i, j in ((p, q), (q, p)):
                for xs, ys in ((o0, o1), (o1, o0)):
                    for t in TSET:
                        out.append((i, j, m, xs, ys, t))
        if PPLUS > 0:
            out.extend(_plus_candidates(self))
        return out

    def random_move(self, rng, pl=None):
        if PPLUS > 0 and rng.random() < PPLUS:
            mv = _plus_move(self, rng)
            if mv is not None:
                return mv
        if pl is None:
            pl = self.pairs()
        if not pl:
            return None
        p, q, m = pl[rng.randrange(len(pl))]
        o0, o1 = OTHER[m]
        if rng.random() < 0.5:
            p, q = q, p
        if rng.random() < 0.5:
            o0, o1 = o1, o0
        return (p, q, m, o0, o1, TSET[rng.randrange(len(TSET))])

    def eval(self, mv):
        if mv[0] == "P":
            return (mv[1].supp - self.supp, None, None)
        i, j, m, xs, ys, t = mv
        P = self.P
        Xi, Xj, Yi, Yj = P[i][xs], P[j][xs], P[i][ys], P[j][ys]
        nX = tuple([a + t * b for a, b in zip(Xi, Xj)])
        lt = self.sg[i][m] * self.sg[j][m] * t
        nY = tuple([a - lt * b for a, b in zip(Yj, Yi)])
        C = self.cmax
        if max(nX) > C or min(nX) < -C or max(nY) > C or min(nY) < -C:
            return None
        d = nnz(nX) - self.nz[i][xs] + nnz(nY) - self.nz[j][ys]
        return d, nX, nY

    def _set(self, i, m, f):
        old = self.P[i][m]
        k0, _ = norm(old)
        g = self.grp[m]
        s = g[k0]
        s.discard(i)
        if not s:
            del g[k0]
        k1, sg = norm(f)
        g.setdefault(k1, set()).add(i)
        self.sg[i][m] = sg
        n1 = nnz(f)
        self.supp += n1 - self.nz[i][m]
        self.nz[i][m] = n1
        self.P[i][m] = f
        return old

    def apply(self, mv, ev=None):
        if mv[0] == "P":
            old = self.copy()
            new = mv[1].copy()
            self.become(new)
            self.red = mv[2]
            return ("P", old)
        if ev is None:
            ev = self.eval(mv)
        i, j, m, xs, ys, t = mv
        d, nX, nY = ev
        oX = self._set(i, xs, nX)
        oY = self._set(j, ys, nY)
        if self.nz[i][xs] == 0 or self.nz[j][ys] == 0:
            self.red = [tuple(p) for p in self.P if all(any(f) for f in p)]
        else:
            r = self._merge_check(i)
            if r is None:
                r = self._merge_check(j)
            if r is not None:
                self.red = r
        return (i, j, xs, ys, oX, oY)

    def undo(self, rec):
        if rec[0] == "P":
            self.become(rec[1])
            return
        i, j, xs, ys, oX, oY = rec
        self._set(j, ys, oY)
        self._set(i, xs, oX)
        self.red = None

    def _merge_check(self, i):
        keys = [norm(self.P[i][m])[0] for m in range(3)]
        for m1 in range(3):
            for k in self.grp[m1].get(keys[m1], ()):
                if k == i:
                    continue
                for m2 in range(m1 + 1, 3):
                    if norm(self.P[k][m2])[0] == keys[m2]:
                        m3 = 3 - m1 - m2
                        al = self.sg[i][m1] * self.sg[k][m1]
                        be = self.sg[i][m2] * self.sg[k][m2]
                        h = tuple(al * be * a + b for a, b in zip(self.P[i][m3], self.P[k][m3]))
                        out = []
                        for q, p in enumerate(self.P):
                            if q == i:
                                continue
                            if q == k:
                                p = list(p)
                                p[m3] = h
                            if all(any(f) for f in p):
                                out.append(tuple(p))
                        return out
        return None

    def canon(self):
        prods = []
        for a, b, c in self.P:
            a2, sa = norm(a)
            b2, sb = norm(b)
            s = sa * sb
            prods.append((a2, b2, c if s == 1 else tuple(-x for x in c)))
        prods.sort()
        return tuple(prods)

    def pattern(self):
        return tuple(sorted(tuple(tuple(1 if e else 0 for e in f) for f in p) for p in self.P))

    def product_moves(self, k):
        out = []
        for m in range(3):
            key = norm(self.P[k][m])[0]
            grp = self.grp[m].get(key, ())
            if len(grp) < 2:
                continue
            o0, o1 = OTHER[m]
            for q in grp:
                if q == k:
                    continue
                for xs, ys in ((o0, o1), (o1, o0)):
                    for t in TSET:
                        out.append((k, q, m, xs, ys, t))
                        out.append((q, k, m, xs, ys, t))
        return out


# ----------------------------------------------------------------------------------------------------------- projective engine
class PState:
    """projective engine over Q (primitive integer vectors + rational scalars) or F_p (normalised vectors + scalars)."""
    __slots__ = ("P", "L", "nz", "supp", "grp", "cmax", "red")

    def __init__(self, prods, cmax=None, _raw=False):
        self.cmax = CMAX if cmax is None else cmax
        self.red = None
        if _raw:
            return
        P, L = [], []
        for p in prods:
            lam = 1
            fs = []
            for f in p:
                if RING == "F":
                    pr, s = _prim_mod([int(e) % PP for e in f])
                    lam = lam * s % PP
                else:
                    pr, s = _prim_q([Fr(e) if isinstance(e, Fr) else int(e) for e in f])
                    lam = lam * s
                fs.append(pr)
            if RING != "F":
                lam = Fr(lam)
            P.append(fs)
            L.append(lam)
        self.P, self.L = P, L
        self._index()

    def _index(self):
        self.nz = [[nnz(f) for f in p] for p in self.P]
        self.supp = sum(map(sum, self.nz))
        self.grp = [dict(), dict(), dict()]
        for i, p in enumerate(self.P):
            for m in range(3):
                self.grp[m].setdefault(p[m], set()).add(i)

    def become(self, other):
        self.P, self.L, self.nz, self.supp, self.grp = other.P, other.L, other.nz, other.supp, other.grp
        self.red = None

    def copy(self):
        s = PState(None, self.cmax, _raw=True)
        s.P = [list(p) for p in self.P]
        s.L = list(self.L)
        s.nz = [list(x) for x in self.nz]
        s.supp = self.supp
        s.grp = [{k: set(v) for k, v in g.items()} for g in self.grp]
        return s

    def explicit(self):
        out = []
        for p, lam in zip(self.P, self.L):
            if RING == "F":
                out.append((tuple(lam * e % PP for e in p[0]), p[1], p[2]))
            else:
                out.append((tuple(lam * e for e in p[0]), p[1], p[2]))
        return out

    def prods(self):
        return self.explicit()

    def pairs(self):
        out = []
        for m in range(3):
            for s in self.grp[m].values():
                if len(s) > 1:
                    l = sorted(s)
                    n = len(l)
                    for a in range(n):
                        for b in range(a + 1, n):
                            out.append((l[a], l[b], m))
        return out

    def moves(self):
        out = []
        for p, q, m in self.pairs():
            o0, o1 = OTHER[m]
            for i, j in ((p, q), (q, p)):
                for xs, ys in ((o0, o1), (o1, o0)):
                    for t in TSET:
                        out.append((i, j, m, xs, ys, t))
        if PPLUS > 0:
            out.extend(_plus_candidates(self))
        return out

    def random_move(self, rng, pl=None):
        if PPLUS > 0 and rng.random() < PPLUS:
            mv = _plus_move(self, rng)
            if mv is not None:
                return mv
        if pl is None:
            pl = self.pairs()
        if not pl:
            return None
        p, q, m = pl[rng.randrange(len(pl))]
        o0, o1 = OTHER[m]
        if rng.random() < 0.5:
            p, q = q, p
        if rng.random() < 0.5:
            o0, o1 = o1, o0
        return (p, q, m, o0, o1, TSET[rng.randrange(len(TSET))])

    def eval(self, mv):
        """returns (delta_support, new_Xi, new_Yj, Li', Lj') or None (cap exceeded)."""
        if mv[0] == "P":
            return (mv[1].supp - self.supp, None, None)
        i, j, m, xs, ys, t = mv
        P = self.P
        Xi, Xj, Yi, Yj = P[i][xs], P[j][xs], P[i][ys], P[j][ys]
        Li, Lj = self.L[i], self.L[j]
        if RING == "F":
            p = PP
            nX, s = _prim_mod([(a + t * b) % p for a, b in zip(Xi, Xj)])
            nLi = Li * s % p
            lt = Li * t % p
            nY, s2 = _prim_mod([(Lj * a - lt * b) % p for a, b in zip(Yj, Yi)])
            nLj = s2
        else:
            al, be = t
            nX, s = _prim_int([al * a + be * b for a, b in zip(Xi, Xj)])
            nLi = Li * s / al
            # V = Lj Yj - Li (be/al) Yi
            c1 = Lj
            c2 = Li * be / al
            dd = c1.denominator * c2.denominator // math.gcd(c1.denominator, c2.denominator)
            n1 = c1.numerator * (dd // c1.denominator)
            n2 = c2.numerator * (dd // c2.denominator)
            nY, s2 = _prim_int([n1 * a - n2 * b for a, b in zip(Yj, Yi)])
            nLj = Fr(s2, dd)
            C = self.cmax
            if max(nX) > C or min(nX) < -C or max(nY) > C or min(nY) < -C:
                return None
            if s and (abs(nLi.numerator) > LCAP or nLi.denominator > LCAP):
                return None
            if s2 and (abs(nLj.numerator) > LCAP or nLj.denominator > LCAP):
                return None
        d = nnz(nX) - self.nz[i][xs] + nnz(nY) - self.nz[j][ys]
        return d, nX, nY, nLi, nLj

    def _set(self, i, m, f):
        old = self.P[i][m]
        g = self.grp[m]
        s = g[old]
        s.discard(i)
        if not s:
            del g[old]
        g.setdefault(f, set()).add(i)
        n1 = nnz(f)
        self.supp += n1 - self.nz[i][m]
        self.nz[i][m] = n1
        self.P[i][m] = f
        return old

    def apply(self, mv, ev=None):
        if mv[0] == "P":
            old = self.copy()
            self.become(mv[1].copy())
            self.red = mv[2]
            return ("P", old)
        if ev is None:
            ev = self.eval(mv)
        i, j, m, xs, ys, t = mv
        d, nX, nY, nLi, nLj = ev
        oLi, oLj = self.L[i], self.L[j]
        oX = self._set(i, xs, nX)
        oY = self._set(j, ys, nY)
        self.L[i], self.L[j] = nLi, nLj
        if self.nz[i][xs] == 0 or self.nz[j][ys] == 0:
            self.red = [p for p in self.explicit() if all(any(f) for f in p)]
        else:
            r = self._merge_check(i)
            if r is None:
                r = self._merge_check(j)
            if r is not None:
                self.red = r
        return (i, j, xs, ys, oX, oY, oLi, oLj)

    def undo(self, rec):
        if rec[0] == "P":
            self.become(rec[1])
            return
        i, j, xs, ys, oX, oY, oLi, oLj = rec
        self._set(j, ys, oY)
        self._set(i, xs, oX)
        self.L[i], self.L[j] = oLi, oLj
        self.red = None

    def _merge_check(self, i):
        P = self.P
        for m1 in range(3):
            for k in self.grp[m1].get(P[i][m1], ()):
                if k == i:
                    continue
                for m2 in range(m1 + 1, 3):
                    if P[k][m2] == P[i][m2]:
                        m3 = 3 - m1 - m2
                        if RING == "F":
                            h, s = _prim_mod([(self.L[i] * a + self.L[k] * b) % PP for a, b in zip(P[i][m3], P[k][m3])])
                        else:
                            Li, Lk = self.L[i], self.L[k]
                            dd = Li.denominator * Lk.denominator // math.gcd(Li.denominator, Lk.denominator)
                            h, s = _prim_int([Li.numerator * (dd // Li.denominator) * a + Lk.numerator * (dd // Lk.denominator) * b
                                              for a, b in zip(P[i][m3], P[k][m3])])
                            s = Fr(s, dd)
                        ex = self.explicit()
                        out = [q for t, q in enumerate(ex) if t not in (i, k)]
                        if s:
                            newp = [None, None, None]
                            newp[m1] = P[i][m1]
                            newp[m2] = P[i][m2]
                            newp[m3] = h
                            if RING == "F":
                                newp[0] = tuple(s * e % PP for e in newp[0])
                            else:
                                newp[0] = tuple(s * e for e in newp[0])
                            out.append(tuple(newp))
                        return out
        return None

    def canon(self):
        return tuple(sorted((p[0], p[1], p[2], lam) for p, lam in zip(self.P, self.L)))

    def pattern(self):
        return tuple(sorted(tuple(tuple(1 if e else 0 for e in f) for f in p) for p in self.P))

    def product_moves(self, k):
        out = []
        for m in range(3):
            grp = self.grp[m].get(self.P[k][m], ())
            if len(grp) < 2:
                continue
            o0, o1 = OTHER[m]
            for q in grp:
                if q == k:
                    continue
                for xs, ys in ((o0, o1), (o1, o0)):
                    for t in TSET:
                        out.append((k, q, m, xs, ys, t))
                        out.append((q, k, m, xs, ys, t))
        return out


State = ZState


# ----------------------------------------------------------------------------------------------------------- plus macro
def _sub(a, b):
    if RING == "F":
        return tuple((x - y) % PP for x, y in zip(a, b))
    return tuple(x - y for x, y in zip(a, b))


def plus_macro(st, rng):
    """one plus-transition excursion: rank 23 -> 24 (plus) -> random flips -> reduction back to 23.  Returns
    (new_state, rank22_list_or_None) or None."""
    STATS["plus_tried"] += 1
    ex = st.explicit()
    n = len(ex)
    i, k = rng.sample(range(n), 2)
    m = rng.randrange(3)
    a, ap = ex[i][m], ex[k][m]
    d = _sub(a, ap)
    if not any(d):
        return None
    if RING == "Z" and (max(d) > st.cmax or min(d) < -st.cmax):
        return None
    pi = list(ex[i])
    pi[m] = d
    pn = list(ex[i])
    pn[m] = ap
    prods = [q for t, q in enumerate(ex) if t != i] + [tuple(pi), tuple(pn)]
    s = State(prods)
    if RING != "F" and any(max(f) > st.cmax or min(f) < -st.cmax for pp in s.P for f in pp):
        return None
    c0 = st.canon()
    top = st.supp + PLUS_W
    pl = s.pairs()
    for _ in range(PLUS_K):
        mv = None
        if not pl:
            break
        p, q, mm = pl[rng.randrange(len(pl))]
        o0, o1 = OTHER[mm]
        if rng.random() < 0.5:
            p, q = q, p
        if rng.random() < 0.5:
            o0, o1 = o1, o0
        mv = (p, q, mm, o0, o1, TSET[rng.randrange(len(TSET))])
        ev = s.eval(mv)
        if ev is None or s.supp + ev[0] > top:
            continue
        s.apply(mv, ev)
        pl = s.pairs()
        if s.red is not None:
            r = s.red
            s.red = None
            if len(r) <= n:
                ns = State(r)
                if len(r) == n and ns.canon() == c0:
                    continue
                r22 = None
                if len(r) < n:
                    r22 = r
                else:
                    rr = find_reduction(ns.explicit())
                    if rr is not None:
                        r22 = rr
                if len(r) < n:
                    STATS["plus_rank22"] += 1
                    return None if len(r) < n - 1 else (st.copy(), r22)
                STATS["plus_ok"] += 1
                if r22 is not None:
                    STATS["plus_rank22"] += 1
                return ns, r22
    return None


def _plus_move(st, rng):
    res = plus_macro(st, rng)
    if res is None:
        return None
    ns, r22 = res
    return ("P", ns, r22, None, None, None)


def _plus_candidates(st, k=None):
    rng = random.Random(hash(st.canon()) ^ STATS["plus_tried"])
    out = []
    for _ in range(int(CFG.get("plus_enum", 2))):
        mv = _plus_move(st, rng)
        if mv is not None:
            out.append(mv)
    return out


def random_walk(st, K, rng, cap_supp=None):
    n = 0
    tries = 0
    while n < K and tries < 100 * K:
        tries += 1
        mv = st.random_move(rng)
        if mv is None:
            break
        ev = st.eval(mv)
        if ev is None:
            continue
        if cap_supp is not None and st.supp + ev[0] > cap_supp:
            continue
        st.apply(mv, ev)
        st.red = None
        n += 1
    return st


# ----------------------------------------------------------------------------------------------------------- lifting (F)
def sym(e):
    e %= PP
    return e - PP if e > PP // 2 else e


def lift_sym(prods_modp):
    """symmetric-representative lift of an explicit mod-p product list; returns integer products (maybe invalid)."""
    return [tuple(tuple(sym(e) for e in f) for f in p) for p in prods_modp]


def positions_of(prods):
    pos = []
    for t, p in enumerate(prods):
        for s in range(3):
            for c, e in enumerate(p[s]):
                if e:
                    pos.append((t, 9 * s + c))
    return pos


def pattern_solve(prods, timeout=120, tag="ps"):
    """exact pattern solver on the support pattern of prods (subprocess with timeout).  Returns (status, scheme_or_None)."""
    os.makedirs(os.path.join(T3C, "tmp"), exist_ok=True)
    fi = os.path.join(T3C, "tmp", "%s_%d_in.json" % (tag, os.getpid()))
    fo = os.path.join(T3C, "tmp", "%s_%d_out.json" % (tag, os.getpid()))
    json.dump(dict(positions=positions_of(prods)), open(fi, "w"))
    if os.path.exists(fo):
        os.remove(fo)
    try:
        subprocess.run([PY, PATTERN_JOB, fi, fo], capture_output=True, text=True, timeout=timeout,
                       cwd=os.path.dirname(PATTERN_JOB))
    except subprocess.TimeoutExpired:
        return "timeout", None
    if not os.path.exists(fo):
        return "error", None
    r = json.load(open(fo))
    if r.get("schemes"):
        x = r["schemes"][0]
        sch = [(tuple(Fr(v) for v in row[0:9]), tuple(Fr(v) for v in row[9:18]), tuple(Fr(v) for v in row[18:27]))
               for row in x]
        return r.get("status", "solved"), sch
    return r.get("status", "unknown"), None


# ----------------------------------------------------------------------------------------------------------- recorder
class Recorder:
    """best state, every distinct state of support <= 138, every rank reduction, a sample of 139 states."""

    def __init__(self, tag, keep139=2000):
        self.tag = tag
        self.t0 = time.time()
        self.c0 = time.process_time()
        self.best = 10 ** 9
        self.best_prods = None
        self.best_time = None
        self.low = {}
        self.reduced = {}
        self.s139 = {}
        self.n139 = set()
        self.keep139 = keep139
        self.steps = 0
        self.trace = []
        self.nlow_seen = 0

    def see(self, st):
        s = st.supp
        if st.red is not None:
            r = st.red
            st.red = None
            if len(r) < len(st.P):
                key = repr(sorted(map(repr, r)))
                if key not in self.reduced and len(self.reduced) < 200:
                    self.reduced[key] = [tuple(p) for p in r]
        if s < self.best:
            self.best = s
            self.best_prods = st.prods()
            self.best_time = time.time() - self.t0
            self.trace.append((round(self.best_time, 1), s))
        if s <= 139:
            c = st.canon()
            h = hash(c)
            if s <= 138:
                self.nlow_seen += 1
                if h not in self.low and len(self.low) < 500:
                    self.low[h] = st.prods()
            elif h not in self.n139:
                self.n139.add(h)
                if len(self.s139) < self.keep139:
                    self.s139[h] = (st.pattern(), st.prods())

    def summary(self):
        return dict(tag=self.tag, best_support=self.best, best_time_s=self.best_time, n_le138=len(self.low),
                    n_reductions=len(self.reduced), n_distinct139=len(self.n139), wall_s=round(time.time() - self.t0, 1),
                    cpu_s=round(time.process_time() - self.c0, 1), steps=self.steps, trace=self.trace[-40:],
                    plus_stats=dict(STATS))


# ----------------------------------------------------------------------------------------------------------- verify/save
def verify_file(path):
    r = subprocess.run([PY, VERIFY, path], capture_output=True, text=True, timeout=600)
    line = r.stdout.strip().splitlines()[-1]
    return json.loads(line)


def next_scheme_path(mid):
    os.makedirs(SCHEMES, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(SCHEMES, "%s_%d.json" % (mid, n))):
        n += 1
    return os.path.join(SCHEMES, "%s_%d.json" % (mid, n))


def start_patterns():
    out = set()
    for nm in CLASSES139:
        prods = load_start(nm)
        out.add(tuple(sorted(tuple(tuple(1 if e else 0 for e in f) for f in p) for p in prods)))
    return out


def _lift_for_save(kind, p, info):
    """returns a product list valid over Z/Q, or None.  For ring F: symmetric lift, then the exact pattern solver."""
    if RING != "F":
        return p
    q = lift_sym(p)
    if valid_int(q):
        info["lift"] = "symmetric"
        return q
    st, sch = pattern_solve(q, timeout=int(CFG.get("ps_timeout", 120)))
    info["lift"] = "pattern_solver:" + st
    return sch


def save_candidates(mid, rec, outdir, max139=5):
    os.makedirs(outdir, exist_ok=True)
    saved = []
    cands = []
    for k, r in rec.reduced.items():
        cands.append(("rank_reduction", r))
    for h, p in rec.low.items():
        cands.append(("support_le138", p))
    spat = start_patterns()
    seenpat = set()
    n139 = 0
    lift_stats = dict(tried=0, symmetric_valid=0)
    for h, (pat, p) in rec.s139.items():
        if n139 >= max139:
            break
        if pat in spat or pat in seenpat:
            continue
        if RING == "F":
            lift_stats["tried"] += 1
            q = lift_sym(p)
            if not valid_int(q):
                continue
            lift_stats["symmetric_valid"] += 1
        seenpat.add(pat)
        cands.append(("support139", p))
        n139 += 1
    nlow_ps = 0
    for kind, p in cands:
        info = {}
        if RING == "F" and kind != "support139":
            nlow_ps += 1
            if nlow_ps > int(CFG.get("max_ps", 20)):
                saved.append(dict(kind=kind, valid=False, note="pattern-solver budget exhausted"))
                continue
        q = _lift_for_save(kind, p, info)
        if q is None:
            entry = dict(kind=kind, valid=False, support=sum(nnz(tuple(f)) for pp in p for f in pp), rank=len(p))
            entry.update(info)
            saved.append(entry)
            continue
        q = [tuple(tuple(f) for f in pp) for pp in q if all(any(f) for f in pp)]
        tmp = os.path.join(outdir, "cand_%s_%d.json" % (rec.tag, len(saved) + 1))
        json.dump(to_hill(q), open(tmp, "w"))
        v = verify_file(tmp)
        entry = dict(kind=kind, rank=v["rank"], support=v["support"], valid=v["valid"], tmp=tmp)
        entry.update(info)
        if v["valid"] and (v["support"] <= 139 or v["rank"] <= 22):
            if kind == "support139" or v["support"] <= 138 or v["rank"] <= 22:
                dst = next_scheme_path(mid)
                with open(dst, "x") as f:
                    json.dump(to_hill(q), f)
                v2 = verify_file(dst)
                entry.update(path=dst, valid=v2["valid"], rank=v2["rank"], support=v2["support"])
        saved.append(entry)
    with open(os.path.join(outdir, "%s_139states.jsonl" % rec.tag), "w") as f:
        for h, (pat, p) in rec.s139.items():
            f.write(json.dumps(to_hill(p)) + "\n")
    return saved, lift_stats


def stop_requested():
    return os.path.exists(os.path.join(T3C, "STOP"))
