import sys,json,time; sys.path.insert(0,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6")
from gl3equiv import *
rng=np.random.default_rng(7)
def rand_gl():
    while True:
        M=rng.integers(0,3,(3,3))
        if inv3(M) is not None: return M
files=json.load(open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\states139.json"))
P={n:load(f) for n,f in files.items()}
out={'controls':{},'classes':{}}
# positive controls on Lane A: random g and each role
A=P['laneA139']
for rn,fn in roles.items():
    g=(rand_gl(),rand_gl(),rand_gl()); t0=time.time(); ok=len(find_equiv(A,fn(act(A,*g)),maxsol=1)); out['controls'][rn]=(ok,round(time.time()-t0,1)); print('control',rn,ok,flush=True)
json.dump(out,open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\classify139b_results.json",'w'),indent=1)
S3={n:sig3(Q) for n,Q in P.items()}
groups={}
for n,s in S3.items(): groups.setdefault(s,[]).append(n)
reps=[]
for gi,(s,members) in enumerate(groups.items()):
    for n in members:
        hit=None; t0=time.time()
        for rn in reps:
            if S3[rn]!=s: continue
            for role,fn in roles.items():
                if find_equiv(P[rn],fn(P[n]),maxsol=1): hit=(rn,role); break
            if hit: break
        if hit is None: reps.append(n)
        out['classes'][n]=dict(sig3_group=gi,cls=hit[0] if hit else n,role=hit[1] if hit else None,sec=round(time.time()-t0,1))
        print(n,out['classes'][n],flush=True)
        json.dump(out,open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\classify139b_results.json",'w'),indent=1)
print('DONE reps',reps)
