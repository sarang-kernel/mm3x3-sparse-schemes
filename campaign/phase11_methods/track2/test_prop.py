
import sys, os, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2core import *
from rsys import *
R=load_R(); S=PatternSystem(pattern(R))
for p in [11, 13, 101]:
    rng=random.Random(1); t0=time.time(); res=[]
    for trial in range(5):
        r=dfs_solve(S, p, rng)
        if r:
            x,dec,used,nodes=r
            ok = all(v % p == 0 for v in S.residual(x))
            res.append((len(dec), nodes, ok))
        else: res.append(None)
    print(p, res, round(time.time()-t0,2))
