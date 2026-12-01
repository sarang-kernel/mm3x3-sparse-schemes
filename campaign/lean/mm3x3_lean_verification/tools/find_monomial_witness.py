"""tools/find_monomial_witness.py

Independent Python search for an element of the symmetry group of the 3 x 3 matrix multiplication tensor that carries one
exact scheme onto another, restricted to slot maps (6), permutation matrices (6 x 6 x 6) and diagonal matrices.  It is a
second implementation of the test in Mm3x3Verify/Algebra.lean and is used to produce the explicit witness that
Mm3x3Verify/Equivalence.lean checks in the Lean kernel.

Method.  For every slot map and every triple of permutation matrices, the zero patterns of the transformed products are
compared with those of the target.  When they agree and the pattern of every product is distinct, the products are paired
by pattern.  A diagonal change of basis together with a rescaling of each product then has to match every nonzero
coefficient.  All coefficients of the schemes tested here are of the form +-2^k, so the condition splits into a linear
system over Q for the exponents of 2 and a linear system over GF(2) for the signs; other primes give homogeneous equations
that are always solvable.  A solution is turned back into matrices, applied exactly, and the product sets are compared.

Usage:  python tools/find_monomial_witness.py data_src/A.json data_src/B.json
"""
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction as F

import numpy as np
import sympy


def read(path):
    if path.endswith(".json"):
        j = json.load(open(path))
        q = lambda x: F(x[0], x[1]) if isinstance(x, list) else F(x)
        return [[q(x) for x in j["u"][i]] + [q(x) for x in j["v"][i]] + [q(x) for x in j["w"][i]] for i in range(len(j["u"]))]
    t = open(path).read().split()
    r = int(t[0]); xs = [F(x) for x in t[1:1 + 27 * r]]
    return [xs[27 * i:27 * i + 27] for i in range(r)]


def valid(s):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                t = 1 if (i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3) else 0
                if sum(r[i] * r[9 + j] * r[18 + k] for r in s) != t:
                    return False
    return True


def norm(row):
    u, v, w = row[:9], row[9:18], row[18:]
    a = next(x for x in u if x); b = next(x for x in v if x)
    return tuple([x / a for x in u] + [x / b for x in v] + [x * a * b for x in w])


def canon(s):
    return sorted(norm(r) for r in s)


def to_m(r):
    U = [[r[3 * a + b] for b in range(3)] for a in range(3)]
    V = [[r[9 + 3 * a + b] for b in range(3)] for a in range(3)]
    W = [[r[18 + 3 * z + x] for z in range(3)] for x in range(3)]          # W[x][z] = w[3z+x]
    return U, V, W


def from_m(U, V, W):
    return [U[a][b] for a in range(3) for b in range(3)] + [V[a][b] for a in range(3) for b in range(3)] + \
           [W[x][z] for z in range(3) for x in range(3)]


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def tr(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]


def inv(M):
    m = sympy.Matrix(M).inv()
    return [[F(int(sympy.fraction(m[i, j])[0]), int(sympy.fraction(m[i, j])[1])) for j in range(3)] for i in range(3)]


def gauge(s, X, Y, Z):
    """u' = X^T U Y^-T, v' = Y^T V Z^-T, W' = X^-1 W Z."""
    Xi, Yi, Zi = inv(X), inv(Y), inv(Z)
    out = []
    for r in s:
        U, V, W = to_m(r)
        out.append(from_m(mul(mul(tr(X), U), tr(Yi)), mul(mul(tr(Y), V), tr(Zi)), mul(mul(Xi, W), Z)))
    return out


def cyc(U, V, W):
    return V, tr(W), tr(U)


def trs(U, V, W):
    return W, tr(V), U


SLOT = {"id": [], "cyc": [cyc], "cyc2": [cyc, cyc], "tr": [trs], "tr.cyc": [cyc, trs], "tr.cyc2": [cyc, cyc, trs]}
PERMS = list(itertools.permutations(range(3)))


def slot(s, ops):
    out = []
    for r in s:
        m = to_m(r)
        for o in ops:
            m = o(*m)
        out.append(from_m(*m))
    return out


def perm_matrix(pi):
    return [[F(1) if pi[i] == j else F(0) for j in range(3)] for i in range(3)]


def pattern(r):
    return tuple(int(x != 0) for x in r)


