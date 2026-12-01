"""Shared utilities for phase-5 slice S1 (exact search & logic).
Scheme = list of rows, each row = 27 Fractions (u[9] v[9] w[9]); u index 3*row+col of A, v 3*row+col of B,
w index 3*col+row of C (hill convention).  T[i,j,k]=1 iff i%3==j//3 and j%3==k//3 and k%3==i//3.
"""
import itertools, json, math, os, random, time
from fractions import Fraction

ROOT = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S1_exact"
ARCH = os.path.join(ROOT, "archive", "mm3x3_campaign_archive")
SCHEMES = os.path.join(ARCH, "data", "schemes")

def tgt(i, j, k):
    return int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)

KEYS = list(itertools.product(range(9), repeat=3))
TGT = {key: tgt(*key) for key in KEYS}

def load_txt(path):
    toks = open(path).read().split()
    n = int(toks[0]); vals = [Fraction(t) for t in toks[1:1 + 27 * n]]
    assert len(vals) == 27 * n, "short scheme file"
    return [vals[27 * t:27 * t + 27] for t in range(n)]

def load_json(path):
    d = json.load(open(path))
    cv = lambda x: Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
    return [[cv(x) for x in d["u"][t]] + [cv(x) for x in d["v"][t]] + [cv(x) for x in d["w"][t]] for t in range(len(d["u"]))]

def load(path):
    return load_json(path) if path.endswith(".json") else load_txt(path)

def save_txt(rows, path, header=None):
    with open(path, "w") as f:
        f.write(f"{len(rows)}\n" if header is None else header + "\n")
        for r in rows:
            f.write(" ".join(str(Fraction(v)) for v in r) + "\n")

def save_json(rows, path):
    enc = lambda v: int(v) if Fraction(v).denominator == 1 else [Fraction(v).numerator, Fraction(v).denominator]
    n = len(rows)
    json.dump({"u": [[enc(rows[t][i]) for i in range(9)] for t in range(n)],
               "v": [[enc(rows[t][9 + i]) for i in range(9)] for t in range(n)],
               "w": [[enc(rows[t][18 + i]) for i in range(9)] for t in range(n)]}, open(path, "w"))

def support(rows):
    return sum(1 for r in rows for v in r if v != 0)

def residual(rows):
    """dict key -> sum_t u v w - T  (exact)."""
    out = {}
    for (i, j, k), tg in TGT.items():
        s = 0
        for r in rows:
            a = r[i]
            if a:
                b = r[9 + j]
                if b:
                    c = r[18 + k]
                    if c: s += a * b * c
        out[(i, j, k)] = s - tg
    return out

def brent_ok(rows):
    return all(v == 0 for v in residual(rows).values())

def residual_target(fixed):
    """target for the freed products: T - sum(fixed), exact."""
    R = residual(fixed)
    return {key: -R[key] for key in KEYS}

def is_dyadic(v):
    v = Fraction(v)
    d = v.denominator
    return d & (d - 1) == 0

def mod3(rows):
    out = []
    for r in rows:
        rr = []
        for v in r:
            v = Fraction(v)
            assert v.denominator % 3 != 0, "coefficient with denominator divisible by 3 cannot be reduced mod 3"
            rr.append((v.numerator * pow(v.denominator, -1, 3)) % 3)
        out.append(tuple(rr))
    return out

# ----------------------------------------------------------------------------------------------- Hensel lift mod 3
def _solve_mod(Amat, b, p):
    m, ncol = len(Amat), len(Amat[0]); M = [row[:] + [bv] for row, bv in zip(Amat, b)]; piv = []; r = 0
    for c in range(ncol):
        pr = next((i for i in range(r, m) if M[i][c] % p), None)
        if pr is None: continue
        M[r], M[pr] = M[pr], M[r]; inv = pow(M[r][c] % p, -1, p)
        M[r] = [(v * inv) % p for v in M[r]]
        for i in range(m):
            if i != r and M[i][c] % p:
                f = M[i][c]; M[i] = [(vi - f * vr) % p for vi, vr in zip(M[i], M[r])]
        piv.append(c); r += 1
        if r == m: break
    for i in range(r, m):
        if M[i][-1] % p: return None
    z = [0] * ncol
    for i, c in enumerate(piv): z[c] = M[i][-1]
    return z

def _ratrec(a, m):
    bound = math.isqrt(m // 2); r0, r1, s0, s1 = m, a % m, 0, 1
    while r1 > bound:
        q = r0 // r1; r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    if s1 == 0 or abs(s1) > bound: return None
    return Fraction(r1, s1) if s1 > 0 else Fraction(-r1, -s1)

def lift_mod3(rows3, N=40, p=3):
    """rows3: list of 27-tuples in 0..2 forming a valid mod-3 scheme.  Returns exact Fraction rows or None."""
    n = len(rows3); x0 = [v % p for r in rows3 for v in r]
    pat = [i for i, v in enumerate(x0) if v]
    d = [Fraction(0)] * len(x0)
    for i in pat: d[i] = Fraction(1 if x0[i] == 1 else -1)
    D = [d[27 * t:27 * t + 27] for t in range(n)]
    if brent_ok(D): return D
    x = x0[:]
    def jac(x):
        rows = []
        for (i, j, k) in KEYS:
            row = []
            for idx in pat:
                t, pos = divmod(idx, 27); s, e = divmod(pos, 9)
                u, v, w = x[27 * t + i], x[27 * t + 9 + j], x[27 * t + 18 + k]
                if s == 0: val = v * w if e == i else 0
                elif s == 1: val = u * w if e == j else 0
                else: val = u * v if e == k else 0
                row.append(val % p)
            rows.append(row)
        return rows
    J = jac(x); mod = p
    for step in range(1, N):
        X = [[Fraction(v) for v in x[27 * t:27 * t + 27]] for t in range(n)]
        R = residual(X)
        b = [(-(int(R[kk]) // mod)) % p for kk in KEYS]
        z = _solve_mod(J, b, p)
        if z is None: return None
        for zi, idx in zip(z, pat): x[idx] += zi * mod
        mod *= p
    q = [Fraction(0)] * len(x)
    for idx in pat:
        r = _ratrec(x[idx] % mod, mod)
        if r is None: return None
        q[idx] = r
    Q = [q[27 * t:27 * t + 27] for t in range(n)]
    return Q if brent_ok(Q) else None

# ----------------------------------------------------------------------------------------------- allowed starts
def allowed_starts():
    """exact rational schemes allowed as scored-run starts (never the 138 component)."""
    out = {}
    for name in ["laderman.txt", "smirnov.txt", "laneA_139.txt", "school.txt", "C01_s144.txt"]:
        p = os.path.join(SCHEMES, name)
        if os.path.exists(p): out[name] = load_txt(p)
    for name in sorted(os.listdir(os.path.join(ARCH, "data"))):
        if name.startswith("cyclic_bilr_") and name.endswith(".txt"):
            out[name] = load_txt(os.path.join(ARCH, "data", name))
    return out

def the138():
    """the campaign 138 (GATE USE ONLY - never a scored start)."""
    return load_json(os.path.join(SCHEMES, "best138_solution.json"))

def log_jsonl(path, rec):
    with open(path, "a") as f: f.write(json.dumps(rec) + "\n")
