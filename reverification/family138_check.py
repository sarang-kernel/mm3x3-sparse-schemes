"""family138_check.py -- standalone exact checks for the classification of the schemes on R's support pattern
(Theorem 2 of the paper "The neighbourhood of a support-138 scheme for 3x3 matrix multiplication").

Standard library only (fractions, itertools, json); it imports no campaign code.  It reads the scheme files and the two
records written by campaign/phase9_more138 (family.json: coordinates, values at R and the exponents of u = 2v - 1 and v;
classification.json: the trivial move tau of the involution) and checks:

  1. R, A, B and the two published schemes satisfy the 729 Brent equations exactly; family.json agrees with R.
  2. Cell shapes on R's pattern: 27 target cells with one term, 65 zero cells with two, 4 with three, 633 empty.
  3. S(v) satisfies every Brent equation as an identity of Laurent polynomials on the curve u = 2v - 1.
  4. The four three-term cells, as Laurent polynomials in independent u and v, each vanish exactly on u = 2v - 1.
  5. Lattices: row reduction with pivots +-1 only (which shows the row lattice saturated) of the binomial exponents,
     the product rescalings, the trivial moves and the trivial moves with the two exponent vectors; ranks 84, 46, 52,
     54; the augmented rows are orthogonal to the binomial rows.
  6. The 1,012 traces tr(A_p B_b1 C_c1 A_q B_b2 C_c2), p < q, as Laurent polynomials reduced on the curve: multiplicity
     of each closed form.
  7. The involution g and the recorded tau: the integer identities that make g S(v) = tau(v) S(v/(2v-1)) an identity of
     Laurent monomials hold coordinate by coordinate.
  8. The invariant j of R, A, B, Sharma's and Perminov's schemes from their own traces, and of the 89 distributed members.
  9. Explicit transporters: for Sharma's and Perminov's schemes, a map built from a slot permutation and three basis
     permutations, a product matching, diagonal changes of basis and product rescalings that carry R onto the scheme;
     the transporter is applied to R and compared with the file entry by entry.

Usage: python family138_check.py SCHEMES_DIR FAMILY_JSON CLASSIFICATION_JSON OUT.json
"""
import itertools
import json
import os
import sys
from collections import Counter
from fractions import Fraction as F

TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}


def load_txt(p):
    lines = [l for l in open(p).read().split("\n") if l.strip()]
    n = int(lines[0])
    S = [[F(x) for x in l.split()] for l in lines[1:1 + n]]
    assert len(S) == n and all(len(r) == 27 for r in S)
    return S


def brent_ok(S):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                if sum(r[i] * r[9 + j] * r[18 + k] for r in S) != (1 if (i, j, k) in TGT else 0):
                    return False
    return True


def support(S):
    return sum(1 for r in S for x in r if x)


# ---- Laurent polynomials in (u, v): dict {(a, b): Fraction}
def lmul(p, q):
    out = {}
    for (a, b), c in p.items():
        for (d, e), f in q.items():
            k = (a + d, b + e)
            out[k] = out.get(k, 0) + c * f
    return {k: c for k, c in out.items() if c}


def ladd(p, q):
    out = dict(p)
    for k, c in q.items():
        out[k] = out.get(k, 0) + c
    return {k: c for k, c in out.items() if c}


def lscale(p, s):
    return {k: c * s for k, c in p.items() if c * s}


def poly_pow(p, k):
    r = [F(1)]
    for _ in range(k):
        q = [F(0)] * (len(r) + len(p) - 1)
        for i, a in enumerate(r):
            for j, b in enumerate(p):
                q[i + j] += a * b
        r = q
    return r


def on_curve(lp):
    """lp with u = 2v - 1 substituted, times u^A v^B, as a polynomial in v (list of coefficients)."""
    if not lp:
        return {}
    A = max(0, -min(a for a, _ in lp)); B = max(0, -min(b for _, b in lp))
    acc = {}
    for (a, b), c in lp.items():
        t = [F(0)] * (b + B) + poly_pow([F(-1), F(2)], a + A)
        for i, x in enumerate(t):
            acc[i] = acc.get(i, 0) + c * x
    return acc


