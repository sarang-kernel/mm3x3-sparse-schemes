# Smirnov's border-rank-20 algorithm for <3,3,3> (Benson & Ballard, fast-matmul, codegen/algorithms/smirnov333-20-182-approx):
# (1) verify sum of the 20 epsilon-products = T + sum_{k>=1} eps^k E_k exactly (Laurent polynomials over Z);
# (2) for eps = 2^-k test whether the residual R_J = sum_{r in J} P_r(eps) - E(eps) can have rank <= 2+|J| for |J| <= 6
#     (then rank T <= 22): flattening ranks mod p are lower bounds on rank over Q (eps = 2^-k is a unit mod odd p);
# (3) scan every eps in F_q^* (q = 10007) for the flattening rank of E(eps).
# Usage: python smirnov_eps_test.py <approx file> out.json
import sys, os, time, re, json, itertools
import numpy as np
def parse_term(s):
    m=re.fullmatch(r'([+-]?)(\d*)(x(\d*)(i?))?',s.strip()); assert m and s.strip(), s
    sg=-1 if m.group(1)=='-' else 1; c=int(m.group(2)) if m.group(2) else 1
    if m.group(3) is None: return {0:sg*c}
    e=int(m.group(4)) if m.group(4) else 1
    return {(-e if m.group(5) else e):sg*c}
def parse_entry(tok):
    parts=tok[1:-1].split('+') if tok.startswith('(') else [tok]; d={}
    for p_ in parts:
        for e,c in parse_term(p_).items(): d[e]=d.get(e,0)+c
    return {e:c for e,c in d.items() if c}
def load_bb(fn):
    blocks=[[]]
    for l in open(fn).read().splitlines():
        if l.strip()=='#': blocks.append([]); continue
        if not l.strip() or l.startswith('#'): continue
        blocks[-1].append([parse_entry(t) for t in re.findall(r'\([^)]*\)|\S+',l)])
    blocks=[b for b in blocks if b]; assert len(blocks)==3 and all(len(b)==9 for b in blocks); return blocks
def lp_mul(a,b):
    d={}
    for e1,c1 in a.items():
        for e2,c2 in b.items(): d[e1+e2]=d.get(e1+e2,0)+c1*c2
    return {e:c for e,c in d.items() if c}
def bb_tensor(bl):
    Ub,Vb,Wb=bl; Tt={}
    for t in range(len(Ub[0])):
        for i in range(9):
            if not Ub[i][t]: continue
            for j in range(9):
                if not Vb[j][t]: continue
                uv=lp_mul(Ub[i][t],Vb[j][t])
                for k in range(9):
                    for e,c in lp_mul(uv,Wb[k][t]).items(): Tt[(i,j,k,e)]=Tt.get((i,j,k,e),0)+c
    return {k:v for k,v in Tt.items() if v}
ref={(3*a+b,3*b+c,3*a+c,0):1 for a,b,c in itertools.product(range(3),repeat=3)}   # Benson-Ballard: A,B,C row-major
def rank_mod(M,p):
    M=M.copy()%p; r=0; rows,cols=M.shape
    for c in range(cols):
        piv=np.nonzero(M[r:,c])[0]
        if len(piv)==0: continue
        pr=r+piv[0]; M[[r,pr]]=M[[pr,r]]; M[r]=(M[r]*pow(int(M[r,c]),p-2,p))%p
        for q in np.nonzero(M[:,c])[0]:
            if q!=r: M[q]=(M[q]-M[q,c]*M[r])%p
        r+=1
        if r==rows: break
    return r
def flat_ranks(Tt,p): return [rank_mod(np.moveaxis(Tt,m,0).reshape(9,81),p) for m in range(3)]
if __name__=='__main__':
    t0=time.time(); bl=load_bb(sys.argv[1]); r=len(bl[0][0]); Tap=bb_tensor(bl)
    neg=sum(1 for k in Tap if k[3]<0); deg0={k:v for k,v in Tap.items() if k[3]==0}
    ok_border=(neg==0 and deg0==ref); Kmax=max(k[3] for k in Tap)
    Ek=np.zeros((Kmax+1,9,9,9),dtype=np.int64)
    for (i,j,k,e),c in Tap.items():
        if e>=1: Ek[e,i,j,k]=c
    def E_at(t,p):
        out=np.zeros((9,9,9),dtype=np.int64); tp=1
        for k in range(Kmax+1):
            if k>=1: out=(out+Ek[k]*tp)%p
            tp=tp*t%p
        return out
    Ub,Vb,Wb=bl
    def ev(d,t,p): return sum(c*pow(t,e,p) for e,c in d.items())%p
    def P3_at(t,p):
        out=[]
        for q in range(r):
            u=np.array([ev(Ub[i][q],t,p) for i in range(9)],dtype=np.int64); v=np.array([ev(Vb[i][q],t,p) for i in range(9)],dtype=np.int64); w=np.array([ev(Wb[i][q],t,p) for i in range(9)],dtype=np.int64)
            out.append((np.einsum('i,j->ij',u,v)%p)[:,:,None]*w[None,None,:]%p)
        return out
    p=1000003; T=np.zeros((9,9,9),dtype=np.int64)
    for (i,j,k,e) in ref: T[i,j,k]=1
    S=sum(P3_at(123457,p))%p; assert ((S-E_at(123457,p)-T)%p==0).all()
    dy={}
    for kk in list(range(1,25)):
        t=pow(2,-kk,p); E=E_at(t,p); P3=P3_at(t,p); best={}
        for js in range(0,7 if kk in (1,2,3,8) else 4):
            mx=99; n=0
            for sub in itertools.combinations(range(r),js):
                R=(-E)%p
                for q in sub: R=(R+P3[q])%p
                mx=min(mx,max(flat_ranks(R,p))); n+=1
                if mx<=2+js: break
            best[js]=dict(min_max_flattening_rank=mx,subsets=n,rank22_possible=mx<=2+js)
        dy[kk]=best; print(kk,{j:v['min_max_flattening_rank'] for j,v in best.items()},round(time.time()-t0),flush=True)
    q=10007; scan={}
    for t in range(1,q):
        m=max(flat_ranks(E_at(t,q),q)); scan[m]=scan.get(m,0)+1
    out=dict(rank=r,laurent_exponents=sorted(set(k[3] for k in Tap)),valid_border_decomposition=ok_border,error_orders=[k for k in range(1,Kmax+1) if Ek[k].any()],
             max_abs_error_coeff=int(np.abs(Ek).max()),dyadic=dy,Fq_scan={'q':q,'hist_max_flattening_rank':scan},seconds=round(time.time()-t0))
    json.dump(out,open(sys.argv[2],'w'),indent=1); print('DONE',round(time.time()-t0))
