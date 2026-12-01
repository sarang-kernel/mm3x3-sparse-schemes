"""syzygy101.py -- classify the possible leading 2-adic-level syzygies of a rational rank-22 scheme: multisets of k
nonzero rank-one tensors over F2 that sum to zero, for k <= 4.  Lemma: in any zero-sum of k rank-one tensors every
u_i lies in the span of the other u_j (apply a functional killing the others), so each factor span has dimension
<= k-1 <= 3; hence it suffices to classify inside F2^3 (x) F2^3 (x) F2^3.  Tensors are 27-bit ints, sum = XOR.
Output: classes by (number of distinct terms, factor-sharing pattern, flattening ranks) with a representative."""
import itertools, json, sys, os
from collections import Counter, defaultdict

def vecs3(): return list(range(1, 8))
def rank1(u, v, w):
    x = 0
    for a in range(3):
        if not (u >> a) & 1: continue
        for b in range(3):
            if not (v >> b) & 1: continue
            for c in range(3):
                if (w >> c) & 1: x |= 1 << (9 * a + 3 * b + c)
    return x
R1 = {}
for u, v, w in itertools.product(vecs3(), repeat=3): R1.setdefault(rank1(u, v, w), (u, v, w))
R1SET = set(R1)

def gf2_rank(rows):
    rows = [r for r in rows if r]; r = 0
    while rows:
        piv = max(rows); rows.remove(piv); r += 1
        hb = piv.bit_length() - 1
        rows = [y for y in (x ^ piv if (x >> hb) & 1 else x for x in rows) if y]
    return r
def span_dim(vs): return gf2_rank(list(vs))

def describe(terms):
    """terms: list of (u,v,w); invariant description"""
    us, vs, ws = zip(*terms)
    k = len(terms); distinct = len(set(terms))
    share = []
    for i, j in itertools.combinations(range(k), 2):
        share.append(sum(terms[i][s] == terms[j][s] for s in range(3)))
    return dict(k=k, distinct=distinct, dims=(span_dim(us), span_dim(vs), span_dim(ws)),
                pair_shared_factors=tuple(sorted(share, reverse=True)))

def classify(kmax=4):
    out = {}
    # k = 2
    out[2] = {json.dumps(describe([R1[x], R1[x]])): [R1[x], R1[x]] for x in [min(R1SET)]}
    # k = 3 : x ^ y = z all rank one
    cls3 = {}
    L = sorted(R1SET)
    for i, x in enumerate(L):
        for y in L[i + 1:]:
            z = x ^ y
            if z in R1SET and z > y:
                d = describe([R1[x], R1[y], R1[z]]); key = json.dumps(d, sort_keys=True)
                cls3.setdefault(key, [R1[x], R1[y], R1[z]])
    out[3] = cls3
    if kmax >= 4:
        pairs = defaultdict(list)
        for i, x in enumerate(L):
            for y in L[i + 1:]: pairs[x ^ y].append((x, y))
        cls4 = {}; count = Counter()
        for s, plist in pairs.items():
            if len(plist) < 2: continue
            for (x, y), (a, b) in itertools.combinations(plist, 2):
                if len({x, y, a, b}) < 4: continue          # disjoint pairs only (repeated terms = k<=2 cases)
                terms = [R1[x], R1[y], R1[a], R1[b]]
                d = describe(terms); key = json.dumps(d, sort_keys=True)
                count[key] += 1
                if key not in cls4: cls4[key] = terms
        out[4] = cls4; out["count4"] = dict(count)
    return out

if __name__ == "__main__":
    res = classify(4)
    summary = {}
    for k in (2, 3, 4):
        summary[k] = [dict(desc=json.loads(key), rep=rep) for key, rep in res[k].items()]
    summary["count4"] = res["count4"]
    json.dump(summary, open(sys.argv[1] if len(sys.argv) > 1 else "syzygy101_classes.json", "w"), indent=1)
    for k in (2, 3, 4): print(k, len(res[k]), "classes")
