
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sat_rebuild import *
R=load_R()
perms=automorphisms(R); reps=orbit_reps(4, perms)
t0=time.time()
pool=IDPool()
y=[[pool.id(("y",t,c)) for c in range(27)] for t in range(23)]
a=[pool.id(("a",t)) for t in range(23)]
cl=[]
for t in range(23):
    for c in range(27): cl.append([-y[t][c], a[t]])
    for sl in range(3): cl.append([-a[t]]+[y[t][9*sl+e] for e in range(9)])
z={}
for t in range(23):
    for cell in CELLS:
        i,j,k=cell; v=pool.id(("z",t,cell)); z[(t,cell)]=v
        cl.extend([[-v,y[t][i]],[-v,y[t][9+j]],[-v,y[t][18+k]],[v,-y[t][i],-y[t][9+j],-y[t][18+k]]])
for cell in CELLS:
    zs=[z[(t,cell)] for t in range(23)]
    if cell in TGT: cl.append(zs)
    else:
        for t in range(23): cl.append([-zs[t]]+[zs[u] for u in range(23) if u!=t])
allv=[v for row in y for v in row]
card=CardEnc.atmost(lits=allv, bound=137, vpool=pool, encoding=EncType.seqcounter)
cl.extend(card.clauses)
print("base clauses", len(cl), "build", round(time.time()-t0,1), flush=True)
S=Solver(name="cadical153", bootstrap_with=cl)
print("load", round(time.time()-t0,1), flush=True)
out=[]
t1=time.time()
for fr in reps[:30]:
    ass=[]
    for t in range(23):
        if t in fr: continue
        for c in range(27): ass.append(y[t][c] if R[t][c] else -y[t][c])
    t2=time.time(); ok=S.solve(assumptions=ass); out.append((ok, round(time.time()-t2,2)))
print(json.dumps(dict(total=round(time.time()-t1,1), res=out)))
