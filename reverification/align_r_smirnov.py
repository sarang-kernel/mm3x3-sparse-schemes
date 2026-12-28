"""align_r_smirnov.py -- how many products R and Smirnov's scheme share under support-preserving symmetries (28 Dec 2026).

Support-preserving symmetries are the maps built from a permutation of the three slots (with the transposition), a
permutation matrix for each basis, diagonal changes of basis and rescalings of products, over any field. Diagonal changes
and rescalings keep each product's support mask, so for each of the 1,296 permutation maps g the number of products of
g(R) that can equal a product of Smirnov's scheme is at most the size of the multiset intersection of their masks: that
bound is computed for all 1,296 maps. For every map attaining the maximum, the matched products are then made equal
exactly over Q by a diagonal change and rescalings found by integer linear algebra (exponents of each prime and signs),
which shows that the maximum is attained.

Usage: python align_r_smirnov.py FAMILY138_CHECK.py R_FILE SMIRNOV_FILE OUT.json
"""
import importlib.util
import json
import sys
from collections import Counter

spec = importlib.util.spec_from_file_location("fc", sys.argv[1]); fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)
R, S = fc.load_txt(sys.argv[2]), fc.load_txt(sys.argv[3])
assert fc.brent_ok(R) and fc.brent_ok(S)
counts = Counter()
best, hits = 0, []
for sm in fc.SLOT:
    for p1 in fc.PERMS:
        for p2 in fc.PERMS:
            for p3 in fc.PERMS:
                gR = fc.apply_g(R, sm, p1, p2, p3)
                c = sum((Counter(fc.mask(r) for r in gR) & Counter(fc.mask(r) for r in S)).values())
                counts[c] += 1
                if c > best:
                    best, hits = c, []
                if c == best:
                    hits.append((sm, p1, p2, p3))
real = []
for g in hits:
    gR = fc.apply_g(R, *g)
    idxS = {}
    for t, r in enumerate(S):
        idxS.setdefault(fc.mask(r), []).append(t)
    pairs = [(i, idxS[fc.mask(r)][0]) for i, r in enumerate(gR) if fc.mask(r) in idxS]
    coords = [(t, c) for (i, t) in pairs for c in range(27) if S[t][c]]
    src = {t: gR[i] for i, t in pairs}
    Tv = fc.trivial_vectors(S, coords)
    A = [[Tv[k][a] for k in range(len(Tv))] for a in range(len(coords))]
    ratio = [S[t][c] / src[t][c] for (t, c) in coords]
    sol = {p: fc.int_solve(A, [fc.vp(x, p) for x in ratio]) for p in fc.primes_of(ratio)}
    sg = fc.gf2_solve(A, [1 if x < 0 else 0 for x in ratio])
    real.append(dict(slot_map=g[0], base_perms=[list(p) for p in g[1:]], products_of_R=[i for i, _ in pairs],
                     products_of_smirnov=[t for _, t in pairs],
                     realized_exactly=sg is not None and all(v is not None for v in sol.values())))
out = dict(maps=sum(counts.values()), histogram={str(k): v for k, v in sorted(counts.items())}, max_shared=best,
           maps_attaining_max=len(hits), alignments=real)
json.dump(out, open(sys.argv[4], "w"), indent=1)
print(json.dumps(out))
