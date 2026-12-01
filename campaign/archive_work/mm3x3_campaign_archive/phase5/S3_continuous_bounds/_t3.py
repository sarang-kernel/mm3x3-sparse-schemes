
import sys,time,numpy as np; sys.path.insert(0,'.')
from numcore import *
R=23; rng=np.random.default_rng(7)
for s in range(3):
    x0=rng.normal(size=27*R)*0.7; t=time.time(); x,rn,it=fast_lm(x0,R,max_iter=400); print(s,rn,it,round(time.time()-t,1),flush=True)
