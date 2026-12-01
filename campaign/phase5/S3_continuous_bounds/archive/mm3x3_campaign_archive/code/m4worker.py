"""One exact mod-3 rebuild: free the given products of the 138, keep the other 23-m fixed, ask for total
support <= budget.  Prints one JSON line.  Uses gf3lns' calibrated encoding unchanged.

  python m4worker.py "0,2,5,9" 137 [conflict_limit]

status: SAT (support, file written, independently re-validated) | UNSAT | LIMIT (conflict budget hit)
"""
import sys, json, time
import gf3lns
from pysat.solvers import Solver as _RealSolver

LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0

class _Limited:
    """Drop-in for pysat Solver inside gf3lns.solve, adding a conflict budget."""
    def __init__(self, name, bootstrap_with):
        self.s = _RealSolver(name=name, bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        if LIMIT:
            self.s.conf_budget(LIMIT)
            r = self.s.solve_limited()
            if r is None:
                raise TimeoutError
            return r
        return self.s.solve()
    def get_model(self): return self.s.get_model()
    def accum_stats(self): return self.s.accum_stats()

gf3lns.Solver = _Limited

def main():
    idx = sorted(int(x) for x in sys.argv[1].split(","))
    budget = int(sys.argv[2])
    S = gf3lns.load3("ours138_mod3.txt")
    assert gf3lns.valid3(S) and gf3lns.sup(S) == 138
    fixed = [S[i] for i in range(23) if i not in idx]
    t0 = time.time()
    rec = {"set": idx, "budget": budget}
    try:
        new = gf3lns.solve(fixed, len(idx), budget - gf3lns.sup(fixed))
    except TimeoutError:
        rec.update(status="LIMIT", sec=round(time.time() - t0, 2)); print(json.dumps(rec)); return
    rec["sec"] = round(time.time() - t0, 2)
    if new is None:
        rec["status"] = "UNSAT"
    else:
        T = list(S)
        for k, i in enumerate(idx):
            T[i] = new[k]
        # independent re-check, not trusting the solver
        ok = gf3lns.valid3(T)
        s = gf3lns.sup(T)
        changed = sum(1 for i in idx if T[i] != S[i])
        fn = f"m4_s{s}_{'-'.join(map(str, idx))}.txt"
        open(fn, "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
        rec.update(status="SAT", support=s, valid_mod3=ok, products_changed=changed, file=fn)
    print(json.dumps(rec))

if __name__ == "__main__":
    main()
