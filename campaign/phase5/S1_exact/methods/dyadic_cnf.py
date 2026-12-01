"""Exact dyadic completion as pure CNF (PB-to-CNF via binary adders), ring Z[1/2], no prime shadow.
Coefficient = 0 or sign*2^k (k in K).  Product value scaled by 2^sh is sign*2^(E+sh), E = ku+kv+kw.
Each identity: sum_t val_t == 2^sh * rhs, decided EXACTLY modulo 2^W (W large enough that no wrap can fake equality):
val_t in two's complement W bits: bit b = pe[b] if positive, prefix-OR_{E<=b} pe[E] if negative.
m terms summed with ripple-carry full adders; the W-bit result is forced to the constant rhs (two's complement).
Solver: CaDiCaL (pysat).  Returns ("SAT", rows) / ("UNSAT", None) / ("UNKNOWN", None)."""
import itertools, os, sys, time
from fractions import Fraction
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common

KEXP = list(range(-3, 4))

class CNF:
    def __init__(self): self.n = 0; self.cl = []
    def new(self): self.n += 1; return self.n
    def add(self, c): self.cl.append(c)
    def iff_and(self, y, xs):
        for x in xs: self.add([-y, x])
        self.add([y] + [-x for x in xs])
    def iff_or(self, y, xs):
        for x in xs: self.add([y, -x])
        self.add([-y] + list(xs))
    def xor3(self, y, a, b, c):
        for x, yy, z in itertools.product([0, 1], repeat=3):
            lits = [a if x else -a, b if yy else -b, c if z else -c]
            self.add([-l for l in lits] + ([y] if (x + yy + z) % 2 else [-y]))
    def xor2(self, y, a, b):
        self.add([-y, a, b]); self.add([-y, -a, -b]); self.add([y, -a, b]); self.add([y, a, -b])
    def maj(self, y, a, b, c):
        self.add([-y, a, b]); self.add([-y, a, c]); self.add([-y, b, c]); self.add([y, -a, -b]); self.add([y, -a, -c]); self.add([y, -b, -c])

