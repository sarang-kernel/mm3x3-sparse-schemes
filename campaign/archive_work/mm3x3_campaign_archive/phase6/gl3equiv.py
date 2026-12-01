"""gl3equiv.py - exact equivalence test of two mod-3 rank-23 schemes under GL3(F3)^3 x S3 (role maps).
Action on factors (u as U[x,y], v as V[y,z], w as Wm[x,z]=w[3z+x]): u' = X^T u Y^-T, v' = Y^T v Z^-T, Wm' = X^-1 Wm Z.
find_equiv(Src,Tgt): guesses the images of three source products (23*22*21 ordered triples x 4 scalar patterns), solves the
resulting LINEAR system for (M,N)=(X^T,Y^T) over F3, checks every u-image, solves Z^T linearly from the v-factors, and
compares canonical product multisets.  v2 (F3 ranks everywhere; sig2/sig3 = pencil-rank invariants). Controls: S->S (identity found), S->gS for random g, S->smirnov_aligned (found under role cyc2).
Usage: python gl3equiv.py A.txt B.txt   (prints the number of solutions per role map)."""
import numpy as np, itertools, sys, time
from collections import Counter
T=np.zeros((9,9,9),int)
for x in range(3):
    for y in range(3):
        for z in range(3): T[3*x+y,3*y+z,3*z+x]=1
def load(f):
    L=open(f).read().split('\n'); n=int(L[0]); P=[]
    for l in L[1:1+n]:
        v=[int(x) for x in l.split()]; assert len(v)==27, len(v)
        P.append((np.array(v[:9])%3,np.array(v[9:18])%3,np.array(v[18:])%3))
    return P

def tensor(P):
    M=np.zeros((9,9,9),int)
    for u,v,w in P: M+=np.einsum('i,j,k->ijk',u,v,w)
    return M%3

def valid(P): return np.array_equal(tensor(P),T)

def inv3(M):
    # inverse mod 3 via adjugate
    M=np.array(M)%3; d=int(round(np.linalg.det(M)))%3
    if d==0: return None
    adj=np.round(np.linalg.inv(M)*np.linalg.det(M)).astype(int)%3
    return (adj*(1 if d==1 else 2))%3

def act(P,X,Y,Z):
    Xi,Yi,Zi=inv3(X),inv3(Y),inv3(Z); out=[]
    for u,v,w in P:
        U=u.reshape(3,3); V=v.reshape(3,3); Wm=w.reshape(3,3).T  # w[3z+x] -> Wm[x,z]
        U2=(X.T@U@Yi.T)%3; V2=(Y.T@V@Zi.T)%3; W2=(Xi@Wm@Z)%3
        out.append((U2.reshape(9),V2.reshape(9),W2.T.reshape(9)))
    return out

def nullspace3(Mat):
    M=np.array(Mat)%3; r,c=M.shape; piv=[]; row=0
    for col in range(c):
        p=None
        for i in range(row,r):
            if M[i,col]: p=i;break
        if p is None: continue
        M[[row,p]]=M[[p,row]]; M[row]=(M[row]*M[row,col])%3  # inverse of 1 is 1, of 2 is 2
        for i in range(r):
            if i!=row and M[i,col]: M[i]=(M[i]-M[i,col]*M[row])%3
        piv.append(col); row+=1
        if row==r: break
    free=[j for j in range(c) if j not in piv]; basis=[]
    for f in free:
        v=np.zeros(c,int); v[f]=1
        for k,pc in enumerate(piv): v[pc]=(-M[k,f])%3
        basis.append(v)
    return basis

def rk3(M):
    # rank over F3 via nullspace3 on 3x3
    return 3-len(nullspace3(np.array(M)%3))

