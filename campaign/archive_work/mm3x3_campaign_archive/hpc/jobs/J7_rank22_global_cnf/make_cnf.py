"""make_cnf.py p budget out.cnf -- DIMACS for the fully unplanted rank-22 instance over F_p (p = 3 or 5) with total support <= budget, via
gfplns_span (one-hot coefficients, loss-free gauge symmetry breaking).  No desktop solver has come close (phase 3 track G could not even close B=80
at p=3); on HPC try kissat with months of wall, or march_cu cube-and-conquer.  Budgets to try: 87 (the proven support floor) up to 137.
Note: by Tomar (2026) there is no rank-22 scheme over F_2 or Z, so a SAT answer here is a genuinely new object over F_p; lift with hensel.py."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import gfplns_span as G
p, budget, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
class Rec:
    def __init__(self, name=None, bootstrap_with=None): self.C = [list(c) for c in bootstrap_with]
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self, **kw):
        nv = max(abs(l) for c in self.C for l in c)
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(self.C)}\n'); [f.write(' '.join(map(str, c)) + ' 0\n') for c in self.C]
        print('wrote', out, nv, len(self.C)); return False
    def get_model(self): return None
    def accum_stats(self): return {}
G.Solver = Rec
G.solve(p, [], 22, budget)   # signature: solve(p, kept_products, m_new, support_budget) -- see gfplns_span.py
