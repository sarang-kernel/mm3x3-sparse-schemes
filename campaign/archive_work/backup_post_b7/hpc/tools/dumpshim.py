"""dumpshim.py -- run any of the campaign's pysat-based worker scripts in CNF-EXPORT mode.
Usage:  python dumpshim.py OUT.cnf worker.py [worker args...]
It replaces pysat.solvers.Solver with a recorder: the worker builds its instance exactly as it would for solving, the recorder
writes the clauses (and any assumptions passed to solve/solve_limited as unit clauses, in a second file OUT.assumptions.cnf that
also contains the clauses) in DIMACS, then reports 'None' (unknown) so the worker exits without solving.  The exported CNF can be
given to kissat / cadical / march_cu + cube-and-conquer on HPC.  To DECODE a model, run the same worker normally on a node with
pysat (recommended), or use decode_model.py with the worker's spec (variable ids are deterministic for a given spec).
Tested on 22 Oct 2026 (Windows, PySAT 1.8): linworker.py on the Z13 job (21,555 vars / 87,654 clauses), symworker.py on track-A job 10_cyc_p3_f01 (33,579 vars), rebuild_worker.py on Lane A's 139 minus products 0-3 at budget 138 (27,362 vars), rworker900.py on a 138 m=5 queue job (20,007 vars).  NOT tested with the sweep drivers (rebuild4_sweep.py, ccworker.py), which call the solver many times per process."""
import sys, runpy, os
out = sys.argv[1]; script = sys.argv[2]; sys.argv = sys.argv[2:]
import pysat.solvers as PS
class Recorder:
    def __init__(self, name=None, bootstrap_with=None, **kw):
        self.C = [list(c) for c in (bootstrap_with or [])]
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def add_clause(self, c): self.C.append(list(c))
    def append_formula(self, F): self.C += [list(c) for c in F]
    def _dump(self, assumptions):
        nv = max((abs(l) for c in self.C for l in c), default=0)
        nv = max(nv, max((abs(a) for a in assumptions), default=0))
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(self.C)}\n')
            for c in self.C: f.write(' '.join(map(str, c)) + ' 0\n')
        if assumptions:
            with open(out + '.assumptions.cnf', 'w') as f:
                f.write(f'p cnf {nv} {len(self.C)+len(assumptions)}\n')
                for c in self.C: f.write(' '.join(map(str, c)) + ' 0\n')
                for a in assumptions: f.write(f'{a} 0\n')
        sys.stderr.write(f'[dumpshim] wrote {out}: {nv} vars, {len(self.C)} clauses, {len(assumptions)} assumptions\n')
    def solve(self, assumptions=()):
        self._dump(list(assumptions)); return None
    def solve_limited(self, assumptions=(), expect_interrupt=False):
        self._dump(list(assumptions)); return None
    def conf_budget(self, *a): pass
    def prop_budget(self, *a): pass
    def interrupt(self): pass
    def clear_interrupt(self): pass
    def get_model(self): return None
    def get_core(self): return None
    def accum_stats(self): return {}
    def delete(self): pass
    def nof_vars(self): return max((abs(l) for c in self.C for l in c), default=0)
    def nof_clauses(self): return len(self.C)
PS.Solver = Recorder
for _n in dir(PS):
    if _n[:1].isupper() and _n not in ('Solver','Recorder','SolverNames'): setattr(PS, _n, Recorder)
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
runpy.run_path(script, run_name='__main__')
