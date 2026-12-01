"""Abstract pseudo-Boolean model for EXACT dyadic completion of a residual (ring Z[1/2], no prime shadow).
Freed product t, slot position c (0..26): coefficient = 0 or sign*2^k, k in KEXP.
Booleans: nz[t][c], sg[t][c], ex[t][c][k].  Per (t,i,j) pair-exponent one-hot puv[F]; per product pe[E], pos[E], neg[E].
Each Brent identity: sum_t sum_E 2^(E+SH) (pos - neg) == 2^SH * rhs, rhs = T - sum(fixed) (exact dyadic).
Output: Model with .nvars, .clauses (lists of ints), .lin (list of (terms[(coef,var)], rhs) equalities),
.card (list of vars, bound) and a decode(val: var->bool) -> rows of Fractions."""
import itertools
from fractions import Fraction

KEXP = list(range(-3, 4))          # exponents allowed per coefficient
SH = 9                              # 3*max|k| : scale so that every product value is an integer

class Model:
    def __init__(self):
        self.nvars = 0; self.clauses = []; self.lin = []; self.card = None
    def new(self):
        self.nvars += 1; return self.nvars
    def clause(self, lits): self.clauses.append(list(lits))
    def iff_and(self, y, xs):
        for x in xs: self.clause([-y, x])
        self.clause([y] + [-x for x in xs])

def build(fixed, m, budget_freed, residual_target, lex=True, kexp=None):
    K = kexp if kexp is not None else KEXP
    kmax = max(abs(k) for k in K); sh = 3 * kmax
    M = Model()
    nz = [[M.new() for c in range(27)] for t in range(m)]
    sg = [[M.new() for c in range(27)] for t in range(m)]
    ex = [[{k: M.new() for k in K} for c in range(27)] for t in range(m)]
    for t in range(m):
        for c in range(27):
            M.clause([nz[t][c], -sg[t][c]])
            for k in K: M.clause([nz[t][c], -ex[t][c][k]])
            M.lin.append(([(1, ex[t][c][k]) for k in K] + [(-1, nz[t][c])], 0))
            for k1, k2 in itertools.combinations(K, 2): M.clause([-ex[t][c][k1], -ex[t][c][k2]])
            M.clause([-nz[t][c]] + [ex[t][c][k] for k in K])
        for s in range(3): M.clause([nz[t][9 * s + c] for c in range(9)])
        for off in (0, 9):   # scaling symmetry: first nonzero of u and of v is exactly +1
            for c in range(9):
                pre = [nz[t][off + c2] for c2 in range(c)]
                M.clause([-nz[t][off + c]] + pre + [-sg[t][off + c]])
                if 0 in K: M.clause([-nz[t][off + c]] + pre + [ex[t][off + c][0]])
    if lex:
        for t in range(m - 1):
            for c in range(9):
                for c1 in range(c):
                    M.clause([-nz[t][c]] + [nz[t][c2] for c2 in range(c)] + [-nz[t + 1][c1]] + [nz[t + 1][c2] for c2 in range(c1)])
    FR = list(range(-2 * kmax, 2 * kmax + 1)); ER = list(range(-3 * kmax, 3 * kmax + 1))
    puv = {}
    for t in range(m):
        for i in range(9):
            for j in range(9):
                nuv = M.new(); M.iff_and(nuv, [nz[t][i], nz[t][9 + j]])
                P = {F: M.new() for F in FR}
                for F in FR: M.clause([-P[F], nuv])
                for ku in K:
                    for kv in K:
                        M.clause([-ex[t][i][ku], -ex[t][9 + j][kv], P[ku + kv]])
                M.lin.append(([(1, P[F]) for F in FR] + [(-1, nuv)], 0))
                puv[(t, i, j)] = (nuv, P)
    for (i, j, k) in itertools.product(range(9), repeat=3):
        terms = []
        for t in range(m):
            nuv, P = puv[(t, i, j)]
            n = M.new(); M.iff_and(n, [nuv, nz[t][18 + k]])
            s = M.new()
            a, b, c_ = sg[t][i], sg[t][9 + j], sg[t][18 + k]
            for x, y, z in itertools.product([0, 1], repeat=3):
                lits = [a if x else -a, b if y else -b, c_ if z else -c_]
                M.clause([-l for l in lits] + ([s] if (x + y + z) % 2 else [-s]))
            pe = {E: M.new() for E in ER}
            for E in ER: M.clause([-pe[E], n])
            for F in FR:
                for kw in K:
                    M.clause([-P[F], -ex[t][18 + k][kw], pe[F + kw]])
            M.lin.append(([(1, pe[E]) for E in ER] + [(-1, n)], 0))
            for E in ER:
                p = M.new(); q = M.new()
                M.iff_and(p, [pe[E], -s]); M.iff_and(q, [pe[E], s])
                terms.append((2 ** (E + sh), p)); terms.append((-(2 ** (E + sh)), q))
        rhs = Fraction(residual_target[(i, j, k)]) * (2 ** sh)
        assert rhs.denominator == 1, "residual not representable at this scale"
        M.lin.append((terms, int(rhs)))
    M.card = ([nz[t][c] for t in range(m) for c in range(27)], budget_freed)
    def decode(val):
        rows = []
        for t in range(m):
            r = []
            for c in range(27):
                if val(nz[t][c]):
                    kk = next(k for k in K if val(ex[t][c][k]))
                    r.append(Fraction(-1 if val(sg[t][c]) else 1) * Fraction(2) ** kk)
                else: r.append(Fraction(0))
            rows.append(r)
        return rows
    M.decode = decode; M.nz = nz; M.sg = sg; M.ex = ex
    return M
