"""Sweep worker: python m5worker.py SCHEME "i,j,k,l,m" budget mode(base|span) conflict_limit -> one JSON line; SAT writes hit file"""
import sys, json, time
import gf3lns_span as G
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
G.Solver = _Lim
def rank_basis(rows):
    M = [list(r) for r in rows]; out = []; r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c] % 3), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]; inv = M[r][c] % 3          # 1 or 2, self-inverse mod 3
        M[r] = [(x * inv) % 3 for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % 3: f = M[i][c]; M[i] = [(a - f * b) % 3 for a, b in zip(M[i], M[r])]
        r += 1
    return [M[i] for i in range(r)]
def spans_for(freed):
    m = len(freed); sp = []
    for s in range(3):
        a, b = (s + 1) % 3, (s + 2) % 3
        # flattening of R = sum of freed products along slot s: column space spanned by the slot-s rows weighted by (other1 (x) other2)
        # colspace(R_s) = image of the 9 x 81 matrix sum_t x_t (y_t (x) z_t)^T ; compute via its transpose rows
        cols = []
        for p in range(9):
            for q in range(9):
                cols.append([sum(f[9 * s + e] * f[9 * a + p] * f[9 * b + q] for f in freed) % 3 for e in range(9)])
        basis = rank_basis(cols)
        sp.append(basis if len(basis) == m else None)
    return sp
S = G.load3(sys.argv[1]); idx = sorted(int(x) for x in sys.argv[2].split(",")); budget = int(sys.argv[3]); mode = sys.argv[4]
fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
sp = spans_for(freed) if mode == "span" else None
t0 = time.time(); rec = {"set": idx, "budget": budget, "mode": mode, "restricted_slots": [s for s in range(3) if sp and sp[s] is not None]}
try:
    new = G.solve(fixed, len(idx), budget - G.sup(fixed), spans=sp)
    rec["status"] = "UNSAT" if new is None else "SAT"
    if new is not None:
        T = list(S)
        for k, i in enumerate(idx): T[i] = new[k]
        rec.update(valid=G.valid3(T), support=G.sup(T))
        fn = f"hit_s{G.sup(T)}_{'-'.join(map(str, idx))}.txt"; rec["file"] = fn
        open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
except TimeoutError: rec["status"] = "LIMIT"
rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec))
