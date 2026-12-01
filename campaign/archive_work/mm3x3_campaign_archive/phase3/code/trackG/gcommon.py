"""Track G: global, unplanted, support-bounded SAT encoder for rank-23 bilinear 3x3 matmul schemes mod p.
Conventions: u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C.
Identity (i,j,k) over indices 0..8 : sum_t u_t[i] v_t[j] w_t[k] == TGT[i,j,k]  (mod p).
All 23 products free; coefficients one-hot over F_p; 729 identities as sequential mod-p counters;
support <= B via seqcounter; loss-free symmetry breaking: per-product rescaling gauge (first nonzero of U and of V is 1,
p>=3 only), each factor nonzero, products in non-decreasing lexicographic order of their 27-digit (U,V,W) vector.
Streamliners (NOT loss-free, label results): shape cap (each factor <= 3 nonzeros); shape multiset (counts of sorted (|u|,|v|,|w|)).
"""
import itertools
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

R = 23

def target(i, j, k):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    return int(ak == bi and cr == ai and cc == bj)

TGT = {(i, j, k): target(i, j, k) for i, j, k in itertools.product(range(9), repeat=3)}

def onehot(C, lits):
    C.append(list(lits))
    for a, b in itertools.combinations(lits, 2): C.append([-a, -b])

