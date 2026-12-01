"""Compact mod-3 one-hot encoder (after the archive's gf3lns_span.py), written for slice S1 with three extra hooks:
 - full-scheme mode (n products, nothing fixed) with per-coefficient value literals usable as ASSUMPTIONS (method 63)
 - optional shape cap (<= cap nonzeros per factor) (method 64)
 - support cardinality optional, so the nz literals can be used as MaxSAT soft literals (methods 3, 62)
Coefficient at (t,c): A = value 1, B = value 2 (never both), Z = nonzero.  Identities as one-hot mod-3 counters."""
import itertools, os, sys
from pysat.card import CardEnc, EncType
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common

class CNF:
    def __init__(self): self.n = 0; self.cl = []
    def new(self): self.n += 1; return self.n
    def add(self, c): self.cl.append(c)

def build(n, const_fn, budget=None, lex=True, shape_cap=None, scale_sb=True):
    """n products; const_fn(i,j,k) -> required mod-3 sum of the n products (target minus fixed contribution)."""
    F = CNF()
    A = [[F.new() for c in range(27)] for t in range(n)]
    B = [[F.new() for c in range(27)] for t in range(n)]
    Z = [[F.new() for c in range(27)] for t in range(n)]
    for t in range(n):
        for c in range(27):
            F.add([-A[t][c], -B[t][c]]); F.add([-Z[t][c], A[t][c], B[t][c]]); F.add([Z[t][c], -A[t][c]]); F.add([Z[t][c], -B[t][c]])
        for s in range(3):
            F.add([Z[t][9 * s + c] for c in range(9)])
            if shape_cap:
                ce = CardEnc.atmost(lits=[Z[t][9 * s + c] for c in range(9)], bound=shape_cap, top_id=F.n, encoding=EncType.seqcounter)
                F.cl += ce.clauses; F.n = max(F.n, ce.nv)
        if scale_sb:
            for off in (0, 9):
                for c in range(9): F.add([-B[t][off + c]] + [Z[t][off + c2] for c2 in range(c)])
    if lex:
        for t in range(n - 1):
            for c in range(9):
                for c1 in range(c):
                    F.add([-Z[t][c]] + [Z[t][c2] for c2 in range(c)] + [-Z[t + 1][c1]] + [Z[t + 1][c2] for c2 in range(c1)])
    for (i, j, k) in common.KEYS:
        tg = const_fn(i, j, k) % 3
        st = [F.new() for r in range(3)]
        F.add([st[0]]); F.add([-st[1]]); F.add([-st[2]])
        for t in range(n):
            zu, zv, zw = Z[t][i], Z[t][9 + j], Z[t][18 + k]; bu, bv, bw = B[t][i], B[t][9 + j], B[t][18 + k]
            nn = F.new(); F.cl += [[-nn, zu], [-nn, zv], [-nn, zw], [nn, -zu, -zv, -zw]]
            sg = F.new()
            for x, y, w in itertools.product([0, 1], repeat=3):
                lits = [bu if x else -bu, bv if y else -bv, bw if w else -bw]
                F.add([-l for l in lits] + ([sg] if (x + y + w) % 2 else [-sg]))
            p_ = F.new(); q_ = F.new()
            F.cl += [[-p_, nn], [-p_, -sg], [p_, -nn, sg], [-q_, nn], [-q_, sg], [q_, -nn, -sg]]
            nst = [F.new() for r in range(3)]
            for r in range(3):
                F.add([-st[r], p_, q_, nst[r]]); F.add([-st[r], -p_, nst[(r + 1) % 3]]); F.add([-st[r], -q_, nst[(r + 2) % 3]])
            F.add(nst); [F.add([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r + 1, 3)]
            st = nst
        F.add([st[tg]])
    if budget is not None:
        lits = [Z[t][c] for t in range(n) for c in range(27)]
        ce = CardEnc.atmost(lits=lits, bound=budget, top_id=F.n, encoding=EncType.seqcounter)
        F.cl += ce.clauses; F.n = max(F.n, ce.nv)
    F.A, F.B, F.Z, F.nprod = A, B, Z, n
    return F

def decode(F, model):
    val = set(l for l in model if l > 0)
    return [tuple(1 if F.A[t][c] in val else (2 if F.B[t][c] in val else 0) for c in range(27)) for t in range(F.nprod)]

def const_from_fixed(fixed3):
    """fixed3: list of 27-tuples mod 3.  Returns const_fn giving target minus fixed contribution (mod 3)."""
    def f(i, j, k):
        return (common.TGT[(i, j, k)] - sum(r[i] * r[9 + j] * r[18 + k] for r in fixed3)) % 3
    return f
