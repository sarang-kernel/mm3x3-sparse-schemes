"""relift_walk.py - random walk on exact rank-23 schemes that keep a fixed support pattern ("re-lift moves").

Move: choose m products, keep every other product fixed and keep the zero pattern of the chosen products, and
ask CP-SAT for a different assignment of their nonzero entries with values +-2^k (|k| <= S) that still satisfies all
729 Brent identities exactly over Q.  Gauge per freed product: first nonzero of u and of v equal to +1.  A found
assignment is verified exactly (Fractions) before it is accepted.  Distinct schemes are recorded modulo the
pattern-preserving symmetries (per-product rescalings and the diagonal torus), using integer log2 invariants and a
canonical sign vector.

Usage: python relift_walk.py start.txt outdir seed wall_seconds [S=4] [mlist=3,4,5] [tlim=20]
"""
import sys, os, json, time, random, itertools
from fractions import Fraction as F
import numpy as np
from ortools.sat.python import cp_model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mmlib

start, outdir, seed, wall = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
S = int(sys.argv[5]) if len(sys.argv) > 5 else 4
MLIST = [int(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else [3, 4, 5]
TLIM = float(sys.argv[7]) if len(sys.argv) > 7 else 20.0
os.makedirs(outdir, exist_ok=True); rng = random.Random(seed)
P0 = mmlib.classify_file(start)[0]['P']; assert mmlib.valid_Q(P0)
P0 = [(list(u), list(v), list(w)) for u, v, w in P0]
coords = [(t, s, e) for t in range(23) for s in range(3) for e in range(9) if P0[t][s][e] != 0]
nzc = {c: i for i, c in enumerate(coords)}
# pattern-preserving symmetry generators acting on (log2|x|, sign) coordinates
Tg = []
for t in range(23):
    for s1 in (0, 1):
        v = np.zeros(len(coords), dtype=np.int64)
        for e in range(9):
            if (t, s1, e) in nzc: v[nzc[(t, s1, e)]] += 1
            if (t, 2, e) in nzc: v[nzc[(t, 2, e)]] -= 1
        Tg.append(v)
for i in range(3):
    vX = np.zeros(len(coords), dtype=np.int64); vY = vX.copy(); vZ = vX.copy()
    for (t, s, e), k in nzc.items():
        r_, c_ = divmod(e, 3); z, x = divmod(e, 3)
        if s == 0 and r_ == i: vX[k] += 1
        if s == 2 and x == i: vX[k] -= 1
        if s == 0 and c_ == i: vY[k] -= 1
        if s == 1 and r_ == i: vY[k] += 1
        if s == 1 and c_ == i: vZ[k] -= 1
        if s == 2 and z == i: vZ[k] += 1
    Tg += [vX, vY, vZ]
Tg = np.array(Tg, dtype=float)
_, _, Vt = np.linalg.svd(Tg); rk = np.linalg.matrix_rank(Tg); INV = Vt[rk:]          # invariants of the log torus
# sign torus: RREF of Tg mod 2 for canonical sign representatives
T2 = (np.abs(Tg).astype(np.int64) % 2).astype(np.uint8)
def rref2(M):
    M = M.copy(); piv = []; r = 0
    for c in range(M.shape[1]):
        rows = [k for k in range(r, M.shape[0]) if M[k, c]]
        if not rows: continue
        M[[r, rows[0]]] = M[[rows[0], r]]
        for k in range(M.shape[0]):
            if k != r and M[k, c]: M[k] ^= M[r]
        piv.append(c); r += 1
    return M[:r], piv
R2, PIV = rref2(T2)
def fingerprint(P):
    lg = np.array([np.log2(abs(float(P[t][s][e]))) for t, s, e in coords]); sg = np.array([1 if P[t][s][e] < 0 else 0 for t, s, e in coords], dtype=np.uint8)
    for row, c in zip(R2, PIV):
        if sg[c]: sg ^= row
    return tuple(np.round(INV @ lg, 6).tolist()) + tuple(sg.tolist())
def mod3key(P): return mmlib.norm_p(mmlib.to_mod(P, 3), 3)
TGT = {(3*x+y, 3*y+z, 3*z+x) for x in range(3) for y in range(3) for z in range(3)}
def relift(P, Fset):
    mdl = cp_model.CpModel(); X = {}; NE = []
    dom = cp_model.Domain.FromValues(sorted({sgn * 2**k for k in range(0, 2*S+1) for sgn in (1, -1)}))   # value = x / 2^S
    for t in Fset:
        for s in range(3):
            first = True
            for e in range(9):
                if P[t][s][e] == 0: continue
                if s < 2 and first: X[(t, s, e)] = 2**S; first = False; continue
                first = False if s < 2 else first
                X[(t, s, e)] = mdl.NewIntVarFromDomain(dom, f'x{t}_{s}_{e}')
    # current normalised values (for the no-good)
    cur = {}
    for t in Fset:
        a = next(x for x in P[t][0] if x); b = next(x for x in P[t][1] if x)
        for e in range(9):
            if P[t][0][e]: cur[(t, 0, e)] = P[t][0][e] / a
            if P[t][1][e]: cur[(t, 1, e)] = P[t][1][e] / b
            if P[t][2][e]: cur[(t, 2, e)] = P[t][2][e] * a * b
    # residual tensor from the fixed products
    R = {}
    for t in range(23):
        if t in Fset: continue
        u, v, w = P[t]
        for i in range(9):
            if not u[i]: continue
            for j in range(9):
                if not v[j]: continue
                for k in range(9):
                    if w[k]: R[(i, j, k)] = R.get((i, j, k), 0) + u[i]*v[j]*w[k]
    cells = set()
    for t in Fset:
        u, v, w = P[t]
        cells |= {(i, j, k) for i in range(9) if u[i] for j in range(9) if v[j] for k in range(9) if w[k]}
    scale = 2**(3*S)
    for c in cells:
        need = (1 if c in TGT else 0) - R.get(c, 0); rhs = need * scale
        if rhs.denominator != 1: return None, 'grid'
        terms = []
        for t in Fset:
            u, v, w = P[t]; i, j, k = c
            if not (u[i] and v[j] and w[k]): continue
            xu, xv, xw = X[(t, 0, i)], X[(t, 1, j)], X[(t, 2, k)]
            consts = [z for z in (xu, xv, xw) if isinstance(z, int)]; vars_ = [z for z in (xu, xv, xw) if not isinstance(z, int)]
            cc = 1
            for z in consts: cc *= z
            if len(vars_) == 0: terms.append(cc); continue
            if len(vars_) == 1: terms.append(cc * vars_[0]); continue
            b = 2**(2*S*len(vars_))
            q = mdl.NewIntVar(-b, b, '')
            mdl.AddMultiplicationEquality(q, vars_)
            terms.append(cc * q)
        mdl.Add(sum(terms) == int(rhs))
    # no-good: differ from the current assignment somewhere
    diff = []
    for key, var in X.items():
        if isinstance(var, int): continue
        cv = cur[key] * 2**S
        if cv.denominator != 1 or abs(cv) > 2**(2*S): continue
        bvar = mdl.NewBoolVar(''); mdl.Add(var != int(cv)).OnlyEnforceIf(bvar); mdl.Add(var == int(cv)).OnlyEnforceIf(bvar.Not()); diff.append(bvar)
    if not diff: return None, 'no free var'
    mdl.AddBoolOr(diff)
    sol = cp_model.CpSolver(); sol.parameters.max_time_in_seconds = TLIM; sol.parameters.num_workers = 1; sol.parameters.random_seed = rng.randrange(10**6)
    st = sol.Solve(mdl)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return None, sol.StatusName(st)
    Q = [(list(u), list(v), list(w)) for u, v, w in P]
    for (t, s, e), var in X.items():
        val = var if isinstance(var, int) else sol.Value(var)
        Q[t][s][e] = F(val, 2**S)
    return Q, 'SAT'
seen = {fingerprint(P0): 0}; mod3 = {mod3key(P0): 0}; log = open(os.path.join(outdir, 'walk.jsonl'), 'a')
cur = P0; t0 = time.time(); it = 0; stats = {}
while time.time() - t0 < wall:
    it += 1; m = rng.choice(MLIST); Fset = sorted(rng.sample(range(23), m))
    Q, st = relift(cur, Fset); stats[st] = stats.get(st, 0) + 1
    if Q is None: continue
    ok = mmlib.valid_Q(Q) and mmlib.support(Q) == 138 and mmlib.rank(Q) == 23
    if not ok: stats['VERIFY_FAIL'] = stats.get('VERIFY_FAIL', 0) + 1; continue
    fp = fingerprint(Q); new = fp not in seen
    if new:
        seen[fp] = len(seen); mk = mod3key(Q) if all(x.denominator % 3 for t in Q for f in t for x in f) else None
        newm3 = mk is not None and mk not in mod3
        if mk is not None and mk not in mod3: mod3[mk] = len(mod3)
        fn = os.path.join(outdir, f's138_relift_seed{seed}_{seen[fp]:05d}.txt')
        with open(fn, 'w') as f:
            f.write('23\n'); [f.write(' '.join(str(x) for x in u+v+w) + '\n') for u, v, w in Q]
        log.write(json.dumps(dict(it=it, sec=round(time.time()-t0), m=m, F=Fset, idx=seen[fp], new_mod3=bool(newm3), file=os.path.basename(fn))) + '\n'); log.flush()
    cur = Q
    if it % 50 == 0:
        print(json.dumps(dict(it=it, sec=round(time.time()-t0), distinct=len(seen), mod3_classes=len(mod3), stats=stats)), flush=True)
json.dump(dict(iterations=it, distinct=len(seen), mod3_images=len(mod3), stats=stats, sec=round(time.time()-t0)), open(os.path.join(outdir, 'summary.json'), 'w'), indent=1)
print('DONE', it, len(seen), len(mod3), stats, flush=True)
