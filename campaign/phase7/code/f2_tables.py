# Build lookup tables for GL3(F2)^3 orbit-minimum support.
# popprod[code(M),a,b] = nnz(G[a] M G[b] mod 2); inv_idx[b] = index of G[b]^-1; invT_idx[a] = index of G[a]^-T.
# Group action used (a symmetry of <3,3,3>): U'=A U B, V'=B^-1 V C, W'=A^-T W C^-T (W[x,z] = w[3z+x]).
import sys, os; sys.path.insert(0,os.path.dirname(__file__)); from mm_common import *
G=GL3F2(); assert len(G)==168
key={tuple(g.ravel()):i for i,g in enumerate(G)}
inv_idx=np.array([key[tuple(inv2(g).ravel())] for g in G]); invT_idx=np.array([key[tuple(inv2(g).T.ravel())] for g in G])
Ms=np.zeros((512,3,3),dtype=np.int64)
for c in range(512): Ms[c]=((c>>np.arange(9))&1).reshape(3,3)
Ga=np.array(G)
popprod=np.zeros((512,168,168),dtype=np.uint8)
for a in range(168):
    L=np.einsum('ij,cjk->cik',Ga[a],Ms)%2
    popprod[:,a,:]=(np.einsum('cik,bkl->cbil',L,Ga)%2).sum((-1,-2))
out=sys.argv[1] if len(sys.argv)>1 else '.'
np.save(os.path.join(out,'f2_popprod.npy'),popprod); np.save(os.path.join(out,'f2_inv_idx.npy'),inv_idx); np.save(os.path.join(out,'f2_invT_idx.npy'),invT_idx)
print('tables written', popprod.shape)
