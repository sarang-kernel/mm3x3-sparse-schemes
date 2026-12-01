"""canon_tab_check.py -- checks the table-based canonical form of rec_census.py and ckpt_census.py (canon_maps.npy)
against the two implementations of campaign/phase10_search/pattern_canon.py (17 November 2026).

(1) Images: R's support pattern and those of N_STARTS strict starts (seeded sample of starts_strict_v2.npz), each
    under N_IMG random maps g
    (slot map and three basis permutations, applied with classify138.apply_g, which does not use the table):
    the table key of g(pattern) must equal the table key of the pattern, and for R it must equal R_key.json.
(2) Agreement: the table key equals pattern_canon.canon_fast on N_FAST patterns (R, the strict starts, the
    integer-collection schemes of hks_all.npy in a seeded random order) and pattern_canon.canon (the direct loop over
    the 1,296 maps) on the first N_SLOW of them.
Writes canon_tab_check.json next to this file.  Usage: python canon_tab_check.py [N_IMG N_FAST N_SLOW]"""
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CAMP = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(CAMP, "phase10_search"))
import rec_census  # noqa: E402  (loads canon_maps.npy and R_key.json)
import pattern_canon  # noqa: E402
from classify138 import apply_g, SLOT  # noqa: E402  (pattern_canon puts phase9_more138 on sys.path)

SEED = 20261117
N_STARTS = 60


def rows01(scheme):
    """scheme as 23 x 3 x 9 entries (u, v, w order) -> 23 rows of 27 zero/one flags."""
    a = np.asarray(scheme).reshape(len(scheme), 27)
    return [[1 if x else 0 for x in r] for r in a.tolist()]


def tab_key(r01):
    return rec_census.canon([sum(1 << i for i, x in enumerate(r) if x) for r in r01])


def positions(r01):
    return [(t, c) for t, r in enumerate(r01) for c, x in enumerate(r) if x]


def main():
    n_img, n_fast, n_slow = (int(x) for x in (sys.argv[1:4] if len(sys.argv) > 3 else (25, 3000, 200)))
    rng = random.Random(SEED)
    t0 = time.time()
    R = json.load(open(os.path.join(CAMP, "phase2", "lab", "best138_solution.json"), encoding="utf-8"))
    pats = {"R": [[1 if x != 0 else 0 for f in "uvw" for x in R[f][t]] for t in range(len(R["u"]))]}
    S = np.load(os.path.join(CAMP, "phase12_gpu", "starts", "starts_strict_v2.npz"))
    for i in sorted(rng.sample(range(len(S["V"])), N_STARTS)):
        pats[f"start{i}:{S['NAME'][i]}"] = rows01(S["V"][i][:int(S["RANK"][i])])
    out = dict(seed=SEED, n_img=n_img, image_failures=[], R_key_equal=None)
    out["R_key_equal"] = tab_key(pats["R"]) == rec_census.RK
    n_images = 0
    for name, p in pats.items():
        k = tab_key(p)
        for _ in range(n_img):
            g = (rng.choice(list(SLOT)), *(tuple(rng.sample(range(3), 3)) for _ in range(3)))  # SLOT: dict, keys as in pattern_canon
            if tab_key(apply_g(p, *g)) != k:
                out["image_failures"].append(name)
            n_images += 1
    out["n_images"] = n_images
    hks = np.load(os.path.join(CAMP, "phase5", "S5_ml_reformulations_process", "hks", "hks_all.npy"))
    order = list(range(len(hks)))
    rng.shuffle(order)
    agree = list(pats.values()) + [rows01(hks[i]) for i in order[:max(0, n_fast - len(pats))]]
    fast_fail, slow_fail = 0, 0
    for j, p in enumerate(agree):
        k = tab_key(p)
        if tuple(k) != tuple(pattern_canon.canon_fast(positions(p))):
            fast_fail += 1
        if j < n_slow and tuple(k) != tuple(pattern_canon.canon(positions(p))):
            slow_fail += 1
    out.update(n_fast=len(agree), fast_failures=fast_fail, n_slow=min(n_slow, len(agree)), slow_failures=slow_fail,
               n_strict_starts=len(pats) - 1, wall_s=round(time.time() - t0, 1))
    out["passed"] = bool(out["R_key_equal"] and not out["image_failures"] and fast_fail == 0 and slow_fail == 0)
    json.dump(out, open(os.path.join(HERE, "canon_tab_check.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