def sig2(P):
    mats_=[[p[0].reshape(3,3)%3,p[1].reshape(3,3)%3,p[2].reshape(3,3)%3] for p in P]
    rk=[[rk3(m) for m in trip] for trip in mats_]
    pairs=Counter()
    for i in range(23):
        for j in range(i+1,23):
            prof=[]
            for k in range(3):
                a,b=mats_[i][k],mats_[j][k]
                prof.append((tuple(sorted((rk[i][k],rk[j][k]))), rk3((a+b)%3), rk3((a-b)%3)))
            # role invariance: sort slots, and the ± pencil is unordered -> sort last two
            prof=tuple(sorted((p[0],tuple(sorted(p[1:]))) for p in prof))
            pairs[prof]+=1
    return tuple(sorted(pairs.items()))

def sig3(P):
    mats_=[[p[k].reshape(3,3)%3 for k in range(3)] for p in P]
    rk=[[rk3(m) for m in trip] for trip in mats_]
    per=[]
    for i in range(23):
        prof=Counter()
        for j in range(23):
            if j==i: continue
            pr=[]
            for k in range(3):
                a,b=mats_[i][k],mats_[j][k]
                pr.append(((rk[i][k],rk[j][k]), tuple(sorted((rk3((a+b)%3),rk3((a-b)%3))))))
            prof[tuple(sorted(pr))]+=1
        per.append(tuple(sorted(prof.items())))
    return tuple(sorted(per))

def canon(P):
    out=[]
    for u,v,w in P:
        u,v,w=u%3,v%3,w%3
        a=u[np.nonzero(u)[0][0]]; b=v[np.nonzero(v)[0][0]]
        if a==2: u=(2*u)%3; w=(2*w)%3
        if b==2: v=(2*v)%3; w=(2*w)%3
        out.append(tuple(u)+tuple(v)+tuple(w))
    return tuple(sorted(out))

def ulist(P): # canonical u's up to scalar
    out=[]
    for u,v,w in P:
        u=u%3; a=u[np.nonzero(u)[0][0]]; out.append(tuple((2*u)%3 if a==2 else u))
    return out

def find_equiv(Src,Tgt,maxsol=5):
    """find (X,Y,Z) in GL3(F3)^3 with canon(act(Src,X,Y,Z))==canon(Tgt); returns list of solutions"""
    tc=canon(Tgt); tu=ulist(Tgt); sols=[]
    # choose 3 source products with full-rank-ish u
    rk=[rk3(u.reshape(3,3)) for u,_,_ in Src]
    idx=sorted(range(23),key=lambda i:-rk[i])[:3]
    U=[Src[i][0].reshape(3,3) for i in idx]
    TU=[t[0].reshape(3,3) for t in Tgt]
    import itertools
    # precompute coefficient blocks: equation rows for product pair: M U - lam U' N = 0  (unknown vector [M(9), N(9)])
    def block(Ui,Uj,lam):
        rows=[]
        for a in range(3):
            for b in range(3):
                r=np.zeros(18,int)
                for c in range(3):
                    r[3*a+c]=(r[3*a+c]+Ui[c,b])%3           # M[a,c]*U[c,b]
                    r[9+3*c+b]=(r[9+3*c+b]-lam*Uj[a,c])%3     # -lam*U'[a,c]*N[c,b]
                rows.append(r)
        return rows
    B={(i,j,l):block(U[i],TU[j],l) for i in range(3) for j in range(23) for l in (1,2)}
    seen=set()
    for js in itertools.permutations(range(23),3):
        for l2 in (1,2):
            for l3 in (1,2):
                rows=B[(0,js[0],1)]+B[(1,js[1],l2)]+B[(2,js[2],l3)]
                ns=nullspace3(np.array(rows))
                if not ns or len(ns)>8: continue
                for coef in itertools.product(range(3),repeat=len(ns)):
                    if not any(coef): continue
                    v=sum(c*b for c,b in zip(coef,ns))%3; M=v[:9].reshape(3,3); N=v[9:].reshape(3,3)
                    if inv3(M) is None or inv3(N) is None: continue
                    key=(tuple(M.reshape(9)),tuple(N.reshape(9)))
                    if key in seen: continue
                    seen.add(key)
                    Ni=inv3(N)
                    # check all u-images
                    imgs=[]
                    okk=True
                    for u,_,_ in Src:
                        Ui2=(M@u.reshape(3,3)@Ni)%3; f=Ui2.reshape(9); a=f[np.nonzero(f)[0][0]]
                        f=tuple((2*f)%3 if a==2 else f)
                        if f not in tu: okk=False;break
                        imgs.append([k for k,t in enumerate(tu) if t==f])
                    if not okk: continue
                    # solve Z^T = K from v: V' K = N V  (unknown K 9), using two source products with unique image
                    cand=[(i,imgs[i][0]) for i in range(23) if len(imgs[i])==1][:3]
                    if len(cand)<2: continue
                    def vblock(Vi,Vj,lam):
                        rows=[]
                        NV=(N@Vi)%3
                        for a in range(3):
                            for b in range(3):
                                r=np.zeros(10,int)
                                for c in range(3): r[3*c+b]=(r[3*c+b]+lam*Vj[a,c])%3
                                r[9]=(-NV[a,b])%3
                                rows.append(r)
                        return rows
                    for lams in itertools.product((1,2),repeat=len(cand)):
                        rows=[]
                        for (i,j),l in zip(cand,lams): rows+=vblock(Src[i][1].reshape(3,3),Tgt[j][1].reshape(3,3),l)
                        # affine system: unknown K (9) with constant column; solve homogeneous in 10 vars, need last coord 1
                        ns2=nullspace3(np.array(rows))
                        for coef in itertools.product(range(3),repeat=len(ns2)):
                            if not any(coef): continue
                            v2=sum(c*b for c,b in zip(coef,ns2))%3
                            if v2[9]==0: continue
                            if v2[9]==2: v2=(2*v2)%3
                            K=v2[:9].reshape(3,3)
                            if inv3(K) is None: continue
                            X=M.T%3; Y=N.T%3; Z=K.T%3
                            if canon(act(Src,X,Y,Z))==tc:
                                sols.append((X,Y,Z))
                                if len(sols)>=maxsol: return sols
    return sols

