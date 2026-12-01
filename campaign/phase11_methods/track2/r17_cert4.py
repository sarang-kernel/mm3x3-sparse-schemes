
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r17_decide as R17
from t2core import OUT
d=json.load(open(os.path.join(OUT,"logs","R14_k4_sat_pattern4.json")))
P=[tuple(x) for x in d["positions"]]
c=R17.certificate(P)
json.dump(dict(freed=d["freed"], positions=d["positions"], **c), open(os.path.join(OUT,"logs","R17_4_certificate.json"),"w"))
print(c["status"], c["certificate_cells"], c["multi_cells"], c["D_values"])
