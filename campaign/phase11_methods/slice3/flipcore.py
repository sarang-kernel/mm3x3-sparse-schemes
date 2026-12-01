"""flipcore.py -- shared exact integer flip engine for Phase 11 slice 3 (T31-T40), strict track.

A state is a rank-23 scheme with integer coefficients (|entry| <= CMAX).  A flip uses two products i, j whose factors in one
slot m are equal up to sign, a_i = lam a_j (lam = +-1):
    a_i (x) X_i (x) Y_i + a_j (x) X_j (x) Y_j = a_i (x) (X_i + t X_j) (x) Y_i + a_j (x) X_j (x) (Y_j - lam t Y_i),
with t = +-1 and (X, Y) the two remaining slots in either order.  Every flip preserves the tensor exactly, so validity is
inherited from the start.  A flip that makes a factor zero, or makes two products share two factors up to sign, yields a
rank-22 scheme; such reductions are recorded (the rank-23 state itself is kept).
Inputs used: only P11/starts/*.json and the integer collection hks_all.npy (allowed starts of the strict track).
"""
import json
import os
import random
import subprocess
import sys
import time

ROOT = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes"
P11 = os.path.join(ROOT, "campaign", "phase11_methods")
S3 = os.path.join(P11, "slice3")
STARTS = os.path.join(P11, "starts")
SCHEMES = os.environ.get("SLICE3_SCHEMES") or os.path.join(P11, "schemes")  # override only for smoke tests
HKS = os.path.join(ROOT, "campaign", "phase5", "S5_ml_reformulations_process", "hks", "hks_all.npy")
VERIFY = os.path.join(P11, "verify.py")
PY = sys.executable
CLASSES139 = ["smirnov139", "laneA139", "c235e139", "classD139"]
OTHER_STARTS = ["hks142_C01", "hks142_nonperfect", "bilr_addtlone", "bilr_addtlthree", "bilr_addtltwo", "bilr_lad",
                "bilr_twofix", "bilr_zfzt", "laderman", "schoolbook"]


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


def to_hill(prods):
    return {"u": [list(p[0]) for p in prods], "v": [list(p[1]) for p in prods], "w": [list(p[2]) for p in prods]}


TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}


def valid_int(prods):
    """fast exact integer check of the 729 identities (used for asserts; the final check is verify.py)."""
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
    for key, v in T.items():
        if v != (1 if key in TGT else 0):
            return False
    return all(T.get(key, 0) == 1 for key in TGT)


# ----------------------------------------------------------------------------------------------------------- engine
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


class State:
    __slots__ = ("P", "nz", "supp", "grp", "sg", "cmax", "red")

    def __init__(self, prods, cmax=2):
        self.cmax = cmax
        self.P = [list(p) for p in prods]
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

    def copy(self):
        s = State.__new__(State)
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

    # ---- moves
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
        """all flips as tuples (i, j, m, xs, ys, t)."""
        out = []
        for p, q, m in self.pairs():
            o0, o1 = OTHER[m]
            for i, j in ((p, q), (q, p)):
                for xs, ys in ((o0, o1), (o1, o0)):
                    out.append((i, j, m, xs, ys, 1))
                    out.append((i, j, m, xs, ys, -1))
        return out

    def random_move(self, rng, pl=None):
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
        return (p, q, m, o0, o1, 1 if rng.random() < 0.5 else -1)

    def eval(self, mv):
        """returns (delta_support, new_Xi, new_Yj) or None when the coefficient cap is exceeded."""
        i, j, m, xs, ys, t = mv
        P = self.P
        Xi, Xj, Yi, Yj = P[i][xs], P[j][xs], P[i][ys], P[j][ys]
        if t == 1:
            nX = tuple([a + b for a, b in zip(Xi, Xj)])
        else:
            nX = tuple([a - b for a, b in zip(Xi, Xj)])
        if self.sg[i][m] * self.sg[j][m] * t == 1:
            nY = tuple([a - b for a, b in zip(Yj, Yi)])
        else:
            nY = tuple([a + b for a, b in zip(Yj, Yi)])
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
        """apply a flip; returns an undo record.  Sets self.red to a rank-22 product list if the flip creates a reduction."""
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
        i, j, xs, ys, oX, oY = rec
        self._set(j, ys, oY)
        self._set(i, xs, oX)
        self.red = None

    def _merge_check(self, i):
        """if product i shares two slots (up to sign) with another product, return the reduced product list."""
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
        """all flips that modify product k (as i with X_i or as j with Y_j)."""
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
                    for t in (1, -1):
                        out.append((k, q, m, xs, ys, t))
                        out.append((q, k, m, xs, ys, t))
        return out