def build(fixed, m, budget_freed, kexp=None, lex=True, shape_cap=None):
    K = kexp if kexp is not None else KEXP
    kmax = max(abs(k) for k in K); sh = 3 * kmax
    W = 2 * kmax * 3 + 1 + (m.bit_length() + 1)      # bits: product magnitude up to 2^(2*sh), m terms
    R = common.residual_target(fixed)
    F = CNF()
    nz = [[F.new() for c in range(27)] for t in range(m)]
    sg = [[F.new() for c in range(27)] for t in range(m)]
    ex = [[{k: F.new() for k in K} for c in range(27)] for t in range(m)]
    for t in range(m):
        for c in range(27):
            F.add([nz[t][c], -sg[t][c]])
            for k in K: F.add([nz[t][c], -ex[t][c][k]])
            for k1, k2 in itertools.combinations(K, 2): F.add([-ex[t][c][k1], -ex[t][c][k2]])
            F.add([-nz[t][c]] + [ex[t][c][k] for k in K])
        for s in range(3):
            F.add([nz[t][9 * s + c] for c in range(9)])
            if shape_cap:
                ce = CardEnc.atmost(lits=[nz[t][9 * s + c] for c in range(9)], bound=shape_cap, top_id=F.n, encoding=EncType.seqcounter)
                F.cl += ce.clauses; F.n = max(F.n, ce.nv)
        for off in (0, 9):
            for c in range(9):
                pre = [nz[t][off + c2] for c2 in range(c)]
                F.add([-nz[t][off + c]] + pre + [-sg[t][off + c]])
                if 0 in K: F.add([-nz[t][off + c]] + pre + [ex[t][off + c][0]])
    if lex:
        for t in range(m - 1):
            for c in range(9):
                for c1 in range(c):
                    F.add([-nz[t][c]] + [nz[t][c2] for c2 in range(c)] + [-nz[t + 1][c1]] + [nz[t + 1][c2] for c2 in range(c1)])
    FR = list(range(-2 * kmax, 2 * kmax + 1)); ER = list(range(-3 * kmax, 3 * kmax + 1))
    puv = {}
    for t in range(m):
        for i in range(9):
            for j in range(9):
                nuv = F.new(); F.iff_and(nuv, [nz[t][i], nz[t][9 + j]])
                P = {f: F.new() for f in FR}
                for f in FR: F.add([-P[f], nuv])
                for ku in K:
                    for kv in K: F.add([-ex[t][i][ku], -ex[t][9 + j][kv], P[ku + kv]])
                for f1, f2 in itertools.combinations(FR, 2): F.add([-P[f1], -P[f2]])
                puv[(t, i, j)] = (nuv, P)
    TRUE = F.new(); F.add([TRUE])
    for (i, j, k) in itertools.product(range(9), repeat=3):
        words = []
        for t in range(m):
            nuv, P = puv[(t, i, j)]
            n = F.new(); F.iff_and(n, [nuv, nz[t][18 + k]])
            s = F.new(); F.xor3(s, sg[t][i], sg[t][9 + j], sg[t][18 + k])
            pe = {E: F.new() for E in ER}
            for E in ER: F.add([-pe[E], n])
            F.add([-n] + [pe[E] for E in ER])
            for f in FR:
                for kw in K: F.add([-P[f], -ex[t][18 + k][kw], pe[f + kw]])
            for e1, e2 in itertools.combinations(ER, 2): F.add([-pe[e1], -pe[e2]])
            # two's complement word of sign*2^(E+sh)
            bits = []; prefix = None
            for b in range(W):
                E = b - sh
                has = E in pe
                if has:
                    npre = F.new()
                    if prefix is None: F.iff_or(npre, [pe[E]])
                    else: F.iff_or(npre, [prefix, pe[E]])
                    prefix = npre
                    bit = F.new()
                    # bit = s ? prefix : pe[E]
                    F.add([-bit, s, pe[E]]); F.add([-bit, -s, prefix]); F.add([bit, s, -pe[E]]); F.add([bit, -s, -prefix])
                else:
                    if prefix is None: bit = -TRUE
                    else:
                        bit = F.new(); F.iff_and(bit, [s, prefix])    # high bits: 1 iff negative and nonzero
                bits.append(bit)
            words.append(bits)
        # ripple-carry sum of words mod 2^W
        acc = words[0]
        for w in words[1:]:
            carry = -TRUE; out = []
            for b in range(W):
                sm = F.new(); F.xor3(sm, acc[b], w[b], carry)
                if b < W - 1:
                    nc = F.new(); F.maj(nc, acc[b], w[b], carry); carry = nc
                out.append(sm)
            acc = out
        rhs = Fraction(R[(i, j, k)]) * (2 ** sh)
        assert rhs.denominator == 1
        rv = int(rhs) % (1 << W)
        for b in range(W): F.add([acc[b] if (rv >> b) & 1 else -acc[b]])
    lits = [nz[t][c] for t in range(m) for c in range(27)]
    card = CardEnc.atmost(lits=lits, bound=budget_freed, top_id=F.n, encoding=EncType.seqcounter)
    F.cl += card.clauses; F.n = max(F.n, card.nv)
    def decode(model):
        val = set(l for l in model if l > 0)
        rows = []
        for t in range(m):
            r = []
            for c in range(27):
                if nz[t][c] in val:
                    kk = next(k for k in K if ex[t][c][k] in val)
                    r.append(Fraction(-1 if sg[t][c] in val else 1) * Fraction(2) ** kk)
                else: r.append(Fraction(0))
            rows.append(r)
        return rows
    return F, decode

def solve(fixed, m, budget_freed, timeout_s, rng, kexp=None, shape_cap=None, solver="cadical153"):
    F, decode = build(fixed, m, budget_freed, kexp=kexp, shape_cap=shape_cap)
    t0 = time.time()
    with Solver(name=solver, bootstrap_with=F.cl) as s:
        # wall enforced by the detached-process killer; conflict budget as a soft cap
        s.conf_budget(int(min(2e9, 20000 * timeout_s)))
        r = s.solve_limited()
        if r is True: return "SAT", decode(s.get_model())
        if r is False: return "UNSAT", None
        return "UNKNOWN", None
