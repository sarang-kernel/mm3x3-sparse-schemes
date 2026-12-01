
import sys, os, json, collections
sys.path.insert(0, os.path.join(os.getcwd(), "track3a"))
import common as C
tot=collections.Counter()
for p in C.HKS_PARTS:
    S, idx = C.hks(p)
    c=collections.Counter(S.support(i) for i in range(len(S)))
    print(p, len(S), sorted(c.items())[:6], idx[:3])
    tot.update(c)
print(sorted(tot.items())[:10])
