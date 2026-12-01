"""ccube.py job.json t s cube out.json -- solve one cube of a linsat instance: product t, slot s; cube is a 9-char string over
'0' (coordinate forced zero), 'n' (forced nonzero), '1'/'2' (forced value) or '.' (free). Writes JSON with status SAT/UNSAT/TIMEOUT."""
import sys,json,time,os
sys.path.insert(0,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\sym_irreducible")
import linsat
from pysat.solvers import Solver
job=json.load(open(sys.argv[1])); t=int(sys.argv[2]); s=int(sys.argv[3]); cube=sys.argv[4]; out=sys.argv[5]
t0=time.time(); enc=linsat.Encoder(job["spec"]); assum=[]
if job.get('plant'):
    for u in enc.plant_units(job['plant']['rows'],job['plant'].get('free',())):
        if not u: enc.unsat=True; break
        assum.append(u[0])
for c,ch in enumerate(cube):
    x=enc.X[(t,9*s+c)]
    if ch=='0': assum.append(x[0])
    elif ch=='n': assum.append(-x[0])
    elif ch in '12': assum.append(x[int(ch)])
res=dict(cube=cube,t=t,s=s,build_s=round(time.time()-t0,1))
if enc.unsat: res.update(status='UNSAT',solve_s=0.0); json.dump(res,open(out,'w')); sys.exit()
ts=time.time()
with Solver(name='cadical153',bootstrap_with=enc.C) as S:
    r=S.solve(assumptions=assum); mdl=S.get_model() if r else None
res.update(status='SAT' if r else 'UNSAT',solve_s=round(time.time()-ts,1))
if r:
    rows=enc.decode(mdl); res.update(rows=linsat.symmetric_repr(rows,job["spec"]["ring"]),violations=linsat.check_rows(rows,job["spec"]["ring"],None,[]),support=sum(1 for row in rows for v in row if v!=0))
json.dump(res,open(out,'w'))
