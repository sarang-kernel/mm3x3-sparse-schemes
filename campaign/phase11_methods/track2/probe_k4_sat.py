
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2core import *
from rsys import PatternSystem
pats=json.load(open(os.path.join(OUT,"logs","R14_k4_sat_patterns.json")))
out=[]
for P in pats:
    S=PatternSystem([tuple(x) for x in P]); n=S.n
    def Fv(x):
        return np.array([sum(x[a]*x[b]*x[c] for a,b,c in mons)-rhs for mons,rhs,_ in S.eqs])
    def Jv(x):
        J=np.zeros((len(S.eqs),n),dtype=complex)
        for e,(mons,rhs,_) in enumerate(S.eqs):
            for a,b,c in mons:
                J[e,a]+=x[b]*x[c]; J[e,b]+=x[a]*x[c]; J[e,c]+=x[a]*x[b]
        return J
    rng=np.random.default_rng(7); best=[]; t0=time.time()
    for s_ in range(30):
        x=(rng.standard_normal(n)+1j*rng.standard_normal(n))
        lam=1e-3
        for it in range(300):
            f=Fv(x); nf=np.linalg.norm(f)
            if nf<1e-12: break
            J=Jv(x)
            A=J.conj().T@J+lam*np.eye(n); dx=np.linalg.solve(A,J.conj().T@f)
            xn=x-dx
            if np.linalg.norm(Fv(xn))<nf: x=xn; lam=max(lam/3,1e-12)
            else: lam*=4
        best.append((float(np.linalg.norm(Fv(x))), float(np.min(np.abs(x)))))
    best.sort()
    out.append(dict(size=n, eqs=len(S.eqs), best=best[:5], converged=sum(1 for r,m in best if r<1e-9 and m>1e-6), seconds=round(time.time()-t0,1)))
    print(json.dumps(out[-1]), flush=True)
json.dump(out, open(os.path.join(OUT,"logs","R14_k4_sat_numeric.json"),"w"))
