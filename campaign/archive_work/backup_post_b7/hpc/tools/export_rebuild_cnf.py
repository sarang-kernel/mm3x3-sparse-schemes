"""export_rebuild_cnf.py scheme.txt "i,j,k,l" budget out.cnf  -- DIMACS for one exact mod-3 rebuild instance (free the listed products of a
rank-23 scheme, keep the rest, total support <= budget) using the campaign's gf3lns_span encoder; for kissat/cadical/cube-and-conquer.
SAT models should be decoded by running common/rebuild_worker.py on the same instance with pysat (seconds) rather than by hand."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import gf3lns_span as G
out = sys.argv[4]
class Rec:
    def __init__(self, name=None, bootstrap_with=None): self.C = [list(c) for c in bootstrap_with]
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self, **kw):
        nv = max(abs(l) for c in self.C for l in c)
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(self.C)}\n'); [f.write(' '.join(map(str, c)) + ' 0\n') for c in self.C]
        print('wrote', out, nv, 'vars', len(self.C), 'clauses'); return False
    def get_model(self): return None
    def accum_stats(self): return {}
G.Solver = Rec
S = G.load3(sys.argv[1]); idx = sorted(int(x) for x in sys.argv[2].split(',')); budget = int(sys.argv[3])
fixed = [S[i] for i in range(len(S)) if i not in idx]
G.solve(fixed, len(idx), budget - G.sup(fixed))
