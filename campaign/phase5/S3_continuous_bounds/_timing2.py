
import time, numpy as np, sys
sys.path.insert(0,'.')
from numcore import *
R=23; rng=np.random.default_rng(3); x=rng.normal(size=27*R)
U,V,W=unpack(x,R); rr=np.einsum('ri,rj,rk->ijk',U,V,W)-T_NP
t=time.time(); H,g=jtj_jtr(U,V,W,rr); print('jtj',time.time()-t)
t=time.time(); s=np.linalg.solve(H+1e-3*np.eye(621), -g); print('solve',time.time()-t)
t=time.time(); xs,rn,it=fast_lm(rng.normal(size=27*R)*0.7,R,max_iter=100); print('fastLM random 100it',rn,it,time.time()-t)
