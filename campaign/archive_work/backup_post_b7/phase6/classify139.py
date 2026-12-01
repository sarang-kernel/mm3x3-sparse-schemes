import sys,json,time; sys.path.insert(0,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6")
from gl3equiv import *
files=json.load(open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\states139.json"))
reps=[]; out={}
for name,f in files.items():
    P=load(f); assert valid(P) and sum(int(np.count_nonzero(np.concatenate(p))) for p in P)==139, name
    _iv=invariants(P); inv=(str(sorted(Counter(tuple(sorted(t)) for t,c in _iv['triples'] for _ in range(c)).items())), tuple(sorted([_iv['u_sharing'],_iv['v_sharing'],_iv['w_sharing']]))); hit=None; t0=time.time()
    for rn,RP,rinv in reps:
        if rinv!=inv: continue
        for role,fn in roles.items():
            if find_equiv(RP,fn(P),maxsol=1): hit=(rn,role); break
        if hit: break
    if hit is None: reps.append((name,P,inv)); out[name]=dict(cls=name,new=True,sec=round(time.time()-t0,1),inv=str(inv))
    else: out[name]=dict(cls=hit[0],role=hit[1],new=False,sec=round(time.time()-t0,1),inv=str(inv))
    print(name,out[name],flush=True)
    json.dump(out,open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\classify139_results.json",'w'),indent=1)
