# f3orbit.py - exact minimum support of a <3,3,3> scheme over its GL3(F3)^3 gauge orbit (mod 3), by exhaustive
# enumeration of all PGL3(F3)^3 triples (5616^3 = 1.77e11) with separable lookup tables:
#   supp(A,B,C) = f(A,B) + g(B,C) + h(A,C),  f = sum_t nnz(A^T U_t B^-T), g = sum_t nnz(B^T V_t C^-T), h = sum_t nnz(A^-1 W_t C).
# Usage: python f3orbit.py scheme.txt|json tables_dir out.json THR
import sys, os, json, time, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mmlib
src, tdir, outp, THR = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
R1=np.load(os.path.join(tdir,'f3_R1.npy')); R2=np.load(os.path.join(tdir,'f3_R2.npy')); G=np.load(os.path.join(tdir,'f3_G.npy')); Ginv=np.load(os.path.join(tdir,'f3_Ginv.npy')); nG=len(G)
pow3=3**np.arange(8,-1,-1)
def code(M): return (np.asarray(M).reshape(-1,9)%3*pow3).sum(1)
c=mmlib.classify_file(src)[0]; P=c['P'] if c['ring']=='p' else mmlib.to_mod(c['P'],3)
P=[([int(x)%3 for x in u],[int(x)%3 for x in v],[int(x)%3 for x in w]) for u,v,w in P]; assert mmlib.valid_mod(P,3)
U=np.array([np.array(u).reshape(3,3) for u,v,w in P]); V=np.array([np.array(v).reshape(3,3) for u,v,w in P]); W=np.array([[[w[3*z+x] for z in range(3)] for x in range(3)] for u,v,w in P])
cL=code(np.einsum('aji,tjk->atik',G,U)%3).reshape(nG,-1); cM=code(np.einsum('bji,tjk->btik',G,V)%3).reshape(nG,-1); cH=code(np.einsum('aij,tjk->atik',Ginv,W)%3).reshape(nG,-1)
f=np.zeros((nG,nG),dtype=np.int16); g=np.zeros((nG,nG),dtype=np.int16); h=np.zeros((nG,nG),dtype=np.int16)
for s in range(0,nG,256):
    f[s:s+256]=R1[cL[s:s+256]].sum(1,dtype=np.int16); g[s:s+256]=R1[cM[s:s+256]].sum(1,dtype=np.int16); h[s:s+256]=R2[cH[s:s+256]].sum(1,dtype=np.int16)
t0=time.time(); best=999; hist={}; trip=[]; MAXTRIP=3000000
for a in range(nG):
    M=g+f[a][:,None]; M+=h[a][None,:]
    m=int(M.min()); best=min(best,m)
    if m<=THR:
        bs,cs=np.nonzero(M<=THR); vals=M[bs,cs]
        for v,k in zip(*np.unique(vals,return_counts=True)): hist[int(v)]=hist.get(int(v),0)+int(k)
        if len(trip)<MAXTRIP: trip.extend((a,int(b),int(cc),int(v)) for b,cc,v in zip(bs,cs,vals))
    if a%500==0: print(a,round(time.time()-t0),best,flush=True)
np.save(outp.replace('.json','_triples.npy'),np.array(trip,dtype=np.int32))
json.dump(dict(src=src,orig_support=mmlib.support(P),orbit_min=best,thr=THR,hist={str(k):v for k,v in sorted(hist.items())},n_triples_saved=len(trip),truncated=len(trip)>=MAXTRIP,sec=round(time.time()-t0)),open(outp,'w'),indent=1)
print('DONE',best,hist,round(time.time()-t0),flush=True)
