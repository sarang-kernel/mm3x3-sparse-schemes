"""hensel_fallback.py -- Phase 12 W2 fallback: p-adic lifting of a mod-p walk state on its own support pattern
(15 November 2026, after council round 1).  Method of code/inherited/gfplift.py and of Phase 11 way R07 (track2/hensel.py):
the Jacobian of the 729 identities with respect to the nonzero positions is taken mod p at the state, Gaussian elimination
with a random column order splits the positions into pivots and free ones, the free positions keep their symmetric
residues (-1, 0, 1 for p = 3) for ever, and Newton's method lifts the pivots p-adically to p^N; every coordinate is then
reconstructed as a rational a/b and the scheme is checked exactly.  Several column orders are tried.  The target cells use
the campaign convention (A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x]; TGT = {(3x+y, 3y+z, 3z+x)}).
A returned scheme has been checked exactly here; w2_lift.py checks it again with verify.py.
w2_lift.py calls it when the exact pattern solver is undecided, times out or errs, and on every pattern of rank <= 22 whatever
the exact answer (a cross-check: on an infeasible pattern no rational scheme exists, so the fallback can only fail)."""
import math, random
from fractions import Fraction as F

TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
KEYS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def residual(x, n):
    out = {}
    for (i, j, k) in KEYS:
        s = 0
        for t in range(n):
            a = x[27 * t + i]
            if a:
                b = x[27 * t + 9 + j]
                if b:
                    c = x[27 * t + 18 + k]
                    if c:
                        s += a * b * c
        out[(i, j, k)] = s - (1 if (i, j, k) in TGT else 0)
    return out


def ratrec(a, m):
    bound = math.isqrt(m // 2); r0, r1, s0, s1 = m, a % m, 0, 1
    while r1 > bound:
        q = r0 // r1; r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    if s1 == 0 or abs(s1) > bound:
        return None
    return F(r1, s1) if s1 > 0 else F(-r1, -s1)


def _solver(J, p, order):
    """row-reduce J (rows x cols) mod p with the column order given; returns (pivot columns, rank, row ops)."""
    m = len(J); M = [row[:] for row in J]; piv = []; r = 0; ops = []
    for c in order:
        q = next((i for i in range(r, m) if M[i][c] % p), None)
        if q is None:
            continue
        M[r], M[q] = M[q], M[r]; ops.append(("swap", r, q)); inv = pow(M[r][c] % p, -1, p)
        M[r] = [(v * inv) % p for v in M[r]]; ops.append(("scale", r, inv))
        for i in range(m):
            if i != r and M[i][c] % p:
                f = M[i][c]; M[i] = [(vi - f * vr) % p for vi, vr in zip(M[i], M[r])]; ops.append(("sub", i, r, f))
        piv.append(c); r += 1
        if r == m:
            break
    return piv, r, ops


def _apply(ops, b, p):
    b = b[:]
    for op in ops:
        if op[0] == "swap":
            b[op[1]], b[op[2]] = b[op[2]], b[op[1]]
        elif op[0] == "scale":
            b[op[1]] = (b[op[1]] * op[2]) % p
        else:
            b[op[1]] = (b[op[1]] - op[3] * b[op[2]]) % p
    return b


def lift(V, p, N=48, tries=8, seed=0, all_coords=False):
    """V: rank x 3 x 9 residues mod p (or signed).  Returns (rows of 27 Fractions, how) or (None, reason).
    all_coords=True takes every coordinate as an unknown (zeros may become multiples of p; used for rank <= 22, where the
    support does not matter); the state's own nonzero positions come first in every column order.  From the second try
    on, the free coordinates take random integer values congruent to their residues (r, r - p or r + p)."""
    n = len(V)
    x0 = [int(v) % p for prod in V for f in prod for v in f]
    sym = lambda r: r if r <= p // 2 else r - p
    own = [i for i, v in enumerate(x0) if v]
    pat = own + [i for i in range(len(x0)) if not x0[i]] if all_coords else own
    if any(v % p for v in residual(x0, n).values()):
        return None, "state is not a solution mod p"
    x = [sym(v) for v in x0]
    if all(v == 0 for v in residual(x, n).values()):
        return [x[27 * t:27 * t + 27] for t in range(n)], "direct (symmetric residues)"
    J = []
    for (i, j, k) in KEYS:
        row = []
        for idx in pat:
            t, pos = divmod(idx, 27); s, e = divmod(pos, 9)
            u, v, w = x0[27 * t + i], x0[27 * t + 9 + j], x0[27 * t + 18 + k]
            val = (v * w if e == i else 0) if s == 0 else ((u * w if e == j else 0) if s == 1 else (u * v if e == k else 0))
            row.append(val % p)
        J.append(row)
    rng = random.Random(seed); reasons = []
    no = len(own)
    for tr in range(tries):
        order = list(range(no)); rng.shuffle(order)
        if all_coords:
            rest = list(range(no, len(pat))); rng.shuffle(rest); order += rest
        piv, r, ops = _solver(J, p, order)
        y = x[:]; mod = p; ok = True
        if tr > 0:   # vary the free values within their residue classes
            pivset = {pat[c] for c in piv}
            for idx in own:
                if idx not in pivset:
                    y[idx] = sym(x0[idx]) + p * rng.choice((0, -1, 1))
        for step in range(1, N):
            R = residual(y, n)
            if any(R[kk] % mod for kk in KEYS):
                ok = False; reasons.append(f"order {tr}: lost precision at step {step}"); break
            b = _apply(ops, [(-(R[kk] // mod)) % p for kk in KEYS], p)
            if any(b[i] % p for i in range(r, len(b))):
                ok = False; reasons.append(f"order {tr}: Hensel step {step} unsolvable (singular Jacobian)")
                if step == 1:   # solvability of step 1 does not depend on the column order
                    return None, reasons[-1]
                break
            for i, c in enumerate(piv):
                y[pat[c]] += b[i] * mod
            mod *= p
        if not ok:
            continue
        q = [F(0)] * len(y)
        for idx in pat:
            if y[idx] % mod == 0:   # an unknown that stayed zero (possible only with all_coords)
                continue
            rr = ratrec(y[idx] % mod, mod)
            if rr is None:
                ok = False; break
            q[idx] = rr
        if not ok:
            reasons.append(f"order {tr}: rational reconstruction failed"); continue
        if all(v == 0 for v in residual(q, n).values()):
            return [q[27 * t:27 * t + 27] for t in range(n)], f"Hensel to {p}^{N} + rational reconstruction (order {tr})"
        reasons.append(f"order {tr}: reconstructed point not exact (p-adic point not rational)")
    return None, "; ".join(reasons[-3:])