def build(p, B, flip=None, shape_cap=None, shape_multiset=None, cube=None, r=R, lex=True, gauge=True, fixed=None, order="lex", counting=False):
    """Return (clauses, X, pool) where X[t][c][v] is the one-hot variable for product t, coefficient c, value v.
    flip: (i,j,k) cell whose target is replaced by (1 - TGT) (soundness test).
    shape_cap: int, each factor has at most shape_cap nonzeros (streamliner).
    shape_multiset: dict {sorted shape tuple: count} (streamliner), counts must sum to r.
    cube: dict with optional keys 'u0','v0','w0' (exact factor sizes of product 0) or 'pat0' (set of U indices of product 0 that are nonzero; others zero).
    fixed: dict {t: 27-tuple} of products forced to given values (calibration only).  Note (2 November 2026): when fixed
    is given, the gauge and lex clauses below are disabled for all products, not only for the fixed ones; the
    docstring said "for those".  The code was run as it stands."""
    pool = IDPool(); C = []
    X = [[[pool.id(("x", t, c, v)) for v in range(p)] for c in range(27)] for t in range(r)]
    Z = [[-X[t][c][0] for c in range(27)] for t in range(r)]          # Z true <=> coefficient nonzero
    for t in range(r):
        for c in range(27): onehot(C, X[t][c])
        for s in range(3): C.append([Z[t][9 * s + c] for c in range(9)])   # factor nonzero
    if fixed:
        for t, vec in fixed.items():
            for c in range(27): C.append([X[t][c][vec[c] % p]])
    if gauge and p >= 3 and not fixed:   # (1) first nonzero entry of U and of V is 1
        for t in range(r):
            for off in (0, 9):
                for c in range(9):
                    for v in range(2, p): C.append([-X[t][off + c][v]] + [Z[t][off + c2] for c2 in range(c)])
    N = None
    if order == "shape" or shape_multiset is not None or cube is not None or counting:
        N = [[count_vars(C, pool, [Z[t][9 * s + c] for c in range(9)], ("n", t, s)) for s in range(3)] for t in range(r)]
    if order == "shape":   # total support per product, exact unary
        ST = [count_vars(C, pool, [Z[t][c] for c in range(27)], ("st", t)) for t in range(r)]
    if lex and not fixed:   # (2) product t <= product t+1: order "lex": lexicographic on the 27 digits (0 < 1 < ... < p-1);
        # order "shape": by (support, |u|, |v|, |w|) first, ties broken by the 27-digit lex order.  Both are loss-free (sorting).
        for t in range(r - 1):
            eq = pool.id(("eq", t, 0)); C.append([eq])
            if order == "shape":
                for key, A1, A2 in (("S", ST[t], ST[t + 1]), ("u", N[t][0], N[t + 1][0]), ("v", N[t][1], N[t + 1][1]), ("w", N[t][2], N[t + 1][2])):
                    n = len(A1); neq = pool.id(("eqk", t, key))
                    for a in range(n):
                        for b in range(a): C.append([-eq, -A1[a], -A2[b]])
                        C.append([-eq, -A1[a], -A2[a], neq])
                    eq = neq
            for c in range(27):
                for a in range(p):
                    for b in range(a): C.append([-eq, -X[t][c][a], -X[t + 1][c][b]])
                if c < 26:
                    neq = pool.id(("eq", t, c + 1))
                    for v in range(p): C.append([-eq, -X[t][c][v], -X[t + 1][c][v], neq])
                    eq = neq
    # identities as mod-p counters
    COV = [[] for _ in range(r)]      # per product: literals 'covers target cell'
    for (i, j, k), tg in TGT.items():
        if flip is not None and (i, j, k) == tuple(flip): tg = (1 - tg) % p
        st = [pool.id(("s", i, j, k, 0, q)) for q in range(p)]
        C.append([st[0]]); [C.append([-st[q]]) for q in range(1, p)]
        pvs = []
        for t in range(r):
            cu, cv, cw = X[t][i], X[t][9 + j], X[t][18 + k]
            pv = [pool.id(("pv", t, i, j, k, q)) for q in range(p)]
            onehot(C, pv); pvs.append(pv)
            C.extend([[-cu[0], pv[0]], [-cv[0], pv[0]], [-cw[0], pv[0]]])
            for a, b, c in itertools.product(range(1, p), repeat=3): C.append([-cu[a], -cv[b], -cw[c], pv[(a * b * c) % p]])
            nst = [pool.id(("s", i, j, k, t + 1, q)) for q in range(p)]
            for q in range(p):
                for d in range(p): C.append([-st[q], -pv[d], nst[(q + d) % p]])
            onehot(C, nst); st = nst
        C.append([st[tg]])
        if tg:
            C.append([pv[q] for pv in pvs for q in range(1, p)])   # implied: some product covers this cell
            for t in range(r): COV[t].append(-pvs[t][0])
    if counting:   # redundant (implied, loss-free) triangle-counting constraints
        import numpy as _np, os as _os
        F = _np.load(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "ftable.npy"))
        GE, LEs, STGE = {}, {}, {}
        for t in range(r):
            cov = count_vars(C, pool, COV[t], ("cov", t))                       # exact count of covered targets
            ge = [pool.id(("covge", t, k)) for k in range(28)]
            for j in range(28):
                for k in range(j + 1): C.append([-cov[j], ge[k]])                 # cov == j -> ge[k] for k <= j
                for k in range(j + 1, 28): C.append([-cov[j], -ge[k]])            # cov == j -> not ge[k] for k > j
            LE = []
            for s in range(3):
                le = [pool.id(("le", t, s, a)) for a in range(10)]
                for a in range(10):
                    for k in range(a + 1): C.append([-N[t][s][k], le[a]])         # |f| == k -> le[a] for a >= k
                LE.append(le)
            for a in range(1, 10):
                for b in range(1, 10):
                    for c in range(1, 10):
                        fm = int(F[a, b, c])
                        if fm < 27: C.append([-LE[0][a], -LE[1][b], -LE[2][c], -ge[fm + 1]])
            GE[t] = ge; LEs[t] = LE
        # global coverage >= 27 expressed over the unary 'cov_t >= k' literals (propagates from per-product bounds)
        C += CardEnc.atleast(lits=[GE[t][k] for t in range(r) for k in range(1, 28)], bound=27, vpool=pool, encoding=EncType.seqcounter).clauses
        if order == "shape":   # link total support s_t with factor sizes (implied arithmetic): s = a+b+c
            for t in range(r):
                stge = [pool.id(("stge", t, k)) for k in range(28)]
                for j in range(28):
                    for k in range(j + 1): C.append([-ST[t][j], stge[k]])
                    for k in range(j + 1, 28): C.append([-ST[t][j], -stge[k]])
                for s_ in range(3, 28):
                    for f in range(3):
                        if s_ - 2 <= 9: C.append([-ST[t][s_], LEs[t][f][s_ - 2]])
                        else: pass
                    for a in range(1, 10):
                        for f1 in range(3):
                            for f2 in range(3):
                                if f1 == f2: continue
                                rem = s_ - a - 1
                                if rem < 1: C.append([-ST[t][s_], -N[t][f1][a]])
                                elif rem <= 9: C.append([-ST[t][s_], -N[t][f1][a], LEs[t][f2][rem]])
                for a in range(1, 10):
                    for b in range(1, 10):
                        for c in range(1, 10):
                            C.append([-N[t][0][a], -N[t][1][b], -N[t][2][c], ST[t][a + b + c]])
                # redundant budget over 'support >= k' literals
                STGE[t] = stge
            C += CardEnc.atmost(lits=[STGE[t][k] for t in range(r) for k in range(1, 28)], bound=B, vpool=pool, encoding=EncType.seqcounter).clauses
    # streamliners
    if shape_cap is not None:
        for t in range(r):
            for s in range(3):
                C += CardEnc.atmost(lits=[Z[t][9 * s + c] for c in range(9)], bound=shape_cap, vpool=pool, encoding=EncType.seqcounter).clauses
    if shape_multiset is not None:
        assert sum(shape_multiset.values()) == r
        shapes = sorted(shape_multiset)
        SH = {}
        for t in range(r):
            for sh in shapes:
                ys = []
                for perm in sorted(set(itertools.permutations(sh))):
                    y = pool.id(("y", t, perm)); ys.append(y)
                    lits = [N[t][s][perm[s]] for s in range(3)]
                    C.append([y] + [-l for l in lits])
                    for l in lits: C.append([-y, l])
                shv = pool.id(("sh", t, sh)); SH[t, sh] = shv
                C.append([-shv] + ys)
                for y in ys: C.append([-y, shv])
            C.append([SH[t, sh] for sh in shapes])
        for sh in shapes:
            C += CardEnc.equals(lits=[SH[t, sh] for t in range(r)], bound=shape_multiset[sh], vpool=pool, encoding=EncType.seqcounter).clauses
    if cube is not None:
        for key, s in (("u0", 0), ("v0", 1), ("w0", 2)):
            if key in cube: C.append([N[0][s][cube[key]]])
        if "shapes" in cube:       # full shape sequence (requires order == "shape" to be a partition of the space)
            for t, (a, b, c) in enumerate(cube["shapes"]):
                C += [[N[t][0][a]], [N[t][1][b]], [N[t][2][c]]]
        if "supports" in cube:     # per-product support sequence (requires order == "shape")
            for t, sv in enumerate(cube["supports"]): C.append([ST[t][sv]])
        if "pat0" in cube:
            pat = set(cube["pat0"])
            for c in range(9): C.append([Z[0][c]] if c in pat else [-Z[0][c]])
    lits = [Z[t][c] for t in range(r) for c in range(27)]
    C += CardEnc.atmost(lits=lits, bound=B, vpool=pool, encoding=EncType.seqcounter).clauses
    return C, X, pool

def count_vars(C, pool, lits, tag):
    """Exact unary count of lits: returns list n[k] (k=0..len(lits)) with n[k] <=> exactly k of lits are true."""
    st = [pool.id((tag, 0, 0))]; C.append([st[0]])
    for i, l in enumerate(lits):
        nst = [pool.id((tag, i + 1, k)) for k in range(i + 2)]
        for k in range(i + 1):
            C.append([-st[k], l, nst[k]]); C.append([-st[k], -l, nst[k + 1]])
        onehot(C, nst); st = nst
    return st

def decode(model, X, p, r=R):
    mdl = set(l for l in model if l > 0)
    return [tuple(next(v for v in range(p) if X[t][c][v] in mdl) for c in range(27)) for t in range(r)]

def save_scheme(S, path, p):
    with open(path, "w") as f:
        f.write(f"{len(S)}\n")
        for t in S: f.write(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n")
