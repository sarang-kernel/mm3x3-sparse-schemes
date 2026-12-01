"""r14_continue.py -- continuation of the registered R14 run (k=4, budget 137) over representatives LO..HI, with every SAT
representative decided at once by the R17 certificate and moduli-Groebner test.  Appends to logs/R14_k4b137.jsonl."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sat_rebuild import *  # noqa
import r17_decide as R17  # noqa
outp, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = load_R()
reps = orbit_reps(4, automorphisms(R))
done = {tuple(json.loads(l)["freed"]) for l in open(outp) if '"freed"' in l}
for fr in reps[lo:hi]:
    if tuple(fr) in done:
        continue
    r = decide(R, list(fr), 137)
    r["freed"] = list(fr)
    if r["sat"] == "SAT":
        P = [tuple(x) for x in r["pattern"]]
        c = R17.certificate(P)
        r["r17_certificate"] = dict(status=c["status"], certificate_cells=c["certificate_cells"], D_values=c["D_values"], multi_cells=c["multi_cells"])
        if c["status"] != "infeasible_char0":
            q = R17.qbar(P, "grow", 600)
            r["r17_qbar"] = {k: q.get(k) for k in ("status", "reason", "moduli", "equations", "binomial_lattice_saturated", "f2_signs", "seconds")}
        r["products_present"] = len({t for t, _ in P})
    r["continuation"] = True
    with open(outp, "a") as f:
        f.write(json.dumps(r) + "\n")
