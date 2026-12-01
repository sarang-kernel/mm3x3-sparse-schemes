"""rank_deficiency.py -- local rank-reduction test (Phase 10, 3 November 2026).

If K products of a scheme could be replaced by K - 1 rank-one terms (lowering the rank by one), the tensor formed by the
K products would have rank at most K - 1, so each of its three flattenings (9 x 81 matrices) would have rank at most
K - 1.  For every subset of K products (K = 2 .. KMAX) the three flattening ranks are computed (floating point SVD in a
batch, with every subset that passes re-checked by exact rational rank).  A subset that passes the exact check is a
candidate for rank reduction and is reported; none passing proves that no rank reduction of this kind exists for the
given values.

Usage: python rank_deficiency.py SCHEMES.json OUT.json [KMAX]   (SCHEMES.json: {name: hill scheme} or the 62-class file)
"""
import itertools
import json
import sys
from fractions import Fraction as F

import numpy as np
import sympy as sp


def hill_rows(d):
    q = lambda e: F(e[0], e[1]) if isinstance(e, list) else F(e)
    return [[q(e) for e in d["u"][t]] + [q(e) for e in d["v"][t]] + [q(e) for e in d["w"][t]] for t in range(len(d["u"]))]


def flattenings(rows):
    """per product, the three rank-one 9 x 81 flattenings as float arrays: a (b c)^T, b (c a)^T, c (a b)^T."""
    A = np.array([[float(x) for x in r[0:9]] for r in rows])
    B = np.array([[float(x) for x in r[9:18]] for r in rows])
    C = np.array([[float(x) for x in r[18:27]] for r in rows])
    f1 = np.einsum("ti,tj,tk->tijk", A, B, C).reshape(len(rows), 9, 81)
    f2 = np.einsum("tj,tk,ti->tjki", B, C, A).reshape(len(rows), 9, 81)
    f3 = np.einsum("tk,ti,tj->tkij", C, A, B).reshape(len(rows), 9, 81)
    return f1, f2, f3


def exact_rank(rows, subset, which):
    M = sp.zeros(9, 81)
    for t in subset:
        r = rows[t]
        a, b, c = r[0:9], r[9:18], r[18:27]
        first, second, third = [(a, b, c), (b, c, a), (c, a, b)][which]
        for i in range(9):
            if first[i]:
                for j in range(9):
                    if second[j]:
                        for k in range(9):
                            if third[k]:
                                M[i, 9 * j + k] += sp.Rational(first[i].numerator, first[i].denominator) * \
                                    sp.Rational(second[j].numerator, second[j].denominator) * sp.Rational(third[k].numerator, third[k].denominator)
    return M.rank()


def core_decision(rows, subset):
    """exact decision whether the K products can have tensor rank K - 1 (= r).  The sum is written in bases of the spans of
    its three factor families (core of size ra x rb x rc).  If two of the modes have rank r, a decomposition into r terms
    would make those factors bases, so the slices along the third mode are S_l = Y diag(x_l) Z^T: a generic combination M is
    invertible and the S_l M^-1 commute and are diagonalisable; conversely these conditions give r terms over C.  A slice
    pencil with identically vanishing determinant therefore proves rank >= K.  Returns 'rank K-1 possible' (over C),
    'rank >= K', or 'undecided' when fewer than two modes have rank r."""
    K = len(subset)
    r = K - 1
    mats = []
    for off in (0, 9, 18):
        M = sp.Matrix([[sp.Rational(x.numerator, x.denominator) for x in rows[t][off:off + 9]] for t in subset]).T
        cols = M.columnspace()
        Bm = sp.Matrix.hstack(*cols)
        mats.append((Bm.T * Bm).inv() * Bm.T * M)
    ranks = [m.rows for m in mats]
    mode = next((m for m in range(3) if all(ranks[o] == r for o in range(3) if o != m)), None)
    if mode is None:
        return "undecided"
    o1, o2 = [o for o in range(3) if o != mode]
    X, Y, Z = mats[mode], mats[o1], mats[o2]
    nl = ranks[mode]
    sl = [sp.Matrix(r, r, lambda i, j: sum(Y[i, t] * Z[j, t] * X[l, t] for t in range(K))) for l in range(nl)]
    lam = sp.symbols(f"l0:{nl}")
    D = sp.expand(sum((lam[l] * sl[l] for l in range(nl)), sp.zeros(r, r)).det())
    if D == 0:
        return "rank >= K"
    pt = None
    for cand in itertools.product(range(-2, 3), repeat=nl):
        if D.subs(dict(zip(lam, cand))) != 0:
            pt = cand; break
    if pt is None:
        return "undecided"
    Minv = sum((pt[l] * sl[l] for l in range(nl)), sp.zeros(r, r)).inv()
    Ns = [S * Minv for S in sl]
    if not all((Ns[p] * Ns[q] - Ns[q] * Ns[p]).is_zero_matrix for p in range(nl) for q in range(p + 1, nl)):
        return "rank >= K"
    if not all(N.is_diagonalizable() for N in Ns):
        return "rank >= K"
    return "rank K-1 possible"


def test_scheme(rows, kmax):
    n = len(rows)
    fl = flattenings(rows)
    out = {}
    for K in range(2, kmax + 1):
        subs = np.array(list(itertools.combinations(range(n), K)))
        passing = np.ones(len(subs), dtype=bool)
        for f in fl:
            S = f[subs].sum(axis=1)
            sv = np.linalg.svd(S, compute_uv=False)
            rk = (sv > 1e-9 * np.maximum(1.0, sv[:, :1])).sum(axis=1)
            passing &= rk <= K - 1
        cand = []
        for idx in np.nonzero(passing)[0]:
            sub = [int(x) for x in subs[idx]]
            if all(exact_rank(rows, sub, w) <= K - 1 for w in range(3)):
                cand.append(sub)
        out[K] = dict(subsets=int(len(subs)), float_pass=int(passing.sum()), exact_pass=cand,
                      core=[core_decision(rows, c) for c in cand])
    return out


def main():
    src, outp = sys.argv[1], sys.argv[2]
    kmax = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    d = json.load(open(src))
    schemes = d["schemes"] if "schemes" in d else d
    res = {}
    for name, v in schemes.items():
        rows = hill_rows(v["scheme"] if "scheme" in v else v)
        res[name] = test_scheme(rows, kmax)
    json.dump(res, open(outp, "w"), indent=1)
    tot = {K: sum(len(r[K]["exact_pass"]) for r in res.values()) for K in range(2, kmax + 1)}
    print(json.dumps(dict(schemes=len(res), exact_candidates=tot, float_pass={K: sum(r[K]["float_pass"] for r in res.values()) for K in range(2, kmax + 1)})))


if __name__ == "__main__":
    main()