def exp2(x):
    x = abs(x); n, d = x.numerator, x.denominator; k = 0
    while n % 2 == 0:
        n //= 2; k += 1
    while d % 2 == 0:
        d //= 2; k -= 1
    if n != 1 or d != 1:
        raise ValueError("coefficient is not +-2^k: %s" % x)
    return k


def solve_diagonal(S, T):
    """Return diagonal (X, Y, Z) with gauge(S) = T as product sets, or a reason string."""
    by_pattern = {}
    for j, r in enumerate(T):
        by_pattern.setdefault(pattern(r), []).append(j)
    if any(len(v) > 1 for v in by_pattern.values()):
        return "ambiguous pairing"
    pi = [by_pattern[pattern(r)][0] for r in S]
    nt = len(S); nv = 9 + 2 * nt          # exponents of x, y, z and the two product scalars of every product
    E, e, G, g = [], [], [], []
    for t, r in enumerate(S):
        U, V, W = to_m(r); BU, BV, BW = to_m(T[pi[t]])
        for a in range(3):
            for b in range(3):
                for M, BM, kind in ((U, BU, "u"), (V, BV, "v"), (W, BW, "w")):
                    if M[a][b] == 0:
                        continue
                    row = [0] * nv
                    if kind == "u":       # B_u[a][b] = alpha x_a u[a][b] / y_b
                        row[a] += 1; row[3 + b] -= 1; row[9 + t] += 1
                    elif kind == "v":     # B_v[a][b] = beta y_a v[a][b] / z_b
                        row[3 + a] += 1; row[6 + b] -= 1; row[9 + nt + t] += 1
                    else:                 # B_W[a][b] = W[a][b] z_b / (x_a alpha beta)
                        row[a] -= 1; row[6 + b] += 1; row[9 + t] -= 1; row[9 + nt + t] -= 1
                    E.append(row); e.append(exp2(BM[a][b]) - exp2(M[a][b]))
                    G.append([c % 2 for c in row]); g.append(int((BM[a][b] < 0) != (M[a][b] < 0)))
    try:
        sol, params = sympy.Matrix(E).gauss_jordan_solve(sympy.Matrix(e))
    except ValueError:
        return "exponents inconsistent"
    sol = sol.subs({p: 0 for p in params})
    M = np.concatenate([np.array(G) % 2, np.array(g)[:, None] % 2], 1); r = 0; piv = []
    for c in range(nv):
        pr = next((i for i in range(r, len(M)) if M[i, c]), None)
        if pr is None:
            continue
        M[[r, pr]] = M[[pr, r]]
        for i in range(len(M)):
            if i != r and M[i, c]:
                M[i] ^= M[r]
        piv.append(c); r += 1
    if any(M[i, -1] and not M[i, :-1].any() for i in range(len(M))):
        return "signs inconsistent"
    sg = [0] * nv
    for i, c in enumerate(piv):
        sg[c] = int(M[i, -1])
    if any(not sol[k].is_integer for k in range(9)):
        return "non-integer exponent"
    val = lambda k: (-1) ** sg[k] * F(2) ** int(sol[k])
    diag = lambda o: [[val(o + a) if a == b else F(0) for b in range(3)] for a in range(3)]
    return diag(0), diag(3), diag(6)


def main():
    S, T = read(sys.argv[1]), read(sys.argv[2])
    assert valid(S) and valid(T)
    target = Counter(pattern(r) for r in T)
    report = []
    for name, ops in SLOT.items():
        S1 = slot(S, ops)
        for px, py, pz in itertools.product(PERMS, repeat=3):
            S2 = gauge(S1, perm_matrix(px), perm_matrix(py), perm_matrix(pz))
            if Counter(pattern(r) for r in S2) != target:
                continue
            res = solve_diagonal(S2, T)
            entry = dict(slot=name, perm_X=px, perm_Y=py, perm_Z=pz)
            if isinstance(res, str):
                entry["result"] = res
            else:
                ok = canon(gauge(S2, *res)) == canon(T)
                entry["result"] = "witness verified exactly" if ok else "solution failed exact check"
                entry["diag_X"], entry["diag_Y"], entry["diag_Z"] = ([str(m[i][i]) for i in range(3)] for m in res)
            report.append(entry)
    print(json.dumps(dict(source=sys.argv[1], target=sys.argv[2], pattern_matches=len(report), results=report), indent=1))


if __name__ == "__main__":
    main()
