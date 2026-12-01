"""Method 1: SMT (Z3) with integer theory over Z[1/2].  Coefficient c = x/8 with x an Int in
{0, +-1, +-2, +-4, +-8, +-16, +-32, +-64} (i.e. +-2^k, k in [-3,3]); identities sum_t x_u x_v x_w == 512*rhs exactly
(nonlinear integer arithmetic, no prime shadow).  Support as a sum of If(x != 0, 1, 0) <= budget."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common
import z3
from fractions import Fraction

VALS = [0] + [s * 2 ** k for k in range(7) for s in (1, -1)]

def solve(fixed, m, budget_freed, timeout_s, rng):
    R = common.residual_target(fixed)
    X = [[z3.Int(f"x_{t}_{c}") for c in range(27)] for t in range(m)]
    s = z3.Solver(); s.set("timeout", int(timeout_s * 1000)); s.set("random_seed", rng.randrange(1 << 20))
    for t in range(m):
        for c in range(27): s.add(z3.Or([X[t][c] == v for v in VALS]))
        for sl in range(3): s.add(z3.Or([X[t][9 * sl + c] != 0 for c in range(9)]))
        for off in (0, 9):   # scaling symmetry: first nonzero of u and v is +1 (= 8 scaled)
            for c in range(9):
                s.add(z3.Implies(z3.And([X[t][off + c2] == 0 for c2 in range(c)] + [X[t][off + c] != 0]), X[t][off + c] == 8))
    # Note (2 November 2026): the loop below creates variables but adds no constraint, so no lex ordering is imposed;
    # the search is larger than intended and remains sound.
    for t in range(m - 1):   # lex order by first nonzero u position (weak form): first-nonzero index nondecreasing
        fu = [z3.Int(f"fu_{t}"), z3.Int(f"fu_{t+1}")]
    for (i, j, k) in common.KEYS:
        rhs = Fraction(R[(i, j, k)]) * 512; assert rhs.denominator == 1
        s.add(z3.Sum([X[t][i] * X[t][9 + j] * X[t][18 + k] for t in range(m)]) == int(rhs))
    s.add(z3.Sum([z3.If(X[t][c] != 0, 1, 0) for t in range(m) for c in range(27)]) <= budget_freed)
    r = s.check()
    if r == z3.sat:
        mdl = s.model()
        rows = [[Fraction(mdl.eval(X[t][c], model_completion=True).as_long(), 8) for c in range(27)] for t in range(m)]
        return "SAT", rows
    if r == z3.unsat: return "UNSAT", None
    return "UNKNOWN", None
