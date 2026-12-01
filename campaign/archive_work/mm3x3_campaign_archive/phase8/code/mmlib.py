# mmlib.py - common loader / verifier / canonical forms for <3,3,3> rank-r schemes (hill convention:
# u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C; T[3x+y,3y+z,3z+x]=1).
import json, re, itertools, os
from fractions import Fraction as F
import numpy as np
TIDX=[(3*x+y,3*y+z,3*z+x) for x in range(3) for y in range(3) for z in range(3)]
def _tok(t):
    t=t.strip()
    return F(t)
def parse_any(path):
    """return list of 'raw' candidate schemes: each a list of products (u,v,w) with Fraction entries"""
    s=open(path,encoding='utf-8',errors='replace').read()
    out=[]
    if path.endswith('.json'):
        try: d=json.loads(s)
        except Exception: return []
        def conv(x):
            if isinstance(x,list): return F(x[0],x[1])
            return F(str(x))
        for keys in (('u','v','w'),('U','V','W')):
            if isinstance(d,dict) and all(k in d for k in keys):
                try:
                    U,V,W=[[ [conv(x) for x in row] for row in d[k]] for k in keys]
                    if len(U)==len(V)==len(W) and all(len(r)==9 for r in U+V+W): out.append(list(zip(U,V,W)))
                except Exception: pass
        if isinstance(d,dict):
            for k in ('scheme','solution'):
                if k in d and isinstance(d[k],dict):
                    tmp=path+'.__tmp__.json'
        return out
    rows=[]
    for line in s.splitlines():
        toks=line.split()
        if len(toks)==27:
            try: rows.append([_tok(t) for t in toks])
            except Exception: rows=None; break
    if rows and 18<=len(rows)<=27: out.append([(r[0:9],r[9:18],r[18:27]) for r in rows])
    return out
def tensor_Q(P):
    T={}
    for u,v,w in P:
        nu=[(i,a) for i,a in enumerate(u) if a]; nv=[(j,b) for j,b in enumerate(v) if b]; nw=[(k,c) for k,c in enumerate(w) if c]
        for i,a in nu:
            for j,b in nv:
                ab=a*b
                for k,c in nw: T[(i,j,k)]=T.get((i,j,k),0)+ab*c
    return T
def valid_Q(P):
    T=tensor_Q(P); want=set(TIDX)
    for key,val in T.items():
        if val!=(1 if key in want else 0): return False
    return all(T.get(k,0)==1 for k in want)
def valid_mod(P,p):
    A=np.zeros((9,9,9),dtype=np.int64)
    for u,v,w in P:
        uu=np.array([int(x)%p for x in u],dtype=np.int64); vv=np.array([int(x)%p for x in v],dtype=np.int64); ww=np.array([int(x)%p for x in w],dtype=np.int64)
        A=(A+np.einsum('i,j,k->ijk',uu,vv,ww))%p
    R=np.zeros((9,9,9),dtype=np.int64)
    for i,j,k in TIDX: R[i,j,k]=1
    return bool(((A-R)%p==0).all())
def classify_file(path):
    """returns list of dicts {ring:'Q'|'p', p, den_scale, P}"""
    res=[]
    for P in parse_any(path):
        P=[(list(u),list(v),list(w)) for u,v,w in P]
        integral=all(x.denominator==1 for t in P for f in t for x in f)
        if valid_Q(P): res.append(dict(ring='Q',p=None,scale=1,P=P)); continue
        done=False
        if integral:
            for den in (8,24,16,4,2,32,64):
                Q=[([x/den for x in u],[x/den for x in v],[x/den for x in w]) for u,v,w in P]
                if valid_Q(Q): res.append(dict(ring='Q',p=None,scale=den,P=Q)); done=True; break
            if done: continue
            for p in (3,5,7,11,13,17,19,23):
                if valid_mod(P,p): res.append(dict(ring='p',p=p,scale=1,P=P)); break
    return res
def support(P): return sum(1 for t in P for f in t for x in f if x!=0)
def rank(P): return sum(1 for t in P if any(x!=0 for x in t[0]) and any(x!=0 for x in t[1]) and any(x!=0 for x in t[2]))
def norm_Q(P):
    out=[]
    for u,v,w in P:
        a=next(x for x in u if x); b=next(x for x in v if x)
        out.append((tuple(x/a for x in u),tuple(x/b for x in v),tuple(x*a*b for x in w)))
    return tuple(sorted(out))
def norm_p(P,p):
    out=[]
    for u,v,w in P:
        u=[int(x)%p for x in u]; v=[int(x)%p for x in v]; w=[int(x)%p for x in w]
        a=next(x for x in u if x); b=next(x for x in v if x); ai=pow(a,p-2,p); bi=pow(b,p-2,p)
        out.append((tuple(x*ai%p for x in u),tuple(x*bi%p for x in v),tuple(x*a*b%p for x in w)))
    return tuple(sorted(out))
def to_mod(P,p):
    """reduce an exact scheme mod p (None if a denominator is divisible by p)"""
    out=[]
    for u,v,w in P:
        f=[]
        for vec in (u,v,w):
            r=[]
            for x in vec:
                if x.denominator%p==0: return None
                r.append(int(x.numerator*pow(x.denominator,p-2,p))%p)
            f.append(r)
        out.append(tuple(f))
    return out
def write27(path,P,header=None):
    with open(path,'w') as f:
        f.write(f"{len(P)}\n")
        for u,v,w in P: f.write(' '.join(str(x) for x in list(u)+list(v)+list(w))+'\n')
