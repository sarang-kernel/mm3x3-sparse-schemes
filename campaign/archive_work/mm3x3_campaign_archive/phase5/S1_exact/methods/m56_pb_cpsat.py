"""Method 56: pseudo-Boolean solver with exact scaled dyadic sums.  Pure Boolean one-hot encoding (dyadic_model),
clauses + big-coefficient linear equalities, solved by CP-SAT used as a PB engine (RoundingSat/Sat4j not installable
here: no Java, no binary).  Exact over Z[1/2]."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, dyadic_model
from ortools.sat.python import cp_model

WORKERS = int(os.environ.get("CPSAT_WORKERS", "1"))

def solve(fixed, m, budget_freed, timeout_s, rng, kexp=None):
    R = common.residual_target(fixed)
    M = dyadic_model.build(fixed, m, budget_freed, R, kexp=kexp)
    mdl = cp_model.CpModel()
    X = [None] + [mdl.NewBoolVar(f"x{i}") for i in range(1, M.nvars + 1)]
    lit = lambda l: X[l] if l > 0 else X[-l].Not()
    for cl in M.clauses: mdl.AddBoolOr([lit(l) for l in cl])
    for terms, rhs in M.lin: mdl.Add(sum(c * X[v] for c, v in terms) == rhs)
    vars_, bound = M.card
    mdl.Add(sum(X[v] for v in vars_) <= bound)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = timeout_s
    s.parameters.num_search_workers = WORKERS; s.parameters.random_seed = rng.randrange(1 << 30)
    st = s.Solve(mdl)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "SAT", M.decode(lambda v: bool(s.Value(X[v])))
    if st == cp_model.INFEASIBLE: return "UNSAT", None
    return "UNKNOWN", None
