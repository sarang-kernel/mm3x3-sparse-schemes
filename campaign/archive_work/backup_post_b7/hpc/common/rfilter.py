
import os, sys, json, itertools, time
from fractions import Fraction
from math import lcm
import numpy as np
PR=sys.argv[1]; m=int(sys.argv[2]); names=sys.argv[3].split(',') if len(sys.argv)>3 else None
SCH=json.load(open(os.path.join(PR,'schemes_exact.json')))
def bareiss_det(M):
    M=[row[:] for row in M]; n=len(M); sign=1; prev=1
    for k in range(n-1):
        if M[k][k]==0:
            sw=next((i for i in range(k+1,n) if M[i][k]!=0),None)
            if sw is None: return 0
            M[k],M[sw]=M[sw],M[k]; sign=-sign
        for i in range(k+1,n):
            for j in range(k+1,n): M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//prev
        prev=M[k][k]
    return sign*M[n-1][n-1]
out={}
for name,pr in SCH.items():
    if names and name not in names: continue
    pr=[[Fraction(x) for x in q] for q in pr]; L=1
    for q in pr:
        for x in q: L=lcm(L,x.denominator)
    Z=[[int(x*L) for x in q] for q in pr]
    F=[np.array([z[9*s:9*s+9] for z in Z],dtype=object) for s in range(3)]
    K=[np.array([np.outer(z[9*((s+1)%3):9*((s+1)%3)+9], z[9*((s+2)%3):9*((s+2)%3)+9]).ravel() for z in Z],dtype=object) for s in range(3)]
    GF=[[[int(x) for x in row] for row in (F[s]@F[s].T)] for s in range(3)]; GK=[[[int(x) for x in row] for row in (K[s]@K[s].T)] for s in range(3)]
    t0=time.time(); surv=[]; nref=0
    for S in itertools.combinations(range(23),m):
        ref=False
        for s in range(3):
            if bareiss_det([[GF[s][a][b] for b in S] for a in S])!=0 and bareiss_det([[GK[s][a][b] for b in S] for a in S])!=0: ref=True; break
        if ref: nref+=1
        else: surv.append(S)
    out[name]={'refuted':nref,'survivors':surv,'sec':round(time.time()-t0,1)}
    json.dump(out,open(os.path.join(PR,f'filter_m{m}.json'),'w'))
    print(name,m,nref,len(surv),round(time.time()-t0,1),flush=True)
