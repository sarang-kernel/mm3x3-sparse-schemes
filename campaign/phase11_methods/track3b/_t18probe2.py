
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3, common, numpy as np
import t18c, t18_nlsat as N
from patip import pattern_of
H=common.hks(); sup=(H!=0).reshape(len(H),-1).sum(1); order=np.argsort(sup,kind='stable')
nb=N.nonbinomial(H,order,60)
log=common.Log("_probe18")
for i in nb[:3]:
    t0=time.time(); red=t18c.reduce_bool(pattern_of(common.from_int(H[i])))
    print(i, red['status'], red.get('k'), red.get('moduli'), t18c.z3_bool(red, 30000) if red['status']=='systems' else None, round(time.time()-t0,1), flush=True)
L=[json.loads(l) for l in open(os.path.join(c3.SLICE1,'out','T15_scored.jsonl'))]
U=[d for d in L if d.get('event')=='undecided_pattern']
P=[tuple(p) for p in U[0]['positions']]
t0=time.time(); red=t18c.reduce_bool(P); print('T15pat', red['status'], red.get('k'), red.get('moduli'), red.get('multi'), round(time.time()-t0,1), flush=True)
print(t18c.z3_bool(red, 60000), round(time.time()-t0,1))
