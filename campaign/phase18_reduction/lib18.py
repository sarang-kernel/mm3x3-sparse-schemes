"""lib18.py -- Phase 18 (27 November 2026): schemes, reduction mod p with primitive representatives, and an independent
mod-p flip BFS and closure checker (re-implementation of the move set of fbp.c / flipbfs.c; it shares no code with them).

Conventions: a scheme is a list of products (u, v, w), each a list of 9 Fractions; the tensor cell (i, j, k) of 3x3 matrix
multiplication is 1 iff i % 3 == j // 3, j % 3 == k // 3 and k % 3 == i // 3 (index 3x+y for entry (x, y)); this is the convention
of flipbfs.c, bfsdy12.c, census.py and the hill format.
"""
import os, json, re, hashlib
from fractions import Fraction
from collections import Counter, deque

TG = {(i, j, k) for i in range(9) for j in range(9) for k in range(9) if i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3}


# ---------------------------------------------------------------- parsing
def _rows_to_scheme(rows):
    return [([Fraction(x) for x in r[0:9]], [Fraction(x) for x in r[9:18]], [Fraction(x) for x in r[18:27]]) for r in rows]


def read_txt(path):
    """'n' line then n lines of 27 rationals ('a' or 'a/b'); lines with another token count are ignored."""
    rows = []
    for line in open(path):
        tok = line.split()
        if len(tok) == 27:
            rows.append([Fraction(t) for t in tok])
    return _rows_to_scheme(rows)


def read_hill(obj):
    """hill format {u, v, w}: 23 rows of 9 entries, each an int or [num, den]."""
    def fr(x):
        return Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
    return [([fr(x) for x in obj['u'][t]], [fr(x) for x in obj['v'][t]], [fr(x) for x in obj['w'][t]]) for t in range(len(obj['u']))]


_TOK = re.compile(r'([+-]?)\s*(\d*)\s*\*?\s*([abc])(\d)(\d)')


def read_exp(exp):
    """products '(a..)*(b..)*(c..)' one per line, as in the collection's .exp files (campaign/hks/census.py)."""
    rows = []
    for line in exp.strip().splitlines():
        parts = re.findall(r'\(([^()]*)\)', line)
        if len(parts) != 3:
            raise ValueError('a product line without exactly three factors')
        r = [0] * 27
        for s, part in enumerate(parts):
            for sg, cf, ch, p, q in _TOK.findall(part):
                r[9 * s + 3 * (int(p) - 1) + int(q) - 1] += (int(cf) if cf else 1) * (-1 if sg == '-' else 1)
        rows.append(r)
    return _rows_to_scheme(rows)


def read_dump(path, den):
    """bfsdy12.c DUMP file: blocks of a count line followed by that many lines of 27 integer numerators over den."""
    out, cur = [], None
    for line in open(path):
        tok = line.split()
        if not tok:
            continue
        if len(tok) == 1:
            if cur is not None:
                out.append(cur)
            cur = []
            continue
        if len(tok) != 27:
            raise ValueError('bad dump line')
        cur.append([Fraction(int(t), den) for t in tok])
    if cur is not None:
        out.append(cur)
    return [_rows_to_scheme(s) for s in out]


# ---------------------------------------------------------------- exact checks
def support(s):
    return sum(1 for (u, v, w) in s for f in (u, v, w) for x in f if x != 0)


def is_scheme_exact(s):
    acc = {}
    for (u, v, w) in s:
        for i in range(9):
            if u[i] == 0:
                continue
            for j in range(9):
                if v[j] == 0:
                    continue
                uv = u[i] * v[j]
                for k in range(9):
                    if w[k] != 0:
                        acc[(i, j, k)] = acc.get((i, j, k), 0) + uv * w[k]
    for key in set(acc) | TG:
        if acc.get(key, 0) != (1 if key in TG else 0):
            return False
    return True


def vp_frac(x, p):
    n, d, v = x.numerator, x.denominator, 0
    while n % p == 0:
        n //= p; v += 1
    while d % p == 0:
        d //= p; v -= 1
    return v


