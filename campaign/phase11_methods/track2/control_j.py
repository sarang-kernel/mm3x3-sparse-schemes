
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2core import *
t0=time.time()
R=load_R(); print("R valid", valid_exact(R), support(R), len(R))
known, d = known_classes()
ok=0; bad=[]
for name,e in d.items():
    s=from_hill(e["scheme"])
    j,_=j_from_traces(s)
    if j==F(e["j"]): ok+=1
    else: bad.append((name,e["j"],str(j)))
jR,_=j_from_traces(R)
print("control j:", ok, "of", len(d), "bad", bad[:5], "jR", jR, "sec", round(time.time()-t0,1))
