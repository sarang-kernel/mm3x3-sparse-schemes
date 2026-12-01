
import sys, os, time, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3, common
import t16_cube_conquer as C
from pysat.solvers import Solver
K=int(sys.argv[1]); budget=int(sys.argv[2]); seed=int(sys.argv[3]); nm=sys.argv[4]
S=common.starts()[nm]
fr=sorted(random.Random(seed).sample(range(23),K))
t0=time.time()
cl,n,s,fixed,fsup=C.encode(S,fr,budget)
sv=Solver(name="cadical195",bootstrap_with=cl)
r=sv.solve()
print(json.dumps(dict(K=K,budget=budget,freed=fr,sat=r,t=round(time.time()-t0,1),fsup=fsup,ncl=len(cl))),flush=True)
