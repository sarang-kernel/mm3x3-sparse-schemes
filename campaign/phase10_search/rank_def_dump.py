"""rank_def_dump.py -- rank_deficiency.test_scheme over the schemes of dump files.  Usage: python rank_def_dump.py OUT.json KMAX DUMP DEN [DUMP DEN ...]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rank_deficiency as RD  # noqa: E402
import screen_states as SS  # noqa: E402

outp, kmax = sys.argv[1], int(sys.argv[2])
res = {}
args = sys.argv[3:]
for i in range(0, len(args), 2):
    dump, den = args[i], int(args[i + 1])
    name = os.path.basename(os.path.dirname(dump))
    for j, s in enumerate(SS.read_dump(dump, den)):
        res[f"{name}:{j}"] = RD.test_scheme(s, kmax)
    json.dump(res, open(outp, "w"))
print(json.dumps({K: sum(len(r[K]["exact_pass"]) for r in res.values()) for K in range(2, kmax + 1)}))
