
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpsat_rebuild import *
R = load_R()
S139 = load_txt(os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
pats, st, fsup, sec = admissible(S139, [1,2,9], 138, maxsol=5)
res = solve_pats(pats)
cR = canon_key(pattern(R))
out=[]
for r in res:
    s = from_hill(r["scheme"])
    j,_ = j_from_traces(s)
    out.append(dict(valid=valid_exact(s), sup=support(s), same=pattern(s)==pattern(R), canonR=(canon_key(pattern(s))==cR), j=str(j),
                    diffrows=[t for t in range(23) if [bool(x) for x in s[t]]!=[bool(x) for x in R[t]]]))
json.dump(dict(res=res, out=out), open(os.path.join(OUT,"logs","ctrl_R08_schemes.json"),"w"))
print(json.dumps(out))
