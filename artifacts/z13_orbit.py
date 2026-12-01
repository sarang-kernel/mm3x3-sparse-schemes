"""z13_orbit.py -- exact exclusion of Z13 (Singer-cycle, simultaneous conjugation) symmetric decompositions of <3,3,3> over F3.
Argument: let g generate the Z13 action on product coordinates (27x27 block-diagonal matrix M = (Mu,Mv,Mw), each block of order 13).
(1) A g-fixed rank-one product u(x)v(x)w has Mu u = l_u u etc. with l_u l_v l_w = 1, l in F3*; since the blocks have odd order they
    have no eigenvalue -1, so every factor lies in the fixed space W_s = Fix(M_s), dim 3 each: the fixed part S lies in W_u(x)W_v(x)W_w (dim 27).
(2) Orbits have size 13 (prime). A scheme of rank < 26 has at most one orbit; zero orbits is impossible because T is not in W^(x)3.
(3) With exactly one orbit, O = sum_k g^k.X for a rank-one X = a(x)b(x)c, and T - O must lie in W^(x)3: Phi(T) = Phi(O) where Phi = I - Pu(x)Pv(x)Pw,
    P_s = sum_k M_s^k (13 = 1 mod 3, so this is the projector onto Fix). For fixed a this is LINEAR in Y = b(x)c (81 unknowns, relaxed to any Y).
(4) Enumerate a over nonzero vectors up to scalar and the g-action (769 orbit representatives) and solve the 729x81 system over F3.
Result: no consistent a  =>  no decomposition of rank < 26 over F3 is invariant under this Z13 action (in particular none of rank 22 or 23).
Controls: planted orbit sums are consistent at their own a (5/5) and inconsistent at random a (0/20).
Usage: python z13_orbit.py job.json out.json"""
import sys,json,time,itertools
import numpy as np
job=json.load(open(sys.argv[1])); sp=job['spec']
M=np.array(sp['links'][0][2])%3; blocks=[M[9*s:9*s+9,9*s:9*s+9] for s in range(3)]
def mpow(A,k):
    R=np.eye(A.shape[0],dtype=np.int64)
    for _ in range(k): R=(R@A)%3
    return R
def nullity(A):
    A=np.array(A)%3; m,n=A.shape; r=0
    for c in range(n):
        rows=np.nonzero(A[r:,c])[0]
        if len(rows)==0: continue
        i=r+rows[0]; A[[r,i]]=A[[i,r]]; A[r]=(A[r]*A[r,c])%3
        col=A[:,c].copy(); col[r]=0; nz=np.nonzero(col)[0]; A[nz]=(A[nz]-np.outer(col[nz],A[r]))%3
        r+=1
        if r==m: break
    return n-r
def solve_affine_f3(A,b):
    Mx=np.concatenate([A%3,(b%3)[:,None]],1).astype(np.int64); m,n=A.shape; piv=[]; r=0
    for c in range(n):
        rows_=np.nonzero(Mx[r:,c])[0]
        if len(rows_)==0: continue
        i=r+rows_[0]; Mx[[r,i]]=Mx[[i,r]]; Mx[r]=(Mx[r]*Mx[r,c])%3
        col=Mx[:,c].copy(); col[r]=0; nz=np.nonzero(col)[0]; Mx[nz]=(Mx[nz]-np.outer(col[nz],Mx[r]))%3
        piv.append(c); r+=1
        if r==m: break
    if np.any(Mx[r:,n]): return None
    return True
out={}
out['block_orders']=[min(k for k in range(1,40) if np.array_equal(mpow(B,k),np.eye(9,dtype=np.int64))) for B in blocks]
out['offblock_nonzeros']=int(sum(np.count_nonzero(M[9*s:9*s+9,9*t:9*t+9]) for s in range(3) for t in range(3) if s!=t))
out['eigenvalue_minus1_nullity']=[nullity((B+np.eye(9,dtype=np.int64))%3) for B in blocks]
P=[sum(mpow(B,k) for k in range(13))%3 for B in blocks]
out['fixed_dims']=[9-nullity(Pk) for Pk in P]; out['projector_idempotent']=[bool(np.array_equal((Pk@Pk)%3,Pk)) for Pk in P]
out['link_powers']=sorted(next(k for k in range(13) if np.array_equal(mpow(M,k),np.array(l[2])%3)) for l in sp['links'])
out['stabs_equal_M']=all(np.array_equal(np.array(s[1])%3,M) for s in sp['stabs']); out['n_fixed_products']=len(sp['stabs'])
T=np.zeros((9,9,9),np.int64)
for x in range(3):
    for y in range(3):
        for z in range(3): T[3*x+y,3*y+z,3*z+x]=1
Mu,Mv,Mw=blocks
out['T_invariant']=bool(np.array_equal(np.einsum('ai,bj,ck,ijk->abc',Mu,Mv,Mw,T)%3,T))
PhiM=(np.eye(729,dtype=np.int64)-np.kron(np.kron(P[0],P[1]),P[2]))%3; PhiT=(PhiM@T.reshape(729))%3
out['PhiT_nonzero']=int(np.count_nonzero(PhiT))
Muk=[mpow(Mu,k) for k in range(13)]; KBC=[np.kron(mpow(Mv,k),mpow(Mw,k))%3 for k in range(13)]
def La(a):
    cols=np.zeros((729,81),np.int64)
    for k in range(13): cols+=np.einsum('a,ye->aye',(Muk[k]@a)%3,KBC[k]).reshape(729,81)
    return (PhiM@(cols%3))%3
def canon_a(a):
    best=None
    for k in range(13):
        v=(Muk[k]@a)%3; nz=np.nonzero(v)[0]
        if v[nz[0]]==2: v=(2*v)%3
        t=tuple(int(x) for x in v)
        if best is None or t<best: best=t
    return best
reps=set()
for a in itertools.product(range(3),repeat=9):
    a=np.array(a)
    if a.any(): reps.add(canon_a(a))
out['a_orbit_reps']=len(reps); t0=time.time()
cons=[a for a in sorted(reps) if solve_affine_f3(La(np.array(a)),PhiT) is not None]
out['consistent_a']=cons; out['enumeration_s']=round(time.time()-t0,1)
rng=np.random.default_rng(3); okc=0; bad=0
for trial in range(5):
    a=rng.integers(0,3,9); b=rng.integers(0,3,9); c=rng.integers(0,3,9)
    if not (a.any() and b.any() and c.any()): continue
    O=sum(np.einsum('i,j,k->ijk',(Muk[k]@a)%3,(mpow(Mv,k)@b)%3,(mpow(Mw,k)@c)%3) for k in range(13))%3
    PhiO=(PhiM@O.reshape(729))%3
    okc+= solve_affine_f3(La(a),PhiO) is not None
    for _ in range(4):
        ra=rng.integers(0,3,9); ra[0]=1
        bad+= solve_affine_f3(La(ra),PhiO) is not None
out['control_planted_consistent']=okc; out['control_random_a_consistent']=bad
out['theorem']='no decomposition of <3,3,3> over F3 of rank < 26 is invariant under this Z13 action' if not cons else 'CANDIDATE FOUND - inspect'
json.dump(out,open(sys.argv[2],'w'),indent=1); print(json.dumps({k:v for k,v in out.items() if k!='consistent_a'}))
