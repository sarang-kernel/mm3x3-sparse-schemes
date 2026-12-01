"""t20c.py -- configurations of T20 (integer gauge sparsification over GL3(Z)^3 plus exact toric degeneration).

Mode 'range': the unchanged slice-1 sparsify() (restarts 2, walk 3, as the parent) and degeneration_check() on the
collection schemes A..B-1 in support order (the parent reached 5,859 collection schemes in support order).
Mode 'deep': a deeper search (RESTARTS restarts, random walks of WALK moves) on the collection schemes A..B-1.
Every image of support <= 139 (or rank <= 22) is saved and verified; images of support <= 142 go to the toric
degeneration LP (at most 60).  Positive control (optional): the parent control with another seed (smirnov139 and
laneA139 under a random gauge; the local search must return to support <= 139).

Usage: python t20c.py MID SEED WALL range A B [CONTROL]
       python t20c.py MID SEED WALL deep A B RESTARTS WALK [CONTROL]
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t20_gauge_sparsify as G  # noqa: E402
from common import from_int, valid_exact  # noqa: E402


def main():
    mid, seed, wall, mode = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    a, b = int(sys.argv[5]), int(sys.argv[6])
    if mode == "deep":
        restarts, walk = int(sys.argv[7]), int(sys.argv[8])
        control = len(sys.argv) > 9 and sys.argv[9] == "control"
    else:
        restarts, walk = 2, 3
        control = len(sys.argv) > 7 and sys.argv[7] == "control"
    save = c3.make_saver(mid)
    rng = random.Random(seed)
    log = common.Log(mid)
    t0 = time.time()
    if control:
        S = common.starts()
        for name in ("smirnov139", "laneA139"):
            s = S[name]
            A, B_, C = G.to_mats(s)
            G0 = G.random_gauge(rng, 8)
            x, y, z = G.image(A, B_, C, G0)
            s2 = G.from_mats(x, y, z)
            sup0 = int(np.count_nonzero(s2))
            best, img, Gb = G.sparsify(s2, rng, restarts=restarts, walk=walk)
            ok = valid_exact(from_int(img))
            log(event="control", start=name, gauged_support=sup0, recovered_support=best, valid=ok, passed=bool(ok and best <= 139))
    H = common.hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = list(np.argsort(sup, kind="stable"))
    queue = [(f"hks{int(i)}", H[i]) for i in order[a:b]]
    log(event="setup", mode=mode, a=a, b=b, n=len(queue), first_support=int(sup[order[a]]), restarts=restarts, walk=walk)
    done, improved, best_overall, deg = 0, 0, None, 0
    hist = {}
    for name, s in queue:
        if time.time() - t0 > wall:
            break
        s0 = int(np.count_nonzero(s))
        best, img, Gb = G.sparsify(s, rng, restarts=restarts, walk=walk)
        done += 1
        hist[best] = hist.get(best, 0) + 1
        if best < s0:
            improved += 1
        if best_overall is None or best < best_overall[0]:
            best_overall = (best, name)
        if best < s0:
            sch = from_int(img)
            ok = valid_exact(sch)
            rec = dict(event="improved", name=name, start_support=s0, best=best, valid=ok)
            if ok and best <= 139:
                p, vr = save(mid, sch, name)
                rec.update(saved=p, verify_valid=vr.get("valid"))
            if ok and best <= 142 and deg < 60:
                rec["degeneration"] = G.degeneration_check(img)
                deg += 1
            log(**rec)
        if done % 200 == 0:
            log(event="progress", done=done, improved=improved, best=best_overall, hist=hist, cpu=round(c3.cpu(), 1))
    last = order[a + done - 1] if done else None
    log(event="end", done=done, range_done=[a, a + done], last_support=int(sup[last]) if last is not None else None,
        improved=improved, best=best_overall, hist=hist, cpu=round(c3.cpu(), 1), wall=round(time.time() - t0, 1))
    print(json.dumps(dict(done=done, improved=improved, best=best_overall, hist=hist)))


if __name__ == "__main__":
    main()
