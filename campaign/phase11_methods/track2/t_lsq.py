
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from newton_real import *
from scipy.optimize import least_squares
rng=np.random.default_rng(11)
out=[]
for k in range(8):
    x0 = rng.choice([-1,1],N)*np.exp(rng.uniform(np.log(0.5),np.log(2),N))
    t0=time.time()
    r=least_squares(Fnum, x0, jac=Jnum, method="trf", x_scale="jac", xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=3000)
    x=r.x; nf=np.linalg.norm(Fnum(x))
    if nf<1e-6:
        x,nf2,it=gauss_newton(x)
    else: nf2=nf
    out.append((float(nf), float(nf2), float(np.min(np.abs(x))), float(np.max(np.abs(x))), r.nfev, round(time.time()-t0,1)))
print(json.dumps(out))
