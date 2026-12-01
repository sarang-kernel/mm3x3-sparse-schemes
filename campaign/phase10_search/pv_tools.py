"""pv_tools.py -- special points of the solution variety of a support pattern (Phase 10, 3 November 2026).

For a scheme x0 with support pattern P, the one-term target cells and two-term zero cells are binomial equations; their
rational solutions are x = x0 * t^K (K an integral kernel basis, t in (Q*)^d) once the binomial lattice is saturated.
The remaining cells (target cells with two or more terms, zero cells with three or more) are kept as a list and every
candidate point is verified exactly against all 729 identities, so the tool never relies on them being absent.

Special points.  Two products s, t whose factors in slot k have the same support S (two or more entries) are
proportional exactly when the ratio characters delta_e = (s,e) - (t,e) - (s,e0) + (t,e0), e in S, all take the value 1.
On the torus this reads t^(K^T delta_e) = 1 / x0^delta_e, a binomial system in t that has a rational solution iff, for
every prime p, the valuations form an integer solution and the signs a solution over F_2.  A solution gives a point at
which a new flip opens (one slot) or at which s and t merge into one product (two slots, rank drops to 22).

Degeneration.  Directions lam with exponents K lam >= 0 send the coefficients with positive exponent to zero; the linear
program maximises their number (each capped at 1), optionally forcing a whole product to vanish (rank 22).  The limit
point (x0 with those coefficients removed) is checked exactly.
"""
import os
import sys
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
P9 = os.path.join(HERE, "..", "phase9_more138")
sys.path.insert(0, P9)
import family138 as F138  # noqa: E402
from classify138 import gf2_solve, int_solve  # noqa: E402

valid_exact = F138.valid_exact


