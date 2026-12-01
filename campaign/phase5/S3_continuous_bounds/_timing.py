
import time, numpy as np, sys, os
sys.path.insert(0,'.')
from numcore import *
s=load_scheme(os.path.join(SCHEMES,'laderman.txt')); U,V,W=to_np(s); R=23
x=pack(U,V,W); J=jac(x,R); r=resid(x,R)
t=time.time(); q=np.linalg.lstsq(J,r,rcond=None); print('lstsq',time.time()-t)
rng=np.random.default_rng(1); x0=x+0.05*rng.normal(size=27*R)
t=time.time(); xs,rn,nfev=lm_solve(x0,R); print('LM',rn,nfev,time.time()-t)
t=time.time(); xs,rn,nfev=lm_solve(rng.normal(size=27*R)*0.7,R,max_nfev=300); print('LM random',rn,nfev,time.time()-t)
