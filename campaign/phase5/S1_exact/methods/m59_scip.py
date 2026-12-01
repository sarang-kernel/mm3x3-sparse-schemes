"""Method 59: mixed-integer (tri)linear programming with SCIP spatial branch-and-bound (free solver).
Integer variables x = 8*coefficient in [-64, 64] (so any coefficient in Z/8 is allowed, dyadic or not);
identities sum_t x_u*x_v*x_w == 512*rhs as nonlinear constraints (SCIP builds McCormick/ multilinear envelopes
itself); support via binaries z with -64 z <= x <= 64 z, sum z <= budget.  Feasibility problem (no objective)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common
from fractions import Fraction
from pyscipopt import Model, quicksum

def solve(fixed, m, budget_freed, timeout_s, rng):
    R = common.residual_target(fixed)
    M = Model("mm3x3"); M.hideOutput(); M.setParam("limits/time", timeout_s); M.setParam("randomization/randomseedshift", rng.randrange(1000))
    X = [[M.addVar(f"x{t}_{c}", vtype="I", lb=-64, ub=64) for c in range(27)] for t in range(m)]
    Z = [[M.addVar(f"z{t}_{c}", vtype="B") for c in range(27)] for t in range(m)]
    for t in range(m):
        for c in range(27):
            M.addCons(X[t][c] <= 64 * Z[t][c]); M.addCons(X[t][c] >= -64 * Z[t][c])
        for sl in range(3): M.addCons(quicksum(Z[t][9 * sl + c] for c in range(9)) >= 1)
    # scaling symmetry: first nonzero of u positive (weak, linear): x_u0 >= 0 for the first slot entry
    for t in range(m): M.addCons(X[t][0] >= 0); M.addCons(X[t][9] >= 0)
    for (i, j, k) in common.KEYS:
        rhs = Fraction(R[(i, j, k)]) * 512; assert rhs.denominator == 1
        M.addCons(quicksum(X[t][i] * X[t][9 + j] * X[t][18 + k] for t in range(m)) == int(rhs))
    M.addCons(quicksum(Z[t][c] for t in range(m) for c in range(27)) <= budget_freed)
    M.optimize()
    st = M.getStatus()
    if M.getNSols() > 0:
        sol = M.getBestSol()
        rows = [[Fraction(int(round(M.getSolVal(sol, X[t][c]))), 8) for c in range(27)] for t in range(m)]
        return "SAT", rows
    if st == "infeasible": return "UNSAT", None
    return "UNKNOWN", None
