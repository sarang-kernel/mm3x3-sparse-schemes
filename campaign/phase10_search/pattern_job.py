"""pattern_job.py -- one pattern_solver call in its own process (input and output as JSON files), so that the caller can
impose a timeout.  Usage: python pattern_job.py IN.json OUT.json"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pattern_solver as PS  # noqa: E402

d = json.load(open(sys.argv[1]))
extra = [({(t, c): e for t, c, e in dl}, F(val)) for dl, val in d.get("extra", [])]
r = PS.solve_pattern([tuple(p) for p in d["positions"]], extra=extra)
if r.get("schemes"):
    r["schemes"] = [[[str(v) for v in row] for row in x] for x in r["schemes"]]
json.dump(r, open(sys.argv[2], "w"))