def image_mod_p(s, p):
    """(ok, reason, image): image as a list of products of tuples mod p, from p-primitive representatives.
    ok is False if a coordinate has p in its denominator ('p_in_denominator') or a product tensor is divisible by p
    ('product_divisible_by_p', i.e. not p-primitive)."""
    img = []
    for (u, v, w) in s:
        if any(x.denominator % p == 0 for f in (u, v, w) for x in f if x != 0):
            return False, 'p_in_denominator', None
        if any(all(x == 0 for x in f) for f in (u, v, w)):
            return False, 'zero_factor', None
        vals = [min(vp_frac(x, p) for x in f if x != 0) for f in (u, v, w)]
        if sum(vals) > 0:
            return False, 'product_divisible_by_p', None
        su, sv = Fraction(1, p ** vals[0]) if vals[0] >= 0 else Fraction(p ** (-vals[0])), \
            Fraction(1, p ** vals[1]) if vals[1] >= 0 else Fraction(p ** (-vals[1]))
        uu = [x * su for x in u]; vv = [x * sv for x in v]; ww = [x / (su * sv) for x in w]
        prod = []
        for f in (uu, vv, ww):
            r = tuple((x.numerator * pow(x.denominator, -1, p)) % p for x in f)
            if not any(r):
                return False, 'factor_zero_mod_p', None
            prod.append(r)
        img.append(tuple(prod))
    return True, 'ok', img


# ---------------------------------------------------------------- mod-p states
def support_m(st):
    return sum(1 for pr in st for f in pr for x in f if x)


def valid_m(st, p):
    acc = {}
    for (u, v, w) in st:
        for i in range(9):
            if not u[i]:
                continue
            for j in range(9):
                if not v[j]:
                    continue
                for k in range(9):
                    if w[k]:
                        acc[(i, j, k)] = (acc.get((i, j, k), 0) + u[i] * v[j] * w[k]) % p
    for key in set(acc) | TG:
        if acc.get(key, 0) % p != (1 if key in TG else 0):
            return False
    return True


def _first(v):
    for x in v:
        if x:
            return x
    return 0


def canon(st, p):
    """bytes: per product u, v scaled to first non-zero 1, w compensated; 27-byte products sorted (fbp.c's canonical bytes)."""
    prods = []
    for (u, v, w) in st:
        cu, cv = _first(u), _first(v)
        iu, iv = pow(cu, -1, p), pow(cv, -1, p)
        prods.append(bytes([x * iu % p for x in u] + [x * iv % p for x in v] + [x * cu * cv % p for x in w]))
    prods.sort()
    return b''.join(prods)


