"""Route step worker.  python route_worker.py CUR TARGET "freed idx (in CUR)" planted_idx (in TARGET) budget conflict_limit
Fix CUR minus freed, plant TARGET[planted], rebuild len(freed)-1 products so the scheme is valid mod 3 with support <= budget.
Prints one JSON line; on SAT writes the new scheme to the file named in the record."""
import sys, json, time, os
import gf3lns_span as G
from pysat.solvers import Solver as _Real
LIMIT = int(sys.argv[6])
class _Lim:
    def __init__(self, name, bootstrap_with): self.s = _Real(name=name, bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        self.s.conf_budget(LIMIT); r = self.s.solve_limited()
        if r is None: raise TimeoutError
        return r
    def get_model(self): return self.s.get_model()
G.Solver = _Lim
def rank_basis(rows):
    M = [list(r) for r in rows]; out = []; r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c] % 3), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]; inv = M[r][c] % 3
        M[r] = [(x * inv) % 3 for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % 3: f = M[i][c]; M[i] = [(a - f * b) % 3 for a, b in zip(M[i], M[r])]
        r += 1
    return [M[i] for i in range(r)]
def spans_for(terms, m):
    """terms: list of (coef, 27-vector); residual = sum coef * u(x)v(x)w.  Slot-s flattening column space; basis if rank == m."""
    sp = []
    for s in range(3):
        a, b = (s + 1) % 3, (s + 2) % 3
        cols = []
        for p in range(9):
            for q in range(9):
                cols.append([sum(cf * f[9 * s + e] * f[9 * a + p] * f[9 * b + q] for cf, f in terms) % 3 for e in range(9)])
        basis = rank_basis(cols); sp.append(basis if len(basis) == m else None)
    return sp
cur = G.load3(sys.argv[1]); tgt = G.load3(sys.argv[2]); freed = sorted(int(x) for x in sys.argv[3].split(",")); pl = int(sys.argv[4]); budget = int(sys.argv[5])
fixed = [cur[i] for i in range(23) if i not in freed] + [tgt[pl]]; m = len(freed) - 1
terms = [(1, cur[i]) for i in freed] + [(2, tgt[pl])]
sp = spans_for(terms, m)
t0 = time.time(); rec = {"freed": freed, "planted": pl, "budget": budget, "m": m, "restricted_slots": [s for s in range(3) if sp[s] is not None]}
try:
    new = G.solve(fixed, m, budget - G.sup(fixed), spans=sp)
    if new is None: rec["status"] = "UNSAT"
    else:
        T = fixed + list(new); rec.update(status="SAT", valid=G.valid3(T), support=G.sup(T))
        fn = f"steps/step_{os.getpid()}_{int(time.time()*1000)%10**8}.txt"; os.makedirs("steps", exist_ok=True)
        open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T)); rec["file"] = fn
except TimeoutError: rec["status"] = "LIMIT"
rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec))
