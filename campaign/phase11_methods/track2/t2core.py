"""t2core.py -- shared helpers for the Phase 11 R-allowed track (track 2), 4 November 2026.

Scheme = list of 23 rows of 27 Fractions (u | v | w), A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x].
The class invariant j is computed from the length-2 traces tr(A_p B_b1 C_c1 A_q B_b2 C_c2), {b1,b2} = {c1,c2} = {p,q}:
on R's pattern the two values of multiplicity 11 are a = 1/(2v) and b = (2v-1)/(2v), a + b = 1 and a b = 1/(4j).
This does not use the parametrisation of the family; it is checked against the 62 known classes (control).
"""
import json
import os
import sys
from collections import Counter
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
SRC = os.path.join(WS, "src")
if os.path.isdir(SRC):  # working copy: phase 9/10 tools unpacked under src/, outputs under out/
    P10 = os.path.join(SRC, "phase10_search")
    P9 = os.path.join(SRC, "phase9_more138")
    OUT = os.path.join(WS, "out")
else:  # campaign layout: ROOT/campaign/phase11_methods/track2
    CAMP = os.path.dirname(WS)
    P10 = os.path.join(CAMP, "phase10_search")
    P9 = os.path.join(CAMP, "phase9_more138")
    OUT = os.path.join(HERE, "out")
SCH = os.path.join(OUT, "schemes")
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def load_txt(p):
    t = open(p).read().split()
    r = int(t[0])
    xs = [F(x) for x in t[1:1 + 27 * r]]
    return [xs[27 * i:27 * i + 27] for i in range(r)]


def _q(x):
    return F(x[0], x[1]) if isinstance(x, list) else F(x)


def from_hill(h):
    if isinstance(h, str):
        h = json.load(open(h))
    return [[_q(x) for x in h["u"][t]] + [_q(x) for x in h["v"][t]] + [_q(x) for x in h["w"][t]] for t in range(len(h["u"]))]


def to_hill(s):
    q = lambda x: int(x) if F(x).denominator == 1 else [F(x).numerator, F(x).denominator]
    return {"u": [[q(x) for x in r[:9]] for r in s], "v": [[q(x) for x in r[9:18]] for r in s],
            "w": [[q(x) for x in r[18:]] for r in s]}


def valid_exact(s):
    acc = {}
    for r in s:
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        a = r[i] * r[9 + j]
                        for k in range(9):
                            if r[18 + k]:
                                acc[(i, j, k)] = acc.get((i, j, k), 0) + a * r[18 + k]
    return all(acc.get(c, 0) == (1 if c in TGT else 0) for c in CELLS)


def support(s):
    return sum(1 for r in s for x in r if x)


def cells(s):
    c = {}
    for t, r in enumerate(s):
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                c.setdefault((i, j, k), []).append(t)
    return c


def pattern(s):
    return sorted((t, c) for t, r in enumerate(s) for c in range(27) if r[c])


def load_R():
    return load_txt(os.path.join(P10, "rebuild", "R.txt"))


def known_classes():
    d = json.load(open(os.path.join(P10, "s138_62_classes.json")))["schemes"]
    return {F(e["j"]): k for k, e in d.items()}, d


def to_m(r):
    A = [[r[3 * x + y] for y in range(3)] for x in range(3)]
    B = [[r[9 + 3 * y + z] for z in range(3)] for y in range(3)]
    C = [[r[18 + 3 * z + x] for x in range(3)] for z in range(3)]
    return A, B, C


def mm(X, Y):
    return [[X[i][0] * Y[0][j] + X[i][1] * Y[1][j] + X[i][2] * Y[2][j] for j in range(3)] for i in range(3)]


def trace_multiset(s):
    ms = [to_m(r) for r in s]
    vals = Counter()
    n = len(s)
    for p in range(n):
        for q in range(p + 1, n):
            for bo in ((p, q), (q, p)):
                for co in ((p, q), (q, p)):
                    P = mm(mm(ms[p][0], ms[bo[0]][1]), ms[co[0]][2])
                    P = mm(mm(mm(P, ms[q][0]), ms[bo[1]][1]), ms[co[1]][2])
                    v = P[0][0] + P[1][1] + P[2][2]
                    if v:
                        vals[v] += 1
    return vals


def j_from_traces(s):
    """class invariant j from the trace multiset, or None if the multiset does not have the R-pattern shape."""
    vals = trace_multiset(s)
    if vals.get(F(1, 2), 0) >= 22:
        return F(1), vals
    big = sorted((v for v, m in vals.items() if m >= 11 and v != 1), key=lambda v: (-vals[v], v))
    for a in big:
        b = 1 - a
        if b != a and vals.get(b, 0) >= 11:
            return 1 / (4 * a * b), vals
    return None, vals


def jinv(v):
    v = F(v)
    return v * v / (2 * v - 1)


def canon_key(positions):
    """canonical form of a support pattern under the 1,296 slot and basis-permutation maps (Phase 10 pattern_canon)."""
    if P10 not in sys.path:
        sys.path.insert(0, P10)
    import pattern_canon as PC
    return PC.canon_fast(positions)


def save_scheme(s, name):
    os.makedirs(SCH, exist_ok=True)
    p = os.path.join(SCH, name + ".json")
    assert not os.path.exists(p), p
    json.dump(to_hill(s), open(p, "w"))
    return p


def height(s):
    return max(max(abs(x.numerator), x.denominator) for r in s for x in r if x)


class Found:
    """registry of j values: the 62 known plus everything found in this track (out/found_j.json)."""
    PATH = os.path.join(OUT, "found_j.json")

    def __init__(self):
        self.known, _ = known_classes()
        self.found = {}
        if os.path.exists(self.PATH):
            self.found = {F(k): v for k, v in json.load(open(self.PATH)).items()}

    def status(self, j):
        if j in self.known:
            return "known62:" + self.known[j]
        if j in self.found:
            return "found_earlier:" + self.found[j]
        return "new"

    def add(self, j, name):
        if j not in self.known and j not in self.found:
            self.found[j] = name
            json.dump({str(k): v for k, v in self.found.items()}, open(self.PATH, "w"), indent=0)
            return True
        return False


FRAG = os.path.join(OUT, "track2.jsonl")


def frag(rec):
    """append one line to the track-2 fragment (append-only)."""
    import datetime
    rec = dict(rec)
    rec.setdefault("track", "R_allowed")
    rec.setdefault("independent", False)
    rec["time"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(FRAG, "a") as f:
        f.write(json.dumps(rec) + "\n")
