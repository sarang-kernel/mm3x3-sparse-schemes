"""lib19.py -- Phase 19 independent reference for exc19.c (written separately from the C code; shares only lib18's canonical form).

States are lists of products (u, v, w), each a tuple of 9 residues mod p.  Moves:
  plus_moves(st, p):  t + u = (a - al a')(b)(c) + (al a')(b - be b')(c) + (al a')(be b')(c + (al be)^-1 c'), for the ordered pair
                      (t, u), the assignment of t's slots to the roles a, b, c, and al, be in F_p^*; skipped when a factor is zero.
  raw_flips(st, p):   the flip of fbp.c / lib18.neighbours without the forced reduction (zero products deleted).
  reductions(st, p):  one merge per (pair, slot) whose other two slots are proportional.
"""
from itertools import permutations
from lib18 import canon, from_canon, support_m, valid_m, _prop


def _vsub(x, y, p):
    return tuple((a - b) % p for a, b in zip(x, y))


def _vadd(x, y, p):
    return tuple((a + b) % p for a, b in zip(x, y))


def _vmul(c, x, p):
    return tuple(c * a % p for a in x)


def nonzero(x):
    return any(x)


def plus_moves(st, p):
    n = len(st)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for roles in permutations(range(3)):
                a, b, c = (st[i][roles[0]], st[i][roles[1]], st[i][roles[2]])
                a1, b1, c1 = (st[j][roles[0]], st[j][roles[1]], st[j][roles[2]])
                for al in range(1, p):
                    for be in range(1, p):
                        ga = pow(al * be, -1, p)
                        A2, B2, C2 = _vmul(al, a1, p), _vmul(be, b1, p), _vmul(ga, c1, p)
                        new3 = [(_vsub(a, A2, p), b, c), (A2, _vsub(b, B2, p), c), (A2, B2, _vadd(c, C2, p))]
                        if not all(nonzero(f) for pr in new3 for f in pr):
                            continue
                        prods = []
                        for (x, y, z) in new3:
                            pr = [None, None, None]
                            pr[roles[0]], pr[roles[1]], pr[roles[2]] = x, y, z
                            prods.append(tuple(pr))
                        yield [st[t] for t in range(n) if t not in (i, j)] + prods


def raw_flips(st, p):
    n = len(st)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for k in range(3):
                c = _prop(st[i][k], st[j][k], p)
                if not c:
                    continue
                for a, b in (((k + 1) % 3, (k + 2) % 3), ((k + 2) % 3, (k + 1) % 3)):
                    for L in range(1, p):
                        pi, pj = list(st[i]), list(st[j])
                        pi[k] = st[j][k]
                        pi[a] = _vadd(_vmul(c, st[i][a], p), _vmul(L, st[j][a], p), p)
                        pj[b] = _vsub(st[j][b], _vmul(L, st[i][b], p), p)
                        new = [st[t] for t in range(n) if t not in (i, j)] + [tuple(pi), tuple(pj)]
                        yield [pr for pr in new if all(nonzero(f) for f in pr)]


def reductions(st, p):
    n = len(st)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(3):
                k1, k2 = (k + 1) % 3, (k + 2) % 3
                c1, c2 = _prop(st[i][k1], st[j][k1], p), _prop(st[i][k2], st[j][k2], p)
                if not (c1 and c2):
                    continue
                pj = list(st[j])
                pj[k] = _vadd(st[j][k], _vmul(c1 * c2 % p, st[i][k], p), p)
                rest = [st[t] for t in range(n) if t not in (i, j)]
                yield rest + ([tuple(pj)] if nonzero(pj[k]) else [])


def is_reducible(st, p):
    for _ in reductions(st, p):
        return True
    return False


def excursion(root, p, cap23, cap24, F):
    """(set of canonical returned rank-23 states, rank_drop flag, dict canonical rank-24 state -> level) for one root.
    Depth: at most F flips in all (the last may delete a product), or at most F flips and then one reduction."""
    rets, drop = set(), False
    seen = {}
    level = []
    for x in plus_moves(root, p):
        if support_m(x) > cap24:
            continue
        key = canon(x, p)
        if key not in seen:
            seen[key] = 0
            level.append(key)

    def ret(y):
        nonlocal drop
        if len(y) < 23 or is_reducible(y, p):
            drop = True
            return
        if cap23 and support_m(y) > cap23:
            return
        rets.add(canon(y, p))

    for d in range(F + 1):
        nxt = []
        for key in level:
            x = from_canon(key)
            for y in reductions(x, p):
                ret(y)
            if d == F:
                continue
            for c in raw_flips(x, p):
                if len(c) < 24:
                    ret(c)
                    continue
                if support_m(c) > cap24:
                    continue
                k2 = canon(c, p)
                if k2 not in seen:
                    seen[k2] = d + 1
                    nxt.append(k2)
        level = nxt
    return rets, drop, seen


def excursion_returns(root, p, cap23, cap24, F):
    rets, drop, seen = excursion(root, p, cap23, cap24, F)
    return rets, drop, len(seen)


def flip_closure(sources, H, p):
    """rank-23 flip closure (uncapped) of the canonical sources not in H; (added list, rank_drop flag)."""
    from lib18 import neighbours
    added, seen, q, drop = [], set(), [], False
    for k in sources:
        if k not in H and is_reducible(from_canon(k), p):
            return [], True
        if k not in H and k not in seen:
            seen.add(k)
            added.append(k)
            q.append(k)
    while q:
        s = from_canon(q.pop())
        for c in neighbours(s, p):
            if len(c) < 23:
                drop = True
                continue
            k = canon(c, p)
            if k in H or k in seen:
                continue
            seen.add(k)
            added.append(k)
            q.append(k)
    return added, drop


def closure(start, p, cap24, F, log=None):
    """the whole excursion closure H(start; F, none, cap24) by rounds, in Python; (status, set of canonical states)."""
    H = set()
    add, drop = flip_closure([canon(start, p)], H, p)
    if drop:
        return 'RANKDROP', H
    H.update(add)
    frontier = add
    r = 0
    while frontier:
        r += 1
        new = set()
        for i, k in enumerate(frontier):
            rets, drop, _ = excursion(from_canon(k), p, 0, cap24, F)
            if drop:
                return 'RANKDROP', H
            new |= {x for x in rets if x not in H}
        add, drop = flip_closure(sorted(new), H, p)
        if drop:
            return 'RANKDROP', H
        if log:
            log(f'round {r}: roots {len(frontier)} new {len(new)} added {len(add)}')
        H.update(add)
        frontier = add
    return 'CLOSED', H
