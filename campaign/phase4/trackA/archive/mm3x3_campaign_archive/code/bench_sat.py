"""SAT backend / parallelism benchmark for the m=4 rebuild instances of C01 (all UNSAT at budget 143).
  python bench_sat.py make  SCHEME            -> writes bench/inst*.cnf (8 fixed random subsets, seeds 11..18)
  python bench_sat.py run   SOLVER [n]        -> solves the first n instances, prints JSON {solver, times, results}
"""
import sys, os, json, time, random
import gf3lns_sb as G
from pysat.formula import CNF
from pysat.solvers import Solver

def make(scheme):
    S = G.load3(scheme); os.makedirs("bench", exist_ok=True)
    cap = {}
    class Cap:
        def __init__(self, name, bootstrap_with): cap["C"] = list(bootstrap_with)
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def solve(self): return False
    G.Solver = Cap
    for q in range(8):
        idx = sorted(random.Random(11 + q).sample(range(23), 4)); fixed = [S[i] for i in range(23) if i not in idx]
        G.solve(fixed, 4, 143 - G.sup(fixed)); CNF(from_clauses=cap["C"]).to_file(f"bench/inst{q}.cnf")
        print(q, idx, len(cap["C"]))

def run(name, n):
    out = {"solver": name, "times": [], "results": []}
    for q in range(n):
        f = CNF(from_file=f"bench/inst{q}.cnf"); t = time.time()
        with Solver(name=name, bootstrap_with=f.clauses) as s: r = s.solve()
        out["times"].append(round(time.time() - t, 2)); out["results"].append(r)
    print(json.dumps(out), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "make": make(sys.argv[2])
    else: run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
