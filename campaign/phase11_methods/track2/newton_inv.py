"""newton_inv.py -- way R16: rational points with a prescribed class invariant, from the conic structure of j.

j = v^2/(2v-1) is rational for rational v exactly when j^2 - j is a square; the conic j^2 - j = s^2 has the rational point
(0, 0), and the lines s = m j through it give every rational point: j = 1/(1 - m^2), with multiplicity-11 trace values
a = (1 - m)/2 and 1 - a.  For a target m the scheme is computed by imposing the invariant itself: one length-2 trace
T = tr(A_p B_b1 C_c1 A_q B_b2 C_c2) whose value is a multiplicity-11 value (identified on R and on two R12 landings) is set
equal to a, on the slice of R12 with the moved coordinate now unknown (86 unknowns, 85 cell equations + the trace
equation).  The solution is followed from R (T = 1/2) by predictor-corrector continuation in a, refined by 120-digit
Newton, recognised as rationals and verified exactly; j is recomputed from all traces and must equal 1/(1 - m^2).
Usage: python newton_inv.py control | run M_LIST(comma separated)
"""
import json
import os
import sys
import time
from fractions import Fraction as F

import numpy as np
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from newton_real import *  # noqa  (R, S, N, EQ, Fnum, Jnum, choose, recognise)

XR = np.array([float(R[t][c]) for (t, c) in S.coords])
RV = [R[t][c] for (t, c) in S.coords]
A_STAR = 14
PC, ROWS, RK = choose(XR)
FREE = [a for a in range(N) if a not in PC]
assert A_STAR in FREE
UNK = sorted(PC + [A_STAR])
POS = {tc: a for a, tc in enumerate(S.coords)}


def mats(x, t):
    """factor matrices of product t as lists of (value, coordinate index or None)."""
    def get(c):
        a = POS.get((t, c))
        return (x[a] if a is not None else 0), a
    A = [[get(3 * i + j) for j in range(3)] for i in range(3)]
    B = [[get(9 + 3 * i + j) for j in range(3)] for i in range(3)]
    C = [[get(18 + 3 * i + j) for j in range(3)] for i in range(3)]
    return A, B, C


def mmul(X, Y, zero):
    return [[sum((X[i][k] * Y[k][j] for k in range(3)), zero) for j in range(3)] for i in range(3)]


def trace_and_grad(x, spec, zero=0.0, one=1.0):
    p, q, bo, co = spec
    seq = [(p, 0), (bo[0], 1), (co[0], 2), (q, 0), (bo[1], 1), (co[1], 2)]
    Ms, Is = [], []
    for t, sl in seq:
        mm = mats(x, t)[sl]
        Ms.append([[v for v, _ in row] for row in mm]); Is.append([[a for _, a in row] for row in mm])
    I3 = [[one if i == j else zero for j in range(3)] for i in range(3)]
    pre = [I3]
    for M in Ms:
        pre.append(mmul(pre[-1], M, zero))
    suf = [I3]
    for M in reversed(Ms):
        suf.append(mmul(M, suf[-1], zero))
    suf = suf[::-1]
    T = sum((pre[6][i][i] for i in range(3)), zero)
    g = {}
    for k in range(6):
        SP = mmul(suf[k + 1], pre[k], zero)
        for r in range(3):
            for c in range(3):
                a = Is[k][r][c]
                if a is not None:
                    g[a] = g.get(a, zero) + SP[c][r]
    return T, g


def find_spec():
    """a trace whose values on R and on two R12 landings are multiplicity-11 values."""
    import itertools
    recs = json.load(open(os.path.join(OUT, "logs", "R12_recs.json")))
    nodes = [from_hill(os.path.join(SCH, recs[i]["file"] + ".json")) for i in (0, 1)]
    vals11 = []
    for s in nodes:
        j, vals = j_from_traces(s)
        vals11.append({v for v, m in vals.items() if m >= 11 and v != 1})
    xs = [[s[t][c] for (t, c) in S.coords] for s in nodes]
    xR = [F(v) for v in RV]
    for p in range(23):
        for q in range(p + 1, 23):
            for bo in ((p, q), (q, p)):
                for co in ((p, q), (q, p)):
                    spec = (p, q, bo, co)
                    if trace_and_grad(xR, spec, F(0), F(1))[0] != F(1, 2):
                        continue
                    if all(trace_and_grad(x, spec, F(0), F(1))[0] in v11 for x, v11 in zip(xs, vals11)):
                        return spec
    return None


