"""multimodular.py -- way R13: multimodular reconstruction of rational points of R's pattern variety.

53 coordinates (the QR-free set of the Jacobian at R) are fixed to chosen rationals c_a.  For each prime q the point
modulo q is solved without lifting: on the binomial torus x = R * t^K, the 53 fixed coordinates are 53 linear congruences
in the discrete logarithms of t modulo q-1, solved by the Smith normal form of the 53 x 54 exponent matrix (all branches);
the remaining torus direction is scanned over Z/(q-1) and the three-term cells select the roots.  Primes with a unique
root are combined by the Chinese remainder theorem and every coordinate is rationally reconstructed; the scheme is verified
exactly and its class invariant computed from traces.  No p-adic lifting and no floating point are used.
Usage: python multimodular.py control | run COUNT SEED
"""
import json
import math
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
import numpy as np  # noqa
import scipy.linalg as sla  # noqa
from sympy import Matrix, ZZ  # noqa
from sympy.matrices.normalforms import smith_normal_decomp  # noqa
from hensel import ratrec  # noqa

R = load_R()
S = PatternSystem(pattern(R))
ST = pv_tools.structure(R)
K, D = ST["K"], ST["d"]
N = S.n
RV = [R[t][c] for (t, c) in S.coords]


def jac_float(x):
    J = np.zeros((len(S.eqs), N))
    for e, (mons, rhs, _) in enumerate(S.eqs):
        for a, b, c in mons:
            J[e, a] += x[b] * x[c]; J[e, b] += x[a] * x[c]; J[e, c] += x[a] * x[b]
    return J


XR = np.array([float(v) for v in RV])
_, _, PIV = sla.qr(jac_float(XR), pivoting=True, mode="economic")
PC = sorted(PIV[:85].tolist())
FREE = [a for a in range(N) if a not in PC]
A = Matrix([[K[a][j] for j in range(D)] for a in FREE])
DM, U, V = smith_normal_decomp(A, domain=ZZ)
assert DM == U * A * V
DIAG = [int(DM[i, i]) for i in range(len(FREE))]
KV = (Matrix(K) * V).tolist()
KV = [[int(v) for v in row] for row in KV]
U = [[int(v) for v in row] for row in U.tolist()]
TRI = [e for e, (mons, rhs, _) in enumerate(S.eqs) if len(mons) >= 3]


def primroot(q):
    m = q - 1
    fs = [p for p in range(2, int(m ** 0.5) + 1) if m % p == 0 and all(p % r for r in range(2, int(p ** 0.5) + 1))]
    mm = m
    for p in fs:
        while mm % p == 0:
            mm //= p
    if mm > 1:
        fs.append(mm)
    for g in range(2, q):
        if all(pow(g, m // p, q) != 1 for p in fs):
            return g


def res(x, q):
    return x.numerator * pow(x.denominator, -1, q) % q


def modq_points(fixed, q, max_branches=4096):
    m = q - 1
    g = primroot(q)
    dl = {}
    v = 1
    for k in range(m):
        dl[v] = k; v = v * g % q
    try:
        l = [dl[res(fixed[a] / RV[a], q)] for a in FREE]
    except (KeyError, ZeroDivisionError, ValueError):
        return None
    b = [sum(U[i][k] * l[k] for k in range(len(FREE))) % m for i in range(len(FREE))]
    choices = []
    for i, d_ in enumerate(DIAG):
        gg = math.gcd(d_, m)
        if b[i] % gg:
            return []
        z0 = (b[i] // gg) * pow(d_ // gg, -1, m // gg) % (m // gg) if m // gg > 1 else 0
        choices.append([(z0 + k * (m // gg)) % m for k in range(gg)])
    nb = 1
    for c in choices:
        nb *= len(c)
    if nb > max_branches:
        return None
    import itertools
    pts = []
    Rq = [res(RV[a], q) for a in range(N)]
    for zz in itertools.product(*choices):
        base = [sum(KV[a][i] * zz[i] for i in range(len(FREE))) % m for a in range(N)]
        step = [KV[a][D - 1] % m for a in range(N)]
        for z54 in range(m):
            x = [Rq[a] * pow(g, (base[a] + step[a] * z54) % m, q) % q for a in range(N)]
            ok = True
            for e in TRI:
                mons, rhs, _ = S.eqs[e]
                if (sum(x[a1] * x[a2] * x[a3] for a1, a2, a3 in mons) - rhs) % q:
                    ok = False; break
            if ok and all(r % q == 0 for r in S.residual(x)):
                pts.append(x)
    return pts


def reconstruct(fixed, primes, need=None):
    resid, M = None, 1
    used = []
    for q in primes:
        pts = modq_points(fixed, q)
        if not pts or len(pts) != 1:
            continue
        x = pts[0]
        if resid is None:
            resid = x[:]; M = q
        else:
            # CRT
            inv = pow(M, -1, q)
            resid = [(r + M * ((xq - r) * inv % q)) for r, xq in zip(resid, x)]
            M *= q
            resid = [r % M for r in resid]
        used.append(q)
        if len(used) >= 3:
            vals = []
            ok = True
            for a in range(N):
                if a in fixed:
                    vals.append(fixed[a]); continue
                qv = ratrec(resid[a], M)
                if qv is None or qv == 0:
                    ok = False; break
                vals.append(qv)
            if ok:
                s = S.to_scheme(vals, F(0))
                if valid_exact(s):
                    return s, used
    return None, used


def primes_from(lo, n):
    out, q = [], lo
    while len(out) < n:
        q += 1
        if all(q % r for r in range(2, int(q ** 0.5) + 1)):
            out.append(q)
    return out


def control():
    fixed = {a: RV[a] for a in FREE}
    s, used = reconstruct(fixed, primes_from(2000, 40))
    print(json.dumps(dict(diag_not_one=[d for d in DIAG if d != 1], recovered=(s == R), primes=used)))


def run(count, seed):
    rng = random.Random(seed)
    out, t0 = [], time.time()
    for k in range(count):
        fixed = {a: RV[a] * rng.choice([F(1), F(-1), F(2), F(-2), F(3), F(1, 2), F(-1, 2), F(3, 2), F(1, 3), F(-3)]) for a in FREE}
        s, used = reconstruct(fixed, primes_from(2000 + 500 * k, 60))
        if s is None:
            out.append(dict(status="no reconstruction", primes=len(used))); continue
        j, _ = j_from_traces(s)
        out.append(dict(status="valid", support=support(s), rank=len(s), j=str(j), height=height(s), primes=len(used),
                        same_pattern=(pattern(s) == pattern(R)), scheme=to_hill(s)))
    print(json.dumps(dict(seed=seed, seconds=round(time.time() - t0, 1), results=out)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        run(int(sys.argv[2]), int(sys.argv[3]))
