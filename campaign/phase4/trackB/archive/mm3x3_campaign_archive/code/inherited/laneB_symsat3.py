"""Exact GLOBAL mod-3 SAT for mirror-symmetric schemes with a planted core (all 23 products free except the core).
Position p = 27t+9s+e carries value in {0,1,2} encoded as (a_p: ==1, b_p: ==2).  Mirror: value(mp[p]) == value(p).
Weighted support: self-mirror positions weigh 1, mirrored pairs weigh 2.
Usage: python3 symsat3.py core.txt budget [map] [timeout_s]   -> SAT (writes scheme) / UNSAT / TIMEOUT"""
import sys, itertools, time, signal
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import t3

def build(core_path, budget, map_path="mirror_map.txt"):
    mp = list(map(int, open(map_path).read().split()))
    core = {}
    for l in open(core_path):
        if not l.strip(): continue
        t, s, e, v = map(int, l.split()); p = 27*t+9*s+e; core[p] = 1; core[mp[p]] = 1
    pool = IDPool(); C = []
    rep = [min(p, mp[p]) for p in range(621)]
    A = {}; B = {}
    for p in range(621):
        if rep[p] == p:
            A[p] = pool.id(("a", p)); B[p] = pool.id(("b", p)); C.append([-A[p], -B[p]])
            if p in core: C.append([A[p]])   # planted 1
    a = lambda p: A[rep[p]]; b = lambda p: B[rep[p]]
    Z = {}
    for p in range(621):
        if rep[p] == p:
            z = pool.id(("z", p)); Z[p] = z; C.extend([[-z, A[p], B[p]], [z, -A[p]], [z, -B[p]]])
    z = lambda p: Z[rep[p]]
    for t in range(23):  # every factor nonzero (rank exactly 23)
        for s in range(3): C.append([a(27*t+9*s+e) for e in range(9)] + [b(27*t+9*s+e) for e in range(9)])
    for i, j, k in itertools.product(range(9), repeat=3):
        tg = int(t3.TGT[i, j, k])
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(3)]
        C.append([st[0]]); C.append([-st[1]]); C.append([-st[2]])
        for t in range(23):
            pu, pv, pw = 27*t+i, 27*t+9+j, 27*t+18+k
            n = pool.id(("n", t, i, j, k)); C.extend([[-n, z(pu)], [-n, z(pv)], [-n, z(pw)], [n, -z(pu), -z(pv), -z(pw)]])
            sg = pool.id(("g", t, i, j, k)); bu, bv, bw = b(pu), b(pv), b(pw)
            for x, y, w in itertools.product([0, 1], repeat=3):
                lits = [bu if x else -bu, bv if y else -bv, bw if w else -bw]
                C.append([-l for l in lits] + ([sg] if (x + y + w) % 2 else [-sg]))
            p_ = pool.id(("p", t, i, j, k)); q_ = pool.id(("q", t, i, j, k))
            C.extend([[-p_, n], [-p_, -sg], [p_, -n, sg], [-q_, n], [-q_, sg], [q_, -n, -sg]])
            nst = [pool.id(("s", i, j, k, t+1, r)) for r in range(3)]
            for r in range(3):
                C.append([-st[r], p_, q_, nst[r]]); C.append([-st[r], -p_, nst[(r+1) % 3]]); C.append([-st[r], -q_, nst[(r+2) % 3]])
            C.append(nst); [C.append([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r+1, 3)]
            st = nst
        C.append([st[tg]])
    lits = []
    for p in range(621):
        if rep[p] == p:
            lits.append(Z[p])
            if mp[p] != p:  # weight 2: add a copy
                z2 = pool.id(("z2", p)); C.extend([[-z2, Z[p]], [z2, -Z[p]]]); lits.append(z2)
    C += CardEnc.atmost(lits=lits, bound=budget, vpool=pool, encoding=EncType.seqcounter).clauses
    return C, A, B, rep, pool

def decode(model, A, B, rep):
    m = set(l for l in model if l > 0); vals = []
    for p in range(621):
        r = rep[p]; vals.append(1 if A[r] in m else (2 if B[r] in m else 0))
    return vals

if __name__ == "__main__":
    core, budget = sys.argv[1], int(sys.argv[2]); mpath = sys.argv[3] if len(sys.argv) > 3 else "mirror_map.txt"
    tmo = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    t0 = time.time(); C, A, B, rep, pool = build(core, budget, mpath)
    print(f"encoded: {pool.top} vars, {len(C)} clauses, {time.time()-t0:.1f}s", flush=True)
    with Solver(name="cadical153", bootstrap_with=C) as s:
        if tmo:
            def stop(*_): s.interrupt()
            signal.signal(signal.SIGALRM, stop); signal.alarm(int(tmo))
            res = s.solve_limited(expect_interrupt=True); signal.alarm(0)
        else: res = s.solve()
        dt = time.time() - t0
        if res is None: print(f"TIMEOUT after {dt:.0f}s"); sys.exit(2)
        if not res: print(f"UNSAT ({core}, budget {budget}, {dt:.0f}s)"); sys.exit(1)
        vals = decode(s.get_model(), A, B, rep)
    import numpy as np
    X = np.array(vals).reshape(23, 27); U, V, W = X[:, :9], X[:, 9:18], X[:, 18:]
    assert t3.valid_modp(U, V, W, 3); sup = t3.support(U, V, W)
    out = f"symsat_{core.split('/')[-1].replace('.txt','')}_s{sup}.txt"
    t3.save_txt(out, np.where(U == 2, -1, U), np.where(V == 2, -1, V), np.where(W == 2, -1, W))
    print(f"SAT: support {sup} -> {out} ({dt:.0f}s)")
