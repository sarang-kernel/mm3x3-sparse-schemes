"""Lift a GF(3) matrix-multiplication scheme to an exact rational scheme with the SAME support pattern.
Steps: (1) verify mod 3; (2) try the direct lift 1 -> 1, 2 -> -1; (3) Hensel-lift 3-adically (support fixed to the
pattern, free directions set to 0), then rational reconstruction, then an exact check of all 729 identities.
Usage: python3 gf3lift.py scheme.txt [out.json] [N]"""
import sys, json, itertools, random, os
PR = int(os.environ.get("PRIME", "3"))
from fractions import Fraction
TGT = {}
for i, j, k in itertools.product(range(9), repeat=3):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    TGT[(i, j, k)] = int(ak == bi and cr == ai and cc == bj)
def load(path):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [[r[27 * 0 + i] for i in range(27)] for r in rows]
def residual(x, n):   # x: flat list of 27n numbers (ints or Fractions); returns dict of F - T
    out = {}
    for (i, j, k), tg in TGT.items():
        s = 0
        for t in range(n):
            a = x[27 * t + i]
            if a:
                b = x[27 * t + 9 + j]
                if b:
                    c = x[27 * t + 18 + k]
                    if c: s += a * b * c
        out[(i, j, k)] = s - tg
    return out
def exact_ok(x, n): return all(v == 0 for v in residual(x, n).values())
def solve_mod3(A, b):
    """Solve A z = b over GF(3) (A: list of rows). Returns one solution (free vars 0) or None."""
    m, ncol = len(A), len(A[0]); M = [row[:] + [bv] for row, bv in zip(A, b)]; piv = []; r = 0
    for c in range(ncol):
        p = next((i for i in range(r, m) if M[i][c] % PR), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]; inv = pow(M[r][c] % PR, -1, PR)
        M[r] = [(v * inv) % PR for v in M[r]]
        for i in range(m):
            if i != r and M[i][c] % PR:
                f = M[i][c]; M[i] = [(vi - f * vr) % PR for vi, vr in zip(M[i], M[r])]
        piv.append(c); r += 1
        if r == m: break
    for i in range(r, m):
        if M[i][-1] % PR: return None
    z = [0] * ncol
    for i, c in enumerate(piv): z[c] = M[i][-1]
    return z
def ratrec(a, m):
    """rational reconstruction of a mod m with |num|, den <= sqrt(m/2)"""
    import math
    bound = math.isqrt(m // 2); r0, r1, s0, s1 = m, a % m, 0, 1
    while r1 > bound: q = r0 // r1; r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    if s1 == 0 or abs(s1) > bound: return None
    return Fraction(r1, s1) if s1 > 0 else Fraction(-r1, -s1)
def lift(x0, n, N=40):
    pat = [i for i, v in enumerate(x0) if v % PR]
    # direct lift 1 -> 1, 2 -> -1
    d = [0] * len(x0)
    for i in pat: r_ = x0[i] % PR; d[i] = r_ if r_ <= PR // 2 else r_ - PR
    if exact_ok(d, n): return d, "direct (+-1)"
    x = [v % PR for v in x0]
    # Jacobian mod 3 at x0, restricted to the pattern
    keys = list(TGT.keys())
    def jac(x):
        rows = []
        for (i, j, k) in keys:
            row = []
            for idx in pat:
                t, pos = divmod(idx, 27); s, e = divmod(pos, 9)
                u, v, w = x[27*t + i], x[27*t + 9 + j], x[27*t + 18 + k]
                if s == 0: val = v * w if e == i else 0
                elif s == 1: val = u * w if e == j else 0
                else: val = u * v if e == k else 0
                row.append(val % PR)
            rows.append(row)
        return rows
    J = jac(x); mod = PR
    for step in range(1, N):
        R = residual(x, n)
        assert all(v % mod == 0 for v in R.values()), "not a solution at current precision"
        b = [(-(R[kk] // mod)) % PR for kk in keys]
        z = solve_mod3(J, b)
        if z is None: return None, f"Hensel step {step} unsolvable"
        for zi, idx in zip(z, pat): x[idx] += zi * mod
        mod *= PR
    q = [Fraction(0)] * len(x)
    for idx in pat:
        r = ratrec(x[idx] % mod, mod)
        if r is None: return None, "rational reconstruction failed"
        q[idx] = r
    if exact_ok(q, n): return q, "Hensel + rational reconstruction"
    return None, "reconstructed rationals fail the exact check (3-adic point not rational)"
if __name__ == "__main__":
    rows = load(sys.argv[1]); n = len(rows); x0 = [v for r in rows for v in r]
    R = residual([v % PR for v in x0], n); ok3 = all(v % PR == 0 for v in R.values())
    sup = sum(1 for v in x0 if v % PR)
    print(f"{sys.argv[1]}: rank {n}, mod-{PR} support {sup}, valid mod {PR}: {ok3}")
    if not ok3: sys.exit(1)
    q, how = lift(x0, n, int(sys.argv[3]) if len(sys.argv) > 3 else 40)
    print("lift:", how)
    if q:
        vals = sorted({str(v) for v in q if v})
        print("coefficients used:", vals, "| exact support:", sum(1 for v in q if v))
        if len(sys.argv) > 2:
            enc = lambda v: int(v) if Fraction(v).denominator == 1 else [Fraction(v).numerator, Fraction(v).denominator]
            json.dump({"u": [[enc(q[27*t+i]) for i in range(9)] for t in range(n)], "v": [[enc(q[27*t+9+i]) for i in range(9)] for t in range(n)],
                       "w": [[enc(q[27*t+18+i]) for i in range(9)] for t in range(n)]}, open(sys.argv[2], "w"))