def zero_on_curve(lp):
    return not any(on_curve(lp).values())


# ---- integer linear algebra
def unit_pivot_rank(rows):
    """Row-reduce integer rows using pivots +-1 only.  Returns (rank, ok); ok is False if nonzero rows remained with no
    entry +-1 (then the reduction could not be completed with unit pivots)."""
    R = [list(r) for r in rows if any(r)]
    rank = 0
    while R:
        piv = next(((i, j) for i, r in enumerate(R) for j, x in enumerate(r) if abs(x) == 1), None)
        if piv is None:
            return rank, False
        i, j = piv
        P = R.pop(i)
        s = P[j]
        newR = []
        for r in R:
            if r[j]:
                f = r[j] * s
                r = [x - f * y for x, y in zip(r, P)]
            if any(r):
                newR.append(r)
        R = newR
        rank += 1
    return rank, True


def int_solve(A, b):
    """Integer solution y of A y = b (A: list of n rows of length m), or None.  Column-style Hermite reduction."""
    n, m = len(A), len(A[0])
    H = [list(r) for r in A]
    U = [[1 if i == j else 0 for j in range(m)] for i in range(m)]

    def colop(c1, c2, a, bb, cc, d):     # (col c1, col c2) <- (a c1 + bb c2, cc c1 + d c2), det +-1
        for M in (H, U):
            for r in M:
                x, y = r[c1], r[c2]
                r[c1], r[c2] = a * x + bb * y, cc * x + d * y

    piv = []
    c = 0
    for i in range(n):
        if c >= m:
            break
        for c2 in range(c + 1, m):
            while H[i][c2]:
                if H[i][c] == 0:
                    colop(c, c2, 0, 1, 1, 0)
                    continue
                q = H[i][c2] // H[i][c]
                colop(c, c2, 1, 0, -q, 1)       # c2 <- c2 - q c
                if H[i][c2]:
                    colop(c, c2, 0, 1, 1, 0)    # swap
        if H[i][c]:
            piv.append((i, c)); c += 1
    z = [0] * m
    for (i, cc) in piv:
        s = b[i] - sum(H[i][k] * z[k] for k in range(cc))
        if s % H[i][cc]:
            return None
        z[cc] = s // H[i][cc]
    if any(sum(H[i][k] * z[k] for k in range(m)) != b[i] for i in range(n)):
        return None
    return [sum(U[r][k] * z[k] for k in range(m)) for r in range(m)]


def gf2_solve(A, b):
    n, m = len(A), len(A[0])
    rows = [[x % 2 for x in r] + [bb % 2] for r, bb in zip(A, b)]
    piv, ri = [], 0
    for c in range(m):
        p = next((i for i in range(ri, n) if rows[i][c]), None)
        if p is None:
            continue
        rows[ri], rows[p] = rows[p], rows[ri]
        for i in range(n):
            if i != ri and rows[i][c]:
                rows[i] = [(x + y) % 2 for x, y in zip(rows[i], rows[ri])]
        piv.append(c); ri += 1
    if any(r[-1] for r in rows[ri:]):
        return None
    x = [0] * m
    for i, c in enumerate(piv):
        x[c] = rows[i][-1]
    return x


def vp(x, p):
    x = F(x); k = 0
    n, d = x.numerator, x.denominator
    while n % p == 0:
        n //= p; k += 1
    while d % p == 0:
        d //= p; k -= 1
    return k


def primes_of(xs):
    out = set()
    for x in xs:
        for n in (abs(F(x).numerator), F(x).denominator):
            p = 2
            while p * p <= n:
                while n % p == 0:
                    out.add(p); n //= p
                p += 1
            if n > 1:
                out.add(n)
    return sorted(out)


# ---- matrices and symmetries
def to_m(r):
    A = [[r[3 * x + y] for y in range(3)] for x in range(3)]
    B = [[r[9 + 3 * y + z] for z in range(3)] for y in range(3)]
    C = [[r[18 + 3 * z + x] for x in range(3)] for z in range(3)]
    return A, B, C


