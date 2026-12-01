"""family138.py -- the one-parameter family of support-138 schemes on the support pattern of R (3 November 2026).

Derivation (exact).  On R's support pattern every cell of the tensor receives one term (27 target cells), two terms (65
zero cells) or three terms (4 zero cells).  The one- and two-term cells are binomial equations; with Smith invariants all
1 their solutions over any field form a torus x = R * t^K, t in G_m^54 (K an integral kernel basis).  The per-product
rescalings and the diagonal changes of basis act on it through a 52-dimensional subtorus, so two moduli remain.  In
coordinates (u, v) on that 2-dimensional quotient (normalised so that R is (1, 1)), each of the four three-term cells
reduces to the same equation u = 2 v - 1.  Hence the schemes with R's support pattern are exactly the points of the
rational curve
        S(v),  v in Q \\ {0, 1/2},   each coefficient = R's coefficient * (2v - 1)^a * v^b,  a, b in {-1, 0, 1},
and the three with signed powers of two (Phase 8) are v = 1 (R), v = 1/4 (A) and v = -1/2 (B).  The map
v -> v / (2v - 1) is a symmetry of the family (it fixes R and exchanges A and B), and j(v) = v^2 / (2v - 1) is invariant
under it.

Outputs (results/):  family.json (the exponents (a, b) of every coefficient), members/*.json in the hill format
({u, v, w}, rationals as [num, den]), verify.json (exact checks), equivalence.json (complete test on every pair).

Usage: python family138.py [N]   (N new classes, default 20)
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F
from math import gcd, log

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
CAMP = os.path.join(PROJ, "campaign")
OUT = os.path.join(HERE, "results")
sys.path.insert(0, os.path.join(PROJ, "reverification", "gl_equivalence"))
import gl_full_test as glt  # noqa: E402

TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
R_FILE = os.path.join(CAMP, "phase5", "M5_dyadic", "s138_exact.txt")
A_FILE = os.path.join(CAMP, "phase8", "schemes", "s138_variantA_exact.txt")
B_FILE = os.path.join(CAMP, "phase8", "schemes", "s138_variantB_exact.txt")
PQ_MAX = 8  # candidate classes: v = p/q with |p|, |q| <= PQ_MAX


def load_txt(p):
    t = open(p).read().split()
    r = int(t[0])
    xs = [F(x) for x in t[1:1 + 27 * r]]
    return [xs[27 * i:27 * i + 27] for i in range(r)]


def valid_exact(s):
    return all(sum(r[i] * r[9 + j] * r[18 + k] for r in s) == (1 if (i, j, k) in TGT else 0)
               for i in range(9) for j in range(9) for k in range(9))


def cells(s):
    c = {}
    for t, r in enumerate(s):
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                c.setdefault((i, j, k), []).append(t)
    return c


def col_reduce(Mrows, n):
    """Unimodular column operations: Mrows * U = [H | 0]; returns (H, U, rank)."""
    M = [row[:] for row in Mrows]
    U = [[int(i == j) for j in range(n)] for i in range(n)]
    col = 0
    for i in range(len(M)):
        while True:
            nz = [j for j in range(col, n) if M[i][j] != 0]
            if not nz:
                break
            p = min(nz, key=lambda j: abs(M[i][j]))
            for row in M:
                row[col], row[p] = row[p], row[col]
            for row in U:
                row[col], row[p] = row[p], row[col]
            done = True
            for j in range(col + 1, n):
                if M[i][j]:
                    q = M[i][j] // M[i][col]
                    for row in M:
                        row[j] -= q * row[col]
                    for row in U:
                        row[j] -= q * row[col]
                    if M[i][j]:
                        done = False
            if done:
                break
        if col < n and M[i][col] != 0:
            col += 1
    H = [[M[i][j] for j in range(col)] for i in range(len(M))]
    return H, U, col


def int_kernel(A, n):
    H, U, rk = col_reduce(A, n)
    K = [[U[r][c] for c in range(rk, n)] for r in range(n)]
    assert all(sum(A[a][r] * K[r][c] for r in range(n)) == 0 for a in range(len(A)) for c in range(n - rk))
    return K, rk


def trivial_vectors(s, coords):
    """Exponent changes of the coordinates under the diagonal changes of basis (9) and the rescalings (2 per product)."""
    nt = len(s)
    V = []
    for g in range(9 + 2 * nt):
        v = []
        for (t, c) in coords:
            blk, e = divmod(c, 9)
            if blk == 0:
                x, y = divmod(e, 3); a = (g == x) - (g == 3 + y) + (g == 9 + t)
            elif blk == 1:
                x, y = divmod(e, 3); a = (g == 3 + x) - (g == 6 + y) + (g == 9 + nt + t)
            else:
                zc, xr = divmod(e, 3); a = -(g == xr) + (g == 6 + zc) - (g == 9 + t) - (g == 9 + nt + t)
            v.append(a)
        V.append(v)
    return V


def derive(R):
    coords = [(t, c) for t, r in enumerate(R) for c in range(27) if r[c]]
    idx = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    rows, tri, shape = [], [], {}
    for (i, j, k), ts in cells(R).items():
        terms = [[idx[(t, i)], idx[(t, 9 + j)], idx[(t, 18 + k)]] for t in ts]
        tg = (i, j, k) in TGT
        shape[f"{'target' if tg else 'zero'}_{len(ts)}terms"] = shape.get(f"{'target' if tg else 'zero'}_{len(ts)}terms", 0) + 1
        if tg and len(ts) == 1:
            row = [0] * n
            for a in terms[0]:
                row[a] += 1
            rows.append(row)
        elif not tg and len(ts) == 2:
            row = [0] * n
            for a in terms[0]:
                row[a] += 1
            for a in terms[1]:
                row[a] -= 1
            rows.append(row)
        else:
            tri.append(((i, j, k), tg, terms))
    assert all(not tg and len(terms) == 3 for (_, tg, terms) in tri)
    K, rank = int_kernel(rows, n)
    d = n - rank
    trank = int(np.linalg.matrix_rank(np.array(trivial_vectors(R, coords), dtype=float)))

    def char_vec(ta, tb):
        w = [0] * n
        for a in tb:
            w[a] += 1
        for a in ta:
            w[a] -= 1
        return [sum(w[r] * K[r][c] for r in range(n)) for c in range(d)]

    CH, EQ = [], []
    for (cell, tg, terms) in tri:
        vals = []
        for tm in terms:
            v = F(1)
            for a in tm:
                t, c = coords[a]
                v *= R[t][c]
            vals.append(v)
        CH.append(char_vec(terms[0], terms[1]))
        CH.append(char_vec(terms[0], terms[2]))
        EQ.append((cell, vals))
    Kc, _ = int_kernel(CH, d)
    Sat, _ = int_kernel([[Kc[r][c] for r in range(d)] for c in range(len(Kc[0]))], d)
    B = [[Sat[r][c] for r in range(d)] for c in range(len(Sat[0]))]
    assert len(B) == 2
    Bm = np.array(B, dtype=float).T
    co = []
    for ch in CH:
        x = np.linalg.lstsq(Bm, np.array(ch, dtype=float), rcond=None)[0]
        xi = tuple(int(round(y)) for y in x)
        assert np.allclose(Bm @ np.array(xi), np.array(ch))
        co.append(xi)
    H, U2, _ = col_reduce(B, d)
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    assert abs(det) == 1
    Hinv = [[F(H[1][1], det), F(-H[0][1], det)], [F(-H[1][0], det), F(H[0][0], det)]]
    lam = [[sum(U2[r][k] * Hinv[k][j] for k in range(2)) for r in range(d)] for j in range(2)]
    assert all(x.denominator == 1 for l in lam for x in l)
    lam = [[int(x) for x in l] for l in lam]
    Klam = [[sum(K[r][c] * lam[j][c] for c in range(d)) for r in range(n)] for j in range(2)]
    trinomials = []
    for i, (cell, vals) in enumerate(EQ):
        trinomials.append(dict(cell=list(cell), term_values_at_R=[str(x) for x in vals],
                               sigma_exponent_uv=list(co[2 * i]), rho_exponent_uv=list(co[2 * i + 1])))
    return dict(coords=coords, n=n, cell_shape=shape, binomial_rank=rank, torus_dim=d, trivial_rank=trank,
                moduli_before_trinomials=d - trank, trinomials=trinomials, exp_u=Klam[0], exp_v=Klam[1])


def member(R, fam, v):
    v = F(v)
    u = 2 * v - 1
    assert u != 0 and v != 0
    s = [row[:] for row in R]
    for a, (t, c) in enumerate(fam["coords"]):
        s[t][c] = R[t][c] * u ** fam["exp_u"][a] * v ** fam["exp_v"][a]
    return s


def jinv(v):
    v = F(v)
    return v * v / (2 * v - 1)


def vp(x, p):
    k, nm, dn = 0, x.numerator, x.denominator
    while nm % p == 0:
        nm //= p; k += 1
    while dn % p == 0:
        dn //= p; k -= 1
    return k


def primes_of(s):
    ps = set()
    for r in s:
        for x in r:
            if x:
                for m in (abs(x.numerator), x.denominator):
                    q = 2
                    while q * q <= m:
                        while m % q == 0:
                            ps.add(q); m //= q
                        q += 1
                    if m > 1:
                        ps.add(m)
    return sorted(ps)


def torus_normalise(s):
    """Equivalent scheme (rescalings and diagonal changes of basis) minimising, for each prime, the sum of |valuations|."""
    cs = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    T_ = np.array(trivial_vectors(s, cs), dtype=float).T
    nc, ng = T_.shape
    out = [row[:] for row in s]
    for p in primes_of(s):
        val = np.array([vp(s[t][c], p) for (t, c) in cs], dtype=float)
        if not val.any():
            continue
        cvec = np.concatenate([np.zeros(ng), np.ones(nc)])
        cons = [LinearConstraint(np.hstack([T_, -np.eye(nc)]), -np.inf, -val),
                LinearConstraint(np.hstack([-T_, -np.eye(nc)]), -np.inf, val)]
        integ = np.concatenate([np.ones(ng), np.zeros(nc)])
        bnds = Bounds(np.concatenate([-20 * np.ones(ng), np.zeros(nc)]), np.concatenate([20 * np.ones(ng), np.full(nc, np.inf)]))
        r = milp(cvec, constraints=cons, integrality=integ, bounds=bnds)
        mu = np.round(r.x[:ng]).astype(int)
        shift = (T_ @ mu).round().astype(int)
        for a, (t, c) in enumerate(cs):
            out[t][c] = out[t][c] * F(p) ** int(shift[a])
    return out


def height(s):
    return max(max(abs(x.numerator), x.denominator) for r in s for x in r if x)


def logh(s):
    return sum(log(max(abs(x.numerator), x.denominator)) for r in s for x in r if x)


def to_hill(s):
    q = lambda x: int(x) if x.denominator == 1 else [x.numerator, x.denominator]
    return {"u": [[q(x) for x in r[:9]] for r in s], "v": [[q(x) for x in r[9:18]] for r in s],
            "w": [[q(x) for x in r[18:]] for r in s]}


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    os.makedirs(os.path.join(OUT, "members"), exist_ok=True)
    R = load_txt(R_FILE); A = load_txt(A_FILE); B = load_txt(B_FILE)
    assert valid_exact(R) and valid_exact(A) and valid_exact(B)
    fam = derive(R)
    json.dump(dict({k: v for k, v in fam.items() if k != "coords"}, coords=[list(x) for x in fam["coords"]],
                   coefficient_at_R=[str(R[t][c]) for (t, c) in fam["coords"]],
                   formula="coefficient(v) = coefficient_at_R * (2v-1)^exp_u * v^exp_v; v in Q minus {0, 1/2}"),
              open(os.path.join(OUT, "family.json"), "w"), indent=1)
    # candidate classes
    known = {jinv(1): "R", jinv(F(1, 4)): "A"}
    best = {}
    for p in range(-PQ_MAX, PQ_MAX + 1):
        for qd in range(1, PQ_MAX + 1):
            if p == 0 or gcd(abs(p), qd) != 1 or F(p, qd) == F(1, 2):
                continue
            v = F(p, qd)
            key = jinv(v)
            if key in known:
                continue
            for vv in {v, v / (2 * v - 1)}:
                sN = torus_normalise(member(R, fam, vv))
                cand = (height(sN), round(logh(sN), 3), vv)
                if key not in best or cand < best[key][0]:
                    best[key] = (cand, sN)
    chosen = sorted(best.items(), key=lambda kv: (kv[1][0][0], kv[1][0][1]))[:N]
    schemes = {"R": torus_normalise(R), "A": torus_normalise(A)}
    ver = []
    for key, ((h, lh, v), sN) in chosen:
        name = f"S138_v{v.numerator}_{v.denominator}".replace("-", "m")
        schemes[name] = sN
        ok = valid_exact(sN)
        sup = sum(1 for r in sN for x in r if x)
        nonzero_products = all(any(r[0:9]) and any(r[9:18]) and any(r[18:27]) for r in sN)
        raw_ok = valid_exact(member(R, fam, v))
        ver.append(dict(name=name, v=str(v), j=str(key), valid_exact=ok, raw_member_valid=raw_ok, support=sup, rank=len(sN),
                        all_products_nonzero=nonzero_products, height=h))
        json.dump(to_hill(sN), open(os.path.join(OUT, "members", name + ".json"), "w"))
    json.dump(to_hill(schemes["R"]), open(os.path.join(OUT, "members", "R_rescaled_height2.json"), "w"))
    json.dump(dict(controls=dict(R_valid=valid_exact(schemes["R"]), A_valid=valid_exact(schemes["A"]),
                                 v1_is_R=member(R, fam, 1) == R),
                   members=ver), open(os.path.join(OUT, "verify.json"), "w"), indent=1)
    # complete equivalence test on every pair, plus the controls A ~ S(1/4), B ~ S(-1/2)
    res = []
    for a, b in [("S(1/4)", "A"), ("S(-1/2)", "B")]:
        SA = member(R, fam, F(1, 4)) if a == "S(1/4)" else member(R, fam, F(-1, 2))
        r = glt.complete_test(SA, A if b == "A" else B)
        res.append(dict(pair=[a, b], verdict=r.get("verdict"), control=True))
    names = list(schemes)
    for a, b in itertools.combinations(names, 2):
        t0 = time.time()
        r = glt.complete_test(schemes[a], schemes[b])
        res.append(dict(pair=[a, b], verdict=r.get("verdict"), stats=dict(r.get("stats", {})), seconds=round(time.time() - t0, 1)))
        json.dump(res, open(os.path.join(OUT, "equivalence.json"), "w"), indent=1)
    print(json.dumps(dict(members=len(ver), all_valid=all(x["valid_exact"] for x in ver),
                          pairs=len(res), verdicts={v: sum(1 for x in res if x["verdict"] == v) for v in {x["verdict"] for x in res}})))


if __name__ == "__main__":
    main()
