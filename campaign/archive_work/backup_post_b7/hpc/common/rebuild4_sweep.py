"""Complete m=4 rebuild sweep mod 3 of a rank-23 scheme at a support budget: python rebuild4_sweep.py scheme.txt budget wid nw outdir
Gate first: Smirnov minus the first 4-subset at budget 139 must be SAT (re-completion)."""
import sys,os,json,time,itertools
sys.path.insert(0,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase5\\S2_metaheuristics_physics\\src")
import gf3lns_span as G
from pysat.solvers import Solver as _Real
LIMIT=200_000_000
class _Limited:
    def __init__(self,name,bootstrap_with): self.s=_Real(name="glucose4",bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self,*a): self.s.delete()
    def solve(self):
        self.s.conf_budget(LIMIT); r=self.s.solve_limited()
        if r is None: raise TimeoutError
        return r
    def get_model(self): return self.s.get_model()
    def accum_stats(self): return self.s.accum_stats()
G.Solver=_Limited
path,budget,wid,nw,outdir=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
S=G.load3(path); assert G.valid3(S); n=len(S)
def run(S,idx,budget):
    fixed=[S[i] for i in range(len(S)) if i not in idx]; t0=time.time()
    try: new=G.solve(fixed,len(idx),budget-G.sup(fixed))
    except TimeoutError: return dict(status='LIMIT',sec=round(time.time()-t0,2))
    if new is None: return dict(status='UNSAT',sec=round(time.time()-t0,2))
    T=list(S)
    for k,i in enumerate(idx): T[i]=new[k]
    return dict(status='SAT',sec=round(time.time()-t0,2),support=G.sup(T),valid=G.valid3(T),scheme=[list(map(int,t)) for t in T])
import glob
done=set()
for lf in glob.glob(os.path.join(outdir,'log_*.jsonl')):
    for l in open(lf):
        try:
            d=json.loads(l)
            if 'set' in d and d.get('status') in ('UNSAT','SAT'): done.add(tuple(d['set']))
        except Exception: pass
out=open(os.path.join(outdir,f'log_w{wid}_r{nw}.jsonl'),'a')
if wid==0 and not done:
    SM=G.load3("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\smirnov.txt"); g=run(SM,[0,1,2,3],139); out.write(json.dumps(dict(gate='smirnov minus 0-3 at 139',**{k:v for k,v in g.items() if k!='scheme'}))+chr(10)); out.flush()
    assert g['status']=='SAT', g
for j,idx in enumerate(itertools.combinations(range(n),4)):
    if j%nw!=wid or tuple(idx) in done: continue
    r=run(S,list(idx),budget); rec=dict(set=list(idx),m=4,budget=budget,**r)
    if r['status']=='SAT':
        fn=os.path.join(outdir,f'SAT_s{r["support"]}_{"-".join(map(str,idx))}.txt'); open(fn,'w').write(f"{n}\n"+"".join(" ".join(str(v if v<2 else -1) for v in t)+"\n" for t in r['scheme'])); rec['file']=fn; del rec['scheme']
    out.write(json.dumps(rec)+chr(10)); out.flush()
out.write(json.dumps(dict(done=True,wid=wid))+chr(10)); out.close()
