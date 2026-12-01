"""repair.py -- mod-3 SAT repair of partial schemes (wraps archive gf3lns.solve with a conflict budget)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "archive", "mm3x3_campaign_archive", "code"))
import gf3lns
from pysat.solvers import Solver as _RealSolver
LIMIT = [200000]
class _Limited:
    def __init__(self, name, bootstrap_with):
        self.s = _RealSolver(name="cadical153", bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        if LIMIT[0]:
            self.s.conf_budget(LIMIT[0]); r = self.s.solve_limited()
            if r is None: raise TimeoutError
            return r
        return self.s.solve()
    def get_model(self): return self.s.get_model()
gf3lns.Solver = _Limited
valid3 = gf3lns.valid3; sup3 = gf3lns.sup; load3 = gf3lns.load3

def repair(fixed, m, budget_total, conflicts=200000):
    """fixed: list of 27-tuples over {0,1,2}; returns ('SAT', scheme) | ('UNSAT', None) | ('LIMIT', None)"""
    LIMIT[0] = conflicts
    b = budget_total - sup3(fixed)
    if b < 3 * m: return ("UNSAT", None)
    try:
        new = gf3lns.solve(list(fixed), m, b)
    except TimeoutError:
        return ("LIMIT", None)
    if new is None: return ("UNSAT", None)
    T = list(fixed) + list(new)
    assert valid3(T)
    return ("SAT", T)

def save3(path, T):
    open(path, "w").write("%d\n" % len(T) + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
