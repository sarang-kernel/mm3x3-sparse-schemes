"""pattern_rebuild.py - hybrid dyadic rebuild: the products listed in FREE are rebuilt from scratch (any pattern), every other
product keeps (a subset of) its support pattern with free dyadic values.  Otherwise identical to pattern_sub.py:
complete search for an exact rank-23 scheme whose support is a SUBSET of a given scheme's support
pattern, with every nonzero coefficient a signed power of two (+-2^k, |k| <= S after per-product normalisation), and
total support <= BUDGET.  Normalisation (loss-free): in every product, some entry of u equals +1 and some entry of v
equals +1 (the scale goes into w).  All three factors of every product stay nonzero (rank 23).
CP-SAT; a SAT answer is re-verified exactly over Q and saved; INFEASIBLE is a proof for this finite search space.

Usage: python pattern_rebuild.py scheme.txt|json out_dir FREE(comma list or -) BUDGET S wall_seconds [workers]
"""
import sys, os, json, time
from fractions import Fraction as F
from ortools.sat.python import cp_model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mmlib
src, outdir = sys.argv[1], sys.argv[2]; FREE = set() if sys.argv[3] == '-' else {int(x) for x in sys.argv[3].split(',')}
B, S, wall = int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
W_ = int(sys.argv[7]) if len(sys.argv) > 7 else 4
os.makedirs(outdir, exist_ok=True)
P = mmlib.classify_file(src)[0]['P']; P = [(list(u), list(v), list(w)) for u, v, w in P]; n = len(P)
P0 = [tuple(list(f) for f in t) for t in P]
for t in FREE: P[t] = ([F(1)]*9, [F(1)]*9, [F(1)]*9)   # every position allowed
TGT = {(3*x+y, 3*y+z, 3*z+x) for x in range(3) for y in range(3) for z in range(3)}
mdl = cp_model.CpModel(); X = {}; NZ = {}
dom = cp_model.Domain.FromValues(sorted({0} | {sg * 2**k for k in range(0, 2*S+1) for sg in (1, -1)}))
for t in range(n):
    for s in range(3):
        ones = []; nzs = []
        for e in range(9):
            if P[t][s][e] == 0: continue
            x = mdl.NewIntVarFromDomain(dom, f'x{t}_{s}_{e}'); z = mdl.NewBoolVar(''); X[(t, s, e)] = x; NZ[(t, s, e)] = z
            mdl.Add(x != 0).OnlyEnforceIf(z); mdl.Add(x == 0).OnlyEnforceIf(z.Not()); nzs.append(z)
            if s < 2:
                o = mdl.NewBoolVar(''); mdl.Add(x == 2**S).OnlyEnforceIf(o); ones.append(o)
        if s < 2: mdl.AddBoolOr(ones)
        else: mdl.AddBoolOr(nzs)
mdl.Add(sum(NZ.values()) <= B)
cells = {}
for t in range(n):
    u, v, w = P[t]
    for i in range(9):
        if not u[i]: continue
        for j in range(9):
            if not v[j]: continue
            for k in range(9):
                if w[k]: cells.setdefault((i, j, k), []).append(t)
if not TGT <= set(cells): print('pattern misses a needed cell'); sys.exit(1)
pairs = {}
for c, ts in cells.items():
    terms = []
    for t in ts:
        i, j, k = c
        key = (t, i, j)
        if key not in pairs:
            p2 = mdl.NewIntVar(-(2**(4*S)), 2**(4*S), ''); mdl.AddMultiplicationEquality(p2, [X[(t, 0, i)], X[(t, 1, j)]]); pairs[key] = p2
        q = mdl.NewIntVar(-(2**(6*S)), 2**(6*S), ''); mdl.AddMultiplicationEquality(q, [pairs[key], X[(t, 2, k)]]); terms.append(q)
    mdl.Add(sum(terms) == (2**(3*S) if c in TGT else 0))
mdl.Minimize(sum(NZ.values()))
solver = cp_model.CpSolver(); solver.parameters.max_time_in_seconds = wall; solver.parameters.num_workers = W_
t0 = time.time(); st = solver.Solve(mdl); dt = time.time() - t0; name = solver.StatusName(st)
res = dict(source=src, free=sorted(FREE), budget=B, S=S, status=name, sec=round(dt, 1), pattern_support=mmlib.support(P0), cells=len(cells))
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    Q = [([F(0)]*9, [F(0)]*9, [F(0)]*9) for _ in range(n)]
    for (t, s, e), x in X.items(): Q[t][s][e] = F(solver.Value(x), 2**S)
    res.update(best_support=mmlib.support(Q), valid_Q=mmlib.valid_Q(Q), rank=mmlib.rank(Q), bound=solver.BestObjectiveBound())
    fn = os.path.join(outdir, f'rb_{"_".join(map(str,sorted(FREE))) or "none"}_s{mmlib.support(Q)}.txt')
    with open(fn, 'w') as f:
        f.write(f'{n}\n'); [f.write(' '.join(str(x) for x in u+v+w) + '\n') for u, v, w in Q]
    res['file'] = fn
open(os.path.join(outdir, 'results.jsonl'), 'a').write(json.dumps(res)+'\n'); print(json.dumps(res), flush=True)
