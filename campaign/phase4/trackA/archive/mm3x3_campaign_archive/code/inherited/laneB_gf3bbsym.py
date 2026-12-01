"""Backbone-guided exact check WITH the mirror symmetry imposed on the freed products (mod 3, budget on total support).
Usage: python3 gf3bbsym.py budget "a,b;c,d;..."  (pairs to free, plus the 3 self-mirror products)"""
import sys, time, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import gf3lns as G
S = G.load3("ours138_mod3.txt"); pi = list(map(int, open("pi.txt").read().split())); mp = list(map(int, open("mirror_map.txt").read().split()))
selfm = [t for t in range(23) if pi[t] == t]
pairs = [tuple(sorted((int(a), int(b)))) for a, b in (p.split(",") for p in sys.argv[2].split(";"))]; budget = int(sys.argv[1])
idx = sorted(set(selfm) | {x for p in pairs for x in p}); fixed = [S[i] for i in range(23) if i not in idx]; m = len(idx)
pos = {t: n for n, t in enumerate(idx)}
# build the gf3lns CNF by re-implementing solve with symmetry clauses
TGT = G.TGT; pool = IDPool(); C = []
A = [[pool.id(("a", t, c)) for c in range(27)] for t in range(m)]; B = [[pool.id(("b", t, c)) for c in range(27)] for t in range(m)]
for t in range(m):
    for c in range(27): C.append([-A[t][c], -B[t][c]])
    for s in range(3): C.append([A[t][9*s+c] for c in range(9)] + [B[t][9*s+c] for c in range(9)])
# mirror: position p=27*slot+c -> mp[p]; both freed -> equal values
for n, t in enumerate(idx):
    for c in range(27):
        q = mp[27*t + c]; t2, c2 = q // 27, q % 27
        if t2 in pos and (t2, c2) > (t, c) or (t2 == t and c2 > c):
            n2 = pos[t2]; C.extend([[-A[n][c], A[n2][c2]], [A[n][c], -A[n2][c2]], [-B[n][c], B[n2][c2]], [B[n][c], -B[n2][c2]]])
def nz(t, c):
    z = pool.id(("z", t, c)); C.extend([[-z, A[t][c], B[t][c]], [z, -A[t][c]], [z, -B[t][c]]]); return z
Z = [[nz(t, c) for c in range(27)] for t in range(m)]
for (i, j, k), tg in TGT.items():
    const = sum(f[i]*f[9+j]*f[18+k] for f in fixed) % 3
    st = [pool.id(("s", i, j, k, 0, r)) for r in range(3)]; C.append([st[const]]); [C.append([-st[r]]) for r in range(3) if r != const]
    for t in range(m):
        zu, zv, zw = Z[t][i], Z[t][9+j], Z[t][18+k]; bu, bv, bw = B[t][i], B[t][9+j], B[t][18+k]
        nn = pool.id(("n", t, i, j, k)); C.extend([[-nn, zu], [-nn, zv], [-nn, zw], [nn, -zu, -zv, -zw]])
        sg = pool.id(("g", t, i, j, k))
        for x, y, w in itertools.product([0, 1], repeat=3):
            lits = [bu if x else -bu, bv if y else -bv, bw if w else -bw]; C.append([-l for l in lits] + ([sg] if (x+y+w) % 2 else [-sg]))
        p_ = pool.id(("p", t, i, j, k)); q_ = pool.id(("q", t, i, j, k))
        C.extend([[-p_, nn], [-p_, -sg], [p_, -nn, sg], [-q_, nn], [-q_, sg], [q_, -nn, -sg]])
        nst = [pool.id(("s", i, j, k, t+1, r)) for r in range(3)]
        for r in range(3): C.append([-st[r], p_, q_, nst[r]]); C.append([-st[r], -p_, nst[(r+1) % 3]]); C.append([-st[r], -q_, nst[(r+2) % 3]])
        C.append(nst); [C.append([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r+1, 3)]; st = nst
    C.append([st[tg]])

# --- symmetry breaking: freed pairs are interchangeable -> lex order on pair representatives (smaller slot id);
#     freed self-mirror slots with equal pattern blocks are interchangeable -> lex order too.
def lex_le(xs, ys):
    e_prev = None
    for x, y in zip(xs, ys):
        e = pool.id(("lex", x, y))
        if e_prev is None: C.append([-x, y]); C.extend([[-e, -x, y], [-e, x, -y], [e, x, y], [e, -x, -y]])
        else:
            C.append([-e_prev, -x, y]); C.extend([[-e, e_prev], [-e, -x, y], [-e, x, -y], [e, -e_prev, x, y], [e, -e_prev, -x, -y]])
        e_prev = e
vec = lambda t: [A[pos[t]][c] for c in range(27)] + [B[pos[t]][c] for c in range(27)]
reps = [p[0] for p in pairs]
for r1, r2 in zip(reps, reps[1:]): lex_le(vec(r1), vec(r2))
import os
MAXSHAPE = int(os.environ.get("MAXSHAPE", "0"))   # optional shape law: <= MAXSHAPE nonzeros per factor of every FREED product
if MAXSHAPE:
    for t in range(m):
        for sblk in range(3):
            C += CardEnc.atmost(lits=[Z[t][9*sblk+e] for e in range(9)], bound=MAXSHAPE, vpool=pool, encoding=EncType.seqcounter).clauses
lits = [l for t in range(m) for c in range(27) for l in (A[t][c], B[t][c])]
C += CardEnc.atmost(lits=lits, bound=budget - G.sup(fixed), vpool=pool, encoding=EncType.seqcounter).clauses
selfpos = [(t, 18+e) for t in selfm for e in (0, 5, 7)]  # 9 self-mirror positions (W e in {0,5,7})
pattern = sys.argv[3] if len(sys.argv) > 3 else None
if pattern:
    for (t, c), ch in zip(selfpos, pattern):
        C.append([Z[pos[t]][c]] if ch == "1" else [-Z[pos[t]][c]])
if pattern:
    blocks = [pattern[0:3], pattern[3:6], pattern[6:9]]
    for (t1, b1), (t2, b2) in zip(zip(selfm, blocks), list(zip(selfm, blocks))[1:]):
        if b1 == b2: lex_le(vec(t1), vec(t2))
tmo = int(sys.argv[4]) if len(sys.argv) > 4 else 0
t0 = time.time(); print(f"SYM{' MAXSHAPE='+str(MAXSHAPE) if MAXSHAPE else ''}: freeing {idx}, budget for them {budget - G.sup(fixed)}, {pool.top} vars {len(C)} clauses", flush=True)
with Solver(name="cadical153", bootstrap_with=C) as s:
    if tmo:
        import threading
        tm = threading.Timer(tmo, s.interrupt); tm.start(); r = s.solve_limited(expect_interrupt=True); tm.cancel()
    else: r = s.solve()
    dt = time.time() - t0
    if r is None: print(f"TIMEOUT {dt:.0f}s"); sys.exit(2)
    if not r: print(f"UNSAT (symmetric) in {dt:.0f}s"); sys.exit(1)
    mdl = set(l for l in s.get_model() if l > 0)
new = [tuple(1 if A[t][c] in mdl else (2 if B[t][c] in mdl else 0) for c in range(27)) for t in range(m)]
T = fixed + new; assert G.valid3(T); print(f"SAT support {G.sup(T)} in {dt:.0f}s"); open(f"gf3bbsym_s{G.sup(T)}.txt", "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
