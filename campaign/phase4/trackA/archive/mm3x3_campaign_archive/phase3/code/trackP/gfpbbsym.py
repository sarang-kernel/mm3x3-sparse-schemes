"""Exact mod-p SAT over MIRROR-SYMMETRIC neighbourhoods of a scheme (the missing p != 3 + symmetry solver).

Generalises gf3bbsym.py (mod 3, unscaled mirror) using the encoding of gfplns.py (general p, one-hot values,
mod-p counters per identity).  The symmetry imposed is the SCALED mirror

    x[mirror(q)] == lambda(q) * x[q]   (mod p)

which is the correct form at every prime.  The unscaled condition x[mirror(q)] == x[q] used by gf3bbsym.py is
the special case lambda == 1, valid only mod 3 (the multiplier is lambda = (-2)^k and -2 == 1 mod 3), which is
why imposing it at p != 3 excludes the 138 and empties the search space.

Freed slots are a mirror-closed set: the self-mirror products (derived from mirror_map.txt) plus the chosen
mirrored pairs.  BOTH members of each pair get their own variables and are tied together by the lambda
equality clauses, so the Brent-identity encoding is exactly gfplns' and needs no weighting.

Usage: python3 gfpbbsym.py P scheme_modp.txt budget "18,21;8,10" [lambda.txt] [MAXSHAPE]
       pairs may be "" to free only the self-mirror products.
"""
import sys, itertools, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import lns, os
TGT = lns.TGT
FREEW = os.environ.get("FREEW") == "1"

def loadp(path, p):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(v % p for v in r) for r in rows]

def validp(S, p):
    return all(sum(t[i] * t[9 + j] * t[18 + k] for t in S) % p == tg for (i, j, k), tg in TGT.items())

sup = lambda S: sum(1 for t in S for v in t if v)

def solve_sym(p, S, freed, mp, lam, budget, maxshape=None):
    """freed: mirror-closed list of slot indices. Returns the full 23-product scheme or None."""
    fixed_idx = [t for t in range(23) if t not in freed]
    fixed = [S[t] for t in fixed_idx]
    pool = IDPool(); C = []
    pos = {t: i for i, t in enumerate(freed)}
    X = [[[pool.id(("x", t, c, v)) for v in range(p)] for c in range(27)] for t in freed]
    for a in range(len(freed)):
        for c in range(27):
            vs = X[a][c][1:]
            C.extend([[-u, -w] for u, w in itertools.combinations(vs, 2)])
            C.append([X[a][c][0]] + vs)
            C.extend([[-X[a][c][0], -v] for v in vs])
        for s in range(3):
            lits = [-X[a][9 * s + c][0] for c in range(9)]
            C.append(lits)                                            # factor nonzero
            if maxshape is not None:
                C += CardEnc.atmost(lits=lits, bound=maxshape, vpool=pool,
                                    encoding=EncType.seqcounter).clauses
    # scaled-mirror equalities, covering self-mirror slots (t2 == t) and pairs alike
    nlink = 0
    for t in freed:
        for c in range(27):
            q = 27 * t + c
            r = mp[q]; t2, c2 = r // 27, r % 27
            assert t2 in pos, "freed set is not mirror-closed"
            L = lam[q] % p
            assert L != 0
            if FREEW and t2 == t and c >= 18:          # gauge-free: on W of self-mirror products only the zero pattern is tied (any unit multiplier)
                C.append([-X[pos[t]][c][0], X[pos[t2]][c2][0]]); C.append([X[pos[t]][c][0], -X[pos[t2]][c2][0]])
            else:
                for v in range(p):
                    C.append([-X[pos[t]][c][v], X[pos[t2]][c2][(L * v) % p]])
            nlink += 1
    for (i, j, k), tg in TGT.items():
        const = sum(f[i] * f[9 + j] * f[18 + k] for f in fixed) % p
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(p)]
        C.append([st[const]]); C.extend([[-st[r]] for r in range(p) if r != const])
        for a in range(len(freed)):
            cu, cv, cw = X[a][i], X[a][9 + j], X[a][18 + k]
            pv = [pool.id(("pv", a, i, j, k, r)) for r in range(p)]
            C.append(pv); C.extend([[-pv[u], -pv[w]] for u, w in itertools.combinations(range(p), 2)])
            C.extend([[-cu[0], pv[0]], [-cv[0], pv[0]], [-cw[0], pv[0]]])
            for u, w, z in itertools.product(range(1, p), repeat=3):
                C.append([-cu[u], -cv[w], -cw[z], pv[(u * w * z) % p]])
            nst = [pool.id(("s", i, j, k, a + 1, r)) for r in range(p)]
            for r in range(p):
                for d in range(p):
                    C.append([-st[r], -pv[d], nst[(r + d) % p]])
            C.append(nst); C.extend([[-nst[u], -nst[w]] for u, w in itertools.combinations(range(p), 2)])
            st = nst
        C.append([st[tg]])
    lits = [-X[a][c][0] for a in range(len(freed)) for c in range(27)]
    C += CardEnc.atmost(lits=lits, bound=budget - sup(fixed), vpool=pool,
                        encoding=EncType.seqcounter).clauses
    with Solver(name="cadical153", bootstrap_with=C) as s:
        if not s.solve():
            return None
        mdl = set(l for l in s.get_model() if l > 0)
    out = list(S)
    for a, t in enumerate(freed):
        out[t] = tuple(next(v for v in range(p) if X[a][c][v] in mdl) for c in range(27))
    return out

if __name__ == "__main__":
    p = int(sys.argv[1]); S = loadp(sys.argv[2], p); budget = int(sys.argv[3])
    pairspec = sys.argv[4].strip()
    lampath = sys.argv[5] if len(sys.argv) > 5 else None
    maxshape = int(sys.argv[6]) if len(sys.argv) > 6 else None
    mp = list(map(int, open("mirror_map.txt").read().split()))
    lam = [int(x) % p for x in open(lampath).read().split()] if lampath else [1] * 621
    assert all(mp[mp[q]] == q for q in range(621))
    assert all((lam[q] * lam[mp[q]]) % p == 1 for q in range(621)), "lambda is not an involution mod p"
    assert validp(S, p), "input scheme is not valid mod p"
    assert all(S[mp[27 * t + c] // 27][mp[27 * t + c] % 27] == (lam[27 * t + c] * S[t][c]) % p
               for t in range(23) for c in range(27)), "input scheme does not satisfy the scaled mirror"
    selfm = [t for t in range(23) if mp[27 * t] // 27 == t]
    freed = list(selfm)
    for chunk in (pairspec.split(";") if pairspec else []):
        a, b = (int(x) for x in chunk.split(","))
        freed += [a, b]
    freed = sorted(set(freed))
    t0 = time.time()
    R = solve_sym(p, S, freed, mp, lam, budget, maxshape)
    el = time.time() - t0
    tag = f"p={p} budget={budget} freed={freed} shape={maxshape}"
    if R is None:
        print(f"UNSAT  {tag}  [{el:.0f}s]", flush=True)
    else:
        assert validp(R, p), "solver returned an invalid scheme"
        s = sup(R)
        fn = f"gf{p}bbsym_s{s}_{'-'.join(map(str, freed))}.txt"
        open(fn, "w").write("23\n" + "".join(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n" for t in R))
        print(f"SAT support {s}  {tag}  [{el:.0f}s] -> {fn}", flush=True)
