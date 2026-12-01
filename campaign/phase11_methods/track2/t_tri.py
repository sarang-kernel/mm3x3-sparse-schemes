
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from newton_real import *
from fractions import Fraction as F
XR = np.array([float(R[t][c]) for (t, c) in S.coords])
eq_vars=[sorted({a for m in mons for a in m}) for mons,_,_ in S.eqs]
def tri(fixed):
    x=[None]*N
    for a,v in fixed.items(): x[a]=v
    used=[]
    changed=True
    while changed:
        changed=False
        for e,(mons,rhs,_) in enumerate(S.eqs):
            un=[a for a in eq_vars[e] if x[a] is None]
            if len(un)==1:
                a0=un[0]; rest=-rhs; coef=None
                for m in mons:
                    if a0 in m:
                        o=[x[b] for b in m if b!=a0]; coef=o[0]*o[1]
                    else: rest+=x[m[0]]*x[m[1]]*x[m[2]]
                if coef==0: return None,'zero coef'
                x[a0]=-rest/coef; used.append(e); changed=True
    left=sum(1 for v in x if v is None)
    return x,left
pc,rows,rk=choose(XR)
free=[a for a in range(N) if a not in pc]
RV=[R[t][c] for (t,c) in S.coords]
x,left=tri({a:RV[a] for a in free})
print('QR free set from R values: undetermined', left)
rng=random.Random(1)
for trial in range(3):
    fx={a:F(rng.choice([-3,-2,-1,1,2,3]),rng.choice([1,2])) for a in free}
    x,left=tri(fx)
    if left==0:
        s=S.to_scheme(x,F(0)); print('random free values: valid', valid_exact(s), 'zeros', sum(1 for v in x if v==0))
    else: print('undetermined', left)
