"""Exact mod-p neighbourhood solver (SAT), generalising gf3lns.  Coefficients one-hot over 1..p-1; each product value per cell
is one-hot over 0..p-1; each identity is a mod-p counter over the freed products.
Usage: python3 gfplns.py p scheme_modp.txt m ntrials budget seed      (module: solve(p, fixed, m, budget))"""
import sys, itertools, random, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import lns
TGT = lns.TGT
def loadp(path, p):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(v % p for v in r) for r in rows]
def validp(S, p): return all(sum(t[i]*t[9+j]*t[18+k] for t in S) % p == tg for (i, j, k), tg in TGT.items())
sup = lambda S: sum(1 for t in S for v in t if v)
def solve(p, fixed, m, budget):
    pool = IDPool(); C = []
    X = [[[pool.id(("x", t, c, v)) for v in range(p)] for c in range(27)] for t in range(m)]   # X[t][c][v]: coeff == v (v>=1)
    for t in range(m):
        for c in range(27):
            vs = X[t][c][1:]; [C.append([-a, -b]) for a, b in itertools.combinations(vs, 2)]
            C.append([X[t][c][0]] + vs); C.extend([[-X[t][c][0], -v] for v in vs])   # X0 <=> none of the others (X0 = zero)
        for s in range(3): C.append([-X[t][9*s+c][0] for c in range(9)])          # factor nonzero
    # --- symmetry breaking (loss-free); nonzero(t,c) == -X[t][c][0] ---------------------------------------
    # (1) rescaling (a*u, b*v, w/(ab)): first nonzero entry of the U factor and of the V factor equals 1.
    for t in range(m):
        for off in (0, 9):
            for c in range(9):
                for v in range(2, p):
                    C.append([-X[t][off + c][v]] + [-X[t][off + c2][0] for c2 in range(c)])
    # (2) unordered multiset of freed products: sort by position of the first nonzero U entry.
    for t in range(m - 1):
        for c in range(9):
            for c1 in range(c):
                C.append([X[t][c][0]] + [-X[t][c2][0] for c2 in range(c)] + [X[t + 1][c1][0]] + [-X[t + 1][c2][0] for c2 in range(c1)])
    for (i, j, k), tg in TGT.items():
        const = sum(f[i]*f[9+j]*f[18+k] for f in fixed) % p
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(p)]
        C.append([st[const]]); [C.append([-st[r]]) for r in range(p) if r != const]
        for t in range(m):
            cu, cv, cw = X[t][i], X[t][9+j], X[t][18+k]
            pv = [pool.id(("pv", t, i, j, k, r)) for r in range(p)]
            C.append(pv); [C.append([-pv[a], -pv[b]]) for a, b in itertools.combinations(range(p), 2)]
            C.extend([[-cu[0], pv[0]], [-cv[0], pv[0]], [-cw[0], pv[0]]])
            for a, b, c in itertools.product(range(1, p), repeat=3):
                C.append([-cu[a], -cv[b], -cw[c], pv[(a*b*c) % p]])
            nst = [pool.id(("s", i, j, k, t+1, r)) for r in range(p)]
            for r in range(p):
                for d in range(p): C.append([-st[r], -pv[d], nst[(r+d) % p]])
            C.append(nst); [C.append([-nst[a], -nst[b]]) for a, b in itertools.combinations(range(p), 2)]
            st = nst
        C.append([st[tg]])
    lits = [-X[t][c][0] for t in range(m) for c in range(27)]
    C += CardEnc.atmost(lits=lits, bound=budget, vpool=pool, encoding=EncType.seqcounter).clauses
    with Solver(name="cadical153", bootstrap_with=C) as s:
        if not s.solve(): return None
        mdl = set(l for l in s.get_model() if l > 0)
    return [tuple(next(v for v in range(p) if X[t][c][v] in mdl) for c in range(27)) for t in range(m)]
if __name__ == "__main__":
    p = int(sys.argv[1]); S = loadp(sys.argv[2], p); m = int(sys.argv[3]); n = int(sys.argv[4]); budget = int(sys.argv[5]); seed = int(sys.argv[6])
    rng = random.Random(seed); assert validp(S, p); t0 = time.time(); found = 0
    for trial in range(n):
        idx = sorted(rng.sample(range(23), m)); fixed = [S[i] for i in range(23) if i not in idx]
        new = solve(p, fixed, m, budget - sup(fixed))
        if new is not None:
            T = fixed + new; assert validp(T, p); found += 1
            print(f"trial {trial} {idx}: SAT -> support {sup(T)}", flush=True)
            open(f"gf{p}lns_s{sup(T)}_{seed}_{trial}.txt", "w").write("23\n" + "".join(" ".join(str(v if v <= p//2 else v-p) for v in t) + "\n" for t in T))
        else: print(f"trial {trial} {idx}: UNSAT [{time.time()-t0:.0f}s]", flush=True)
    print(f"done {n} trials p={p} m={m} budget={budget}: {found} SAT, {time.time()-t0:.0f}s")
