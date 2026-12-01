"""Method 2: CP-SAT with integer domains {-8..8} (ALL integers, not only powers of two; exact over Z after scaling
is not needed because the domain is integral - coefficients are plain integers).  Bilinear terms via TABLE
constraints: uv = table(u, v) over 17x17 tuples, p = table(uv, w); identities as linear sums of p; support as a
sum of Booleans linked by (x != 0) <-> z.  Differs from the lead's method 55 (dyadic one-hot via
AddMultiplicationEquality on scaled integers)."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common
from ortools.sat.python import cp_model
from fractions import Fraction

D = list(range(-8, 9))
WORKERS = int(os.environ.get("CPSAT_WORKERS", "1"))
TAB2 = [(a, b, a * b) for a in D for b in D]
PRODS = sorted({a * b for a in D for b in D})
TAB3 = [(p, c, p * c) for p in PRODS for c in D]

def solve(fixed, m, budget_freed, timeout_s, rng):
    R = common.residual_target(fixed)
    for v in R.values():
        if Fraction(v).denominator != 1: return "UNSAT", None    # integer-coefficient completion impossible
    mdl = cp_model.CpModel()
    X = [[mdl.NewIntVar(-8, 8, f"x{t}_{c}") for c in range(27)] for t in range(m)]
    Z = [[mdl.NewBoolVar(f"z{t}_{c}") for c in range(27)] for t in range(m)]
    for t in range(m):
        for c in range(27):
            mdl.Add(X[t][c] == 0).OnlyEnforceIf(Z[t][c].Not()); mdl.Add(X[t][c] != 0).OnlyEnforceIf(Z[t][c])
        for sl in range(3): mdl.AddBoolOr([Z[t][9 * sl + c] for c in range(9)])
        for off in (0, 9):     # scaling symmetry (sign only, since general integers): first nonzero of u, v is positive
            for c in range(9):
                b = mdl.NewBoolVar(""); mdl.AddBoolAnd([Z[t][off + c2].Not() for c2 in range(c)] + [Z[t][off + c]]).OnlyEnforceIf(b)
                mdl.AddBoolOr([Z[t][off + c2] for c2 in range(c)] + [Z[t][off + c].Not()]).OnlyEnforceIf(b.Not())
                mdl.Add(X[t][off + c] >= 1).OnlyEnforceIf(b)
    UV = {}
    for t in range(m):
        for i in range(9):
            for j in range(9):
                uv = mdl.NewIntVar(-64, 64, ""); mdl.AddAllowedAssignments([X[t][i], X[t][9 + j], uv], TAB2); UV[(t, i, j)] = uv
    for (i, j, k) in common.KEYS:
        ps = []
        for t in range(m):
            p = mdl.NewIntVar(-512, 512, ""); mdl.AddAllowedAssignments([UV[(t, i, j)], X[t][18 + k], p], TAB3); ps.append(p)
        mdl.Add(sum(ps) == int(R[(i, j, k)]))
    mdl.Add(sum(Z[t][c] for t in range(m) for c in range(27)) <= budget_freed)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = timeout_s; s.parameters.num_search_workers = WORKERS
    s.parameters.random_seed = rng.randrange(1 << 30)
    st = s.Solve(mdl)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "SAT", [[Fraction(s.Value(X[t][c])) for c in range(27)] for t in range(m)]
    if st == cp_model.INFEASIBLE: return "UNSAT", None
    return "UNKNOWN", None
