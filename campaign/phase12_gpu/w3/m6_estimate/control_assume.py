"""Positive control by assignment: the six-product CNF that m6worker builds (original encoder, span restriction, budget B)
must be satisfied by R's own freed products.  R's products are brought into the encoder's normal form (first nonzero
entry of U and of V equal to 1, W rescaled to keep the product; products sorted stably by the position of the first
nonzero U entry), their 54*m coefficient literals are passed to glucose4 as assumptions, and the solver completes the
auxiliary variables.  The model is decoded and the scheme re-validated mod 3.  Variable numbering follows the encoder's
IDPool order: A[t][c] = 1 + 27 t + c, B[t][c] = 1 + 27 m + 27 t + c (asserted below via the decoded model).
This tests that the encoding admits the known solution; it does not test how hard the solver finds it unaided.
Usage: python control_assume.py "i,j,k,l,m,n" BUDGET -> one JSON line
"""
import json, sys, time
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # script folder first (safe-path interpreters)
import gf3lns_span as G
from pysat.solvers import Solver as _Real
from m6common import SCHEME, spans_for

S = G.load3(SCHEME); idx = sorted(int(x) for x in sys.argv[1].split(",")); budget = int(sys.argv[2]); m = len(idx)
fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]


def normal(t):
    u, v, w = list(t[0:9]), list(t[9:18]), list(t[18:27])
    a = next(x for x in u if x); b = next(x for x in v if x)          # 1 or 2; both self-inverse mod 3
    return tuple([(a * x) % 3 for x in u] + [(b * x) % 3 for x in v] + [(a * b * x) % 3 for x in w])


NF = sorted((normal(t) for t in freed), key=lambda t: next(c for c in range(9) if t[c]))
assert sum(sum(NF[k][i] * NF[k][9 + j] * NF[k][18 + l] for k in range(m)) % 3 != sum(
    f[i] * f[9 + j] * f[18 + l] for f in freed) % 3 for i in range(9) for j in range(9) for l in range(9)) == 0
ASSUME = []
for t in range(m):
    for c in range(27):
        a, b = 1 + 27 * t + c, 1 + 27 * m + 27 * t + c
        ASSUME += [a if NF[t][c] == 1 else -a, b if NF[t][c] == 2 else -b]
INFO = {}


class _Assume:
    def __init__(self, name=None, bootstrap_with=None):
        INFO["clauses"] = len(bootstrap_with); self.s = _Real(name="glucose4", bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        t0 = time.time(); r = self.s.solve(assumptions=ASSUME); INFO["solve_s"] = round(time.time() - t0, 3); return r
    def get_model(self): return self.s.get_model()


G.Solver = _Assume
t0 = time.time()
sp = spans_for(freed)
new = G.solve(fixed, m, budget - G.sup(fixed), spans=sp)
rec = dict(control="assignment", freed=idx, budget=budget, restricted_slots=[s for s in range(3) if sp[s] is not None],
           clauses=INFO.get("clauses"), status="SAT" if new is not None else "UNSAT")
if new is not None:
    T = fixed + list(new)
    rec.update(valid=G.valid3(T), support=G.sup(T), model_equals_R_normal_form=sorted(new) == sorted(NF))
rec.update(solve_s=INFO.get("solve_s"), total_s=round(time.time() - t0, 2))
rec["ok"] = bool(rec["status"] == "SAT" and rec.get("valid") and rec.get("support", 999) <= budget
                 and rec.get("model_equals_R_normal_form"))
print(json.dumps(rec))
