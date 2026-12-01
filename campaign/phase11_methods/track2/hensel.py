"""hensel.py -- way R07: Hensel lifting of mod-p points on R's support pattern with rational reconstruction.

1. A point of R's pattern variety over F_p (p not used before: 11..31) is taken at random: x = R * t^K mod p on the
   binomial torus (t uniform in (F_p^*)^54), with one torus coordinate scanned over F_p^* until all 96 equations vanish
   mod p (the three-term cells).
2. Gaussian elimination of the Jacobian mod p with a random column order splits the 138 coordinates into 85 pivots and 53
   free ones; the free ones are fixed to their symmetric integer residues, an arbitrary integer lift.
3. Newton's method on 85 independent equations in the 85 pivots, mod p^(2^k), lifts the point p-adically.
4. Every pivot coordinate is reconstructed as a rational a/b (half-extended Euclid, |a|, b < sqrt(p^N / 2)); the scheme is
   verified exactly (729 identities).  Its class invariant j is computed from traces (t2core.j_from_traces).
Usage: python hensel.py control | run P COUNT SEED
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
from rsys import PatternSystem  # noqa
sys.path.insert(0, P10)
import pv_tools  # noqa

R = load_R()
S = PatternSystem(pattern(R))
ST = pv_tools.structure(R)
assert [tuple(c) for c in ST["coords"]] == S.coords
K, D = ST["K"], ST["d"]
RV = [R[t][c] for (t, c) in S.coords]


def residue(q, m):
    return q.numerator * pow(q.denominator, -1, m) % m


def modp_point(p, rng, tries=400):
    base = [residue(RV[a], p) for a in range(S.n)]
    for _ in range(tries):
        tv = [rng.randrange(1, p) for _ in range(D)]
        js = list(range(D)); rng.shuffle(js)
        for j in js[:4]:
            for val in range(1, p):
                tv[j] = val
                x = []
                for a in range(S.n):
                    v = base[a]
                    for jj in range(D):
                        k = K[a][jj]
                        if k:
                            v = v * pow(tv[jj], k, p) % p
                    x.append(v)
                if all(r % p == 0 for r in S.residual(x)):
                    return x
    return None


def jacobian(x, m):
    J = [[0] * S.n for _ in S.eqs]
    for e, (mons, rhs, _) in enumerate(S.eqs):
        row = J[e]
        for (a, b, c) in mons:
            row[a] = (row[a] + x[b] * x[c]) % m
            row[b] = (row[b] + x[a] * x[c]) % m
            row[c] = (row[c] + x[a] * x[b]) % m
    return J


def pivots(J, p, col_order):
    M = [r[:] for r in J]
    used_rows, piv = [], []
    rows = list(range(len(M)))
    for c in col_order:
        r0 = next((r for r in rows if r not in used_rows and M[r][c] % p), None)
        if r0 is None:
            continue
        inv = pow(M[r0][c], -1, p)
        for r in rows:
            if r != r0 and M[r][c] % p:
                f = M[r][c] * inv % p
                M[r] = [(a - f * b) % p for a, b in zip(M[r], M[r0])]
        used_rows.append(r0); piv.append(c)
    return piv, used_rows


def solve_mod(A, b, m, p):
    """solve A y = b mod m (m a power of p, A invertible mod p)."""
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        r0 = next(r for r in range(c, n) if M[r][c] % p)
        M[c], M[r0] = M[r0], M[c]
        inv = pow(M[c][c], -1, m)
        M[c] = [v * inv % m for v in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [(a - f * bb) % m for a, bb in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def ratrec(x, m):
    """a/b = x mod m with |a|, b <= sqrt(m/2), or None."""
    import math
    bound = math.isqrt(m // 2)
    r0, r1, s0, s1 = m, x % m, 0, 1
    while r1 > bound:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
    if s1 == 0 or abs(s1) > bound:
        return None
    from math import gcd
    if gcd(r1, abs(s1)) != 1 and r1 != 0:
        pass
    return F(r1, s1)


def lift(x0, p, fixed_vals, piv, rows, max_digits=1500):
    """Newton on the pivot coordinates with the others fixed (exact integers or rationals that are p-adic units)."""
    n = S.n
    free = [a for a in range(n) if a not in piv]
    N = 1
    x = list(x0)
    out = None
    while True:
        N2 = 2 * N
        m = p ** N2
        xm = [residue(fixed_vals[a], m) if a in fixed_vals else x[a] % m for a in range(n)]
        Fv = S.residual(xm)
        J = jacobian(xm, m)
        A = [[J[r][c] for c in piv] for r in rows]
        b = [Fv[r] % m for r in rows]
        dl = solve_mod(A, b, m, p)
        for i, c in enumerate(piv):
            xm[c] = (xm[c] - dl[i]) % m
        x = xm
        N = N2
        if N * len(str(p)) >= 40 and (N & (N - 1)) == 0:
            rec = {}
            ok = True
            for c in piv:
                q = ratrec(x[c], m)
                if q is None:
                    ok = False; break
                rec[c] = q
            if ok:
                vals = [fixed_vals[a] if a in fixed_vals else rec[a] for a in range(n)]
                s = S.to_scheme(vals, F(0))
                if valid_exact(s):
                    return s, N
        if N * 0.5 * len(str(p)) > max_digits:
            return None, N


def sym(r, p):
    r %= p
    return r - p if r > p // 2 else r


def control():
    out = {}
    # control 1: R from its reduction mod p and its own exact free coordinates
    for p in (11, 13):
        x0 = [residue(RV[a], p) for a in range(S.n)]
        rng = random.Random(5)
        order = list(range(S.n)); rng.shuffle(order)
        piv, rows = pivots(jacobian(x0, p), p, order)
        fixed = {a: RV[a] for a in range(S.n) if a not in piv}
        s, N = lift(x0, p, fixed, piv, rows)
        out[f"R_mod{p}"] = dict(pivots=len(piv), recovered=(s == R), digits=N)
    # control 2: a known family member (S(2), from the 62) from its reduction mod 17
    known, d = known_classes()
    s2 = from_hill(d["S138_v2_1"]["scheme"])
    pos2 = pattern(s2)
    out["S138_v2_1_same_pattern_as_R"] = (pos2 == pattern(R))
    if pos2 == pattern(R):
        v2 = [s2[t][c] for (t, c) in S.coords]
        p = 17
        x0 = [residue(v2[a], p) for a in range(S.n)]
        order = list(range(S.n)); random.Random(7).shuffle(order)
        piv, rows = pivots(jacobian(x0, p), p, order)
        fixed = {a: v2[a] for a in range(S.n) if a not in piv}
        s, N = lift(x0, p, fixed, piv, rows)
        out["S138_v2_1_mod17"] = dict(recovered=(s == s2), digits=N)
    print(json.dumps(out))


def runp(p, count, seed):
    rng = random.Random(seed)
    fd = Found()
    res = []
    t0 = time.time()
    tries = 0
    while len(res) < count and tries < 4 * count:
        tries += 1
        x0 = modp_point(p, rng)
        if x0 is None:
            res.append(dict(p=p, status="no mod-p point")); continue
        order = list(range(S.n)); rng.shuffle(order)
        piv, rows = pivots(jacobian(x0, p), p, order)
        fixed = {a: F(sym(x0[a], p)) for a in range(S.n) if a not in piv}
        s, N = lift(x0, p, fixed, piv, rows)
        if s is None:
            res.append(dict(p=p, status="no rational reconstruction", digits=N, pivots=len(piv))); continue
        j, _ = j_from_traces(s)
        stt = fd.status(j) if j is not None else "no j"
        name = f"R07_{len([r for r in res if r.get('file')]) + 1}_p{p}_s{seed}"
        rec = dict(p=p, status="valid", support=support(s), rank=len(s), j=str(j), cls=stt, height=height(s), digits=N,
                   pivots=len(piv), same_pattern=(pattern(s) == pattern(R)))
        if stt == "new":
            fd.add(j, name)
        rec["scheme"] = to_hill(s)
        res.append(rec)
    print(json.dumps(dict(p=p, seed=seed, seconds=round(time.time() - t0, 1), results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        runp(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
