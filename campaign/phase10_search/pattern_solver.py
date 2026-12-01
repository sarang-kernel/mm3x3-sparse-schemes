"""pattern_solver.py -- does a support pattern carry a rational scheme? (Phase 10, 3 November 2026)

Input: a set of positions (product t, coefficient c in 0..26).  Steps:
  1. products with an empty slot are removed; a target cell without a term or a zero cell with one term ends the test;
  2. one-term target cells (x^r = 1) and two-term zero cells (x^a = -x^b) are binomial: a sign solution over F_2 gives a
     particular solution with all absolute values 1, and the rational solutions are x = signs * eps * t^K, eps in the
     F_2 kernel and t a positive rational point of the torus;
  3. every other cell gives an equation in the term characters; their lattice is saturated and its coordinates u are the
     moduli that matter; for each sign pattern of the terms the equations are solved over Q with a Groebner basis,
     variables being fixed to small positive rationals while the system has positive dimension;
  4. the torus point is recovered from u (valuations by integer solving) and the scheme is verified exactly.
A returned scheme is always verified; "no solution" for a sign pattern means the Groebner basis is {1} (no complex
solution), while a failure to find a rational point on a positive-dimensional set is reported as "undecided".
"""
import itertools
import os
import sys
from fractions import Fraction as F

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pv_tools import F138, gf2_solve, int_solve  # noqa: E402

SMALL = [F(2), F(3), F(1, 2), F(3, 2), F(5), F(1, 3), F(2, 3), F(7), F(5, 2), F(4, 3), F(1, 5), F(7, 3)]


def f2_kernel(rows, n):
    R = [[x % 2 for x in r] for r in rows]
    piv, ri = [], 0
    for c in range(n):
        p = next((i for i in range(ri, len(R)) if R[i][c]), None)
        if p is None:
            continue
        R[ri], R[p] = R[p], R[ri]
        for i in range(len(R)):
            if i != ri and R[i][c]:
                R[i] = [(a + b) % 2 for a, b in zip(R[i], R[ri])]
        piv.append(c); ri += 1
    free = [c for c in range(n) if c not in piv]
    basis = []
    for f in free:
        v = [0] * n
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = R[i][f]
        basis.append(v)
    return basis


def f2_rank_cols(G, cols):
    """indices of a maximal independent subset of the columns of G (over F_2)."""
    chosen, rowsp = [], []
    for j in cols:
        v = [G[i][j] % 2 for i in range(len(G))]
        w = v[:]
        for (pv, pr) in rowsp:
            if w[pv]:
                w = [(a + b) % 2 for a, b in zip(w, pr)]
        if any(w):
            pv = next(i for i, x in enumerate(w) if x)
            rowsp.append((pv, w)); chosen.append(j)
    return chosen


