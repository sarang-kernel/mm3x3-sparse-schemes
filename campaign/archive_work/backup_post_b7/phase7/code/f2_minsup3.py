
import numpy as np, sys, json, time
from multiprocessing import Pool
bitw=1<<np.arange(9)
def init():
    global popprod,inv_idx,invT_idx,arr
    popprod=np.load('f2_popprod.npy',mmap_mode='r'); inv_idx=np.load('f2_inv_idx.npy'); invT_idx=np.load('f2_invT_idx.npy'); arr=np.load('kauers_f2_valid.npy',mmap_mode='r')
def codes(F): return (F.reshape(-1,9)*bitw).sum(1)
def minsup(S):
    S=np.asarray(S,dtype=np.int64); U=S[:,0:9].reshape(-1,3,3); V=S[:,9:18].reshape(-1,3,3)
    Wv=S[:,18:27]; Wm=np.stack([Wv[:,[3*z+x for z in range(3)]] for x in range(3)],1)
    su=popprod[codes(U)].sum(0,dtype=np.int32); sv=popprod[codes(V)].sum(0,dtype=np.int32)[inv_idx]
    sw=popprod[codes(Wm)].sum(0,dtype=np.int32)[invT_idx][:,invT_idx]
    tot=su[:,:,None]+sv[None,:,:]+sw[:,None,:]
    i=int(tot.argmin()); return int(tot.flat[i]), [int(x) for x in np.unravel_index(i,tot.shape)]
def work(rng): return [(i,)+tuple(minsup(arr[i])) for i in range(*rng)]

if __name__=='__main__':
    wid,nw=int(sys.argv[1]),int(sys.argv[2]); init()
    n=len(arr); t0=time.time(); out=[]
    for i in range(wid,n,nw):
        out.append((i,)+tuple(minsup(arr[i])))
        if len(out)%2000==0: print(len(out),round(time.time()-t0),flush=True)
    json.dump(out,open(f'f2_minsup_w{wid}.json','w')); print('DONE',len(out),round(time.time()-t0),flush=True)
