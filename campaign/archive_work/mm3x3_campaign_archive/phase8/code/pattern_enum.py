"""pattern_enum.py - enumerate ALL exact rank-23 schemes with a given support pattern whose nonzero coefficients are
signed powers of two, +-2^k with |k| <= S (after per-product normalisation: first nonzero of u and of v equal to +1,
which is loss-free because the product's scale can be moved into w).  CP-SAT with all-solution enumeration; every
solution is re-verified exactly over Q, and solutions are grouped modulo the remaining pattern-preserving symmetries
(the diagonal torus) by an exact invariant fingerprint.

Usage: python pattern_enum.py scheme.txt|json out_dir S wall_seconds [workers]
"""
import sys, os, json, time
from fractions import Fraction as F
import numpy as np
from ortools.sat.python import cp_model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mmlib
src, outdir, S, wall = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
os.makedirs(outdir, exist_ok=True)
P = mmlib.classify_file(src)[0]['P']; P = [(list(u), list(v), list(w)) for u, v, w in P]; n = len(P)
TGT = {(3*x+y, 3*y+z, 3*z+x) for x in range(3) for y in range(3) for z in range(3)}
mdl = cp_model.CpModel(); X = {}
dom = cp_model.Domain.FromValues(sorted({sg * 2**k for k in range(0, 2*S+1) for sg in (1, -1)}))
for t in range(n):
    for s in range(3):
        first = s < 2
        for e in range(9):
            if P[t][s][e] == 0: continue
            if first: X[(t, s, e)] = 2**S; first = False
            else: X[(t, s, e)] = mdl.NewIntVarFromDomain(dom, f'x{t}_{s}_{e}')
# ---- fix the diagonal torus: choose 6 free coordinates on which the effective torus action is unimodular ----
freek = [k for k, v in X.items() if not isinstance(v, int)]
firstu = {t: next(e for e in range(9) if P[t][0][e]) for t in range(n)}; firstv = {t: next(e for e in range(9) if P[t][1][e]) for t in range(n)}
def delta(gen, t, s, e):
    who, i = gen; r_, c_ = divmod(e, 3); z, x = divmod(e, 3)
    if who == 'X': return (1 if (s == 0 and r_ == i) else 0) - (1 if (s == 2 and x == i) else 0)
    if who == 'Y': return -(1 if (s == 0 and c_ == i) else 0) + (1 if (s == 1 and r_ == i) else 0)
    return -(1 if (s == 1 and c_ == i) else 0) + (1 if (s == 2 and z == i) else 0)
gens = [(w_, i) for w_ in 'XYZ' for i in range(3)]
A = np.zeros((9, len(freek)), dtype=np.int64)
for gi, gen in enumerate(gens):
    for ci, (t, s, e) in enumerate(freek):
        du = delta(gen, t, 0, firstu[t]); dv = delta(gen, t, 1, firstv[t]); d0 = delta(gen, t, s, e)
        A[gi, ci] = d0 - du if s == 0 else (d0 - dv if s == 1 else d0 + du + dv)
rkA = np.linalg.matrix_rank(A)
import itertools as _it
Ared = A[np.linalg.svd(A.astype(float))[0][:, :rkA].T.argmax(1)] if False else A
# greedy integer basis of the row space via HNF-like selection of independent rows
rows = []; 
for gi in range(9):
    if np.linalg.matrix_rank(A[rows + [gi]]) > len(rows): rows.append(gi)
B = A[rows]
fixcols = None; rng_ = np.random.default_rng(0)
cand = [ci for ci in range(len(freek)) if B[:, ci].any()]
for trial in range(20000):
    cols = sorted(rng_.choice(cand, size=len(rows), replace=False).tolist())
    d = round(np.linalg.det(B[:, cols].astype(float)))
    if abs(d) == 1: fixcols = cols; break
TORUS_FIXED = []
if fixcols is not None:
    for ci in fixcols:
        t, s, e = freek[ci]; a = next(x for x in P[t][0] if x); b = next(x for x in P[t][1] if x)
        val = P[t][s][e] / a if s == 0 else (P[t][s][e] / b if s == 1 else P[t][s][e] * a * b)
        mdl.Add(X[(t, s, e)] == int(val * 2**S)); TORUS_FIXED.append((t, s, e, str(val)))
print('torus rank', rkA, 'fixed coordinates', TORUS_FIXED, flush=True)
cells = {}
for t in range(n):
    u, v, w = P[t]
    for i in range(9):
        if not u[i]: continue
        for j in range(9):
            if not v[j]: continue
            for k in range(9):
                if w[k]: cells.setdefault((i, j, k), []).append(t)