def system(x, spec, target):
    f = Fnum(x)[ROWS]
    T, g = trace_and_grad(list(x), spec)
    J = Jnum(x)[np.ix_(ROWS, UNK)]
    gt = np.array([g.get(a, 0.0) for a in UNK])
    return np.concatenate([f, [T - target]]), np.vstack([J, gt[None, :]])


def corr(x, spec, target, it=30):
    for _ in range(it):
        f, J = system(x, spec, target)
        if np.max(np.abs(f)) < 1e-13:
            return x, True
        try:
            dx = np.linalg.solve(J, f)
        except np.linalg.LinAlgError:
            return x, False
        x = x.copy(); x[UNK] -= dx
        if not np.all(np.isfinite(x)):
            return x, False
    f, _ = system(x, spec, target)
    return x, np.max(np.abs(f)) < 1e-10


def land(spec, a_target, steps=80):
    x = XR.copy()
    for k in range(1, steps + 1):
        a = 0.5 + (float(a_target) - 0.5) * k / steps
        x, ok = corr(x, spec, a)
        if not ok or np.min(np.abs(x)) < 1e-9:
            return None, "path failed"
    mp.mp.dps = 120
    xm = [mp.mpf(RV[a].numerator) / RV[a].denominator if a not in UNK else mp.mpf(x[a]) for a in range(N)]
    tgt = mp.mpf(a_target.numerator) / a_target.denominator
    for it in range(60):
        f = []
        for e in ROWS:
            mons, rhs, _ = EQ[e]
            f.append(mp.fsum(xm[i] * xm[j] * xm[k] for i, j, k in mons) - rhs)
        T, g = trace_and_grad(xm, spec, mp.mpf(0), mp.mpf(1))
        f.append(T - tgt)
        if max(abs(v) for v in f) < mp.mpf(10) ** (-105):
            break
        Jm = mp.zeros(len(UNK), len(UNK))
        col = {a: i for i, a in enumerate(UNK)}
        for r_, e in enumerate(ROWS):
            for i, j, k in EQ[e][0]:
                if i in col: Jm[r_, col[i]] += xm[j] * xm[k]
                if j in col: Jm[r_, col[j]] += xm[i] * xm[k]
                if k in col: Jm[r_, col[k]] += xm[i] * xm[j]
        for a, v in g.items():
            if a in col:
                Jm[len(ROWS), col[a]] += v
        dx = mp.lu_solve(Jm, mp.matrix(f))
        for i, a in enumerate(UNK):
            xm[a] -= dx[i]
    vals = []
    for a in range(N):
        if a not in UNK:
            vals.append(RV[a])
        else:
            qv = recognise(xm[a])
            if qv is None or qv == 0:
                return None, "no rational recognised"
            vals.append(qv)
    s = S.to_scheme(vals, F(0))
    return (s, "ok") if valid_exact(s) else (None, "recognised values not exact")


def control():
    """known-answer control: target m = 1/3 (j = 9/8, a = 1/3) must land on a valid scheme of the class j = 9/8."""
    spec = find_spec()
    out = dict(spec=[spec[0], spec[1], list(spec[2]), list(spec[3])] if spec else None)
    if spec:
        s, why = land(spec, F(1, 3))
        out["why"] = why
        if s is not None:
            j, _ = j_from_traces(s)
            out.update(valid=valid_exact(s), j=str(j), j_expected="9/8")
    print(json.dumps(out))


def run(ms):
    spec = find_spec()
    res, t0 = [], time.time()
    for m in ms:
        jt = 1 / (1 - m * m)
        s, why = land(spec, (1 - m) / 2)
        if s is None:
            res.append(dict(m=str(m), j_target=str(jt), status=why)); continue
        j, _ = j_from_traces(s)
        res.append(dict(m=str(m), j_target=str(jt), status="valid", j=str(j), j_matches=(j == jt), support=support(s), rank=len(s),
                        height=height(s), scheme=to_hill(s)))
    print(json.dumps(dict(spec=[spec[0], spec[1], list(spec[2]), list(spec[3])], seconds=round(time.time() - t0, 1), results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        run([F(x) for x in sys.argv[2].split(",")])
