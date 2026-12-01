"""Gauge-fixed continuation of the 1-dimensional zero-preserving deformation family of the 138 (idea 3).
python deform_trace.py DIR(+1/-1) H NSTEPS OUT.jsonl ; logs t, min|c|, argmin var, max|c|, 2nd nontrivial sv, sign flips, coefficient sum of squares."""
import json, sys, time, numpy as np
from fractions import Fraction
from scipy.linalg import null_space, lstsq
def frac(x): return Fraction(x[0],x[1]) if isinstance(x,list) else Fraction(x)
t_=open(sys.argv[5]).read().split(); Xf=np.array([float(v) for v in t_[1:1+27*23]]).reshape(23,27)
mask=(Xf!=0); idx_sup=np.argwhere(mask.flatten()).flatten(); zc=np.array([i for i in range(621) if not mask.flatten()[i]])
TGv=np.zeros(729)
for i in range(9):
    for j in range(9):
        for k in range(9): TGv[81*i+9*j+k]=float((i%3==j//3) and (j%3==k//3) and (k%3==i//3))
def full(x): Xm=np.zeros(621); Xm[idx_sup]=x; return Xm.reshape(23,27)
def F(x): Xm=full(x); return np.einsum('ri,rj,rk->ijk',Xm[:,:9],Xm[:,9:18],Xm[:,18:]).flatten()-TGv
def Jf(x):
    Xm=full(x); J=np.zeros((729,621))
    for r in range(23):
        u,v,w=Xm[r,:9],Xm[r,9:18],Xm[r,18:]
        J[:,27*r:27*r+9]+=np.einsum('jk,ie->ijke',np.outer(v,w),np.eye(9)).reshape(729,9)
        J[:,27*r+9:27*r+18]+=np.einsum('ik,je->ijke',np.outer(u,w),np.eye(9)).reshape(729,9)
        J[:,27*r+18:27*r+27]+=np.einsum('ij,ke->ijke',np.outer(u,v),np.eye(9)).reshape(729,9)
    return J[:,idx_sup]
E9=[np.zeros((3,3)) for _ in range(9)]
for a in range(9): E9[a][a//3,a%3]=1
def triv(x):
    Xm=full(x); vecs=[]
    for r in range(23):
        for sl in (0,1):
            v=np.zeros((23,27)); v[r,9*sl:9*sl+9]=Xm[r,9*sl:9*sl+9]; v[r,18:]=-Xm[r,18:]; vecs.append(v.flatten())
    for who in range(3):
        for a in range(9):
            G=E9[a]; v=np.zeros((23,27))
            for r in range(23):
                U=Xm[r,:9].reshape(3,3); V=Xm[r,9:18].reshape(3,3); W=Xm[r,18:].reshape(3,3).T
                if who==0: dU,dV,dW=G@U,np.zeros((3,3)),-G.T@W
                if who==1: dU,dV,dW=-U@G,G@V,np.zeros((3,3))
                if who==2: dU,dV,dW=np.zeros((3,3)),-V@G,W@G.T
                v[r,:9]=dU.flatten(); v[r,9:18]=dV.flatten(); v[r,18:]=dW.T.flatten()
            vecs.append(v.flatten())
    T=np.array(vecs); Nc=null_space(T[:,zc].T); Tin=(Nc.T@T)[:,idx_sup]
    Ut,St,_=np.linalg.svd(Tin.T,full_matrices=False); return Ut[:,St>1e-9*St.max()]
def newton(xp,Q,maxit=60):
    for it in range(maxit):
        r=F(xp)
        if np.abs(r).max()<1e-12: return xp,np.abs(r).max()
        dx,*_=lstsq(Jf(xp),-r,cond=1e-10); dx=dx-Q@(Q.T@dx); lam=1.0
        while lam>1e-4 and np.abs(F(xp+lam*dx)).max()>np.abs(r).max(): lam*=0.5
        xp=xp+lam*dx
    return xp,np.abs(F(xp)).max()
def tangent(x,Q):
    Nn=null_space(Jf(x)); Np=Nn-Q@(Q.T@Nn); U_,S_,_=np.linalg.svd(Np,full_matrices=False); return U_[:,0],S_

mode=sys.argv[1]; h=float(sys.argv[2]); n=int(sys.argv[3]); out=open(sys.argv[4],"a"); seed=int(sys.argv[6]) if len(sys.argv)>6 else 0
rng=np.random.default_rng(seed)
x=Xf.flatten()[idx_sup]; assert np.abs(F(x)).max()==0.0; Q=triv(x); s0=np.sign(x); t=0.0; t0=time.time()
def tangent_basis(x,Q):
    Nn=null_space(Jf(x)); Np=Nn-Q@(Q.T@Nn); U_,S_,_=np.linalg.svd(Np,full_matrices=False); k=int((S_>1e-6).sum()); return U_[:,:k],S_[:k]
B,S=tangent_basis(x,Q); out.write(json.dumps({"event":"start","tangent_dim":int(B.shape[1]),"sv":S.tolist()})+"\n"); out.flush()
if mode=="random": d=B@rng.normal(size=B.shape[1]); d/=np.linalg.norm(d)
for s in range(n):
    if mode=="descent":
        am=np.abs(x); k=int(np.argmin(am)); g=np.zeros_like(x); g[k]=-np.sign(x[k]); d=B@(B.T@g)
        if np.linalg.norm(d)<1e-9: out.write(json.dumps({"event":"no descent direction","var":int(idx_sup[k])})+"\n"); break
        d/=np.linalg.norm(d); step=min(h,0.5*am[k]/max(abs(d[k]),1e-9))
    else: step=h
    xp,res=newton(x+step*d,Q)
    if res>1e-8:
        h/=2; out.write(json.dumps({"t":t,"event":"halve step","h":h})+"\n"); out.flush()
        if h<1e-5: break
        continue
    Q=triv(xp); Bn,S=tangent_basis(xp,Q)
    if mode=="random":
        dn=Bn@(Bn.T@d); dn/=np.linalg.norm(dn); d=dn
    x=xp; B=Bn; t+=step; am=np.abs(x)
    rec={"t":round(t,4),"min":float(am.min()),"argmin":int(idx_sup[np.argmin(am)]),"max":float(am.max()),"tdim":int(B.shape[1]),"flips":int((np.sign(x)!=s0).sum()),"norm":float(np.linalg.norm(x)),"sec":round(time.time()-t0)}
    out.write(json.dumps(rec)+"\n"); out.flush()
    if s%50==0: np.save(sys.argv[4].replace(".jsonl",f"_t{t:.1f}.npy"),x)
    if am.min()<1e-9 or np.linalg.norm(x)>80: out.write(json.dumps({"event":"stop","why":"zero" if am.min()<1e-9 else "diverged","t":t})+"\n"); np.save(sys.argv[4].replace(".jsonl","_END.npy"),x); break
out.write(json.dumps({"event":"done","t":t})+"\n")
