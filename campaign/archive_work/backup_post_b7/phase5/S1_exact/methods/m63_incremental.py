"""Method 63: incremental SAT with assumption-based neighbourhood sweeps.  ONE solver instance holding the full
23-product mod-3 encoding with hard support <= BUDGET (no lex/scale symmetry breaking, which would clash with
pinning).  Each neighbourhood = assumptions pinning the 23-m kept products' coefficients to their current values;
the m free slots are unconstrained.  Learned clauses persist across neighbourhoods.  Hits are lifted exactly."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, gf3
from pysat.solvers import Solver

_S = {"solver": None, "F": None, "budget": None, "n": None}

def _init(n, budget):
    F = gf3.build(n, lambda i, j, k: common.TGT[(i, j, k)], budget=budget, lex=False, scale_sb=False)
    s = Solver(name="cadical153", bootstrap_with=F.cl)
    _S.update(solver=s, F=F, budget=budget, n=n)

def solve(fixed, m, budget_freed, timeout_s, rng):
    n = len(fixed) + m
    budget = common.support(fixed) + budget_freed
    if _S["solver"] is None or _S["n"] != n or _S["budget"] != budget: _init(n, budget)
    F, s = _S["F"], _S["solver"]
    fixed3 = common.mod3(fixed)
    assum = []
    for t, r in enumerate(fixed3):
        for c in range(27):
            v = r[c]
            assum.append(F.A[t][c] if v == 1 else (F.B[t][c] if v == 2 else -F.Z[t][c]))
    s.conf_budget(int(min(2e9, 20000 * timeout_s)))
    r = s.solve_limited(assumptions=assum)
    if r is None: return "UNKNOWN", None
    if r is False: return "UNSAT", None
    rows3 = gf3.decode(F, s.get_model())
    lifted = common.lift_mod3(rows3)
    if lifted is None: return "SAT_BUT_INVALID", None
    return "SAT_FULL", lifted