def mats(p):
    u,v,w=p; return u.reshape(3,3), v.reshape(3,3), w.reshape(3,3).T   # U[x,y], V[y,z], Wm[x,z]

def pack(U,V,Wm): return (U.reshape(9)%3, V.reshape(9)%3, Wm.T.reshape(9)%3)

def cyc(P):   # (U,V,W)->(V,W^T,U^T)
    return [pack(V,Wm.T,U.T) for U,V,Wm in map(mats,P)]

def tr(P):    # (U,V,W)->(W,V^T,U)
    return [pack(Wm,V.T,U) for U,V,Wm in map(mats,P)]

def invariants(P):
    rk=lambda m: rk3(m.reshape(3,3))
    triples=Counter((rk(u),rk(v),rk(w)) for u,v,w in P)
    def norm(x):
        x=x%3; a=x[np.nonzero(x)[0][0]]; return tuple((2*x)%3 if a==2 else x)
    us=Counter(norm(u) for u,_,_ in P); vs=Counter(norm(v) for _,v,_ in P); ws=Counter(norm(w) for _,_,w in P)
    mult=lambda c: tuple(sorted(c.values(),reverse=True))
    return dict(triples=tuple(sorted(triples.items())), u_sharing=mult(us), v_sharing=mult(vs), w_sharing=mult(ws))

def shared(P,Q):
    cp=set(canon(P)); return sum(1 for x in canon(Q) if x in cp)

roles={'id':lambda P:P,'cyc':cyc,'cyc2':lambda P:cyc(cyc(P)),'tr':tr,'tr.cyc':lambda P:tr(cyc(P)),'tr.cyc2':lambda P:tr(cyc(cyc(P)))}

if __name__=='__main__':
    A=load(sys.argv[1]); B=load(sys.argv[2]); assert valid(A) and valid(B)
    print('invariants equal:', invariants(A)==invariants(B))
    for rn,f in roles.items():
        t0=time.time(); print(rn, len(find_equiv(A,f(B),maxsol=1)), round(time.time()-t0,1),'s', flush=True)
