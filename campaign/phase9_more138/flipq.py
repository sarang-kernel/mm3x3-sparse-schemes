"""flipq.py -- breadth-first exploration of the rational flip graph from a scheme, under a support cap (3 November 2026).

A flip uses two products whose factors in one slot are proportional, a_i = lam * a_j:
    lam a_j (x) X_i (x) Y_i + a_j (x) X_j (x) Y_j  =  lam a_j (x) (X_i + t X_j) (x) Y_i + a_j (x) X_j (x) (Y_j - lam t Y_i),
and likewise with the roles of the two remaining slots exchanged.  The parameter t is taken from the finite set of values that
cancel an entry of X_i + t X_j or of Y_j - lam t Y_i (cancellation flips), together with the multipliers of the Phase 8
dyadic search (+-1, +-2, +-1/2, +-4, +-1/4); new coefficients of height above HMAX are rejected.  Every flip preserves the tensor exactly, so validity is inherited; schemes of support <= 138 found are re-verified.
States are identified up to permutation and rescaling of products (each a- and b-factor scaled to leading entry 1).
A product with a zero factor is dropped (rank reduction; reported separately).

Usage: python flipq.py START.json CAP MAXSTATES WALLSECONDS OUTPREFIX
"""
import hashlib
import json
import sys
import time
from collections import deque
from fractions import Fraction as F

MULTS = [F(1), F(-1), F(2), F(-2), F(1, 2), F(-1, 2), F(4), F(-4), F(1, 4), F(-1, 4)]
HMAX = 64
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}


def load_hill(p):
    d = json.load(open(p))
    q = lambda e: F(e[0], e[1]) if isinstance(e, list) else F(e)
    return [tuple(tuple(q(e) for e in d[k][t]) for k in ("u", "v", "w")) for t in range(len(d["u"]))]


def valid(s):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                if sum(a[i] * b[j] * c[k] for a, b, c in s) != (1 if (i, j, k) in TGT else 0):
                    return False
    return True


def lead_scale(x):
    for e in x:
        if e:
            return e
    return None


def canon(s):
    prods = []
    for a, b, c in s:
        la, lb = lead_scale(a), lead_scale(b)
        prods.append((tuple(e / la for e in a), tuple(e / lb for e in b), tuple(e * la * lb for e in c)))
    return tuple(sorted(prods))


def key_of(s):
    return hashlib.blake2b(repr(canon(s)).encode(), digest_size=16).digest()


def ser(s):
    return ";".join(",".join(str(e) for f in p for e in f) for p in s)


def deser(z):
    out = []
    for p in z.split(";"):
        xs = [F(e) for e in p.split(",")]
        out.append((tuple(xs[:9]), tuple(xs[9:18]), tuple(xs[18:])))
    return out


def supp(s):
    return sum(1 for p in s for f in p for e in f if e)


def prop(x, y):
    """lam with x = lam * y, or None."""
    lam = None
    for a, b in zip(x, y):
        if (a == 0) != (b == 0):
            return None
        if a:
            r = a / b
            if lam is None:
                lam = r
            elif r != lam:
                return None
    return lam


def neighbours(s, cap):
    n = len(s)
    base = supp(s)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for m in range(3):
                lam = prop(s[i][m], s[j][m])
                if lam is None:
                    continue
                o = [k for k in range(3) if k != m]
                for (xs, ys) in ((o[0], o[1]), (o[1], o[0])):
                    Xi, Xj, Yi, Yj = s[i][xs], s[j][xs], s[i][ys], s[j][ys]
                    ts = set(MULTS)
                    for k in range(9):
                        if Xi[k] and Xj[k]:
                            ts.add(-Xi[k] / Xj[k])
                        if Yj[k] and Yi[k]:
                            ts.add(Yj[k] / (lam * Yi[k]))
                    for t in ts:
                        nXi = tuple(a + t * b for a, b in zip(Xi, Xj))
                        nYj = tuple(a - lam * t * b for a, b in zip(Yj, Yi))
                        d = (sum(1 for e in nXi if e) - sum(1 for e in Xi if e)
                             + sum(1 for e in nYj if e) - sum(1 for e in Yj if e))
                        if base + d > cap:
                            continue
                        new = [list(p) for p in s]
                        new[i][xs] = nXi
                        new[j][ys] = nYj
                        if any(max(abs(e.numerator), e.denominator) > HMAX for e in nXi + nYj if e):
                            continue
                        new = [tuple(p) for p in new]
                        if any(not any(f) for p in new for f in p):
                            new = [p for p in new if all(any(f) for f in p)]
                        yield new


def main():
    start, cap, maxst, wall, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    s0 = load_hill(start)
    assert valid(s0)
    t0 = time.time()
    seen = {key_of(s0)}
    Q = deque([ser(s0)])
    found, lowrank, hist = {}, [], {}
    edges = 0
    status = "closed"
    while Q:
        if len(seen) >= maxst:
            status = "state_limit"; break
        if time.time() - t0 > wall:
            status = "wall_limit"; break
        s = deser(Q.popleft())
        for nb in neighbours(s, cap):
            edges += 1
            key = key_of(nb)
            if key in seen:
                continue
            sp = supp(nb)
            seen.add(key)
            hist[sp] = hist.get(sp, 0) + 1
            if len(nb) < 23:
                lowrank.append(nb)
            elif sp <= 138:
                found[key] = nb
            Q.append(ser(nb))
        if len(seen) % 2000 < 30:
            print(f"states={len(seen)} queue={len(Q)} edges={edges} found138={len(found)} t={time.time()-t0:.0f}", flush=True)
    q = lambda x: int(x) if x.denominator == 1 else [x.numerator, x.denominator]
    out = dict(start=start, cap=cap, status=status, states=len(seen), edges=edges, seconds=round(time.time() - t0, 1),
               support_hist={str(k): v for k, v in sorted(hist.items())}, rank_reductions=len(lowrank),
               support138=[dict(valid=valid(s), support=supp(s),
                                scheme={"u": [[q(e) for e in p[0]] for p in s], "v": [[q(e) for e in p[1]] for p in s],
                                        "w": [[q(e) for e in p[2]] for p in s]}) for s in found.values()])
    json.dump(out, open(outp + ".json", "w"))
    print(json.dumps({k: out[k] for k in ("status", "states", "edges", "seconds", "support_hist", "rank_reductions")}),
          len(found), flush=True)


if __name__ == "__main__":
    main()
