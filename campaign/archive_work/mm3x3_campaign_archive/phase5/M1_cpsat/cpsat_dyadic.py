
"""M1: dyadic CP-SAT finder.  Exact over Z[1/2]: each coefficient is an integer c in D = {0, ±1, ±2, ±4, ±8, ±16, ±32} standing for c/8
(i.e. values 0, ±1/8, ±1/4, ±1/2, ±1, ±2, ±4).  For fixed products the identity constants are exact rationals scaled by 8^3 = 512.
Brent identity (i,j,k):  sum_t u_t[i] v_t[j] w_t[k] = 512*T[i,j,k]  with the free products' terms as products of three bounded ints.
Support: sum of Booleans (c != 0) over free products + fixed support <= budget.
Usage: python cpsat_dyadic.py scheme.json removed_csv budget wall_s out.json   (scheme.json: 23 products of 27 strings as fractions)
"""
import sys, json, time
from fractions import Fraction
from ortools.sat.python import cp_model
sch=json.load(open(sys.argv[1])); removed=set(int(x) for x in sys.argv[2].split(',') if x!=''); budget=int(sys.argv[3]); wall=float(sys.argv[4]); outp=sys.argv[5]
prods=[[Fraction(x) for x in p] for p in sch]
kept=[p for i,p in enumerate(prods) if i not in removed]; m=len(removed)
assert all((x*8).denominator==1 for p in kept for x in p)
fixed_support=sum(1 for p in kept for x in p if x!=0)
D=[0,1,-1,2,-2,4,-4,8,-8,16,-16,32,-32]
mdl=cp_model.CpModel()
X=[[mdl.NewIntVarFromDomain(cp_model.Domain.FromValues(D),f'x{t}_{c}') for c in range(27)] for t in range(m)]
NZ=[[mdl.NewBoolVar(f'nz{t}_{c}') for c in range(27)] for t in range(m)]
for t in range(m):
    for c in range(27):
        mdl.Add(X[t][c]==0).OnlyEnforceIf(NZ[t][c].Not()); mdl.Add(X[t][c]!=0).OnlyEnforceIf(NZ[t][c])
    for s in range(3): mdl.AddBoolOr([NZ[t][9*s+c] for c in range(9)])        # factor nonzero
    # gauge: first nonzero of u and of v is +8 (=1)  -- loss-free rescaling (scalars pushed into w)
    for off in (0,9):
        for c in range(9):
            mdl.Add(X[t][off+c]==8).OnlyEnforceIf([NZ[t][off+c]]+[NZ[t][off+c2].Not() for c2 in range(c)])
mdl.Add(sum(NZ[t][c] for t in range(m) for c in range(27))+fixed_support<=budget)
# products: P[t][i][j] = u_i * v_j  (range ±1024), Q = P * w_k (range ±32768)
for i in range(9):
    for j in range(9):
        for k in range(9):
            want=int((i%3)==(j//3) and (j%3)==(k//3) and (k%3)==(i//3))
            const=sum(p[i]*p[9+j]*p[18+k] for p in kept)*512; assert const.denominator==1; const=int(const)
            terms=[]
            for t in range(m):
                pv=mdl.NewIntVar(-1024,1024,f'p{t}_{i}_{j}') if k==0 else None
                if k==0:
                    mdl.AddMultiplicationEquality(pv,[X[t][i],X[t][9+j]]); X[t].append(pv)   # stash at index 27+9i+j
                pv=X[t][27+9*i+j]
                q=mdl.NewIntVar(-32768,32768,f'q{t}_{i}_{j}_{k}'); mdl.AddMultiplicationEquality(q,[pv,X[t][18+k]]); terms.append(q)
            mdl.Add(sum(terms)==512*want-const)
solver=cp_model.CpSolver(); solver.parameters.max_time_in_seconds=wall; solver.parameters.num_workers=2
t0=time.time(); st=solver.Solve(mdl); dt=time.time()-t0
res=dict(status=solver.StatusName(st),sec=round(dt,1),m=m,budget=budget,removed=sorted(removed))
if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    new=[[Fraction(solver.Value(X[t][c]),8) for c in range(27)] for t in range(m)]
    full=kept+new
    ok=all(sum(p[i]*p[9+j]*p[18+k] for p in full)==int((i%3)==(j//3) and (j%3)==(k//3) and (k%3)==(i//3)) for i in range(9) for j in range(9) for k in range(9))
    res.update(verified_exact=ok,support=sum(1 for p in full for x in p if x!=0),scheme=[[str(x) for x in p] for p in full])
json.dump(res,open(outp,'w')); print(json.dumps({k:v for k,v in res.items() if k!='scheme'}))
