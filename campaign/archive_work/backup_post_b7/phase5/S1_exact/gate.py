"""Planted-recovery gate for a method module.  python gate.py METHOD START m TIMEOUT SEED OUTFILE
START = 'gate138' (the 138, budget 138) or a scheme path (budget = its support).  Removes m random products,
asks the method to re-complete within budget, verifies independently, writes a JSON result."""
import sys, os, time, json, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "methods"))
import common, verify
method, start, m, to, seed, outfile = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
S = common.the138() if start == "gate138" else common.load(start)
budget = common.support(S); rng = random.Random(seed)
idx = sorted(rng.sample(range(len(S)), m)); fixed = [S[t] for t in range(len(S)) if t not in idx]
mod = importlib.import_module(method)
t0 = time.time()
try:
    st, rows = mod.solve(fixed, m, budget - common.support(fixed), to, rng)
except Exception as e:
    st, rows = "ERROR:" + repr(e)[:200], None
rec = {"method": method, "start": start, "m": m, "idx": idx, "status": st, "dt": round(time.time() - t0, 1), "budget": budget}
if rows is not None:
    full = (fixed + rows) if st == "SAT" else rows
    p = outfile + ".scheme.txt"; common.save_txt(full, p)
    rep = verify.verify(p); rec["verify"] = {k: rep[k] for k in ("rank", "support", "brent_failures", "random_matrix_failures", "valid")}
    rec["pass"] = rep["valid"] and rep["support"] <= budget
else: rec["pass"] = False
json.dump(rec, open(outfile, "w"))
print(json.dumps(rec))
