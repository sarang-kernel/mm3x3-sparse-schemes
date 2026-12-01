"""core_decide.py -- exact core decision (rank_deficiency.core_decision) for the candidate subsets of a rank_deficiency
result file whose schemes come from s138_62_classes.json.  Usage: python core_decide.py IN.json OUT.json PART NPARTS"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rank_deficiency as RD  # noqa: E402

d = json.load(open(sys.argv[1]))
part, nparts = int(sys.argv[3]), int(sys.argv[4])
src = json.load(open(os.path.join(HERE, "s138_62_classes.json")))["schemes"]
out = {}
for i, (name, v) in enumerate(sorted(d.items())):
    if i % nparts != part:
        continue
    rows = RD.hill_rows(src[name]["scheme"])
    out[name] = {K: [RD.core_decision(rows, c) for c in rec["exact_pass"]] for K, rec in v.items()}
    json.dump(out, open(sys.argv[2], "w"))
