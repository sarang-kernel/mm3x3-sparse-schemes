"""Find all (role, P, Q, R) symmetries of a GF(2) scheme (as in equiv.c) and describe them."""
import numpy as np, itertools, sys
def load(p):
    rows=[list(map(int,l.split())) for l in open(p).read().split("\n")[1:] if l.strip()]
    return [tuple(tuple(x%2 for x in r[9*s:9*s+9]) for s in range(3)) for r in rows]
def mat(v): return np.array(v).reshape(3,3)
G=[]; 
for bits in range(512):
    M=np.array([(bits>>i)&1 for i in range(9)]).reshape(3,3)
    if round(np.linalg.det(M))%2: G.append(M)
def inv2(M):
    for N in G:
        if ((M@N)%2==np.eye(3,dtype=int)).all(): return N
Ginv=[inv2(M) for M in G]
def act(S,role,p,q,r):
    out=[]
    for u,v,w in S:
        a=[mat(u),mat(v),mat(w)]
        a=a[role%3:]+a[:role%3]
        if role>=3: a=[a[2].T,a[1].T,a[0].T]
        U=(Ginv[p].T@a[0]@G[q].T)%2; V=(Ginv[q].T@a[1]@G[r].T)%2; W=(Ginv[r].T@a[2]@G[p].T)%2
        out.append((tuple(U.ravel()),tuple(V.ravel()),tuple(W.ravel())))
    return out
if __name__=='__main__':
    S=load(sys.argv[1]); key=sorted(S); I=[i for i,M in enumerate(G) if (M==np.eye(3,dtype=int)).all()][0]
    print("identity index",I)
    # search only diagonal-ish candidates fast: all roles, all p,q,r would be 28M python ops -> restrict using stabilizer of first factors is complex; brute force over p==q==r and general for role 0 via numpy is heavy, so check p=q=r first
    found=[]
    for role in range(6):
        for p in range(168):
            if sorted(act(S,role,p,p,p))==key: found.append((role,p,p,p))
    print("symmetries of form (role,P,P,P):",found)
    for role,p,_,_ in found:
        if (role,p)!=(0,I):
            P=G[p]; print("role",role,"P=\n",P,"\nP^2=I:",((P@P)%2==np.eye(3,dtype=int)).all())
            img=act(S,role,p,p,p); fixed=sum(1 for t in S if t in set([x for x in img if x==t]))
            fixed=sum(1 for a,b in zip(S,img) if a==b)
            # count terms mapped to themselves
            fx=sum(1 for t in S if act([t],role,p,p,p)[0]==t)
            print("terms fixed by the symmetry:",fx,"  paired terms:",23-fx)
    