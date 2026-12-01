"""One exact mod-3 rebuild of SCHEME (env var) with symmetry breaking: free the given products, ask support <= budget.
  python mworker.py "0,2,5,9" 143 [conflict_limit]   -> one JSON line: SAT | UNSAT | LIMIT"""
import sys, json, time, os
import gf3lns_sb as G
from pysat.solvers import Solver as _RealSolver
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0
class _Limited:
    def __init__(self, name, bootstrap_with): self.s = _RealSolver(name=name, bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self, *a, **k):
        if LIMIT:
            self.s.conf_budget(LIMIT); r = self.s.solve_limited()
            if r is None: raise TimeoutError
            return r
        return self.s.solve()
    def get_model(self): return self.s.get_model()
    def accum_stats(self): return self.s.accum_stats()
G.Solver = _Limited
def main():
    idx = sorted(int(x) for x in sys.argv[1].split(",")); budget = int(sys.argv[2])
    S = G.load3(os.environ["SCHEME"]); assert G.valid3(S)
    fixed = [S[i] for i in range(len(S)) if i not in idx]; t0 = time.time(); rec = {"set": idx, "budget": budget}
    try: new = G.solve(fixed, len(idx), budget - G.sup(fixed))
    except TimeoutError:
        rec.update(status="LIMIT", sec=round(time.time()-t0, 2)); print(json.dumps(rec)); return
    rec["sec"] = round(time.time()-t0, 2)
    if new is None: rec["status"] = "UNSAT"
    else:
        T = list(S)
        for k, i in enumerate(idx): T[i] = new[k]
        ok = G.valid3(T); s = G.sup(T)
        fn = f"hit_s{s}_{'-'.join(map(str, idx))}.txt"
        open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
        rec.update(status="SAT", support=s, valid_mod3=ok, file=fn)
    print(json.dumps(rec))
if __name__ == "__main__": main()
