"""linsat.py (phase 5, slice S4) -- generic one-hot SAT encoder for rank-r bilinear schemes of 3x3 matrix
multiplication over a small finite ring R in {F2, F3, F4, F5, F7, F9, Z4}.

Products t = 0..r-1 have 27 coordinates (u[9] v[9] w[9]), each a one-hot over the ring elements.  Per-factor
restrictions: 'free', a fixed constant vector, or a support menu (zero pattern must be one of a list of supports).
Extras: linear links x_j = M x_i (M = block-diagonal 27x27 over R, for non-monomial symmetries), stabiliser
constraints h x = (lu, lv, lw).x with solver-chosen unit scalars lu*lv*lw = 1, support budget (sequential counter),
per-product factor weight bounds, planted units, target overrides / flipped cells (gates), cell subsets.
Brent identities: for every (a,b,c) in `cells`, sum_t u_t[a] v_t[b] w_t[c] = target[a,b,c] in R, via one-hot adder chains.
"""
import itertools, json, time, sys
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType

# ---------------------------------------------------------------- rings
def make_ring(name):
    if name in ("F2", "F3", "F5", "F7"):
        p = int(name[1:]); els = list(range(p))
        add = [[(a + b) % p for b in els] for a in els]; mul = [[(a * b) % p for b in els] for a in els]
    elif name == "Z4":
        els = list(range(4)); add = [[(a + b) % 4 for b in els] for a in els]; mul = [[(a * b) % 4 for b in els] for a in els]
    elif name == "F4":  # F2[x]/(x^2+x+1); element bits (b1 b0) = b1*x + b0
        els = list(range(4)); add = [[a ^ b for b in els] for a in els]
        def m(a, b):
            r = 0
            for i in range(2):
                if (b >> i) & 1: r ^= a << i
            if r & 4: r ^= 0b111          # reduce x^2 = x + 1
            return r & 3
        mul = [[m(a, b) for b in els] for a in els]
    elif name == "F9":  # F3[i]/(i^2+1); element a + 3b = a + b i
        els = list(range(9))
        def add_(x, y): return (x % 3 + y % 3) % 3 + 3 * ((x // 3 + y // 3) % 3)
        def mul_(x, y):
            a, b, c, d = x % 3, x // 3, y % 3, y // 3
            return (a * c - b * d) % 3 + 3 * ((a * d + b * c) % 3)
        add = [[add_(a, b) for b in els] for a in els]; mul = [[mul_(a, b) for b in els] for a in els]
    else: raise ValueError(name)
    q = len(els)
    units = [a for a in els if any(mul[a][b] == 1 for b in els)]
    inv = {a: next(b for b in els if mul[a][b] == 1) for a in units}
    neg = {a: next(b for b in els if add[a][b] == 0) for a in els}
    # canonical representatives of R^* orbits on R\{0} (for first-nonzero gauge fixing)
    reps = []; seen = set()
    for a in els:
        if a == 0 or a in seen: continue
        orb = {mul[a][x] for x in units}; seen |= orb; reps.append(min(orb))
    return dict(name=name, q=q, els=els, add=add, mul=mul, units=units, inv=inv, neg=neg, reps=reps,
                is_field=(len(units) == q - 1))

def tensor_cells():
    T = {}
    for a in range(9):
        ra, ca = divmod(a, 3)
        for b in range(9):
            rb, cb = divmod(b, 3)
            for c in range(9):
                cc, rc = divmod(c, 3)
                T[(a, b, c)] = int(ca == rb and rc == ra and cc == cb)
    return T
TARGET = tensor_cells()
CELLS = sorted(TARGET)

# ---------------------------------------------------------------- encoder
class Encoder:
    def __init__(self, spec):
        self.spec = spec; self.R = make_ring(spec["ring"]); q = self.q = self.R["q"]
        self.pool = IDPool(); self.C = []; self.unsat = False
        self.r = len(spec["products"])
        self.X = {}       # (t,c) -> list of q lits/consts
        self._build_vars()
        self._restrictions()
        self._links(); self._stabs()
        if spec.get("sb", True): self._symmetry_breaking()
        self._brent()
        if spec.get("support_max") is not None: self._support_budget(spec["support_max"])
        for (t, s, lo, hi) in spec.get("weights", []): self._weight(t, s, lo, hi)
        self.nvars = max(self.pool.top, getattr(self, '_cardtop', 0))

    # --- clause helper: literals may be bool constants
    def add(self, cl):
        out = []
        for l in cl:
            if l is True: return
            if l is False: continue
            out.append(l)
        if not out: self.unsat = True; z = self.pool.id(("false",)); self.C.append([z]); self.C.append([-z]); return
        self.C.append(out)
    def exactly_one(self, lits):
        self.add(list(lits))
        for a, b in itertools.combinations(lits, 2): self.add([neg(a), neg(b)])
    def fresh_onehot(self, key):
        v = [self.pool.id(key + (i,)) for i in range(self.q)]; self.exactly_one(v); return v
    def const_onehot(self, val): return [i == val for i in range(self.q)]

    def _build_vars(self):
        for t, pr in enumerate(self.spec["products"]):
            for s, fac in enumerate(pr):
                for c in range(9):
                    if isinstance(fac, list):            # fixed constant vector
                        self.X[(t, 9 * s + c)] = self.const_onehot(fac[c] % self.q if self.R["name"] not in ("F4", "F9") else fac[c])
                    else:
                        self.X[(t, 9 * s + c)] = self.fresh_onehot(("x", t, 9 * s + c))
                # every factor nonzero (unless declared "free0": free and allowed to vanish)
                if fac != "free0": self.add([neg(self.X[(t, 9 * s + c)][0]) for c in range(9)])

    def _restrictions(self):
        for t, pr in enumerate(self.spec["products"]):
            for s, fac in enumerate(pr):
                if isinstance(fac, dict) and "menu" in fac:
                    menu = [set(m) for m in fac["menu"]]
                    sel = [self.pool.id(("sel", t, s, i)) for i in range(len(menu))]
                    self.exactly_one(sel)
                    for i, m in enumerate(menu):
                        for c in range(9):
                            z = self.X[(t, 9 * s + c)][0]
                            self.add([-sel[i], neg(z) if c in m else z])

    # --- arithmetic on one-hots
    def scale(self, x, k):
        """one-hot of k*x (k constant)"""
        mul = self.R["mul"]; out = [False] * self.q
        for a in range(self.q):
            if x[a] is False: continue
            tgt = mul[k][a]
            out[tgt] = x[a] if out[tgt] is False else None
        if any(o is None for o in out):               # non-injective (ring): materialise with clauses
            z = self.fresh_onehot(("sc", self.pool.top, 0))
            for a in range(self.q): self.add([neg(x[a]), z[mul[k][a]]])
            return z
        return out
    def mul_onehot(self, x, y, key):
        mul = self.R["mul"]
        if all(isinstance(v, bool) for v in x) and all(isinstance(v, bool) for v in y):
            return self.const_onehot(mul[x.index(True)][y.index(True)])
        if all(isinstance(v, bool) for v in x): return self.scale(y, x.index(True))
        if all(isinstance(v, bool) for v in y): return self.scale(x, y.index(True))
        z = self.fresh_onehot(key)
        for a in range(self.q):
            if x[a] is False: continue
            for b in range(self.q):
                if y[b] is False: continue
                self.add([neg(x[a]), neg(y[b]), z[mul[a][b]]])
        return z
    def sum_chain(self, terms, key, target=None):
        """terms: list of one-hots; returns one-hot of the sum, or (if target given) asserts sum == target"""
        add = self.R["add"]
        acc = self.const_onehot(0)
        for n, tm in enumerate(terms):
            if all(isinstance(v, bool) for v in tm) and tm[0] is True: continue        # constant zero term
            if all(isinstance(v, bool) for v in acc) and all(isinstance(v, bool) for v in tm):
                acc = self.const_onehot(add[acc.index(True)][tm.index(True)]); continue
            last = (n == len(terms) - 1) or all(all(isinstance(v, bool) for v in u) and u[0] is True for u in terms[n + 1:])
            if target is not None and last:
                # assert acc + tm == target  <=>  for all a,b: acc_a & tm_b -> add[a][b]==target
                for a in range(self.q):
                    if acc[a] is False: continue
                    for b in range(self.q):
                        if tm[b] is False: continue
                        if add[a][b] != target: self.add([neg(acc[a]), neg(tm[b])])
                return None
            nxt = self.fresh_onehot(key + (n,))
            for a in range(self.q):
                if acc[a] is False: continue
                for b in range(self.q):
                    if tm[b] is False: continue
                    self.add([neg(acc[a]), neg(tm[b]), nxt[add[a][b]]])
            acc = nxt
        if target is not None:
            self.add([acc[target]]); return None
        return acc
    def equate(self, x, y):
        for a in range(self.q):
            self.add([neg(x[a]), y[a]]); self.add([neg(y[a]), x[a]])
    def linear_image(self, t, M, key):
        """one-hots of (M x_t)_d for d in 0..26; M is 27x27 (list of lists) over R"""
        out = []
        for d in range(27):
            terms = [self.scale(self.X[(t, c)], M[d][c]) for c in range(27) if M[d][c] != 0]
            out.append(self.sum_chain(terms, key + (d,)) if terms else self.const_onehot(0))
        return out

    def _links(self):
        for (j, i, M) in self.spec.get("links", []):
            img = self.linear_image(i, M, ("lk", j, i))
            for d in range(27): self.equate(img[d], self.X[(j, d)])
    def _stabs(self):
        units = self.R["units"]; mul = self.R["mul"]; inv = self.R["inv"]
        for si, (t, M) in enumerate(self.spec.get("stabs", [])):
            img = self.linear_image(t, M, ("st", si))
            lu = [self.pool.id(("lu", si, a)) for a in units]; lv = [self.pool.id(("lv", si, a)) for a in units]
            self.exactly_one(lu); self.exactly_one(lv)
            LU = [False] * self.q; LV = [False] * self.q; LW = [False] * self.q
            for k, a in enumerate(units): LU[a] = lu[k]; LV[a] = lv[k]
            # lw = inv(lu*lv)
            lw = self.fresh_onehot(("lw", si))
            for ka, a in enumerate(units):
                for kb, b in enumerate(units): self.add([-lu[ka], -lv[kb], lw[inv[mul[a][b]]]])
            for s, L in enumerate((LU, LV, lw)):
                for c in range(9):
                    d = 9 * s + c
                    rhs = self.mul_onehot(L, self.X[(t, d)], ("sr", si, d))
                    self.equate(img[d], rhs)

    def _symmetry_breaking(self):
        reps = set(self.R["reps"]); linked = {j for (j, i, M) in self.spec.get("links", [])}
        free_ids = {}
        for t, pr in enumerate(self.spec["products"]):
            if t in linked: continue
            for s in (0, 1):
                if isinstance(pr[s], list): continue
                for c in range(9):
                    x = self.X[(t, 9 * s + c)]
                    for v in range(1, self.q):
                        if v in reps: continue
                        self.add([neg(x[v])] + [neg(self.X[(t, 9 * s + c2)][0]) for c2 in range(c)])
            key = json.dumps([pr, sorted(w for w in self.spec.get("weights", []) if w[0] == t)], sort_keys=True)
            if not any(l[1] == t for l in self.spec.get("links", [])) and not any(st[0] == t for st in self.spec.get("stabs", [])) \
                    and not isinstance(pr[0], list):
                free_ids.setdefault(key, []).append(t)
        for key, ts in free_ids.items():
            for t1, t2 in zip(ts, ts[1:]):      # first-nonzero(u) index of t1 <= that of t2
                for c in range(9):
                    for c1 in range(c):
                        self.add([self.X[(t1, c)][0]] + [neg(self.X[(t1, c2)][0]) for c2 in range(c)] +
                                 [self.X[(t2, c1)][0]] + [neg(self.X[(t2, c2)][0]) for c2 in range(c1)])

    def _brent(self):
        spec = self.spec
        target = dict(TARGET)
        if spec.get("target"): target = {tuple(k) if not isinstance(k, str) else tuple(int(x) for x in k.split(",")): v for k, v in spec["target"].items()}
        for cell in spec.get("flip", []): target[tuple(cell)] ^= 1
        cells = [tuple(c) for c in spec["cells"]] if spec.get("cells") else CELLS
        self.uv = {}; self.pv_by_t = {}
        if spec.get("waring"):
            # Waring / symmetric-form mode: identities for every multiset {i<=j<=k} of the 27 coordinates:
            # sum_t l_t[i] l_t[j] l_t[k] = T[i, j-9, k-18] if (i,j,k) has one coordinate per block, else 0.
            for i, j, k in itertools.combinations_with_replacement(range(27), 3):
                tg = target[(i, j - 9, k - 18)] if (i < 9 and 9 <= j < 18 and k >= 18) else 0
                terms = []
                for t in range(self.r):
                    if (t, i, j) not in self.uv: self.uv[(t, i, j)] = self.mul_onehot(self.X[(t, i)], self.X[(t, j)], ("uv", t, i, j))
                    terms.append(self.mul_onehot(self.uv[(t, i, j)], self.X[(t, k)], ("pv", t, i, j, k)))
                self.sum_chain(terms, ("s", i, j, k), target=tg)
            return
        for (a, b, c) in cells:
            terms = []
            for t in range(self.r):
                if (t, a, b) not in self.uv:
                    self.uv[(t, a, b)] = self.mul_onehot(self.X[(t, a)], self.X[(t, 9 + b)], ("uv", t, a, b))
                terms.append(self.mul_onehot(self.uv[(t, a, b)], self.X[(t, 18 + c)], ("pv", t, a, b, c)))
            self.sum_chain(terms, ("s", a, b, c), target=target[(a, b, c)])
            for t in range(self.r): self.pv_by_t.setdefault(t, []).append(((a, b, c), terms[t]))
        if spec.get("useful"):      # every product contributes to at least one needed (target=1) cell
            for t in range(self.r):
                lits = [neg(pv[0]) for (cell, pv) in self.pv_by_t[t] if target[cell] == 1]
                self.add(lits)

    def nonzero_lits(self):
        return [neg(self.X[(t, c)][0]) for t in range(self.r) for c in range(27) if not isinstance(self.X[(t, c)][0], bool)]
    def fixed_support(self):
        return sum(1 for t in range(self.r) for c in range(27) if isinstance(self.X[(t, c)][0], bool) and self.X[(t, c)][0] is False)
    def _card_atmost(self, lits, k):
        if k < 0: self.unsat = True; self.add([]); return
        if k >= len(lits): return
        top = max(self.pool.top, getattr(self, "_cardtop", 0))
        enc = CardEnc.atmost(lits=lits, bound=k, top_id=top, encoding=EncType.seqcounter)
        if enc.nv > top: self.pool.occupy(top + 1, enc.nv); self._cardtop = enc.nv
        self.C.extend(enc.clauses)
    def _card_atleast(self, lits, k):
        if k <= 0: return
        top = max(self.pool.top, getattr(self, "_cardtop", 0))
        enc = CardEnc.atleast(lits=lits, bound=k, top_id=top, encoding=EncType.seqcounter)
        if enc.nv > top: self.pool.occupy(top + 1, enc.nv); self._cardtop = enc.nv
        self.C.extend(enc.clauses)
    def _support_budget(self, smax):
        lits = self.nonzero_lits(); self._card_atmost(lits, smax - self.fixed_support())
    def _weight(self, t, s, lo, hi):
        lits = [neg(self.X[(t, 9 * s + c)][0]) for c in range(9) if not isinstance(self.X[(t, 9 * s + c)][0], bool)]
        fixed = sum(1 for c in range(9) if self.X[(t, 9 * s + c)][0] is False)
        if hi is not None: self._card_atmost(lits, hi - fixed)
        if lo is not None: self._card_atleast(lits, lo - fixed)

    def plant_units(self, rows, free=()):
        units = []
        for t, row in enumerate(rows):
            if t in free or row is None: continue
            for c in range(27):
                x = self.X[(t, c)]
                v = row[c] % self.q if self.R["name"] not in ("F4", "F9") else row[c]
                if isinstance(x[v], bool):
                    if x[v] is False: units.append([])   # contradiction
                    continue
                units.append([x[v]])
        return units
    def decode(self, model):
        mdl = set(l for l in model if l > 0)
        rows = []
        for t in range(self.r):
            row = []
            for c in range(27):
                x = self.X[(t, c)]
                row.append(next(v for v in range(self.q) if (x[v] is True) or (not isinstance(x[v], bool) and x[v] in mdl)))
            rows.append(row)
        return rows

def neg(l):
    if isinstance(l, bool): return not l
    return -l

def check_rows(rows, ring, target=None, flip=()):
    """exact check over the ring of all 729 identities; returns number of violations"""
    R = make_ring(ring); add, mul = R["add"], R["mul"]
    tgt = dict(TARGET) if target is None else dict(target)
    for cell in flip: tgt[tuple(cell)] ^= 1
    bad = 0
    for (a, b, c), t in tgt.items():
        s = 0
        for r in rows: s = add[s][mul[mul[r[a]][r[9 + b]]][r[18 + c]]]
        if s != t: bad += 1
    return bad

def symmetric_repr(rows, ring):
    """ints -> symmetric residues for prime fields (for text output / Hensel lifting)"""
    if ring in ("F3", "F5", "F7"):
        p = int(ring[1:]); return [[v if v <= p // 2 else v - p for v in r] for r in rows]
    return rows

def normalize_rows(rows, ring):
    """gauge-normalise rows so that planted units are compatible with symmetry breaking: first nonzero of u and of v
    scaled to a canonical unit-orbit representative (fields: 1), the inverse scaling pushed into w; products sorted by
    first-nonzero(u) index"""
    R = make_ring(ring); mul, inv = R["mul"], R["inv"]
    out = []
    for r in rows:
        r = list(r)
        for s in (0, 1):
            fnz = next(c for c in range(9) if r[9 * s + c] != 0)
            a = r[9 * s + fnz]
            if a in inv:
                k = inv[a]
                for c in range(9): r[9 * s + c] = mul[k][r[9 * s + c]]
                for c in range(9): r[18 + c] = mul[a][r[18 + c]]
        out.append(r)
    out.sort(key=lambda r: next(c for c in range(9) if r[c] != 0))
    return out
