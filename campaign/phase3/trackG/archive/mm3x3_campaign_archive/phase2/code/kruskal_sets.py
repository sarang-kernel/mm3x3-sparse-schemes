"""python kruskal_sets.py P SCHEME M PI -> sets.json (mirror-orbit representatives of all M-subsets), kruskal_certified.json (reps certified UNSAT by Kruskal),
coverage check: orbits of the reps cover all C(23,M) subsets."""
import sys, json, itertools
import gfplns_span as GP
p = int(sys.argv[1]); S = GP.loadp(sys.argv[2], p); M = int(sys.argv[3]); pi = [int(x) for x in open(sys.argv[4]).read().split()]
assert sorted(pi) == list(range(23)) and all(pi[pi[i]] == i for i in range(23))
allsets = list(itertools.combinations(range(23), M)); reps = []; seen = set()
for s in allsets:
    if s in seen: continue
    img = tuple(sorted(pi[i] for i in s)); reps.append(list(s)); seen.add(s); seen.add(img)
assert len(seen) == len(allsets)
cert = [s for s in reps if GP.kruskal_unique([S[i] for i in s], p)]
json.dump(reps, open("sets.json", "w")); json.dump(cert, open("kruskal_certified.json", "w"))
print(json.dumps({"p": p, "M": M, "subsets": len(allsets), "reps": len(reps), "kruskal_certified": len(cert), "to_solve": len(reps) - len(cert)}))