def structure(s):
    coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    rows, other = [], []
    for (i, j, k), ts in F138.cells(s).items():
        tg = (i, j, k) in F138.TGT
        terms = [(pos[(t, i)], pos[(t, 9 + j)], pos[(t, 18 + k)]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            row = [0] * len(coords)
            for a in terms[0]:
                row[a] += 1
            if len(ts) == 2:
                for a in terms[1]:
                    row[a] -= 1
            rows.append(row)
        else:
            other.append(((i, j, k), tg, terms))
    K, rk = F138.int_kernel(rows, len(coords)) if rows else ([[int(a == b) for b in range(len(coords))] for a in range(len(coords))], 0)
    d = len(coords) - rk
    T = F138.trivial_vectors(s, coords)
    trank = int(np.linalg.matrix_rank(np.array(T, dtype=float)))
    return dict(coords=coords, pos=pos, rows=rows, other=other, K=K, d=d, trank=trank, moduli=d - trank)


def same_support_pairs(s):
    out = []
    n = len(s)
    for a in range(n):
        for b in range(a + 1, n):
            for k in range(3):
                Sa = [e for e in range(9) if s[a][9 * k + e]]
                Sb = [e for e in range(9) if s[b][9 * k + e]]
                if Sa == Sb and len(Sa) >= 2:
                    out.append((a, b, k, Sa))
    return out


def conditions(s, st, a, b, k, S):
    """ratio characters for proportionality of slot k of products a and b: list of (K^T delta, target c)."""
    pos, K, d = st["pos"], st["K"], st["d"]
    e0 = S[0]
    out = []
    for e in S[1:]:
        delta = {}
        for (t, ee, sg) in ((a, e, 1), (b, e, -1), (a, e0, -1), (b, e0, 1)):
            i = pos[(t, 9 * k + ee)]
            delta[i] = delta.get(i, 0) + sg
        val = F(1)
        for i, sg in delta.items():
            t, c = st["coords"][i]
            val *= s[t][c] ** sg
        vec = [sum(K[i][j] * sg for i, sg in delta.items()) for j in range(d)]
        out.append((vec, 1 / val))
    return out


def primes_of_list(xs):
    return sorted({p for x in xs for p in F138.primes_of([[x]])})


def solve_point(s, st, conds):
    """rational t with t^vec = c for all conditions; returns the new scheme or None (or 'generic' if all c = 1, vec any)."""
    if all(c == 1 for _, c in conds):
        return "generic"
    if any(not any(v) and c != 1 for v, c in conds):
        return None
    d, K = st["d"], st["K"]
    Mrows = [v for v, _ in conds]
    ps = primes_of_list([c for _, c in conds])
    ys = {}
    for p in ps:
        y = int_solve(Mrows, d, [F138.vp(c, p) for _, c in conds])
        if y is None:
            return None
        ys[p] = y
    sg = gf2_solve(Mrows, d, [1 if c < 0 else 0 for _, c in conds])
    if sg is None:
        return None
    new = [r[:] for r in s]
    for i, (t, c) in enumerate(st["coords"]):
        f = F(-1) if sum(K[i][j] * sg[j] for j in range(d)) % 2 else F(1)
        for p, y in ys.items():
            f *= F(p) ** sum(K[i][j] * y[j] for j in range(d))
        new[t][c] = s[t][c] * f
    return new


def special_analysis(s, st=None):
    st = st or structure(s)
    pairs = same_support_pairs(s)
    by = {}
    for (a, b, k, S) in pairs:
        by[(a, b, k)] = (S, conditions(s, st, a, b, k, S))
    flips, merges = [], []
    for (a, b, k), (S, cd) in by.items():
        r = solve_point(s, st, cd)
        if r is None:
            continue
        flips.append(dict(pair=[a, b], slot=k, support=len(S), generic=(r == "generic"), point=None if r == "generic" else r))
    keys = {}
    for (a, b, k) in by:
        keys.setdefault((a, b), []).append(k)
    for (a, b), ks in keys.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                cd = by[(a, b, ks[i])][1] + by[(a, b, ks[j])][1]
                r = solve_point(s, st, cd)
                if r is not None:
                    merges.append(dict(pair=[a, b], slots=[ks[i], ks[j]], generic=(r == "generic"), point=None if r == "generic" else r))
    return st, pairs, flips, merges


def merge_products(s, a, b, ks):
    """products a and b proportional in slots ks (two of 0, 1, 2): return the rank-reduced scheme."""
    k3 = [k for k in range(3) if k not in ks][0]
    ra, rb = s[a], s[b]
    lam = []
    for k in ks:
        e = next(e for e in range(9) if ra[9 * k + e])
        lam.append(rb[9 * k + e] / ra[9 * k + e])
    merged = ra[:]
    for e in range(9):
        merged[9 * k3 + e] = ra[9 * k3 + e] + lam[0] * lam[1] * rb[9 * k3 + e]
    out = [r for t, r in enumerate(s) if t not in (a, b)]
    if any(merged[9 * k3: 9 * k3 + 9]):
        out.append(merged)
    return out


def degeneration(s, st=None, force_product=None):
    st = st or structure(s)
    K = np.array(st["K"], dtype=float)
    n, d = K.shape
    c = np.concatenate([np.zeros(d), -np.ones(n)])
    A_ub = np.hstack([-K, np.eye(n)])
    b_ub = np.zeros(n)
    bounds = [(None, None)] * d + [(0, 1)] * n
    if force_product is not None:
        idx = [i for i, (t, _) in enumerate(st["coords"]) if t == force_product]
        for i in idx:
            bounds[d + i] = (1, 1)
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    if r.status != 0:
        return dict(status=int(r.status), vanish=0)
    lam = r.x[:d]
    w = K @ lam
    vanish = [i for i in range(n) if w[i] > 1e-7]
    lim = [row[:] for row in s]
    for i in vanish:
        t, cc = st["coords"][i]
        lim[t][cc] = F(0)
    lim = [row for row in lim if any(row[0:9]) and any(row[9:18]) and any(row[18:27])]
    return dict(status=0, vanish=len(vanish), vanish_positions=[list(st["coords"][i]) for i in vanish], limit_valid=(valid_exact(lim) if vanish else None), limit_rank=len(lim),
                limit_support=sum(1 for row in lim for x in row if x))
