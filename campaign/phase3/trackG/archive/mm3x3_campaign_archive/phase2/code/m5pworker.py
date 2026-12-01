"""python m5pworker.py P SCHEME "i,j,k,l,m" budget conflict_limit -> one JSON line (span-restricted, mod P); SAT writes hit file"""
import sys, json, time
import gfplns_span as GP
from pysat.solvers import Solver as _Real
LIMIT = int(sys.argv[5])
class _Lim:
    def __init__(self, name, bootstrap_with): self.s = _Real(name=name, bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        self.s.conf_budget(LIMIT); r = self.s.solve_limited()
        if r is None: raise TimeoutError
        return r
    def get_model(self): return self.s.get_model()
GP.Solver = _Lim
p = int(sys.argv[1]); S = GP.loadp(sys.argv[2], p); idx = sorted(int(x) for x in sys.argv[3].split(",")); budget = int(sys.argv[4])
fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
sp = GP.spans_for([(1, f) for f in freed], len(idx), p)
t0 = time.time(); rec = {"p": p, "set": idx, "budget": budget, "restricted_slots": [s for s in range(3) if sp[s] is not None]}
try:
    new = GP.solve(p, fixed, len(idx), budget - GP.sup(fixed), spans=sp)
    rec["status"] = "UNSAT" if new is None else "SAT"
    if new is not None:
        T = list(S)
        for k, i in enumerate(idx): T[i] = new[k]
        rec.update(valid=GP.validp(T, p), support=GP.sup(T))
        fn = f"hit_p{p}_s{GP.sup(T)}_{'-'.join(map(str, idx))}.txt"; rec["file"] = fn
        open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n" for t in T))
except TimeoutError: rec["status"] = "LIMIT"
rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec))
