"""One rebuild instance of the 138 mod 3, exactly as original/m5_138/m5worker.py in mode "span", for any number of freed
products (here six): free the products idx, restrict every slot whose residual flattening has rank len(idx) to its
column space (spans_for, verbatim), and call the original encoder gf3lns_span.solve with total budget B.
Differences from m5worker: the solver is glucose4 (gf3lns_span hard-codes cadical153; the substitute class ignores the
requested name), there is no conflict limit (the driver kills the process at the wall limit), and the record carries the
encode / load / solve split and the process CPU time.
Usage: python m6worker.py "i,j,k,l,m,n" BUDGET [SOLVER]  -> one JSON line; a SAT answer writes hits/hit_s<support>_<idx>.txt
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # script folder first (safe-path interpreters)
T0 = time.time()
import gf3lns_span as G
from pysat.solvers import Solver as _Real
from m6common import SCHEME, spans_for

SOLVER = sys.argv[3] if len(sys.argv) > 3 else "glucose4"
TIMES = {}


class _Timed:
    def __init__(self, name=None, bootstrap_with=None):
        TIMES["encoded"] = time.time(); TIMES["requested_name"] = name
        TIMES["clauses"] = len(bootstrap_with)
        TIMES["vars"] = max(abs(l) for c in bootstrap_with for l in c)
        self.s = _Real(name=SOLVER, bootstrap_with=bootstrap_with)
        TIMES["loaded"] = time.time()
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        r = self.s.solve(); TIMES["solved"] = time.time(); TIMES["result"] = r
        try:
            st = self.s.accum_stats() or {}
        except Exception:
            st = {}
        TIMES["conflicts"] = st.get("conflicts"); TIMES["decisions"] = st.get("decisions")
        return r
    def get_model(self): return self.s.get_model()


G.Solver = _Timed
S = G.load3(SCHEME); idx = sorted(int(x) for x in sys.argv[1].split(",")); budget = int(sys.argv[2])
assert len(S) == 23 and G.valid3(S) and G.sup(S) == 138
fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
t_start = time.time()
sp = spans_for(freed)
rec = {"set": idx, "budget": budget, "mode": "span", "solver": SOLVER,
       "restricted_slots": [s for s in range(3) if sp[s] is not None], "freed_support": G.sup(freed)}
new = G.solve(fixed, len(idx), budget - G.sup(fixed), spans=sp)
rec["status"] = "SAT" if new is not None else ("UNSAT" if TIMES.get("result") is False else "ERROR")   # UNSAT only on a False answer
if new is not None:
    T = list(S)
    for k, i in enumerate(idx): T[i] = new[k]
    rec.update(valid=G.valid3(T), support=G.sup(T))
    os.makedirs("hits", exist_ok=True)
    fn = os.path.join("hits", f"hit_s{G.sup(T)}_b{budget}_{'-'.join(map(str, idx))}.txt"); rec["file"] = fn
    open(fn, "w").write(f"{len(T)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
rec.update(clauses=TIMES.get("clauses"), vars=TIMES.get("vars"), conflicts=TIMES.get("conflicts"),
           decisions=TIMES.get("decisions"), requested_name=TIMES.get("requested_name"),
           startup_s=round(t_start - T0, 2), encode_s=round(TIMES["encoded"] - t_start, 2),
           load_s=round(TIMES["loaded"] - TIMES["encoded"], 2), solve_s=round(TIMES["solved"] - TIMES["loaded"], 2),
           sec=round(time.time() - t_start, 2), cpu_s=round(time.process_time(), 2))
print(json.dumps(rec), flush=True)
