"""overlap_check.py -- combinatorial check of Phase 15 B3 and prediction for B4 (desktop, 22 November 2026).

Usage: python overlap_check.py LIBRARY_DIR HIT_FILE OUT.json
For every library pattern: the largest number of products shared with an image of R's support pattern under the pattern maps
(row and column permutations, cyclic shift of the factors, transpose; products unordered), and for k = 3 and 4 the number of
freed sets F, up to the automorphisms of the pattern, whose kept products all lie in one image of R's pattern (the freed sets
that have a solution on R's pattern at budget 138).  R's pattern is taken from a HIT scheme of B3 on L000.
"""
import json, os, sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations


def val(x):
    return Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)


def readpat(f):
    L = open(f).read().split("\n"); r = int(L[0])
    return [tuple(int(x) for x in L[1 + i].split()) for i in range(r)]


def pat_of_scheme(s):
    return [tuple(int(val(x) != 0) for m in ("u", "v", "w") for x in s[m][r]) for r in range(len(s["u"]))]


def mat(v):
    return [[v[3 * i + j] for j in range(3)] for i in range(3)]


def flat(m):
    return [m[i][j] for i in range(3) for j in range(3)]


def apply(p, s, t, r, rot, tr):
    out = []
    for row in p:
        A, B, C = mat(row[:9]), mat(row[9:18]), mat(row[18:])
        if tr:
            A, B, C = [list(x) for x in zip(*C)], [list(x) for x in zip(*B)], [list(x) for x in zip(*A)]
        for _ in range(rot):
            A, B, C = B, C, A
        A2 = [[A[s[i]][t[j]] for j in range(3)] for i in range(3)]
        B2 = [[B[t[j]][r[k]] for k in range(3)] for j in range(3)]
        C2 = [[C[r[k]][s[i]] for i in range(3)] for k in range(3)]
        out.append(tuple(flat(A2) + flat(B2) + flat(C2)))
    return out


G = [(s, t, r, rot, tr) for s in permutations(range(3)) for t in permutations(range(3)) for r in permutations(range(3))
     for rot in range(3) for tr in (0, 1)]


def main():
    libdir, hitf, outp = sys.argv[1:4]
    Rp = pat_of_scheme(json.load(open(hitf))["scheme"])
    seen, RI = set(), []
    for g in G:
        im = apply(Rp, *g); key = tuple(sorted(im))
        if key not in seen:
            seen.add(key); RI.append(Counter(im))
    idx = json.load(open(os.path.join(libdir, "library_index.json")))["patterns"]
    out = {}
    for p in idx:
        P = readpat(os.path.join(libdir, p["name"] + ".txt"))
        ov = max(sum((Counter(P) & ri).values()) for ri in RI)
        rec = dict(overlap=ov)
        if ov >= 19:
            auts = set()
            for g in G:
                im = apply(P, *g)
                if Counter(im) == Counter(P):
                    pos = {row: i for i, row in enumerate(P)}
                    auts.add(tuple(pos[row] for row in im))
            for k in (3, 4):
                S = set()
                for ri in RI:
                    miss = [i for i in range(len(P)) if ri[P[i]] == 0]
                    if len(miss) <= k:
                        rest = [i for i in range(len(P)) if i not in miss]
                        S |= {tuple(sorted(miss + list(e))) for e in combinations(rest, k - len(miss))}
                done, n = set(), 0
                for F in sorted(S):
                    if F not in done:
                        n += 1; done |= {tuple(sorted(a[i] for i in F)) for a in auts}
                rec[f"k{k}_sets"] = n
            rec["automorphisms"] = len(auts)
        out[p["name"]] = rec
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if v["overlap"] >= 19}))


if __name__ == "__main__":
    main()
