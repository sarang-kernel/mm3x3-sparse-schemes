
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpsat_rebuild import *
R=load_R()
out=[]
for fr in [[7, 8, 21],[3, 9, 15],[6, 13, 16],[0,1,2],[4,5,15]]:
    pats, st, fsup, sec = admissible(R, fr, 999, maxsol=1, objective=False, lin=2, tlimit=120, need_vanish=1)
    out.append((fr, st, sec, len(pats[0]) if pats else None))
print(json.dumps(out))