def solve_pattern(positions, max_sign_patterns=4096, want=1, timeout_vars=6, extra=None, debug=None):
    """extra: list of (dict {(t, c): exponent}, value): monomial side conditions x^delta = value."""
    extra = extra or []
    sk = [[0] * 27 for _ in range(23)]
    for t, c in positions:
        sk[t][c] = 1
    keep_t = [t for t in range(23) if any(sk[t][0:9]) and any(sk[t][9:18]) and any(sk[t][18:27])]
    renum = {t: i for i, t in enumerate(keep_t)}
    sk = [sk[t] for t in keep_t]
    extra = [({(renum[t], c): e for (t, c), e in dl.items()}, val) for dl, val in extra if all(t in renum for (t, c) in dl)]
    cells = F138.cells(sk)
    if sum(1 for cl in F138.TGT if cl in cells) < 27:
        return dict(status="infeasible", reason="target cell without a term")
    if any(len(ts) == 1 and cl not in F138.TGT for cl, ts in cells.items()):
        return dict(status="infeasible", reason="zero cell with one term")
    coords = [(t, c) for t, r in enumerate(sk) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    rows, rhs, multi = [], [], []
    for cl, ts in cells.items():
        tg = cl in F138.TGT
        terms = [(pos[(t, cl[0])], pos[(t, 9 + cl[1])], pos[(t, 18 + cl[2])]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * n
            for a in terms[0]:
                r[a] += 1
            if len(ts) == 2:
                for a in terms[1]:
                    r[a] -= 1
            rows.append(r); rhs.append(0 if tg else 1)
        else:
            multi.append((cl, tg, terms))
    sgn = gf2_solve(rows, n, rhs)
    if sgn is None:
        return dict(status="infeasible", reason="signs of the binomial cells", support=n, rank=len(sk))
    K, rk = F138.int_kernel(rows, n)
    d = n - rk

    def build(eps, tval):
        x = [[F(0)] * 27 for _ in sk]
        for a, (t, c) in enumerate(coords):
            e = (sgn[a] + eps[a]) % 2
            f = F(-1) if e else F(1)
            for j in range(d):
                if K[a][j]:
                    f *= tval[j] ** K[a][j]
            x[t][c] = f
        return x
    if not multi and not extra:
        x = build([0] * n, [F(1)] * d)
        ok = F138.valid_exact(x)
        return dict(status="solved" if ok else "error", schemes=[x] if ok else [], support=n, rank=len(sk), multi=0)
    # characters
    chars, eqs = [], []
    for cl, tg, terms in multi:
        cvec = [[sum(K[a][j] for a in tm) for j in range(d)] for tm in terms]
        if tg:
            eqs.append((tg, terms, [cv for cv in cvec]))
            chars += cvec
        else:
            rel = [[cv[j] - cvec[0][j] for j in range(d)] for cv in cvec]
            eqs.append((tg, terms, rel))
            chars += rel[1:]
    xvecs = []
    for dl, val in extra:
        dv = [0] * n
        for tc, e in dl.items():
            dv[pos[tc]] += e
        xvecs.append((dv, val, [sum(K[a][j] * dv[a] for a in range(n)) for j in range(d)]))
        chars.append(xvecs[-1][2])
    chars = [c for c in chars if any(c)]
    if chars:
        Kc, _ = F138.int_kernel(chars, d)
        Sat, _ = F138.int_kernel([[Kc[r][c] for r in range(d)] for c in range(len(Kc[0]))], d) if Kc and Kc[0] else (None, None)
        B = [[Sat[r][c] for r in range(d)] for c in range(len(Sat[0]))] if Sat else [[int(i == j) for j in range(d)] for i in range(d)]
    else:
        B = []
    m = len(B)

    def coords_in_B(v):
        if not any(v):
            return [0] * m
        Mrows = [[B[k][j] for k in range(m)] for j in range(d)]
        sol = int_solve(Mrows, m, v)
        assert sol is not None
        return sol
    U = sp.symbols(f"u0:{max(m, 1)}", positive=True)
    ZS = sp.Symbol("z", positive=True)
    # sign patterns
    kb = f2_kernel(rows, n)
    # sign functionals that the trivial moves leave unchanged: relative signs within zero cells, absolute signs of the terms
    # of target cells and of the side conditions; sign choices that agree on them give equivalent systems
    G = []
    for _, tg, terms in multi:
        for ti, tm in enumerate(terms):
            if tg:
                G.append([sum(kb[j][a] for a in tm) % 2 for j in range(len(kb))])
            elif ti > 0:
                G.append([(sum(kb[j][a] for a in tm) + sum(kb[j][a] for a in terms[0])) % 2 for j in range(len(kb))])
    G += [[sum(kb[j][a] * (dv[a] % 2) for a in range(n)) % 2 for j in range(len(kb))] for dv, _, _ in xvecs]
    idx = f2_rank_cols(G, list(range(len(kb))))
    if 2 ** len(idx) > max_sign_patterns:
        return dict(status="undecided", reason=f"{2 ** len(idx)} sign patterns", support=n, rank=len(sk), multi=len(multi), moduli=m)
    expo = [[coords_in_B(v) for v in vecs] for (_, _, vecs) in eqs]
    xexpo = [coords_in_B(cv) for _, _, cv in xvecs]
    found, undecided, nosol = [], 0, 0
    for combo in itertools.product((0, 1), repeat=len(idx)):
        eps = [0] * n
        for bit, j in zip(combo, idx):
            if bit:
                eps = [(a + b) % 2 for a, b in zip(eps, kb[j])]
        polys = []
        for (tg, terms, vecs), ex in zip(eqs, expo):
            sig = []
            for tm in terms:
                s_ = sum((sgn[a] + eps[a]) for a in tm) % 2
                sig.append(-1 if s_ else 1)
            if not tg:
                sig = [sv * sig[0] for sv in sig]
            expr = sum(sv * sp.Mul(*[U[k] ** e[k] for k in range(m)]) for sv, e in zip(sig, ex)) - (1 if tg else 0)
            num, _ = sp.fraction(sp.together(expr))
            polys.append(sp.expand(num))
        for (dv, val, _), ex in zip(xvecs, xexpo):
            s_ = sum((sgn[a] + eps[a]) * (dv[a] % 2) for a in range(n)) % 2
            sv = -1 if s_ else 1
            expr = sv * sp.Mul(*[U[k] ** ex[k] for k in range(m)]) - sp.Rational(val.numerator, val.denominator)
            num, _ = sp.fraction(sp.together(expr))
            polys.append(sp.expand(num))
        if m:
            polys.append(ZS * sp.Mul(*U[:m]) - 1)
        vlist = ([ZS] + list(U[:m])) if m else []
        if debug is not None:
            G_ = sp.groebner([p for p in polys if p != 0], *vlist, order="lex", domain="QQ") if any(p != 0 for p in polys) else None
            debug.append(dict(combo=combo, polys=[str(p) for p in polys], gb=[str(g) for g in G_.exprs] if G_ is not None else []))
            continue
        res = rational_points(polys, vlist, timeout_vars + 1)
        if res == "none":
            nosol += 1; continue
        if res == "undecided":
            undecided += 1; continue
        uval = res[1:] if m else []
        # torus point with t^B = u
        tval = [F(1)] * d
        ps = sorted({p for x in uval for p in F138.primes_of([[x]])})
        ok = True
        for p in ps:
            y = int_solve(B, d, [F138.vp(x, p) for x in uval])
            if y is None:
                ok = False; break
            for j in range(d):
                tval[j] *= F(p) ** y[j]
        if not ok:
            undecided += 1; continue
        x = build(eps, tval)
        if F138.valid_exact(x):
            found.append(x)
            if len(found) >= want:
                break
        else:
            undecided += 1
    if found:
        return dict(status="solved", schemes=found, support=n, rank=len(sk), multi=len(multi), moduli=m)
    if undecided == 0:
        return dict(status="infeasible", reason="no solution with all coordinates nonzero, over C, for any sign pattern", support=n, rank=len(sk), multi=len(multi), moduli=m)
    return dict(status="undecided", reason=f"{undecided} sign patterns without a rational point found", support=n, rank=len(sk),
                multi=len(multi), moduli=m)


def rational_points(polys, vars_, depth, budget=None):
    """a positive rational point of {polys = 0}, 'none' if the Groebner basis is {1}, or 'undecided'.
    On a positive-dimensional set only the free variables of the lex basis (those leading no basis element) are fixed,
    to values from SMALL; at most budget[0] Groebner bases are computed."""
    budget = budget if budget is not None else [40]
    polys = [p for p in polys if p != 0]
    if not vars_:
        return "none" if any(p != 0 for p in polys) else []
    if not polys:
        return [F(2)] * len(vars_)
    if budget[0] <= 0:
        return "undecided"
    budget[0] -= 1
    G = sp.groebner(polys, *vars_, order="lex", domain="QQ")
    if list(G.exprs) == [1]:
        return "none"
    if G.is_zero_dimensional:
        try:
            sols = sp.solve_poly_system(list(G.exprs), *vars_)
        except Exception:
            return "undecided"
        for sol in sols or []:
            if all(v.is_Rational and v > 0 for v in sol):
                return [F(int(v.p), int(v.q)) for v in sol]
        return "undecided"
    if depth <= 0:
        return "undecided"
    lead = set()
    for g in G.exprs:
        present = [k for k, v in enumerate(vars_) if g.has(v)]
        if present:
            lead.add(min(present))
    free = [k for k in range(len(vars_)) if k not in lead]
    if not free:
        free = [len(vars_) - 1]
    k = free[-1]
    v = vars_[k]
    rest = vars_[:k] + vars_[k + 1:]
    for val in SMALL[:6]:
        sub = [sp.expand(p.subs(v, sp.Rational(val.numerator, val.denominator))) for p in G.exprs]
        r = rational_points(sub, rest, depth - 1, budget)
        if isinstance(r, list):
            return r[:k] + [val] + r[k:]
        if budget[0] <= 0:
            break
    return "undecided"