def from_m(A, B, C):
    r = [0] * 27
    for x in range(3):
        for y in range(3):
            r[3 * x + y] = A[x][y]; r[9 + 3 * x + y] = B[x][y]; r[18 + 3 * x + y] = C[x][y]
    return r


T_ = lambda X: [[X[j][i] for j in range(3)] for i in range(3)]
SLOT = {"id": lambda A, B, C: (A, B, C), "cyc": lambda A, B, C: (B, C, A), "cyc2": lambda A, B, C: (C, A, B),
        "tau": lambda A, B, C: (T_(B), T_(A), T_(C))}
SLOT["tau_cyc"] = lambda A, B, C: SLOT["tau"](*SLOT["cyc"](A, B, C))
SLOT["tau_cyc2"] = lambda A, B, C: SLOT["tau"](*SLOT["cyc2"](A, B, C))
PERMS = list(itertools.permutations(range(3)))


def permconj(X, pi, rho):
    Y = [[0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            Y[pi[i]][rho[j]] = X[i][j]
    return Y


def apply_g(S, sm, p1, p2, p3):
    out = []
    for r in S:
        A, B, C = SLOT[sm](*to_m(r))
        out.append(from_m(permconj(A, p1, p2), permconj(B, p2, p3), permconj(C, p3, p1)))
    return out


def mask(r):
    return tuple(1 if x else 0 for x in r)


def trivial_vectors(S, coords):
    """Exponent vectors (one per generator, over the coordinates) of the trivial moves: 9 diagonal generators
    (A -> P A Q^-1, B -> Q B R^-1, C -> R C P^-1 with P = diag of gens 0-2, Q 3-5, R 6-8) and two rescalings per product
    (gen 9+t: A x, C / x; gen 9+nt+t: B x, C / x)."""
    nt = len(S)
    V = []
    for g in range(9 + 2 * nt):
        v = []
        for (t, c) in coords:
            blk, e = divmod(c, 9)
            x, y = divmod(e, 3)
            if blk == 0:
                a = (g == x) - (g == 3 + y) + (g == 9 + t)
            elif blk == 1:
                a = (g == 3 + x) - (g == 6 + y) + (g == 9 + nt + t)
            else:     # C stored as C[z][x], e = 3 z + x
                a = -(g == y) + (g == 6 + x) - (g == 9 + t) - (g == 9 + nt + t)
            v.append(a)
        V.append(v)
    return V


def traces(ms, zero, mul, add):
    def mm(X, Y):
        return [[add(add(mul(X[i][0], Y[0][j]), mul(X[i][1], Y[1][j])), mul(X[i][2], Y[2][j])) for j in range(3)]
                for i in range(3)]
    out = []
    n = len(ms)
    for p in range(n):
        for q in range(p + 1, n):
            for bo in ((p, q), (q, p)):
                for co in ((p, q), (q, p)):
                    P = ms[p][0]
                    for slot, idx in ((1, bo[0]), (2, co[0]), (0, q), (1, bo[1]), (2, co[1])):
                        P = mm(P, ms[idx][slot])
                    out.append(add(add(P[0][0], P[1][1]), P[2][2]))
    return out


def j_of(S):
    """j from the numeric trace multiset of a scheme: the values other than 0 and 1 of multiplicity >= 11."""
    ms = [to_m(r) for r in S]
    vals = Counter(traces(ms, F(0), lambda a, b: a * b, lambda a, b: a + b))
    big = sorted(x for x, c in vals.items() if x not in (0, 1) and c >= 11)
    if len(big) == 2 and sum(big) == 1:
        return F(1) / (4 * big[0] * big[1]), {str(x): vals[x] for x in big}
    if len(big) == 1 and big[0] == F(1, 2):
        return F(1), {str(big[0]): vals[big[0]]}
    return None, {str(x): vals[x] for x in big}


def transporter(R, Tg):
    """Find g (slot map, base permutations), a product matching, and a trivial move carrying R onto Tg; verify exactly."""
    target_masks = Counter(mask(r) for r in Tg)
    idxT = {}
    for t, r in enumerate(Tg):
        idxT.setdefault(mask(r), []).append(t)
    coordsT = None
    for sm in SLOT:
        for p1 in PERMS:
            for p2 in PERMS:
                for p3 in PERMS:
                    gR = apply_g(R, sm, p1, p2, p3)
                    if Counter(mask(r) for r in gR) != target_masks:
                        continue
                    if any(len(v) > 1 for v in idxT.values()):
                        continue
                    perm = [idxT[mask(r)][0] for r in gR]        # product t of gR -> product perm[t] of Tg
                    gRo = [None] * len(Tg)
                    for t, r in enumerate(gR):
                        gRo[perm[t]] = r
                    coords = [(t, c) for t in range(len(Tg)) for c in range(27) if Tg[t][c]]
                    Tv = trivial_vectors(Tg, coords)
                    A = [[Tv[k][a] for k in range(len(Tv))] for a in range(len(coords))]
                    ratio = [Tg[t][c] / gRo[t][c] for (t, c) in coords]
                    ps = primes_of(ratio)
                    sol = {p: int_solve(A, [vp(x, p) for x in ratio]) for p in ps}
                    sg = gf2_solve(A, [1 if x < 0 else 0 for x in ratio])
                    if sg is None or any(s is None for s in sol.values()):
                        continue
                    lam = [(F(-1) if sg[k] else F(1)) for k in range(len(Tv))]
                    for p, s in sol.items():
                        lam = [l * F(p) ** s[k] for k, l in enumerate(lam)]
                    # apply: diagonal P, Q, R from generators 0-8, rescalings 9.. ; check entry by entry
                    nt = len(Tg)
                    out = [[F(0)] * 27 for _ in range(nt)]
                    for t in range(nt):
                        A_, B_, C_ = to_m(gRo[t])
                        al, be = lam[9 + t], lam[9 + nt + t]
                        for x in range(3):
                            for y in range(3):
                                out[t][3 * x + y] = lam[x] * A_[x][y] / lam[3 + y] * al
                                out[t][9 + 3 * x + y] = lam[3 + x] * B_[x][y] / lam[6 + y] * be
                                out[t][18 + 3 * x + y] = lam[6 + x] * C_[x][y] / lam[y] / (al * be)
                    if out == Tg:
                        diag = [str(l) for l in lam[:9]]
                        return dict(slot_map=sm, base_perms=[list(p1), list(p2), list(p3)],
                                    product_of_g_R_to_target=perm, diagonal_P=diag[:3], diagonal_Q=diag[3:6],
                                    diagonal_R=diag[6:9], rescale_A=[str(lam[9 + t]) for t in range(nt)],
                                    rescale_B=[str(lam[9 + nt + t]) for t in range(nt)],
                                    note="target product perm[t] = rescaled (P A Q^-1 x a_t, Q B R^-1 x b_t, R C P^-1 /(a_t b_t)) "
                                         "of product t of g(R); C stored as C[z][x]; equal entry by entry")
    return None


def main():
    sdir, famf, clf, outf = sys.argv[1:5]
    res = {}
    R = load_txt(os.path.join(sdir, "R_support138.txt"))
    others = {n: load_txt(os.path.join(sdir, f)) for n, f in (("A", "A_support138.txt"), ("B", "B_support138.txt"),
              ("Sharma2026", "Sharma2026_support138.txt"), ("Perminov2026", "Perminov2026_support138.txt"))}
    res["1_brent"] = {"R": brent_ok(R), **{n: brent_ok(S) for n, S in others.items()}}
    res["1_support"] = {"R": support(R), **{n: support(S) for n, S in others.items()}}
    fam = json.load(open(famf))
    coords = [tuple(c) for c in fam["coords"]]; eu, ev = fam["exp_u"], fam["exp_v"]
    n = len(coords)
    res["1_family_matches_R"] = (n == 138 and sorted(coords) == sorted((t, c) for t in range(23) for c in range(27) if R[t][c])
                                 and all(F(x) == R[t][c] for (t, c), x in zip(coords, fam["coefficient_at_R"])))
    res["1_constant_coordinates"] = sum(1 for a, b in zip(eu, ev) if a == 0 and b == 0)
    res["1_exponent_range"] = sorted(set(eu) | set(ev))
    pos = {tc: a for a, tc in enumerate(coords)}
    sym = [[{} for _ in range(27)] for _ in range(23)]
    for a, (t, c) in enumerate(coords):
        sym[t][c] = {(eu[a], ev[a]): R[t][c]}
    # 2, 3, 4
    shape = Counter(); brows = []; tri = []; brent_curve = True
    for i in range(9):
        for j in range(9):
            for k in range(9):
                ts = [t for t in range(23) if R[t][i] and R[t][9 + j] and R[t][18 + k]]
                tg = (i, j, k) in TGT
                shape[("target" if tg else "zero", len(ts))] += 1
                lp = {}
                for t in ts:
                    lp = ladd(lp, lmul(lmul(sym[t][i], sym[t][9 + j]), sym[t][18 + k]))
                if not zero_on_curve(ladd(lp, {(0, 0): F(-1)} if tg else {})):
                    brent_curve = False
                if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
                    row = [0] * n
                    for a_ in (pos[(ts[0], i)], pos[(ts[0], 9 + j)], pos[(ts[0], 18 + k)]):
                        row[a_] += 1
                    if len(ts) == 2:
                        for a_ in (pos[(ts[1], i)], pos[(ts[1], 9 + j)], pos[(ts[1], 18 + k)]):
                            row[a_] -= 1
                    brows.append(row)
                if len(ts) == 3:
                    # residual as Laurent polynomial in independent u, v; is it (2v - u - 1) times a monomial?
                    lead = min(lp)
                    norm = {(a - lead[0], b - lead[1]): c / lp[lead] for (a, b), c in lp.items()}
                    curve = {(0, 1): F(2), (1, 0): F(-1), (0, 0): F(-1)}
                    ok = any({(a + da, b + db): c * s for (a, b), c in curve.items()} == norm
                             for da in range(-2, 3) for db in range(-2, 3) for s in (F(1), F(-1), F(1, 2), F(-1, 2), F(2), F(-2)))
                    tri.append(dict(cell=[i, j, k], laurent={f"u^{a} v^{b}": str(c) for (a, b), c in sorted(lp.items())},
                                    multiple_of_2v_minus_u_minus_1=ok))
    res["2_cell_shapes"] = {f"{a}_{b}terms": c for (a, b), c in sorted(shape.items())}
    res["3_brent_identity_on_curve"] = brent_curve
    res["4_three_term_cells"] = tri
    # 5
    Tv = trivial_vectors(R, coords)
    resc = Tv[9:]
    aug = Tv + [list(eu), list(ev)]
    res["5_lattices"] = {name: dict(zip(("rank", "unit_pivots_only"), unit_pivot_rank(rows)))
                         for name, rows in (("binomial", brows), ("rescalings", resc), ("trivial", Tv), ("trivial_plus_uv", aug))}
    res["5_augmented_orthogonal_to_binomial"] = all(sum(x * y for x, y in zip(b, w)) == 0 for b in brows for w in aug)
    res["5_binomial_equations"] = len(brows)
    # 6
    ms = [to_m(r) for r in sym]
    tr = traces(ms, {}, lmul, ladd)
    targets = {"1": {(0, 0): F(1)}, "2": {(0, 0): F(2)}, "-1": {(0, 0): F(-1)}, "-u": {(1, 0): F(-1)},
               "-1/u": {(-1, 0): F(-1)}, "1/(2v)": {(0, -1): F(1, 2)}, "u/(2v)": {(1, -1): F(1, 2)},
               "2v/u": {(-1, 1): F(2)}, "2v": {(0, 1): F(2)}}
    closed = Counter(); unmatched = 0
    for lp in tr:
        if zero_on_curve(lp):
            closed["0"] += 1; continue
        hit = [nm for nm, Tg in targets.items() if zero_on_curve(ladd(lp, lscale(Tg, -1)))]
        if len(hit) == 1:
            closed[hit[0]] += 1
        else:
            unmatched += 1
    res["6_traces"] = dict(expressions=len(tr), closed_forms_on_curve=dict(closed), unmatched=unmatched)
    # 7
    cl = json.load(open(clf))["step3"]
    g = cl["g"]; sm = g[0]; pp = [tuple(int(x) for x in s.strip("()").split(",")) for s in g[1:]]
    mono = [[(R[t][c], eu[pos[(t, c)]], ev[pos[(t, c)]]) if R[t][c] else 0 for c in range(27)] for t in range(23)]
    gy = apply_g(mono, sm, *pp)
    idxR = {mask(r): t for t, r in enumerate(R)}
    assert len(idxR) == 23
    gyo = [None] * 23
    for r in gy:
        gyo[idxR[mask(r)]] = r
    su, sv = cl["tau_exponent_u"], cl["tau_exponent_v"]; s2 = cl["tau_valuations"]["2"]; sg = cl["tau_signs"]
    ok7 = True
    for a, (t, c) in enumerate(coords):
        cy, ay, by = gyo[t][c]
        const = F(cy) / R[t][c]
        col = [Tv[k][a] for k in range(len(Tv))]
        dot = lambda s: sum(x * y for x, y in zip(col, s))
        if dot(su) != ay + eu[a] + ev[a] or dot(sv) != by - ev[a] or dot(s2) != vp(const, 2) \
                or primes_of([const]) not in ([], [2]) or dot(sg) % 2 != (1 if const < 0 else 0):
            ok7 = False
    autos = [(s_, p1, p2, p3) for s_ in SLOT for p1 in PERMS for p2 in PERMS for p3 in PERMS
             if Counter(mask(r) for r in apply_g(R, s_, p1, p2, p3)) == Counter(mask(r) for r in R)]
    res["7_maps_tested"] = len(SLOT) * len(PERMS) ** 3
    res["7_pattern_automorphisms"] = [[a[0]] + [list(p) for p in a[1:]] for a in autos]
    res["7_tau_identity_holds_symbolically"] = ok7
    # 8
    res["8_j_from_traces"] = {}
    for nm, S in [("R", R)] + list(others.items()):
        j, big = j_of(S)
        res["8_j_from_traces"][nm] = dict(j=str(j) if j is not None else None, values_ge_11=big)
    dy = {}
    for v in (F(1), F(1, 4), F(-1, 2)):
        u = 2 * v - 1
        dy[str(v)] = all(((x := R[t][c] * u ** eu[a] * v ** ev[a]).denominator & (x.denominator - 1)) == 0
                         and (abs(x.numerator) & (abs(x.numerator) - 1)) == 0 for a, (t, c) in enumerate(coords))
    res["8_signed_powers_of_2_at_v"] = dy
    p89 = os.path.join(sdir, "s138_89_rational_classes.json")
    if os.path.exists(p89):
        mem = json.load(open(p89))["schemes"].values()
        okj = 0; seen = set(); nmem = 0; okb = 0
        for m in mem:
            sc = m["scheme"]
            fr = lambda x: F(x[0], x[1]) if isinstance(x, list) else F(x)     # [numerator, denominator] or integer
            S = [[fr(x) for x in a + b + c] for a, b, c in zip(sc["u"], sc["v"], sc["w"])]
            if not brent_ok(S):     # the file may store the third factor as c_ik: transpose it
                S = [r[:18] + [r[18 + 3 * (e % 3) + e // 3] for e in range(9)] for r in S]
            nmem += 1
            okb += brent_ok(S) and support(S) == 138
            j, _ = j_of(S)
            if j is not None and str(j) == str(F(m["j"])):
                okj += 1
            seen.add(j)
        res["8_89_members"] = dict(members=nmem, brent_and_support_138=okb, j_matches_label=okj, distinct_j=len(seen))
    # 9
    res["9_transporters"] = {nm: transporter(R, others[nm]) for nm in ("Sharma2026", "Perminov2026")}
    json.dump(res, open(outf, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("9_") and k != "4_three_term_cells"}, indent=0)[:4000])
    print("transporters found:", {k: v is not None for k, v in res["9_transporters"].items()})
    print("three-term cells:", [(x["cell"], x["multiple_of_2v_minus_u_minus_1"], x["laurent"]) for x in tri])


if __name__ == "__main__":
    main()
