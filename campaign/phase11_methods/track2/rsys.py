"""rsys.py -- the Brent equations restricted to a support pattern, and a randomised propagation solver over a field.

Equations: for every cell (i,j,k) with at least one term, sum over products t of x[t,i] x[t,9+j] x[t,18+k] = delta.
Each equation is multilinear and each variable occurs in at most one of its monomials, so an equation with exactly one
unknown variable determines it (the coefficient is a product of two known nonzero values).  The propagation solver
assigns random nonzero values to a variable whenever no equation has exactly one unknown, and checks every equation
whose variables are all known.  No parametrisation of the family is used.
"""
import random
from t2core import cells, TGT


class PatternSystem:
    def __init__(self, positions):
        self.coords = sorted(positions)
        self.pos = {tc: a for a, tc in enumerate(self.coords)}
        sk = [[0] * 27 for _ in range(23)]
        for t, c in self.coords:
            sk[t][c] = 1
        self.eqs = []  # (monomials [(a,b,c)], rhs)
        for cl, ts in sorted(cells(sk).items()):
            mons = [(self.pos[(t, cl[0])], self.pos[(t, 9 + cl[1])], self.pos[(t, 18 + cl[2])]) for t in ts]
            self.eqs.append((mons, 1 if cl in TGT else 0, cl))
        self.n = len(self.coords)
        self.var_eqs = [[] for _ in range(self.n)]
        for e, (mons, _, _) in enumerate(self.eqs):
            for m in mons:
                for a in m:
                    self.var_eqs[a].append(e)

    def residual(self, x, mul=lambda a, b: a * b):
        out = []
        for mons, rhs, _ in self.eqs:
            s = 0
            for a, b, c in mons:
                s = s + x[a] * x[b] * x[c]
            out.append(s - rhs)
        return out

    def to_scheme(self, x, zero=0):
        s = [[zero] * 27 for _ in range(23)]
        for a, (t, c) in enumerate(self.coords):
            s[t][c] = x[a]
        return s


class Fp:
    def __init__(self, p):
        self.p = p

    def norm(self, a):
        return a % self.p

    def inv(self, a):
        return pow(a % self.p, -1, self.p)

    def rand(self, rng):
        return rng.randrange(1, self.p)


def propagate(S, field, rng, preset=None, order=None, max_free=None):
    """returns (x, free_list, used) or None on contradiction.  used[a] = equation index that determined variable a."""
    p = field.p
    n = S.n
    x = [None] * n
    used = [None] * n
    free = []
    unk = [len({a for m in mons for a in m}) for mons, _, _ in S.eqs]
    eq_vars = [sorted({a for m in mons for a in m}) for mons, _, _ in S.eqs]
    queue = []
    checked = [False] * len(S.eqs)

    def setv(a, val):
        x[a] = val
        for e in S.var_eqs[a]:
            unk[e] -= 1
            if unk[e] <= 1:
                queue.append(e)

    def process():
        while queue:
            e = queue.pop()
            mons, rhs, _ = S.eqs[e]
            if unk[e] == 0:
                if checked[e]:
                    continue
                checked[e] = True
                s = sum(x[a] * x[b] * x[c] for a, b, c in mons) - rhs
                if s % p:
                    return False
            elif unk[e] == 1:
                a0 = next(a for a in eq_vars[e] if x[a] is None)
                rest, coef = -rhs, None
                for m in mons:
                    if a0 in m:
                        o = [x[a] for a in m if a != a0]
                        coef = o[0] * o[1]
                    else:
                        rest += x[m[0]] * x[m[1]] * x[m[2]]
                coef %= p
                if coef == 0:
                    return False
                val = (-rest * pow(coef, -1, p)) % p
                if val == 0:
                    return False
                used[a0] = e
                setv(a0, val)
        return True
    for e in range(len(S.eqs)):
        if unk[e] <= 1:
            queue.append(e)
    preset = preset or {}
    order = order or list(range(n))
    oi = 0
    while True:
        if not process():
            return None
        if all(v is not None for v in x):
            break
        while x[order[oi]] is not None:
            oi += 1
        a = order[oi]
        val = preset[a] % p if a in preset else field.rand(rng)
        free.append(a)
        if max_free is not None and len(free) > max_free:
            return None
        setv(a, val)
    return x, free, used


def dfs_solve(S, p, rng, preset=None, node_limit=200000):
    """backtracking search over F_p^* with propagation: returns (x, decisions, used) or None.
    decisions = list of variables set by a decision (with their values), used[a] = equation that determined a."""
    n = S.n
    eq_vars = [sorted({a for m in mons for a in m}) for mons, _, _ in S.eqs]
    preset = preset or {}
    nodes = [0]

    def prop(x, used, unk, queue):
        while queue:
            e = queue.pop()
            mons, rhs, _ = S.eqs[e]
            u = unk[e]
            if u == 0:
                s = sum(x[a] * x[b] * x[c] for a, b, c in mons) - rhs
                if s % p:
                    return False
            elif u == 1:
                a0 = next(a for a in eq_vars[e] if x[a] is None)
                rest, coef = -rhs, None
                for m in mons:
                    if a0 in m:
                        o = [x[a] for a in m if a != a0]
                        coef = (o[0] * o[1]) % p
                    else:
                        rest += x[m[0]] * x[m[1]] * x[m[2]]
                if coef == 0:
                    return False
                val = (-rest * pow(coef, -1, p)) % p
                if val == 0:
                    return False
                x[a0] = val
                used[a0] = e
                for e2 in S.var_eqs[a0]:
                    unk[e2] -= 1
                    if unk[e2] <= 1:
                        queue.append(e2)
        return True

    def assign(x, used, unk, a, val):
        x = x[:]; used = used[:]; unk = unk[:]
        x[a] = val
        q = []
        for e in S.var_eqs[a]:
            unk[e] -= 1
            if unk[e] <= 1:
                q.append(e)
        ok = prop(x, used, unk, q)
        return ok, x, used, unk

    x0 = [None] * n; used0 = [None] * n
    unk0 = [len(v) for v in eq_vars]
    if not prop(x0, used0, unk0, [e for e in range(len(S.eqs)) if unk0[e] <= 1]):
        return None
    decisions = []

    def rec(x, used, unk):
        nodes[0] += 1
        if nodes[0] > node_limit:
            return None
        un = [a for a in range(n) if x[a] is None]
        if not un:
            return x, used
        best, bk = None, None
        for a in un:
            k = min((unk[e] for e in S.var_eqs[a] if unk[e] >= 2), default=99)
            key = (k, rng.random())
            if bk is None or key < bk:
                best, bk = a, key
        a = best
        vals = [preset[a] % p] if a in preset else rng.sample(range(1, p), p - 1)
        for val in vals:
            ok, x2, u2, k2 = assign(x, used, unk, a, val)
            if ok:
                decisions.append((a, val))
                r = rec(x2, u2, k2)
                if r is not None:
                    return r
                decisions.pop()
        return None
    r = rec(x0, used0, unk0)
    if r is None:
        return None
    return r[0], list(decisions), r[1], nodes[0]
