"""newton_cont.py -- way R12: numerical continuation from R along its pattern variety, with exact rational landing.

At R the Jacobian of the 96 equations has rank 85; QR with column pivoting gives 85 pivot coordinates and 53 free ones.
52 free coordinates are frozen at R's exact values and the remaining free coordinate a* is moved from R's value to
r * R[a*] along a straight path (predictor: tangent step, corrector: Newton on 85 independent equations in the pivots).
At the target r (a small rational) the point is refined by 120-digit Newton and every pivot recognised as a rational
(continued fractions), then verified exactly.  The parameter coordinate a* is drawn at random among the free ones; a
choice for which the landing stays in R's class (a gauge direction) is reported and replaced by the next one.
Usage: python newton_cont.py control | run SEED TARGETS(comma list of fractions)
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from newton_real import *  # noqa  (R, S, N, Fnum, Jnum, choose, finish)

XR = np.array([float(R[t][c]) for (t, c) in S.coords])
RV = [R[t][c] for (t, c) in S.coords]


def corrector(x, pc, rows, it=30):
    for _ in range(it):
        f = Fnum(x)[rows]
        if np.max(np.abs(f)) < 1e-13:
            return x, True
        J = Jnum(x)[np.ix_(rows, pc)]
        try:
            dx = np.linalg.solve(J, f)
        except np.linalg.LinAlgError:
            return x, False
        x = x.copy(); x[pc] -= dx
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e8:
            return x, False
    return x, np.max(np.abs(Fnum(x))) < 1e-10


def track(pc, rows, astar, r, steps=60):
    x = XR.copy()
    for k in range(1, steps + 1):
        rk = 1 + (float(r) - 1) * k / steps
        x = x.copy(); x[astar] = XR[astar] * rk
        x, ok = corrector(x, pc, rows)
        if not ok:
            return None
        if np.min(np.abs(x)) < 1e-9:
            return None
    return x


def land(pc, rows, astar, r):
    xf = track(pc, rows, astar, r)
    if xf is None:
        return None, "path failed (singular or a coordinate reached 0)"
    xfix = {a: RV[a] for a in range(N) if a not in pc}
    xfix[astar] = RV[astar] * F(r)
    return finish(xf, pc, rows, xfix)


def control():
    """known-answer control: with the slice chosen from the family's exponent classes (coordinates of exponent (0,0) frozen,
    one coordinate of exponent (0,1) moved), landing at r = 2 must give exactly the member S(2) of Phase 9 in R's gauge."""
    sys.path.insert(0, P9)
    import family138 as F138
    fam = F138.derive(R)
    s2 = F138.member(R, fam, F(2))
    v2 = [s2[t][c] for (t, c) in S.coords]
    same = [a for a in range(N) if v2[a] == RV[a]]
    lin = [a for a in range(N) if v2[a] == 2 * RV[a]]
    J = Jnum(XR)
    import scipy.linalg as sla
    # pivots: complete a basis of the columns outside the frozen set
    cand = [a for a in range(N) if a not in same]
    _, _, pv = sla.qr(J[:, cand], pivoting=True, mode="economic")
    rk = np.linalg.matrix_rank(J, tol=1e-9)
    out = dict(rank=int(rk), frozen_candidates=len(same), linear_coords=len(lin))
    for astar in lin:
        base = [a for a in cand if a != astar]
        if np.linalg.matrix_rank(J[:, base], tol=1e-9) < len(base):
            continue
        pc = list(base)
        cur = len(base)
        for a in same:
            if cur == rk:
                break
            if np.linalg.matrix_rank(J[:, pc + [a]], tol=1e-9) > cur:
                pc.append(a); cur += 1
        if cur < rk:
            continue
        pc = sorted(pc)
        _, _, pr = sla.qr(J[:, pc].T, pivoting=True, mode="economic")
        rows = sorted(pr[:rk].tolist())
        s, why = land(pc, rows, astar, 2)
        out.update(astar=astar, why=why, valid=(s is not None and valid_exact(s)), equals_member=(s == s2))
        if s is not None:
            j, _ = j_from_traces(s)
            out["j"] = str(j)
        break
    print(json.dumps(out))


def runc(seed, targets, start_coord=None):
    rng = random.Random(seed)
    pc, rows, rk = choose(XR)
    free = [a for a in range(N) if a not in pc]
    order = free[:]; rng.shuffle(order)
    if start_coord is not None:
        order = [start_coord] + [a for a in order if a != start_coord]
    res, t0 = [], time.time()
    gauge = []
    ai = 0
    for r in targets:
        while ai < len(order):
            astar = order[ai]
            s, why = land(pc, rows, astar, r)
            if s is None:
                res.append(dict(r=str(r), astar=astar, status=why))
                if why.startswith("path failed") and F(r) < 0:
                    break  # a real straight path from r = 1 to r < 0 crosses 0: the target, not the coordinate, is unreachable
                ai += 1; continue
            j, _ = j_from_traces(s)
            if j == 1:
                gauge.append(astar); res.append(dict(r=str(r), astar=astar, status="landed in R's class (gauge direction)")); ai += 1; continue
            res.append(dict(r=str(r), astar=astar, status="valid", support=support(s), rank=len(s), j=str(j), height=height(s),
                            same_pattern=(pattern(s) == pattern(R)), scheme=to_hill(s)))
            break
    print(json.dumps(dict(seed=seed, seconds=round(time.time() - t0, 1), gauge_coords=gauge, results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        runc(int(sys.argv[2]), [F(x) for x in sys.argv[3].split(",")], int(sys.argv[4]) if len(sys.argv) > 4 else None)
