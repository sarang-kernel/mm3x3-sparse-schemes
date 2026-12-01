
import numpy as np, itertools, re, json, os, sys, hashlib, tarfile
BW9=1<<np.arange(9)
def ref_tensor():
    T=np.zeros((9,9,9),dtype=int)
    for x,y,z in itertools.product(range(3),repeat=3): T[3*x+y,3*y+z,3*z+x]=1   # hill convention: u=3row+col of A, v of B, w=3col+row of C
    return T
def to_mats(S):
    S=np.asarray(S,dtype=np.int64); U=S[:,0:9].reshape(-1,3,3); V=S[:,9:18].reshape(-1,3,3); Wv=S[:,18:27]
    W=np.stack([Wv[:,[3*z+x for z in range(3)]] for x in range(3)],1)   # W[t,x,z]=w[3z+x]
    return U,V,W
def from_mats(U,V,W):
    return np.array([np.concatenate([u.ravel(),v.ravel(),np.array([w[x,z] for z in range(3) for x in range(3)])]) for u,v,w in zip(U,V,W)])
def valid_mod(S,p=None):
    U,V,W=to_mats(S); Tt=np.einsum('tab,tcd,tef->abcdef',U,V,W).reshape(9,9,3,3)
    Tt=np.stack([Tt[:,:,x,z] for z in range(3) for x in range(3)],-1)   # index 3z+x
    R=ref_tensor(); return ((Tt-R)%p==0).all() if p else (Tt==R).all()
def GL3F2():
    return [np.array(m).reshape(3,3) for m in itertools.product([0,1],repeat=9) if round(np.linalg.det(np.array(m).reshape(3,3)))%2]
def inv2(M): return np.round(np.linalg.inv(M)*np.linalg.det(M)).astype(int)%2
def codes(F): return (np.asarray(F).reshape(-1,9)*BW9).sum(1)
def tensor_syms(U,V,W):
    T_=lambda M: np.swapaxes(M,-1,-2); out=[]; a=(U,V,W)
    for k in range(3):
        out.append(a); out.append((T_(a[1]),T_(a[0]),T_(a[2]))); a=(a[1],T_(a[2]),T_(a[0]))
    return out
