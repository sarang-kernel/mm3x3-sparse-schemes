"""newton_real.py -- way R09: real Gauss-Newton on R's support pattern from random starts, rational recognition.

1. From a random real start (entries N(0,1), sign pattern random) Gauss-Newton with minimum-norm steps (pseudo-inverse of
   the 96 x 138 Jacobian) solves the 96 equations of R's pattern in floating point.
2. QR with column pivoting of the Jacobian at the solution picks 85 well-conditioned pivot coordinates; the other 53 are
   rounded to nearby rationals of small denominator (limit_denominator(DEN)).
3. Newton's method in 120-digit arithmetic (mpmath) on 85 independent equations in the pivots, then every pivot is
   recognised as a rational by continued fractions (tolerance 1e-80), and the scheme is verified exactly.
Usage: python newton_real.py control | run COUNT SEED DEN
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np
import scipy.linalg as sla
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
from rsys import PatternSystem  # noqa

R = load_R()
S = PatternSystem(pattern(R))
N = S.n
EQ = S.eqs


def Fnum(x):
    out = np.empty(len(EQ))
    for e, (mons, rhs, _) in enumerate(EQ):
        out[e] = sum(x[a] * x[b] * x[c] for a, b, c in mons) - rhs
    return out


def Jnum(x):
    J = np.zeros((len(EQ), N))
    for e, (mons, rhs, _) in enumerate(EQ):
        for a, b, c in mons:
            J[e, a] += x[b] * x[c]; J[e, b] += x[a] * x[c]; J[e, c] += x[a] * x[b]
    return J


def gauss_newton(x, iters=200, tol=1e-13):
    for it in range(iters):
        f = Fnum(x)
        nf = np.linalg.norm(f)
        if nf < tol:
            return x, nf, it
        J = Jnum(x)
        dx = np.linalg.lstsq(J, f, rcond=None)[0]
        # damped step
        lam = 1.0
        while lam > 1e-4:
            xn = x - lam * dx
            if np.linalg.norm(Fnum(xn)) < nf:
                break
            lam /= 2
        x = xn
    return x, np.linalg.norm(Fnum(x)), iters


def choose(x):
    J = Jnum(x)
    _, _, piv = sla.qr(J, pivoting=True, mode="economic")
    rk = np.linalg.matrix_rank(J, tol=1e-9)
    pc = sorted(piv[:rk].tolist())
    Jp = J[:, pc]
    _, _, pr = sla.qr(Jp.T, pivoting=True, mode="economic")
    rows = sorted(pr[:rk].tolist())
    return pc, rows, int(rk)


def mp_newton(xfix, x0, pc, rows, dps=120, iters=60):
    mp.mp.dps = dps
    x = [mp.mpf(F(v).numerator) / F(v).denominator if a in xfix else mp.mpf(x0[a]) for a, v in
         ((a, xfix.get(a, 0)) for a in range(N))]
    for it in range(iters):
        f = []
        for e in rows:
            mons, rhs, _ = EQ[e]
            f.append(mp.fsum(x[a] * x[b] * x[c] for a, b, c in mons) - rhs)
        nf = max(abs(v) for v in f)
        if nf < mp.mpf(10) ** (-(dps - 15)):
            return x, nf
        Jm = mp.zeros(len(rows), len(pc))
        col = {a: i for i, a in enumerate(pc)}
        for r_, e in enumerate(rows):
            for a, b, c in EQ[e][0]:
                if a in col: Jm[r_, col[a]] += x[b] * x[c]
                if b in col: Jm[r_, col[b]] += x[a] * x[c]
                if c in col: Jm[r_, col[c]] += x[a] * x[b]
        try:
            dx = mp.lu_solve(Jm, mp.matrix(f))
        except ZeroDivisionError:
            return None, None
        for i, a in enumerate(pc):
            x[a] -= dx[i]
        if nf > 1e6:
            return None, None
    return None, None


def recognise(v, maxden=10 ** 40, tol=None):
    tol = tol or mp.mpf(10) ** (-80)
    q = F(mp.nstr(v, mp.mp.dps - 5, min_fixed=-10 ** 6, max_fixed=10 ** 6)).limit_denominator(maxden)
    if abs(mp.mpf(q.numerator) / q.denominator - v) < tol * max(1, abs(v)):
        return q
    return None


def finish(xf, pc, rows, xfix):
    xm, nf = mp_newton(xfix, xf, pc, rows)
    if xm is None:
        return None, "newton failed"
    vals = []
    for a in range(N):
        if a in xfix:
            vals.append(F(xfix[a]))
        else:
            q = recognise(xm[a])
            if q is None or q == 0:
                return None, "no rational recognised"
            vals.append(q)
    s = S.to_scheme(vals, F(0))
    return (s, "ok") if valid_exact(s) else (None, "recognised values not exact")


def control():
    rng = np.random.default_rng(3)
    xR = np.array([float(R[t][c]) for (t, c) in S.coords])
    x0 = xR * (1 + 1e-3 * rng.standard_normal(N))
    xf, nf, it = gauss_newton(x0)
    pc, rows, rk = choose(xf)
    xfix = {a: R[S.coords[a][0]][S.coords[a][1]] for a in range(N) if a not in pc}
    s, why = finish(xf, pc, rows, xfix)
    out = dict(perturbed_R=dict(gn_residual=float(nf), rank=int(rk), recovered=bool(s == R), why=why))
    print(json.dumps(out))


def runn2(count, seed, den):
    """configuration c2: trust-region least squares in log-magnitudes, signs of R, random magnitudes exp(N(0, 0.7))."""
    from scipy.optimize import least_squares
    sg = np.array([1.0 if R[t][c] > 0 else -1.0 for (t, c) in S.coords])
    Fy = lambda y: Fnum(sg * np.exp(y))
    Jy = lambda y: Jnum(sg * np.exp(y)) * (sg * np.exp(y))[None, :]
    rng = np.random.default_rng(seed)
    res, tries = [], 0
    t0 = time.time()
    while len([r for r in res if r.get("status") == "valid"]) < count and tries < 8 * count:
        tries += 1
        r = least_squares(Fy, rng.normal(0, 0.7, N), jac=Jy, method="trf", xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=500)
        xf = sg * np.exp(r.x)
        nf = np.linalg.norm(Fnum(xf))
        if nf > 1e-10:
            res.append(dict(status="no convergence", residual=float(nf))); continue
        pc, rows, rk = choose(xf)
        xfix = {a: F(float(xf[a])).limit_denominator(den) for a in range(N) if a not in pc}
        if any(v == 0 for v in xfix.values()):
            res.append(dict(status="free value rounded to 0", min_abs=float(np.min(np.abs(xf))))); continue
        s, why = finish(xf, pc, rows, xfix)
        if s is None:
            res.append(dict(status=why)); continue
        j, _ = j_from_traces(s)
        res.append(dict(status="valid", support=support(s), rank=len(s), j=str(j), height=height(s), pivots=len(pc),
                        same_pattern=(pattern(s) == pattern(R)), scheme=to_hill(s)))
    print(json.dumps(dict(config="c2", seed=seed, den=den, tries=tries, seconds=round(time.time() - t0, 1), results=res)))


def runn(count, seed, den):
    rng = np.random.default_rng(seed)
    res, tries = [], 0
    t0 = time.time()
    while len([r for r in res if r.get("status") == "valid"]) < count and tries < 8 * count:
        tries += 1
        x0 = rng.standard_normal(N) * rng.choice([1, 2], N)
        xf, nf, it = gauss_newton(x0)
        if nf > 1e-10 or np.min(np.abs(xf)) < 1e-6:
            res.append(dict(status="no convergence", residual=float(nf), min_abs=float(np.min(np.abs(xf))))); continue
        pc, rows, rk = choose(xf)
        xfix = {a: F(float(xf[a])).limit_denominator(den) for a in range(N) if a not in pc}
        if any(v == 0 for v in xfix.values()):
            res.append(dict(status="free value rounded to 0")); continue
        s, why = finish(xf, pc, rows, xfix)
        if s is None:
            res.append(dict(status=why)); continue
        j, _ = j_from_traces(s)
        res.append(dict(status="valid", support=support(s), rank=len(s), j=str(j), height=height(s), gn_iters=int(it), pivots=len(pc),
                        same_pattern=(pattern(s) == pattern(R)), scheme=to_hill(s)))
    print(json.dumps(dict(seed=seed, den=den, tries=tries, seconds=round(time.time() - t0, 1), results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    elif sys.argv[1] == "run2":
        runn2(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    else:
        runn(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
