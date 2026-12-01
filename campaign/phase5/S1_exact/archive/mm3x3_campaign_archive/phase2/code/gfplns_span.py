"""Exact mod-p neighbourhood solver with loss-free symmetry breaking and span restriction (general-p port of gf3lns_span).
Keep 23-m products fixed (mod p); rebuild m products so all 729 identities hold mod p with total support <= budget.
Module: solve(p, fixed, m, budget, spans=None) -> list of m 27-tuples (values 0..p-1) or None.
spans[s] = basis (list of 9-vectors mod p) of the slot-s column space of the residual, or None (only sound when rank == m)."""
import sys, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import lns
TGT = lns.TGT
def loadp(path, p):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(v % p for v in r) for r in rows]
def validp(S, p): return all(sum(t[i] * t[9 + j] * t[18 + k] for t in S) % p == tg for (i, j, k), tg in TGT.items())
sup = lambda S: sum(1 for t in S for v in t if v)
def rank_basis(rows, p):
    M = [[x % p for x in r] for r in rows]; r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c]), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]; inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]: f = M[i][c]; M[i] = [(a - f * b) % p for a, b in zip(M[i], M[r])]
        r += 1
    return M[:r]
def spans_for(terms, m, p):
    """terms: list of (coef, 27-vector).  Residual R = sum coef*u(x)v(x)w.  Returns per-slot basis if slot flattening has rank m."""
    sp = []
    for s in range(3):
        a, b = (s + 1) % 3, (s + 2) % 3
        cols = [[sum(cf * f[9 * s + e] * f[9 * a + q1] * f[9 * b + q2] for cf, f in terms) % p for e in range(9)] for q1 in range(9) for q2 in range(9)]
        basis = rank_basis(cols, p); sp.append(basis if len(basis) == m else None)
    return sp
def krank(vecs, p):
    """Kruskal rank of a list of vectors mod p: largest k such that every k of them are independent."""
    n = len(vecs); k = 0
    for kk in range(1, n + 1):
        if all(len(rank_basis([vecs[i] for i in sub], p)) == kk for sub in itertools.combinations(range(n), kk)): k = kk
        else: break
    return k
def kruskal_unique(freed, p):
    m = len(freed)
    return sum(krank([f[9 * s:9 * s + 9] for f in freed], p) for s in range(3)) >= 2 * m + 2
def solve(p, fixed, m, budget, spans=None, solver_name="cadical153"):
    pool = IDPool(); C = []
    X = [[[pool.id(("x", t, c, v)) for v in range(p)] for c in range(27)] for t in range(m)]
    Z = [[-X[t][c][0] for c in range(27)] for t in range(m)]            # Z true <=> coefficient nonzero
    for t in range(m):
        for c in range(27):
            C.append(X[t][c]); [C.append([-a, -b]) for a, b in itertools.combinations(X[t][c], 2)]
        for s in range(3): C.append([Z[t][9 * s + c] for c in range(9)])   # factor nonzero
    # symmetry breaking (1): first nonzero entry of the U and V factors is 1
    for t in range(m):
        for off in (0, 9):
            for c in range(9):
                for v in range(2, p): C.append([-X[t][off + c][v]] + [Z[t][off + c2] for c2 in range(c)])
    # (2): order the freed products by the position of the first nonzero U entry
    for t in range(m - 1):
        for c in range(9):
            for c1 in range(c):
                C.append([-Z[t][c]] + [Z[t][c2] for c2 in range(c)] + [-Z[t + 1][c1]] + [Z[t + 1][c2] for c2 in range(c1)])
    for (i, j, k), tg in TGT.items():
        const = sum(f[i] * f[9 + j] * f[18 + k] for f in fixed) % p
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(p)]
        C.append([st[const]]); [C.append([-st[r]]) for r in range(p) if r != const]
        for t in range(m):
            cu, cv, cw = X[t][i], X[t][9 + j], X[t][18 + k]
            pv = [pool.id(("pv", t, i, j, k, r)) for r in range(p)]
            C.append(pv); [C.append([-pv[a], -pv[b]]) for a, b in itertools.combinations(range(p), 2)]
            C.extend([[-cu[0], pv[0]], [-cv[0], pv[0]], [-cw[0], pv[0]]])
            for a, b, c in itertools.product(range(1, p), repeat=3): C.append([-cu[a], -cv[b], -cw[c], pv[(a * b * c) % p]])
            nst = [pool.id(("s", i, j, k, t + 1, r)) for r in range(p)]
            for r in range(p):
                for d in range(p): C.append([-st[r], -pv[d], nst[(r + d) % p]])
            C.append(nst); [C.append([-nst[a], -nst[b]]) for a, b in itertools.combinations(range(p), 2)]
            st = nst
        C.append([st[tg]])
    if spans:
        for s, basis in enumerate(spans):
            if basis is None: continue
            for t in range(m):
                cq = [[pool.id(("c", s, t, q, v)) for v in range(p)] for q in range(len(basis))]
                for q in range(len(basis)): C.append(cq[q]); [C.append([-a, -b]) for a, b in itertools.combinations(cq[q], 2)]
                for e in range(9):
                    st = [pool.id(("ls", s, t, e, 0, r)) for r in range(p)]; C.append([st[0]]); [C.append([-st[r]]) for r in range(1, p)]
                    for q, bvec in enumerate(basis):
                        coef = bvec[e] % p
                        if coef == 0: continue
                        nst = [pool.id(("ls", s, t, e, q + 1, r)) for r in range(p)]
                        for r in range(p):
                            for v in range(p): C.append([-st[r], -cq[q][v], nst[(r + coef * v) % p]])
                        C.append(nst); [C.append([-nst[a], -nst[b]]) for a, b in itertools.combinations(range(p), 2)]
                        st = nst
                    for r in range(p): C.append([-st[r], X[t][9 * s + e][r]])
    lits = [Z[t][c] for t in range(m) for c in range(27)]
    C += CardEnc.atmost(lits=lits, bound=budget, vpool=pool, encoding=EncType.seqcounter).clauses
    with Solver(name=solver_name, bootstrap_with=C) as s:
        if not s.solve(): return None
        mdl = set(l for l in s.get_model() if l > 0)
    return [tuple(next(v for v in range(p) if X[t][c][v] in mdl) for c in range(27)) for t in range(m)]
