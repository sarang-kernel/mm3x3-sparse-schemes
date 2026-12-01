"""family_more.py -- further explicit classes of support 138 from the family S(v) of Phase 9 (3 November 2026).

Candidate parameters v = p/q with |p|, |q| <= PQ (default 16); each class j(v) = v^2/(2v-1) is represented by the member of
lower height among v and v/(2v-1) after rescaling and diagonal changes of basis (family138.torus_normalise).  Classes
already distributed in Phase 9 (results/members) and those of R and A are skipped.  The NEW lowest-height classes are kept,
each verified exactly (729 identities, rank 23, support 138, no zero factor) and written in the hill format.
Distinct j means inequivalent by the Phase 9 classification (classify138.py).

Usage: python family_more.py NEW [PQ]
Output: family_more/members/*.json, family_more/verify.json
"""
import json
import os
import sys
from fractions import Fraction as F
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
P9 = os.path.join(HERE, "..", "phase9_more138")
sys.path.insert(0, P9)
import family138 as F138  # noqa: E402

OUT = os.path.join(HERE, "family_more")


def main():
    new = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    pq = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    os.makedirs(os.path.join(OUT, "members"), exist_ok=True)
    R = F138.load_txt(F138.R_FILE)
    fam = F138.derive(R)
    have = {F(1), F(-1, 8)}
    for m in json.load(open(os.path.join(P9, "results", "verify.json")))["members"]:
        have.add(F(m["j"]))
    cand = {}
    for p in range(-pq, pq + 1):
        for q in range(1, pq + 1):
            if p == 0 or gcd(abs(p), q) != 1 or F(p, q) == F(1, 2):
                continue
            v = F(p, q)
            j = F138.jinv(v)
            if j in have or j in cand:
                continue
            best = None
            for vv in {v, v / (2 * v - 1)}:
                s = F138.torus_normalise(F138.member(R, fam, vv))
                key = (F138.height(s), round(F138.logh(s), 3), str(vv))
                if best is None or key < best[0]:
                    best = (key, vv, s)
            cand[j] = best
    chosen = sorted(cand.items(), key=lambda kv: kv[1][0][:2])[:new]
    ver = []
    for j, ((h, lh, _), v, s) in chosen:
        name = f"S138_v{v.numerator}_{v.denominator}".replace("-", "m")
        ok = F138.valid_exact(s)
        sup = sum(1 for r in s for x in r if x)
        nz = all(any(r[0:9]) and any(r[9:18]) and any(r[18:27]) for r in s)
        ver.append(dict(name=name, v=str(v), j=str(j), height=h, valid_exact=ok, support=sup, rank=len(s), all_products_nonzero=nz))
        json.dump(F138.to_hill(s), open(os.path.join(OUT, "members", name + ".json"), "w"))
    json.dump(dict(pq=pq, candidates=len(cand), members=ver), open(os.path.join(OUT, "verify.json"), "w"), indent=1)
    print(json.dumps(dict(candidates=len(cand), kept=len(ver), all_ok=all(m["valid_exact"] and m["support"] == 138 and m["rank"] == 23
                                                                             and m["all_products_nonzero"] for m in ver),
                          max_height=max(m["height"] for m in ver))))


if __name__ == "__main__":
    main()
