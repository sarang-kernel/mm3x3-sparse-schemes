"""collect_candidates.py -- the candidate patterns of the Phase 14 library (PREREG_phase14.md Section 1), from files of the
repository.  Usage (from the repository root): python campaign/phase14_cores/collect_candidates.py OUT.json

Candidates, in this order: (a) for each folder of campaign/phase10_search/states (sorted) with a dump.txt, its states of
support at most 145, one per distinct raw support pattern, in file order; (b) the schemes of
campaign/phase4/trackB/runs/starts/hks_all.txt with support at most 145, in file order; (c) the canonical keys of support
at most 145 in every campaign/phase12_gpu/results/**/ck/off_known.json (sorted paths), one per key, with the run family
(third path component under results) of every file it occurs in.  Each candidate is {source, support, masks}, masks being
the 23 product supports as 27-bit integers (bit c = coordinate c), exact_scheme True if the candidate's coefficients
(dumps and HKS) form an exact scheme over Q (checked here), None for the GPU patterns (mod-3 states of the walks, whose
coefficients the censuses did not keep)."""
import glob
import json
import os
import sys

ROOT = os.getcwd()
MAXS = 145


def masks_of(rows):
    return [sum(1 << c for c in range(27) if r[c]) for r in rows]


MM = {(3 * i + j, 3 * j + k, 3 * k + i) for i in range(3) for j in range(3) for k in range(3)}


def exact_scheme(rows):
    """True if sum_r a_r (x) b_r (x) c_r equals v times the 3x3 matrix multiplication tensor for one nonzero integer v
    (coordinates a_ij -> 3i+j, b_jk -> 3j+k, c_ki -> 3k+i), so that the rows with c divided by v are a scheme over Q."""
    T = {}
    for r in rows:
        for x in range(9):
            if r[x]:
                for y in range(9):
                    if r[9 + y]:
                        for z in range(9):
                            if r[18 + z]:
                                T[(x, y, z)] = T.get((x, y, z), 0) + r[x] * r[9 + y] * r[18 + z]
    T = {k: v for k, v in T.items() if v}
    return set(T) == MM and len(set(T.values())) == 1


def read_blocks(path, with_name):
    L = open(path).read().split("\n")
    i, out = 0, []
    while i < len(L):
        t = L[i].strip()
        if not t:
            i += 1
            continue
        name = None
        if with_name:
            name = t
            i += 1
        r = int(L[i].strip())
        rows = [list(map(int, L[i + 1 + j].split())) for j in range(r)]
        out.append((name, rows))
        i += 1 + r
    return out


cand = []
sd = os.path.join(ROOT, "campaign", "phase10_search", "states")
for d in sorted(os.listdir(sd)):
    p = os.path.join(sd, d, "dump.txt")
    if not os.path.exists(p):
        continue
    seen = set()
    for _, rows in read_blocks(p, False):
        sp = sum(1 for r in rows for x in r if x)
        if sp > MAXS:
            continue
        m = masks_of(rows)
        key = tuple(sorted(m))
        if key in seen:
            continue
        seen.add(key)
        cand.append(dict(source="phase10_dump:" + d, support=sp, masks=m, exact_scheme=exact_scheme(rows)))
for name, rows in read_blocks(os.path.join(ROOT, "campaign", "phase4", "trackB", "runs", "starts", "hks_all.txt"), True):
    sp = sum(1 for r in rows for x in r if x)
    if len(rows) == 23 and sp <= MAXS:
        cand.append(dict(source="hks:" + name, support=sp, masks=masks_of(rows), exact_scheme=exact_scheme(rows)))
lib = {}
for p in sorted(glob.glob(os.path.join(ROOT, "campaign", "phase12_gpu", "results", "**", "ck", "off_known.json"), recursive=True)):
    fam = os.path.relpath(p, ROOT).replace("\\", "/").split("/")[3]
    for d in json.load(open(p)):
        if d["support"] > MAXS:
            continue
        e = lib.setdefault(tuple(d["canon_key"]), dict(support=d["support"], sources=set()))
        e["sources"].add(fam)
for ck, v in lib.items():
    cand.append(dict(source="gpu_off_known:" + ",".join(sorted(v["sources"])), support=v["support"], masks=list(ck), exact_scheme=None))
assert all(len(c["masks"]) == 23 and sum(bin(m).count("1") for m in c["masks"]) == c["support"] for c in cand)
json.dump(cand, open(sys.argv[1], "w"))
from collections import Counter
print(len(cand), dict(Counter(c["source"].split(":")[0] for c in cand)), dict(Counter(str(c["exact_scheme"]) for c in cand)))
