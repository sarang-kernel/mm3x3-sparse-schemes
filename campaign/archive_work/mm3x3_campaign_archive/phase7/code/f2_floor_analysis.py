# Merge orbit-minimum supports from f2_minsup_w*.json, add the nine named schemes, our four support-139 classes and
# the Benson-Ballard (fast-matmul) schemes, and decide F2 class membership of each against the minimum-support class.
# Usage: python f2_floor_analysis.py <dir with tables, kauers_f2_valid.npy, names, worker jsons> <kauers tgz> <schemes dir> <fast-matmul dir> <out json>
import sys, os, glob; sys.path.insert(0,os.path.dirname(__file__)); from mm_common import *
from collections import Counter
from kauers_f2_prepare import parse_exp
D,TGZ,SCH,FMM,OUT=sys.argv[1:6]
pp=np.load(os.path.join(D,'f2_popprod.npy'),mmap_mode='r'); inv_idx=np.load(os.path.join(D,'f2_inv_idx.npy')); invT_idx=np.load(os.path.join(D,'f2_invT_idx.npy'))
arr=np.load(os.path.join(D,'kauers_f2_valid.npy'),mmap_mode='r'); names=json.load(open(os.path.join(D,'kauers_f2_valid_names.json')))
G=GL3F2()
def tot_arr(S):
    U,V,W=to_mats(np.asarray(S)%2)
    su=pp[codes(U)].sum(0,dtype=np.int32); sv=pp[codes(V)].sum(0,dtype=np.int32)[inv_idx]; sw=pp[codes(W)].sum(0,dtype=np.int32)[invT_idx][:,invT_idx]
    return su[:,:,None]+sv[None]+sw[:,None,:]
def act(U,V,W,a,b,c):
    A,B,C=G[a],G[b],G[c]; Ai,Bi,Ci=inv2(A),inv2(B),inv2(C)
    return [(A@u@B%2, Bi@v@C%2, Ai.T@w@Ci.T%2) for u,v,w in zip(U,V,W)]
def argmin_sets(S):
    U0,V0,W0=to_mats(np.asarray(S)%2); best=None; sets=set()
    for U,V,W in tensor_syms(U0,V0,W0):
        t=tot_arr(from_mats(U,V,W)); m=int(t.min())
        if best is None or m<best: best=m; sets=set()
        if m>best: continue
        for a,b,c in zip(*np.where(t==m)):
            sets.add(frozenset((int(codes(u)[0]),int(codes(v)[0]),int(codes(w)[0])) for u,v,w in act(U,V,W,a,b,c)))
    return best,sets
res=[]
for f in sorted(glob.glob(os.path.join(D,'f2_minsup_w*.json'))): res+=json.load(open(f))
res.sort(); assert [r[0] for r in res]==list(range(len(arr))), 'incomplete scan'
ms=np.array([r[1] for r in res]); hist=sorted(Counter(ms.tolist()).items())
iK=int(ms.argmin()); mK,setK=argmin_sets(arr[iK]); assert mK==ms.min()
# spot-check recorded minima by applying the recorded group element
rng=np.random.default_rng(0); spot=[]
for i in list(rng.choice(len(arr),20,replace=False))+[iK]:
    _,m,(a,b,c)=res[i]; U,V,W=to_mats(arr[i]); pr=act(U,V,W,a,b,c)
    spot.append(int(sum(int(u.sum()+v.sum()+w.sum()) for u,v,w in pr))==m and valid_mod(from_mats(*zip(*pr)),2))
tf=tarfile.open(TGZ); named={}
for m in tf.getmembers():
    if m.isfile() and m.name.endswith('.txt'):
        S=np.array(parse_exp(tf.extractfile(m).read().decode()))%2; assert valid_mod(S,2)
        mm,ss=argmin_sets(S); named[m.name.split('/')[-1]]=dict(orbit_min_support=mm,in_min_class=bool(ss&setK))
def load27(fn): return np.array([list(map(int,l.split())) for l in open(fn) if len(l.split())==27])
ours={}
for nm in ['smirnov.txt','laneA_139.txt','new139b_eq_HKS_i41w163c235e.txt','new139_classD_flip_of_hks_10a4b4dj4n.txt']:
    S=load27(os.path.join(SCH,nm)); assert valid_mod(S) and np.abs(S).max()==1
    mm,ss=argmin_sets(S); ours[nm]=dict(integer_support=int((S!=0).sum()),orbit_min_support_mod2=mm,in_min_class=bool(ss&setK))
fmm={}
for f in sorted(glob.glob(os.path.join(FMM,'*333-23-*'))):
    S=load27(f); mm,ss=argmin_sets(S); fmm[os.path.basename(f)]=dict(integer_support=int((S!=0).sum()),orbit_min_support_mod2=mm,in_min_class=bool(ss&setK))
out=dict(n_schemes=len(arr),histogram=hist,min=int(ms.min()),argmin_file=names[iK],n_at_min=int((ms==ms.min()).sum()),
         n_le_138=int((ms<=138).sum()),median=float(np.median(ms)),max=int(ms.max()),spot_checks_pass=all(spot),n_spot=len(spot),
         n_argmin_reps_min_class=len(setK),named=named,our_139_classes=ours,fast_matmul=fmm)
json.dump(out,open(OUT,'w'),indent=1); print(json.dumps({k:v for k,v in out.items() if k!='histogram'},indent=1))
