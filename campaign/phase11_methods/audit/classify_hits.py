"""classify_hits.py -- lead-side audit of Phase 11 schemes (4 November 2026).
For each hill JSON scheme: exact check of the 729 identities, rank, support, canonical support pattern (pattern_canon.canon_fast),
whether the pattern is R's, the trace fingerprint (multiset of the length-2 traces tr(A_p B_b C_c A_q B_b' C_c'), invariant under
changes of basis and rescalings), and on R's pattern the class invariant j = 1/(4ab), a and b the two trace values of multiplicity 11
(one value of multiplicity 22 when a = b).  Different fingerprints prove inequivalence; on R's pattern j decides the class (Phase 9)."""
import hashlib, json, os, sys
from collections import Counter
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "campaign", "phase10_search"))
from pattern_canon import canon_fast  # noqa: E402
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}

def fr(x):
    return F(x[0], x[1]) if isinstance(x, list) else F(x)

def load(path):
    d = json.load(open(path, encoding="utf-8-sig"))
    if isinstance(d, dict) and "u" not in d:
        d = d.get("scheme", d)
    rows = []
    for t in range(len(d["u"])):
        rows.append([fr(x) for x in d["u"][t]] + [fr(x) for x in d["v"][t]] + [fr(x) for x in d["w"][t]])
    return [r for r in rows if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]

def valid(s):
    T = {}
    for r in s:
        nu = [(i, r[i]) for i in range(9) if r[i]]
        nv = [(i, r[9 + i]) for i in range(9) if r[9 + i]]
        nw = [(i, r[18 + i]) for i in range(9) if r[18 + i]]
        for a, x in nu:
            for b, y in nv:
                xy = x * y
                for c, z in nw:
                    T[(a, b, c)] = T.get((a, b, c), 0) + xy * z
    return all((T.get(k, 0) == (1 if k in TGT else 0)) for k in set(T) | TGT)

def mats(r):
    A = [[r[3 * x + y] for y in range(3)] for x in range(3)]
    B = [[r[9 + 3 * y + z] for z in range(3)] for y in range(3)]
    C = [[r[18 + 3 * z + x] for x in range(3)] for z in range(3)]
    return (A, B, C)

def mm(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

def traces(s):
    ms = [mats(r) for r in s]
    vals = Counter()
    n = len(s)
    for p in range(n):
        for q in range(p + 1, n):
            for bo in ((p, q), (q, p)):
                for co in ((p, q), (q, p)):
                    P = mm(mm(mm(mm(mm(ms[p][0], ms[bo[0]][1]), ms[co[0]][2]), ms[q][0]), ms[bo[1]][1]), ms[co[1]][2])
                    t = P[0][0] + P[1][1] + P[2][2]
                    if t:
                        vals[t] += 1
    return vals

def jval(vals):
    m11 = [v for v, c in vals.items() if c == 11]
    m22 = [v for v, c in vals.items() if c == 22]
    if len(m11) == 2:
        return 1 / (4 * m11[0] * m11[1])
    if len(m11) == 0 and len(m22) == 1:
        return 1 / (4 * m22[0] * m22[0])
    return None

def r_key():
    p = os.path.join(ROOT, "campaign", "phase5", "M5_dyadic", "s138_exact.txt")
    s = []
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            s.append([F(x) for x in line.replace(",", " ").split()])
    s = [r for r in s if len(r) == 27]
    assert len(s) == 23 and valid(s)
    return canon_fast([(t, c) for t, r in enumerate(s) for c in range(27) if r[c]])

def classify(path, RK):
    s = load(path)
    ok = valid(s)
    sup = sum(1 for r in s for x in r if x)
    key = canon_fast([(t, c) for t, r in enumerate(s) for c in range(27) if r[c]])
    vals = traces(s)
    fp = hashlib.sha256(repr(sorted((str(v), c) for v, c in vals.items())).encode()).hexdigest()[:16]
    onR = key == RK
    j = jval(vals) if onR else None
    pk = hashlib.sha256(repr(key).encode()).hexdigest()[:16]
    return dict(file=os.path.basename(path), valid=ok, rank=len(s), support=sup, pattern_key=pk, on_R_pattern=onR,
                j=(str(j) if j is not None else None), fingerprint=fp)

def audit(scheme_dir, RK, known, seen_path):
    """classify every file not yet in seen_path (a JSONL written append-only); returns the new rows."""
    seen = {}
    if os.path.exists(seen_path):
        for l in open(seen_path, encoding="utf-8"):
            if l.strip():
                d = json.loads(l); seen[d["file"]] = d
    new = []
    for fn in sorted(os.listdir(scheme_dir)):
        if not fn.endswith(".json") or fn in seen:
            continue
        p = os.path.join(scheme_dir, fn)
        s = load(p)
        ok = valid(s)
        sup = sum(1 for r in s for x in r if x)
        key = canon_fast([(t, c) for t, r in enumerate(s) for c in range(27) if r[c]])
        row = dict(file=fn, sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(), valid=ok, rank=len(s), support=sup,
                   pattern_key=hashlib.sha256(repr(key).encode()).hexdigest()[:16], on_R_pattern=(key == RK))
        if ok and (sup <= 138 or len(s) <= 22):
            vals = traces(s)
            fp = hashlib.sha256(repr(sorted((str(v), c) for v, c in vals.items())).encode()).hexdigest()[:16]
            row["fingerprint"] = fp
            if fp in known:
                row["class"] = "known62:" + known[fp]["name"]; row["j"] = known[fp]["j"]
            elif row["on_R_pattern"]:
                j = jval(vals)
                row["j"] = str(j) if j is not None else None
                row["class"] = "new_on_R_pattern" if j is not None else "on_R_pattern_j_unresolved"
            else:
                row["class"] = "NEW_PATTERN"
        new.append(row)
        with open(seen_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(row) + "\n")
    return new
