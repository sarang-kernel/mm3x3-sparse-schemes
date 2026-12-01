
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2core import *
sys.path.insert(0, P10)
import pattern_solver as PS
pats=json.load(open(os.path.join(OUT,"logs","R14_k4_sat_patterns.json")))
out=[]
for P in pats:
    P=[tuple(x) for x in P]
    t0=time.time()
    r=PS.solve_pattern(P)
    item=dict(size=len(P), status=r["status"], reason=r.get("reason",""), rank=r.get("rank"), multi=r.get("multi"), moduli=r.get("moduli"), seconds=round(time.time()-t0,1))
    if r["status"]=="solved":
        x=r["schemes"][0]; item.update(valid=valid_exact(x), support=support(x), scheme=to_hill(x))
    out.append(item); print(json.dumps({k:v for k,v in item.items() if k!="scheme"}), flush=True)
json.dump(out, open(os.path.join(OUT,"logs","R14_k4_sat_solved.json"),"w"))
