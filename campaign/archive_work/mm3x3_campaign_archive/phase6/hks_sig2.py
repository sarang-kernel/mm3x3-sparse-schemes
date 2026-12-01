import sys,json,pickle,time; sys.path.insert(0,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6")
from gl3equiv import *
hk=np.load("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase5\\S5_ml_reformulations_process\\hks\\hks_all.npy"); out=[]; t0=time.time()
for s in range(hk.shape[0]):
    P=[(hk[s,t,:9]%3,hk[s,t,9:18]%3,hk[s,t,18:]%3) for t in range(23)]
    out.append(hash(sig2(P)))
    if s%2000==0: print(s,round(time.time()-t0),flush=True)
pickle.dump(out,open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\hks_sig2_hashes.pkl",'wb'))
print('DONE',len(out),len(set(out)))
