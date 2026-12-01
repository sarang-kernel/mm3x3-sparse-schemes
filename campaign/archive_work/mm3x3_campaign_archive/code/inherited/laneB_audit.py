import sys, glob, itertools, pickle, numpy as np, t3
from collections import defaultdict
G, C, MIR = pickle.load(open("symgroup.pkl","rb"))
def load(p):
    U,V,W = t3.load_txt(p); return np.stack([U%3,V%3,W%3],1)
def normprod(u,v,w):
    if not (u.any() and v.any() and w.any()): return ()
    if u[np.nonzero(u)[0][0]]==2: u=(2*u)%3; w=(2*w)%3
    if v[np.nonzero(v)[0][0]]==2: v=(2*v)%3; w=(2*w)%3
    return tuple(u)+tuple(v)+tuple(w)
def canon(X): return tuple(sorted(normprod(X[t,0].copy(),X[t,1].copy(),X[t,2].copy()) for t in range(23)))
def act(g,X):
    b,p=g; Y=np.zeros_like(X)
    for s in range(3):
        for e in range(9): Y[:,s,p[s][e]]=X[:,b[s],e]
    return Y
def signs(X,a,b,c):
    Y=X.copy()
    for e in range(9):
        r,cc=divmod(e,3)
        if a[r]*b[cc]<0: Y[:,0,e]=(2*Y[:,0,e])%3
        if b[r]*c[cc]<0: Y[:,1,e]=(2*Y[:,1,e])%3
        cW,rW=divmod(e,3)
        if a[rW]*c[cW]<0: Y[:,2,e]=(2*Y[:,2,e])%3
    return Y
S=list(itertools.product([1,-1],repeat=3))
def orbit(X): return {canon(signs(act(g,X),a,b,c)) for g in G for a in S for b in S for c in S}
def stats(X, refc):
    viol=int(np.count_nonzero(t3.residual_modp(X[:,0],X[:,1],X[:,2],3))); sup=int(np.count_nonzero(X))
    maxf=max(int(np.count_nonzero(X[t,s])) for t in range(23) for s in range(3))
    hits=sum(int(np.count_nonzero(X[t,0]))*int(np.count_nonzero(X[t,1]))*int(np.count_nonzero(X[t,2])) for t in range(23))
    return viol,sup,maxf,hits,len(set(canon(X)) & set(refc))
if __name__ == "__main__":
    ref=load("ours138_mod3.txt"); refc=canon(ref); orb138=orbit(ref)
    classes=defaultdict(list)
    for f in sys.argv[1:]:
        X=load(f); v,s,m,h,sh=stats(X,refc); c=canon(X); classes[c].append(f.split('/')[-1])
        tag="LITERAL-138" if c==refc else ("138-ORBIT" if c in orb138 else "other")
        if tag!="LITERAL-138" or v: print(f"{f.split('/')[-1]:45s} viol {v:3d} supp {s} maxfactor {m} hits {h} shared-with-138 {sh} {tag}")
    print(f"\n{len(sys.argv)-1} files -> {len(classes)} literal classes (slot order + per-product scaling)")
    for c,fs in classes.items(): print(f"  {len(fs):3d} files, e.g. {fs[0]}")
