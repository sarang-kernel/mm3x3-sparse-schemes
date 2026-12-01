"""Method 64: streamliners from the shape law as HARD constraints, global search from nothing.
Full 23-product mod-3 encoding (no start scheme), every factor <= CAP nonzeros, total support <= BUDGET,
scale + lex symmetry breaking, CaDiCaL.  usage: python m64_global.py BUDGET CAP OUTDIR [RANK]
Any model is lifted exactly and written to OUTDIR.  Wall is enforced by the launcher killing the process."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, gf3
from pysat.solvers import Solver

budget, cap, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rank = int(sys.argv[4]) if len(sys.argv) > 4 else 23
os.makedirs(out, exist_ok=True)
t0 = time.time()
F = gf3.build(rank, lambda i, j, k: common.TGT[(i, j, k)], budget=budget, lex=True, shape_cap=cap)
json.dump({"vars": F.n, "clauses": len(F.cl), "build_s": time.time() - t0}, open(os.path.join(out, "model.json"), "w"))
with Solver(name="cadical153", bootstrap_with=F.cl) as s:
    r = s.solve()
    rec = {"result": r, "elapsed": time.time() - t0}
    if r:
        rows3 = gf3.decode(F, s.get_model())
        lifted = common.lift_mod3(rows3)
        rec["lifted"] = lifted is not None
        common.save_txt([[v for v in r_] for r_ in rows3], os.path.join(out, "model_mod3.txt"))
        if lifted:
            common.save_txt(lifted, os.path.join(out, f"HIT_s{common.support(lifted)}.txt")); rec["support"] = common.support(lifted)
    json.dump(rec, open(os.path.join(out, "result.json"), "w"))
