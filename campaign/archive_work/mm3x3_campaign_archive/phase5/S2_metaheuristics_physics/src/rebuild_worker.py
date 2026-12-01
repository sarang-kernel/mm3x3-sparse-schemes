"""One exact mod-3 rebuild of an arbitrary rank-23 scheme (slice S2): free the given products, keep the rest fixed,
ask for total support <= budget.  Uses the campaign's calibrated gf3lns_span encoder unchanged, glucose4 with a conflict budget.
  python rebuild_worker.py scheme.txt "0,2,5,9" 137 conflict_limit out_prefix
Prints one JSON line: status SAT (file written, re-validated mod 3) | UNSAT | LIMIT."""
import sys, json, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gf3lns_span as G
from pysat.solvers import Solver as _Real

LIMIT = int(sys.argv[4])
class _Limited:
    def __init__(self, name, bootstrap_with): self.s = _Real(name="glucose4", bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        if LIMIT:
            self.s.conf_budget(LIMIT); r = self.s.solve_limited()
            if r is None: raise TimeoutError
            return r
        return self.s.solve()
    def get_model(self): return self.s.get_model()
    def accum_stats(self): return self.s.accum_stats()
G.Solver = _Limited

def main():
    path = sys.argv[1]; idx = sorted(int(x) for x in sys.argv[2].split(",")); budget = int(sys.argv[3]); pref = sys.argv[5]
    S = G.load3(path); assert G.valid3(S)
    fixed = [S[i] for i in range(len(S)) if i not in idx]
    t0 = time.time(); rec = {"scheme": os.path.basename(path), "set": idx, "budget": budget, "m": len(idx), "sup_in": G.sup(S)}
    try:
        new = G.solve(fixed, len(idx), budget - G.sup(fixed))
    except TimeoutError:
        rec.update(status="LIMIT", sec=round(time.time() - t0, 2)); print(json.dumps(rec)); return
    rec["sec"] = round(time.time() - t0, 2)
    if new is None: rec["status"] = "UNSAT"
    else:
        T = list(S)
        for k, i in enumerate(idx): T[i] = new[k]
        ok = G.valid3(T); s = G.sup(T)
        fn = f"{pref}_s{s}_{'-'.join(map(str, idx))}.txt"
        open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
        rec.update(status="SAT", support=s, valid_mod3=ok, file=fn)
    print(json.dumps(rec))

if __name__ == "__main__":
    main()
