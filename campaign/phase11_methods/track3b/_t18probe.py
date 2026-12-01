
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3, common
import numpy as np
import t18_nlsat as N
from patip import exact_solve, pattern_of
H=common.hks(); sup=(H!=0).reshape(len(H),-1).sum(1); order=np.argsort(sup,kind='stable')
nb=N.nonbinomial(H,order,60)
t0=time.time(); tried=0
for i in nb[:60]:
    P=pattern_of(common.from_int(H[i]))
    for p in P:
        Q=[q for q in P if q!=p]
        red=N.reduce_pattern(Q, max_sign_patterns=16)
        if red['status']!='systems': continue
        tried+=1
        st,sch,info=exact_solve(Q, timeout=45)
        print(json.dumps(dict(i=int(i),p=p,st=st,reason=str(info.get('reason',''))[:80],sc=len(red['systems']),t=round(time.time()-t0,1))),flush=True)
        if st=='infeasible' and 'over C' in str(info.get('reason','')):
            print('FOUND', json.dumps(dict(i=int(i), deleted=p, positions=Q)), flush=True); sys.exit(0)
        if time.time()-t0>280: sys.exit(0)
