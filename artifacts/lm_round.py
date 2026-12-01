
"""M2: Levenberg-Marquardt on the 729 Brent residuals (rank 23, 621 unknowns) from random starts; converged solutions are
gauge-fixed, rounded to dyadics (denominator <= 8) by continued fractions, and verified exactly.  Scoring: exact rank-23 scheme, support <= 138."""
import sys, os, json, time, numpy as np
from fractions import Fraction
from scipy.optimize import least_squares
out_dir=sys.argv[1]; seed0=int(sys.argv[2]); nrest=int(sys.argv[3]); wall=float(sys.argv[4]); R=23
T=np.zeros((9,9,9))
for i in range(9):
    for j in range(9):
        for k in range(9):
            T[i,j,k]=float((i%3)==(j//3) and (j%3)==(k//3) and (k%3)==(i//3))
def resid(x):
    U=x[:9*R].reshape(R,9); V=x[9*R:18*R].reshape(R,9); W=x[18*R:].reshape(R,9)
    return (np.einsum('ri,rj,rk->ijk',U,V,W)-T).ravel()
def jac(x):
    U=x[:9*R].reshape(R,9); V=x[9*R:18*R].reshape(R,9); W=x[18*R:].reshape(R,9)
    J=np.zeros((729,27*R)); idx=np.arange(729).reshape(9,9,9)
    for r in range(R):
        for a in range(9):
            # d/dU[r,a]: V[r,j]W[r,k] at i=a
            J[idx[a,:,:].ravel(), 9*r+a]=np.outer(V[r],W[r]).ravel()
            J[idx[:,a,:].ravel(), 9*R+9*r+a]=np.outer(U[r],W[r]).ravel()
            J[idx[:,:,a].ravel(), 18*R+9*r+a]=np.outer(U[r],V[r]).ravel()
    return J
def verify_exact(prods):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                s=sum(p[i]*p[9+j]*p[18+k] for p in prods)
                if s!=Fraction(int((i%3)==(j//3) and (j%3)==(k//3) and (k%3)==(i//3))): return False
    return True
def to_dyadic(v,maxden=8):
    best=None
    for den in (1,2,4,8):
        num=round(v*den)
        if abs(num/den-v)<2e-3: best=Fraction(num,den); break
    return best
t0=time.time(); log=open(os.path.join(out_dir,f'lm_{seed0}.jsonl'),'a'); best=None
for s in range(nrest):
    if time.time()-t0>wall: break
    rng=np.random.default_rng(seed0*100000+s); mode=s%3
    x0=rng.normal(size=27*R)*0.7
    if mode>0:  # sparse starts
        mask=rng.random(27*R)<(0.35 if mode==1 else 0.2); x0=np.where(mask,np.sign(x0)*rng.choice([0.5,1,1,2],size=27*R),0.0)
    res=least_squares(resid,x0,jac=jac,method='lm',max_nfev=400,xtol=1e-14,ftol=1e-14)
    rn=np.linalg.norm(res.fun); rec=dict(seed=seed0,restart=s,mode=mode,resid=float(rn),nfev=int(res.nfev))
    if rn<1e-9:
        x=res.x.copy(); U=x[:9*R].reshape(R,9); V=x[9*R:18*R].reshape(R,9); W=x[18*R:].reshape(R,9)
        # gauge: scale u,v so largest |entry| = 1, push scalars into w
        for r in range(R):
            a=U[r][np.argmax(np.abs(U[r]))]; b=V[r][np.argmax(np.abs(V[r]))]; U[r]/=a; V[r]/=b; W[r]*=a*b
        supp_num=int((np.abs(U)>1e-6).sum()+(np.abs(V)>1e-6).sum()+(np.abs(W)>1e-6).sum()); rec['support_numeric']=supp_num
        prods=[]; ok=True
        for r in range(R):
            row=[]
            for v in list(U[r])+list(V[r])+list(W[r]):
                if abs(v)<1e-6: row.append(Fraction(0))
                else:
                    d=to_dyadic(v)
                    if d is None: ok=False; break
                    row.append(d)
            if not ok: break
            prods.append(row)
        rec['dyadic_recognised']=ok
        if ok:
            ex=verify_exact(prods); rec['exact_valid']=ex
            if ex:
                sup=sum(1 for p in prods for v in p if v!=0); rec['support_exact']=sup
                json.dump([[str(v) for v in p] for p in prods],open(os.path.join(out_dir,f'exact_s{seed0}_r{s}_sup{sup}.json'),'w'))
                if best is None or sup<best: best=sup
    log.write(json.dumps(rec)+'\n'); log.flush()
log.write(json.dumps(dict(seed=seed0,done=True,best_exact_support=best,wall=round(time.time()-t0,1)))+'\n'); log.close()
