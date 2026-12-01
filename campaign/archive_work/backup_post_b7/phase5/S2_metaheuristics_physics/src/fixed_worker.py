"""SAT-complete a partial scheme mod 3: given fixed products (JSON list of 27-tuples), find m more with total support <= budget.
  python fixed_worker.py '<json fixed>' m budget [conflict_limit]
Prints one JSON line: {status: SAT|UNSAT|LIMIT, support, scheme (re-validated mod 3)}"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gf3lns_span as G
from pysat.solvers import Solver as _Real
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 300000
class _Limited:
    def __init__(self, name, bootstrap_with): self.s = _Real(name="glucose4", bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        self.s.conf_budget(LIMIT); r = self.s.solve_limited()
        if r is None: raise TimeoutError
        return r
    def get_model(self): return self.s.get_model()
    def accum_stats(self): return self.s.accum_stats()
G.Solver = _Limited
fixed = [tuple(p) for p in json.loads(sys.argv[1])]; m = int(sys.argv[2]); budget = int(sys.argv[3])
t0 = time.time()
try:
    new = G.solve(fixed, m, budget - G.sup(fixed))
except TimeoutError:
    print(json.dumps({"status": "LIMIT", "sec": round(time.time() - t0, 2)})); sys.exit()
if new is None: print(json.dumps({"status": "UNSAT", "sec": round(time.time() - t0, 2)}))
else:
    T = list(fixed) + [tuple(p) for p in new]
    print(json.dumps({"status": "SAT", "sec": round(time.time() - t0, 2), "support": G.sup(T), "valid_mod3": G.valid3(T), "scheme": [list(t) for t in T]}))