def from_canon(b):
    return [(tuple(b[27 * t:27 * t + 9]), tuple(b[27 * t + 9:27 * t + 18]), tuple(b[27 * t + 18:27 * t + 27])) for t in range(len(b) // 27)]


def hbytes(b):
    """the 64-bit slot hash of fbp.c (FNV-1a over the canonical bytes, then a mix); used only for the census skip rule."""
    x = 1469598103934665603
    M = (1 << 64) - 1
    for c in b:
        x ^= c
        x = (x * 1099511628211) & M
    x ^= x >> 31
    x = (x * 0x9E3779B97F4A7C15) & M
    x ^= x >> 29
    return x | 1


def write_modp(path, st):
    with open(path, 'w') as f:
        f.write(f"{len(st)}\n")
        for (u, v, w) in st:
            f.write(' '.join(str(x) for x in list(u) + list(v) + list(w)) + "\n")


def _prop(a, b, p):
    c = 0
    for x, y in zip(a, b):
        if (x == 0) != (y == 0):
            return 0
        if y:
            cc = x * pow(y, -1, p) % p
            if not c:
                c = cc
            elif cc != c:
                return 0
    return c


def _reduce(st, p):
    st = [list(pr) for pr in st]
    changed = True
    while changed:
        changed = False
        n = len(st)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(3):
                    k1, k2 = (k + 1) % 3, (k + 2) % 3
                    c1 = _prop(st[i][k1], st[j][k1], p)
                    if not c1:
                        continue
                    c2 = _prop(st[i][k2], st[j][k2], p)
                    if not c2:
                        continue
                    st[j][k] = tuple((st[j][k][e] + st[i][k][e] * c1 * c2) % p for e in range(9))
                    del st[i]
                    if not any(st[j - 1][k]):
                        del st[j - 1]
                    changed = True
                    break
                if changed:
                    break
            if changed:
                break
    return [tuple(pr) for pr in st]


def reducible(st, p):
    """True if the state has a pair of products sharing two factors up to scalars (a reduction lowers its rank)."""
    return len(_reduce(st, p)) < len(st)


def neighbours(st, p):
    """every flip neighbour (after deletion of zero products and reductions) of a rank-n state, as lists of products."""
    n = len(st)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for k in range(3):
                c = _prop(st[i][k], st[j][k], p)
                if not c:
                    continue
                for sw in (0, 1):
                    a, b = ((k + 1) % 3, (k + 2) % 3) if not sw else ((k + 2) % 3, (k + 1) % 3)
                    for L in range(1, p):
                        new = [list(pr) for pr in st]
                        old_ib = st[i][b]
                        new[i][k] = st[j][k]
                        new[i][a] = tuple((st[i][a][e] * c + L * st[j][a][e]) % p for e in range(9))
                        new[j][b] = tuple((st[j][b][e] - L * old_ib[e]) % p for e in range(9))
                        new = [tuple(pr) for pr in new if any(pr[0]) and any(pr[1]) and any(pr[2])]
                        yield _reduce(new, p)


def bfs(start, p, cap=0, maxs=10 ** 6):
    """independent BFS; returns (result dict, set of canonical byte strings)."""
    target = len(start)
    s0 = canon(start, p)
    seen = {s0}
    dq = deque([s0])
    hist = Counter([support_m(start)])
    rank_drops = overcap = 0
    status = 'CLOSED'
    while dq:
        s = from_canon(dq.popleft())
        for c in neighbours(s, p):
            if len(c) < target:
                rank_drops += 1
                continue
            sup = support_m(c)
            if cap and sup > cap:
                overcap += 1
                continue
            h = canon(c, p)
            if h in seen:
                continue
            if len(seen) >= maxs:
                status = 'TRUNCATED'
                dq.clear()
                break
            seen.add(h)
            dq.append(h)
            hist[sup] += 1
    return dict(status=status, size=len(seen), rank_drops=rank_drops, overcap=overcap, min_support=min(hist),
                hist={str(k): v for k, v in sorted(hist.items())}), seen


def list_digest(keys):
    h = hashlib.sha256()
    for k in sorted(keys):
        h.update(k)
    return h.hexdigest()


def read_states_bin(path, n=23):
    sb = 27 * n
    data = open(path, 'rb').read()
    if len(data) % sb:
        raise ValueError('states.bin length')
    return [data[i:i + sb] for i in range(0, len(data), sb)]


def check_closure(keys, p, cap=0, sample=None, seed=0, start_key=None):
    """closure certificate check of a state list (canonical bytes): every listed state is canonical, distinct and a valid scheme mod p;
    every flip neighbour of every listed (or sampled) state has rank 23 (no zero product, no reduction) and its canonical form is in the
    list, or exceeds the cap.  Returns a dict of counts; ok iff all failure counts are 0."""
    import random
    keyset = set(keys)
    res = dict(states=len(keys), duplicates=len(keys) - len(keyset), not_canonical=0, invalid=0, checked=0, rank_drops=0,
               missing=0, overcap=0, start_in_list=(None if start_key is None else start_key in keyset),
               min_support=min((support_m(from_canon(k)) for k in keyset), default=None))
    todo = list(keys)
    if sample is not None and sample < len(todo):
        todo = random.Random(seed).sample(todo, sample)
    for k in todo:
        st = from_canon(k)
        if canon(st, p) != k:
            res['not_canonical'] += 1
        if not valid_m(st, p):
            res['invalid'] += 1
        for c in neighbours(st, p):
            if len(c) < len(st):
                res['rank_drops'] += 1
                continue
            if cap and support_m(c) > cap:
                res['overcap'] += 1
                continue
            if canon(c, p) not in keyset:
                res['missing'] += 1
        res['checked'] += 1
    res['ok'] = all(res[x] == 0 for x in ('duplicates', 'not_canonical', 'invalid', 'rank_drops', 'missing')) and res['start_in_list'] is not False
    return res


def iter_dump_int(path):
    """stream a bfsdy12.c dump: yields lists of rows of 27 integer numerators (one list per state)."""
    cur = None
    with open(path) as f:
        for line in f:
            tok = line.split()
            if not tok:
                continue
            if len(tok) == 1:
                if cur is not None:
                    yield cur
                cur = []
                continue
            if len(tok) != 27:
                raise ValueError('bad dump line')
            cur.append([int(t) for t in tok])
    if cur is not None:
        yield cur


def check_dump_file(path, den, keyset, p):
    """dump check for integer numerators over den (den prime to p): a factor is primitive iff some numerator is prime to p (the
    numerators are integers and den is a p-unit), so a state is p-primitive iff every factor has such a numerator; its image takes
    n * den^-1 mod p coordinate-wise.  Every state must be p-primitive, its image's canonical form in keyset, and the image support
    at most the state's support."""
    if den % p == 0:
        raise ValueError('den divisible by p')
    inv = pow(den, -1, p)
    res = dict(states=0, not_exact=0, not_primitive=0, not_in_component=0, support_rises=0, min_exact_support=None, support_pairs={})
    D3 = den ** 3
    for rows in iter_dump_int(path):
        res['states'] += 1
        acc = {}
        for r in rows:
            nu = [(i, x) for i, x in enumerate(r[0:9]) if x]
            nv = [(j, x) for j, x in enumerate(r[9:18]) if x]
            nw = [(k, x) for k, x in enumerate(r[18:27]) if x]
            for i, a_ in nu:
                for j, b_ in nv:
                    ab = a_ * b_
                    for k, c_ in nw:
                        acc[(i, j, k)] = acc.get((i, j, k), 0) + ab * c_
        if any(acc.get(key, 0) != (D3 if key in TG else 0) for key in set(acc) | TG):
            res['not_exact'] += 1
        img, prim, se = [], True, 0
        for r in rows:
            se += sum(1 for x in r if x)
            fs = (r[0:9], r[9:18], r[18:27])
            if any(all(x % p == 0 for x in f) for f in fs):
                prim = False
                break
            img.append(tuple(tuple(x * inv % p for x in f) for f in fs))
        if not prim or len(rows) != 23:
            res['not_primitive'] += 1
            continue
        si = support_m(img)
        if canon(img, p) not in keyset:
            res['not_in_component'] += 1
        if si > se:
            res['support_rises'] += 1
        key = f"{se}:{si}"
        res['support_pairs'][key] = res['support_pairs'].get(key, 0) + 1
        res['min_exact_support'] = se if res['min_exact_support'] is None else min(res['min_exact_support'], se)
    res['ok'] = res['states'] > 0 and res['not_exact'] == 0 and res['not_primitive'] == 0 and res['not_in_component'] == 0 and res['support_rises'] == 0
    return res


def check_closure_file(path, p, sample, seed=18, n=23, start_key=None):
    """sampled closure check of a large states.bin: membership by an 8-byte BLAKE2b digest of the canonical bytes (streamed), a seeded
    sample of states read at their offsets; each sampled state is checked as in check_closure."""
    import random
    sb = 27 * n
    size = os.path.getsize(path) // sb
    keyset = set()
    dup = 0
    minsup = None
    with open(path, 'rb') as f:
        while True:
            b = f.read(sb)
            if not b:
                break
            d = hashlib.blake2b(b, digest_size=8).digest()
            if d in keyset:
                dup += 1
            keyset.add(d)
            s_ = sum(1 for x in b if x)
            minsup = s_ if minsup is None else min(minsup, s_)
    idx = sorted(random.Random(seed).sample(range(size), min(sample, size)))
    res = dict(states=size, duplicates=dup, not_canonical=0, invalid=0, checked=0, rank_drops=0, missing=0, overcap=0, membership='blake2b-64',
               min_support=minsup, start_in_list=(None if start_key is None else hashlib.blake2b(start_key, digest_size=8).digest() in keyset))
    with open(path, 'rb') as f:
        for i in idx:
            f.seek(i * sb)
            k = f.read(sb)
            st = from_canon(k)
            if canon(st, p) != k:
                res['not_canonical'] += 1
            if not valid_m(st, p):
                res['invalid'] += 1
            for c in neighbours(st, p):
                if len(c) < len(st):
                    res['rank_drops'] += 1
                    continue
                if hashlib.blake2b(canon(c, p), digest_size=8).digest() not in keyset:
                    res['missing'] += 1
            res['checked'] += 1
    res['ok'] = all(res[x] == 0 for x in ('duplicates', 'not_canonical', 'invalid', 'rank_drops', 'missing')) and res['start_in_list'] is not False
    return res


def check_dump(states, keyset, p):
    """dyadic dump check: every state must be p-primitive, its image (primitive representatives) a rank-23 state of the component
    (keyset) with support at most the state's support."""
    res = dict(states=len(states), not_primitive=0, not_in_component=0, support_rises=0, min_exact_support=None, reasons=Counter())
    for s in states:
        ok, why, img = image_mod_p(s, p)
        if not ok:
            res['not_primitive'] += 1
            res['reasons'][why] += 1
            continue
        if canon(img, p) not in keyset:
            res['not_in_component'] += 1
        se, si = support(s), support_m(img)
        if si > se:
            res['support_rises'] += 1
        res['min_exact_support'] = se if res['min_exact_support'] is None else min(res['min_exact_support'], se)
    res['reasons'] = dict(res['reasons'])
    res['ok'] = res['not_primitive'] == 0 and res['not_in_component'] == 0 and res['support_rises'] == 0
    return res
