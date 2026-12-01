"""Classify mod-3 rank-23 schemes by core (which product computes which needed product), canonicalised under the
1,296-element symmetry group of the 3x3 matmul needed-cell set, plus the basis-invariant rank fingerprint.
  python classify_cores.py out.json file1.txt file2.txt ...
Writes core files core_<classid>.txt (entries 't s e v', v in 1..2) for every perfect-pairing class."""
import sys, json, itertools
from collections import Counter

NEED = [(3*x+y, 3*y+z, 3*z+x) for x in range(3) for y in range(3) for z in range(3)]
NEEDS = set(NEED)
PAIR = [(0, 1), (1, 2), (2, 0)]
S3 = list(itertools.permutations(range(3)))

def build(sigma, orient, ps):
    out = {}
    for s, (I, J) in enumerate(PAIR):
        nI, nJ = sigma[I], sigma[J]; tp = (nI, nJ) if orient == 1 else (nJ, nI)
        if tp not in PAIR: return None
        s2 = PAIR.index(tp)
        for e in range(9):
            u, v = divmod(e, 3); nu, nv = ps[nI][u], ps[nJ][v]
            out[(s, e)] = (s2, nu*3+nv if orient == 1 else nv*3+nu)
    return out

def cellf(m):
    def f(c):
        d = [None]*3
        for s, e in zip(range(3), c):
            s2, e2 = m[(s, e)]; d[s2] = e2
        return tuple(d)
    return f

GROUP = []
_seen = set()
for sigma in S3:
    for orient in (1, -1):
        for ps in itertools.product(S3, repeat=3):
            m = build(sigma, orient, ps)
            if m is None: continue
            f = cellf(m)
            if {f(c) for c in NEED} != NEEDS: continue
            k = tuple(sorted(m.items()))
            if k in _seen: continue
            _seen.add(k); GROUP.append({c: f(c) for c in NEED})
assert len(GROUP) == 1296, len(GROUP)

def rows3(fp):
    t = open(fp).read().split(); n = int(t[0]); v = [int(x) % 3 for x in t[1:1+27*n]]
    return [v[27*i:27*i+27] for i in range(n)]

def rank3(M):
    M = [list(r) for r in M]; r = 0
    for c in range(3):
        piv = next((i for i in range(r, 3) if M[i][c] % 3), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]; inv = M[r][c] % 3
        M[r] = [(x*inv) % 3 for x in M[r]]
        for i in range(3):
            if i != r and M[i][c] % 3:
                f = M[i][c]; M[i] = [(a - f*b) % 3 for a, b in zip(M[i], M[r])]
        r += 1
    return r

def fingerprint(S):
    c = Counter()
    for row in S:
        c[tuple(sorted(rank3([row[9*k+3*a:9*k+3*a+3] for a in range(3)]) for k in range(3)))] += 1
    return tuple(sorted(c.items()))

def cover(S):
    return {c: [t for t, r in enumerate(S) if r[c[0]] and r[9+c[1]] and r[18+c[2]]] for c in NEED}

def canon_blocks(blocks):
    """blocks: list of frozensets of cells (one per product that hits >=2 needed cells). Canonical under GROUP."""
    best = None
    for g in GROUP:
        key = tuple(sorted(tuple(sorted(g[c] for c in b)) for b in blocks))
        if best is None or key < best: best = key
    return best

def classify(fp):
    S = rows3(fp); cov = cover(S)
    mult = Counter(len(v) for v in cov.values())
    rec = {"file": fp, "support": sum(1 for r in S for v in r if v), "fingerprint": fingerprint(S),
           "cell_multiplicity": dict(sorted(mult.items()))}
    perfect = set(mult) == {1}
    rec["perfect_pairing"] = perfect
    if perfect:
        by = {}
        for c, (t,) in cov.items(): by.setdefault(t, set()).add(c)
        blocks = [frozenset(b) for b in by.values() if len(b) >= 2]
        rec["block_profile"] = dict(sorted(Counter(len(b) for b in by.values()).items()))
        rec["products_hitting_none"] = len(S) - len(by)
        rec["core_class"] = canon_blocks(blocks)
        rec["core_entries"] = sorted({(t, s, e, S[t][9*s+e]) for c, (t,) in cov.items() for s, e in zip(range(3), c)})
    return rec

def smirnov_class(corefile="smirnov_core.txt"):
    ent = [tuple(map(int, l.split())) for l in open(corefile) if l.strip()]
    by = {}
    for t, s, e, *_ in ent: by.setdefault(t, {0: set(), 1: set(), 2: set()})[s].add(e)
    blocks = []
    for t, d in by.items():
        b = frozenset(c for c in NEED if c[0] in d[0] and c[1] in d[1] and c[2] in d[2])
        if len(b) >= 2: blocks.append(b)
    return canon_blocks(blocks)

if __name__ == "__main__":
    out = sys.argv[1]; files = sys.argv[2:]
    SM = smirnov_class()
    recs = [classify(f) for f in files]
    classes = {}
    for r in recs:
        if r["perfect_pairing"]:
            key = r["core_class"]
            classes.setdefault(key, []).append(r)
    summary = []
    for i, (key, rs) in enumerate(sorted(classes.items(), key=lambda kv: min(r["support"] for r in kv[1]))):
        best = min(rs, key=lambda r: r["support"])
        cid = f"C{i:02d}"
        open(f"core_{cid}.txt", "w").write("".join(f"{t} {s} {e} {v}\n" for t, s, e, v in best["core_entries"]))
        summary.append({"class": cid, "is_smirnov_core": key == SM, "n_schemes": len(rs),
                        "best_support": best["support"], "best_file": best["file"],
                        "block_profile": best["block_profile"], "fingerprints": sorted({str(r["fingerprint"]) for r in rs})})
    nonperfect = [{"file": r["file"], "support": r["support"], "cell_multiplicity": r["cell_multiplicity"]} for r in recs if not r["perfect_pairing"]]
    json.dump({"n_files": len(recs), "classes": summary, "non_perfect": nonperfect}, open(out, "w"), indent=1)
    print(json.dumps({"n_files": len(recs), "n_perfect": sum(r["perfect_pairing"] for r in recs),
                      "n_classes": len(summary), "n_nonperfect": len(nonperfect)}))
    for s in summary:
        print(f"{s['class']}: smirnov={s['is_smirnov_core']} schemes={s['n_schemes']} best={s['best_support']} blocks={s['block_profile']}")
    for r in sorted(nonperfect, key=lambda r: r["support"])[:10]:
        print(f"non-perfect: support {r['support']} multiplicity {r['cell_multiplicity']}")
