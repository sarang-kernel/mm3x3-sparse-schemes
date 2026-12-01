# Duplicate check of the 17,376 HKS schemes: (1) mod-2 orbit hash under index permutations (S3^3) x the six tensor
# symmetries (1,296 maps); (2) exact test over Z, with sign changes of products, for every mod-2 collision group.
# Usage: python hks_duplicates.py hks_all.npy hks_ids.json out.json
import sys, os, time; sys.path.insert(0,os.path.dirname(__file__)); from mm_common import *
A=np.load(sys.argv[1]).astype(np.int64); ids=json.load(open(sys.argv[2])); N=len(A)
U,V,W=to_mats(A.reshape(-1,27)); U=U.reshape(N,23,3,3); V=V.reshape(N,23,3,3); W=W.reshape(N,23,3,3)
perms=list(itertools.permutations(range(3))); bw=BW9.reshape(3,3); mult=np.int64(1000003)
best=np.full(N,np.iinfo(np.int64).max,dtype=np.int64); t0=time.time()
for Us,Vs,Ws in tensor_syms(U,V,W):
    U2,V2,W2=Us&1,Vs&1,Ws&1
    for P in perms:
        for Q in perms:
            Uc=(U2[:,:,P][:,:,:,Q]*bw).sum((-1,-2))
            for R in perms:
                Vc=(V2[:,:,Q][:,:,:,R]*bw).sum((-1,-2)); Wc=(W2[:,:,P][:,:,:,R]*bw).sum((-1,-2))
                code=np.sort((Uc<<18)|(Vc<<9)|Wc,axis=1); h=np.zeros(N,dtype=np.int64)
                for t in range(23): h=h*mult+code[:,t]
                best=np.minimum(best,h)
vals,inv,cnt=np.unique(best,return_inverse=True,return_counts=True)
groups=[np.where(inv==k)[0].tolist() for k in np.where(cnt>1)[0]]
def norm_set(Uc,Vc,Wc):
    out=[]
    for u,v,w in zip(Uc,Vc,Wc):
        u,v,w=u.ravel(),v.ravel(),w.ravel(); su=np.sign(u[np.nonzero(u)[0][0]]); sv=np.sign(v[np.nonzero(v)[0][0]])
        out.append(tuple((u*su).tolist()+(v*sv).tolist()+(w*su*sv).tolist()))
    return tuple(sorted(out))
signs=[np.diag(s) for s in itertools.product([1,-1],repeat=3)]
def exact_equiv(i,j):
    target=norm_set(U[j],V[j],W[j])
    for Us,Vs,Ws in tensor_syms(U[i],V[i],W[i]):
        for P,Q,R in itertools.product(perms,repeat=3):
            for Dx,Dy,Dz in itertools.product(signs,repeat=3):
                X=Dx@np.eye(3,dtype=int)[list(P)]; Y=Dy@np.eye(3,dtype=int)[list(Q)]; Z=Dz@np.eye(3,dtype=int)[list(R)]
                if norm_set(X@Us@Y.T,Y@Vs@Z.T,X@Ws@Z.T)==target: return True
    return False
pairs=[]
for g in groups:
    for a,b in itertools.combinations(g,2): pairs.append(dict(a=ids[a],b=ids[b],exact_equivalent_signed_permutation=exact_equiv(a,b)))
out=dict(n=N,mod2_perm_classes=len(vals),mod2_collision_groups=[[ids[i] for i in g] for g in groups],pairs=pairs,
         exact_classes=N-sum(1 for p in pairs if p['exact_equivalent_signed_permutation']),seconds=round(time.time()-t0))
json.dump(out,open(sys.argv[3],'w'),indent=1); print(json.dumps(out,indent=1))
