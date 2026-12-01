"""rec_census.py -- Phase 12 audit of GPU walk records (14 November 2026).
Streams a records.jsonl written by flipgpu.py (one JSON object per distinct recorded state, with V = r x 3 x 9 factor
entries mod p in u, v, w order), forms the support pattern of each state (one 27 bit mask per product), deduplicates raw
patterns, and canonicalizes each distinct raw pattern under the 1,296 slot and basis permutations exported from
campaign/phase10_search/pattern_canon.py (canon_maps.npy).  Patterns whose canonical key differs from R's (R_key.json)
are written in full to off_R.jsonl together with one representative state; counts go to census.json.
Usage: python rec_census.py records.jsonl outdir"""
import json, os, sys, time
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T = np.load(os.path.join(HERE, "canon_maps.npy"))
RK = tuple(json.load(open(os.path.join(HERE, "R_key.json"))))
T0, T1, T2 = T[:, 0, :], T[:, 1, :], T[:, 2, :]


def canon(ms):
    ms = np.asarray(ms, dtype=np.uint32)
    K = T0[:, ms & 511] | T1[:, (ms >> 9) & 511] | T2[:, (ms >> 18) & 511]
    K.sort(axis=1)
    i = np.lexsort(K.T[::-1])
    return tuple(int(x) for x in K[i[0]])


def masks(V):
    out = []
    for prod in V:
        flat = [x for f in prod for x in f]
        m = 0
        for c, x in enumerate(flat):
            if x:
                m |= 1 << c
        out.append(m)
    return tuple(sorted(out))


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    raw = {}
    n = 0
    by_rs = Counter()
    for line in open(src):
        d = json.loads(line)
        n += 1
        by_rs[(d["rank"], d["support"])] += 1
        k = masks(d["V"])
        if k not in raw:
            raw[k] = [0, line]
        raw[k][0] += 1
        if n % 100000 == 0:
            print(n, len(raw), round(time.time() - t0, 1), flush=True)
    canon_count = Counter()
    off = []
    for k, (cnt, line) in raw.items():
        ck = canon(list(k))
        d = json.loads(line) if ck != RK else None
        canon_count[ck] += cnt
        if ck != RK:
            off.append((ck, cnt, d))
    with open(os.path.join(out, "off_R.jsonl"), "w") as f:
        for ck, cnt, d in off:
            f.write(json.dumps(dict(canon_key=list(ck), count=cnt, rank=d["rank"], support=d["support"], key=d.get("key"),
                                    start=d.get("start"), walk=d.get("walk"), V=d["V"])) + "\n")
    summ = dict(source=src, records=n, by_rank_support={f"{r}/{s}": c for (r, s), c in sorted(by_rs.items())},
                distinct_raw_patterns=len(raw), distinct_canonical_patterns=len(canon_count),
                records_on_R_pattern=canon_count.get(RK, 0), raw_patterns_off_R=len(off),
                canonical_off_R=len({o[0] for o in off}), seconds=round(time.time() - t0, 1))
    json.dump(summ, open(os.path.join(out, "census.json"), "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
