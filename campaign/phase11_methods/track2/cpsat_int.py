"""cpsat_int.py -- way R10: CP-SAT over small integers on R's support pattern.

Every one of the 138 coordinates of R's pattern is an integer variable in [-H, -1] u [1, H]; each monomial
x_a x_b x_c of every cell equation is built with two multiplication constraints and every cell equation (target 1, zero
cell 0) is a linear constraint.  One worker.  To reach different points of the solution set, each run maximises a random
integer combination of 12 coordinates, with a random sign assignment of 6 coordinates as hard constraints.  Every
solution is an integer scheme verified exactly; its class invariant is computed from traces.
Usage: python cpsat_int.py control | run RUNS H SEED TLIMIT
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
from ortools.sat.python import cp_model  # noqa

R = load_R()
S = PatternSystem(pattern(R))
N = S.n


def build(H, fixed=None, signs=None, obj=None, D=1):
    m = cp_model.CpModel()
    dom = cp_model.Domain.FromIntervals([[-H, -1], [1, H]])
    x = [m.NewIntVarFromDomain(dom, f"x{a}") for a in range(N)]
    fixed = fixed or {}
    for a, v in fixed.items():
        m.Add(x[a] == v)
    for a, sg in (signs or {}).items():
        m.Add(x[a] >= 1) if sg > 0 else m.Add(x[a] <= -1)
    cache = {}

    def prod2(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            v = m.NewIntVar(-H * H, H * H, "")
            m.AddMultiplicationEquality(v, [x[a], x[b]])
            cache[key] = v
        return cache[key]
    for mons, rhs, _ in S.eqs:
        terms = []
        for a, b, c in mons:
            p = prod2(a, b)
            t = m.NewIntVar(-H ** 3, H ** 3, "")
            m.AddMultiplicationEquality(t, [p, x[c]])
            terms.append(t)
        m.Add(sum(terms) == rhs * D ** 3)
    if obj:
        m.Maximize(sum(w * x[a] for a, w in obj.items()))
    return m, x


def solve(m, x, tlimit, seed, D=1):
    sv = cp_model.CpSolver()
    sv.parameters.num_workers = 1
    sv.parameters.max_time_in_seconds = tlimit
    sv.parameters.random_seed = seed
    st = sv.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        vals = [F(sv.Value(v), D) for v in x]
        return sv.StatusName(st), S.to_scheme(vals, F(0)), sv.WallTime()
    return sv.StatusName(st), None, sv.WallTime()


def integer_member():
    """the known member on R's exact positions with the smallest (common denominator, numerator bound) among the 62."""
    from math import lcm
    known, d = known_classes()
    best = None
    for name, e in d.items():
        s = from_hill(e["scheme"])
        if pattern(s) != pattern(R):
            continue
        D = 1
        for r in s:
            for x in r:
                D = lcm(D, x.denominator)
        hn = max(abs(x * D) for r in s for x in r)
        key = (D * hn, D, int(hn), name, s)
        if best is None or key[:2] < best[:2]:
            best = key
    return best


def control():
    im = integer_member()
    out = dict(integer_member=None)
    if im is None:
        print(json.dumps(out)); return
    _, D, hn, name, s0 = im
    vals = [s0[t][c] * D for (t, c) in S.coords]
    rng = random.Random(4)
    freed_products = rng.sample(range(23), 5)
    fixed = {a: int(vals[a]) for a, (t, c) in enumerate(S.coords) if t not in freed_products}
    m, x = build(max(hn, 8), fixed=fixed, D=D)
    st, s, wt = solve(m, x, 300, 1, D=D)
    out = dict(integer_member=name, D=D, numerator_bound=hn, freed_products=freed_products, free_coords=N - len(fixed), status=st,
               valid=(valid_exact(s) if s else None), equals_member=(s == s0 if s else None), seconds=round(wt, 1))
    print(json.dumps(out))


def run(runs, H, seed, tlimit, D=1):
    rng = random.Random(seed)
    res = []
    t0 = time.time()
    for k in range(runs):
        obj = {a: rng.choice([-3, -2, -1, 1, 2, 3]) for a in rng.sample(range(N), 12)}
        signs = {a: rng.choice([-1, 1]) for a in rng.sample(range(N), 6)}
        m, x = build(H, signs=signs, obj=obj, D=D)
        st, s, wt = solve(m, x, tlimit, seed * 100 + k, D=D)
        if s is None:
            res.append(dict(run=k, status=st, seconds=round(wt, 1))); continue
        ok = valid_exact(s)
        j, _ = j_from_traces(s) if ok else (None, None)
        res.append(dict(run=k, status="valid" if ok else "invalid", solver=st, support=support(s), rank=len(s), j=str(j), height=height(s),
                        seconds=round(wt, 1), scheme=to_hill(s)))
    print(json.dumps(dict(H=H, D=D, seed=seed, seconds=round(time.time() - t0, 1), results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 1)