assert TGT <= set(cells), 'pattern misses a needed cell'
nmul = 0
for c, ts in cells.items():
    terms = []
    for t in ts:
        i, j, k = c; fac = [X[(t, 0, i)], X[(t, 1, j)], X[(t, 2, k)]]
        const = 1; vs = []
        for z in fac:
            if isinstance(z, int): const *= z
            else: vs.append(z)
        if not vs: terms.append(const)
        elif len(vs) == 1: terms.append(const * vs[0])
        else:
            if len(vs) == 3:
                p2 = mdl.NewIntVar(-(2**(4*S)), 2**(4*S), ''); mdl.AddMultiplicationEquality(p2, vs[:2]); vs = [p2, vs[2]]; nmul += 1
            q = mdl.NewIntVar(-(2**(6*S)), 2**(6*S), ''); mdl.AddMultiplicationEquality(q, vs); nmul += 1; terms.append(const * q)
    mdl.Add(sum(terms) == (2**(3*S) if c in TGT else 0))
free = [v for v in X.values() if not isinstance(v, int)]
class CB(cp_model.CpSolverSolutionCallback):
    def __init__(s):
        super().__init__(); s.sols = []
    def on_solution_callback(s):
        s.sols.append({k: (v if isinstance(v, int) else s.Value(v)) for k, v in X.items()})
        if len(s.sols) % 500 == 1: print('solutions', len(s.sols), round(time.time()-t0), flush=True)
solver = cp_model.CpSolver(); solver.parameters.max_time_in_seconds = wall; solver.parameters.enumerate_all_solutions = True
solver.parameters.num_workers = 1
cb = CB(); t0 = time.time(); st = solver.Solve(mdl, cb); dt = time.time() - t0
sols = []
for sv in cb.sols:
    Q = [([F(0)]*9, [F(0)]*9, [F(0)]*9) for _ in range(n)]
    for (t, s, e), val in sv.items(): Q[t][s][e] = F(val, 2**S)
    sols.append(Q)
ver = [mmlib.valid_Q(Q) and mmlib.support(Q) == mmlib.support(P) for Q in sols]
# group modulo the diagonal torus: fingerprint = log2|x| and sign modulo the torus lattice (rational invariants)
coords = [(t, s, e) for t in range(n) for s in range(3) for e in range(9) if P[t][s][e] != 0]; nzc = {c: i for i, c in enumerate(coords)}
Tg = []
for i in range(3):
    vX = np.zeros(len(coords)); vY = vX.copy(); vZ = vX.copy()
    for (t, s, e), k in nzc.items():
        r_, c_ = divmod(e, 3); z, x = divmod(e, 3)
        if s == 0 and r_ == i: vX[k] += 1
        if s == 2 and x == i: vX[k] -= 1
        if s == 0 and c_ == i: vY[k] -= 1
        if s == 1 and r_ == i: vY[k] += 1
        if s == 1 and c_ == i: vZ[k] -= 1
        if s == 2 and z == i: vZ[k] += 1
    Tg += [vX, vY, vZ]
for t in range(n):
    for s1 in (0, 1):
        v = np.zeros(len(coords))
        for e in range(9):
            if (t, s1, e) in nzc: v[nzc[(t, s1, e)]] += 1
            if (t, 2, e) in nzc: v[nzc[(t, 2, e)]] -= 1
        Tg.append(v)
Tg = np.array(Tg); rk = np.linalg.matrix_rank(Tg); _, _, Vt = np.linalg.svd(Tg); INV = Vt[rk:]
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
def fp(Q):
    lg = np.array([np.log2(abs(float(Q[t][s][e]))) for t, s, e in coords]); sg = np.array([1 if Q[t][s][e] < 0 else 0 for t, s, e in coords], dtype=np.uint8)
    for row, c in zip(R2, PIV):
        if sg[c]: sg ^= row
    return tuple(np.round(INV @ lg, 6).tolist()) + tuple(sg.tolist())
classes = {}
for Q, ok in zip(sols, ver):
    if ok: classes.setdefault(fp(Q), []).append(Q)
m3 = {}
for k_, qs in classes.items():
    Q = qs[0]; key = mmlib.norm_p(mmlib.to_mod(Q, 3), 3); m3.setdefault(key, []).append(k_)
reps = []
for ci, (k_, qs) in enumerate(classes.items()):
    fn = os.path.join(outdir, f'class{ci:03d}.txt')
    with open(fn, 'w') as f:
        f.write(f'{n}\n'); [f.write(' '.join(str(x) for x in u+v+w) + '\n') for u, v, w in qs[0]]
    reps.append(dict(file=os.path.basename(fn), n_normalised_solutions=len(qs), coeffs=sorted({str(x) for t in qs[0] for f_ in t for x in f_ if x}, key=lambda z: F(z))))
out = dict(source=src, S=S, torus_rank=int(rkA), torus_fixed=TORUS_FIXED, status=solver.StatusName(st), complete=(solver.StatusName(st) == 'OPTIMAL'), sec=round(dt, 1),
           free_vars=len(free), multiplications=nmul, cells=len(cells), solutions=len(sols), verified=sum(ver),
           torus_classes=len(classes), mod3_images=len(m3), reps=reps)
json.dump(out, open(os.path.join(outdir, 'summary.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'reps'}), flush=True)
