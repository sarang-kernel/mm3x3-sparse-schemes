
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from newton_real import *
from scipy.optimize import least_squares
rng=np.random.default_rng(12)
sg=np.array([1.0 if R[t][c]>0 else -1.0 for (t,c) in S.coords])
def Fy(y): return Fnum(sg*np.exp(y))
def Jy(y):
    x=sg*np.exp(y); return Jnum(x)*x[None,:]
out=[]
for k in range(8):
    y0 = rng.normal(0,0.7,N)
    t0=time.time()
    r=least_squares(Fy, y0, jac=Jy, method="trf", xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=500)
    x=sg*np.exp(r.x); nf=np.linalg.norm(Fnum(x))
    x2,nf2,it=gauss_newton(x) if nf<1e-4 else (x,nf,0)
    out.append((float(nf), float(nf2), float(np.min(np.abs(x2))), float(np.max(np.abs(x2))), r.nfev, round(time.time()-t0,1)))
print(json.dumps(out))
