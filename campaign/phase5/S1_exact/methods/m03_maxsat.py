"""Method 3: MaxSAT / weighted support minimisation.  Hard = Brent identities (mod-3 one-hot encoder), soft = "coefficient
is zero" (unit weight) for every coefficient of the freed products.  One optimisation call per neighbourhood, linear
SAT-UNSAT search (LSU) on the support objective; the optimum is accepted only if it fits the budget; the mod-3 scheme
is then lifted to an exact rational scheme (Hensel) and returned as a full scheme (SAT_FULL).
Method 62 variant (core-guided RC2) lives in m62_rc2.py and shares this file's machinery."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, gf3
from pysat.formula import WCNF
from pysat.examples.lsu import LSU
from pysat.examples.rc2 import RC2

def _wcnf(fixed, m):
    fixed3 = common.mod3(fixed)
    F = gf3.build(m, gf3.const_from_fixed(fixed3), budget=None)
    W = WCNF()
    for c in F.cl: W.append(c)
    for t in range(m):
        for c in range(27): W.append([-F.Z[t][c]], weight=1)
    return F, W, fixed3

def _finish(F, model, fixed3, fixed, budget_freed):
    rows3 = gf3.decode(F, model)
    if sum(1 for r in rows3 for v in r if v) > budget_freed: return "UNSAT", None   # optimum exceeds budget
    full3 = fixed3 + rows3
    lifted = common.lift_mod3(full3)
    if lifted is None: return "SAT_BUT_INVALID", None   # mod-3 solution does not lift (prime shadow)
    return "SAT_FULL", lifted

def solve(fixed, m, budget_freed, timeout_s, rng):
    F, W, fixed3 = _wcnf(fixed, m)
    lsu = LSU(W, solver="cd15", expect_interrupt=False, verbose=0)
    t0 = time.time()
    ok = lsu.solve()
    if not ok: return "UNSAT", None
    return _finish(F, lsu.model, fixed3, fixed, budget_freed)

def solve_rc2(fixed, m, budget_freed, timeout_s, rng):
    F, W, fixed3 = _wcnf(fixed, m)
    with RC2(W, solver="cd15", adapt=True, exhaust=True, minz=True) as rc2:
        model = rc2.compute()
    if model is None: return "UNSAT", None
    return _finish(F, model, fixed3, fixed, budget_freed)