def random_walk(st, K, rng, cap_supp=None):
    """K random flips (any support change, coefficient cap respected); used to build perturbed control states."""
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


# ----------------------------------------------------------------------------------------------------------- recorder
class Recorder:
    """keeps the best state, every distinct state of support <= 138, every rank reduction, and a sample of 139 states."""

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

    def see(self, st):
        s = st.supp
        if st.red is not None:
            r = st.red
            st.red = None
            key = repr(sorted(r))
            if key not in self.reduced:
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
                if h not in self.low:
                    self.low[h] = st.prods()
            elif h not in self.n139:
                self.n139.add(h)
                if len(self.s139) < self.keep139:
                    self.s139[h] = (st.pattern(), st.prods())

    def summary(self):
        return dict(tag=self.tag, best_support=self.best, best_time_s=self.best_time, n_le138=len(self.low),
                    n_reductions=len(self.reduced), n_distinct139=len(self.n139), wall_s=round(time.time() - self.t0, 1),
                    cpu_s=round(time.process_time() - self.c0, 1), steps=self.steps, trace=self.trace[-40:])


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


def start_canons():
    out = set()
    for nm in CLASSES139:
        out.add(hash(State(load_start(nm)).canon()))
    return out


def save_candidates(mid, rec, outdir, max139=5):
    """verify and save: all rank reductions, all support <= 138 states, and up to max139 support-139 states with distinct
    support patterns that are not one of the four allowed start files.  Returns list of saved scheme records."""
    os.makedirs(outdir, exist_ok=True)
    saved = []
    cands = []
    for k, r in rec.reduced.items():
        cands.append(("rank_reduction", r))
    for h, p in rec.low.items():
        cands.append(("support_le138", p))
    sc = start_canons()
    seenpat = set()
    n139 = 0
    for h, (pat, p) in rec.s139.items():
        if n139 >= max139:
            break
        if h in sc or pat in seenpat:
            continue
        seenpat.add(pat)
        cands.append(("support139", p))
        n139 += 1
    for kind, p in cands:
        tmp = os.path.join(outdir, "cand_%s_%d.json" % (rec.tag, len(saved) + 1))
        json.dump(to_hill(p), open(tmp, "w"))
        v = verify_file(tmp)
        entry = dict(kind=kind, rank=v["rank"], support=v["support"], valid=v["valid"], tmp=tmp)
        if v["valid"]:
            dst = next_scheme_path(mid)
            with open(dst, "x") as f:
                json.dump(to_hill([q for q in p if all(any(g) for g in q)]), f)
            v2 = verify_file(dst)
            entry.update(path=dst, valid=v2["valid"], rank=v2["rank"], support=v2["support"])
        saved.append(entry)
    with open(os.path.join(outdir, "%s_139states.jsonl" % rec.tag), "w") as f:
        for h, (pat, p) in rec.s139.items():
            f.write(json.dumps(to_hill(p)) + "\n")
    return saved


def control_state(seed, K=30, cls=None):
    """positive-control instance: a support-139 class (allowed start) perturbed by K random flips (seeded)."""
    rng = random.Random(seed)
    nm = cls or CLASSES139[seed % 4]
    st = State(load_start(nm))
    random_walk(st, K, rng)
    return nm, st


def stop_requested():
    return os.path.exists(os.path.join(S3, "STOP"))
