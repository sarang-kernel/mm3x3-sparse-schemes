"""descent2.py -- descent that alternates toric degenerations with flips opened at special points (Phase 10).

Step A (descent.descend): toric degenerations along the torus of the current pattern, with exact checks, and the
sub-pattern solver when they stall.  Step B: for every pair of same-support factors of the current scheme, the point of
its solution variety where they become proportional is solved (pv_tools.solve_point on the binomial torus when the pattern
has no other cells, otherwise pattern_solver with the proportionality as side conditions); at each such point all flips
(flipq.neighbours) are applied and the neighbour of smallest support is kept if it is below the current support (ties are
accepted up to PLATEAU times).  The loop ends when neither step lowers the support.  Every scheme kept is verified exactly.

Usage: python descent2.py DUMP DEN OUT.jsonl [INDEX_LIST.json] [PLATEAU] [MAXROUNDS]
"""
import json
import os
import sys
import time
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "phase9_more138"))
import descent as DS  # noqa: E402
import flipq  # noqa: E402
import pv_tools as PV  # noqa: E402
import screen_states as SS  # noqa: E402
import special_points as SPm  # noqa: E402
from pv_tools import F138  # noqa: E402


def special_flip_step(s, plateau_ok):
    cur = DS.supp(s)
    st = PV.structure(s)
    best = None
    for (a, b, k, S) in PV.same_support_pairs(s):
        if st["other"]:
            r = SPm.run_job(SPm.positions(s), SPm.special_conditions(s, a, b, k), 120)
            if r["status"] != "solved":
                continue
            pt = [[F(v) for v in row] for row in r["schemes"][0]]
        else:
            pt = PV.solve_point(s, st, PV.conditions(s, st, a, b, k, S))
            if pt is None or pt == "generic":
                continue
        if not F138.valid_exact(pt):
            continue
        for nb in flipq.neighbours(SPm.as_flip(pt), cur):
            sp_ = flipq.supp(nb)
            if best is None or sp_ < best[0]:
                best = (sp_, nb)
    if best is None:
        return None
    if best[0] < cur or (best[0] == cur and plateau_ok):
        x = DS.clean(SPm.from_flip(best[1]))
        if F138.valid_exact(x):
            return x
    return None


def run(s, plateau, maxrounds, rng):
    path = [("start", DS.supp(s))]
    cur = s
    plat = 0
    for _ in range(maxrounds):
        nxt, p = DS.descend(cur, 4, rng)
        if DS.supp(nxt) < DS.supp(cur):
            cur = nxt; path.append(("toric", DS.supp(cur))); continue
        y = special_flip_step(cur, plat < plateau)
        if y is None:
            break
        if DS.supp(y) == DS.supp(cur):
            plat += 1
        cur = y; path.append(("special_flip", DS.supp(cur)))
    return cur, path


def main():
    dump, den, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    S = SS.read_dump(dump, den)
    idx = json.load(open(sys.argv[4])) if len(sys.argv) > 4 and sys.argv[4] != "-" else list(range(len(S)))
    plateau = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    maxrounds = int(sys.argv[6]) if len(sys.argv) > 6 else 30
    with open(outp, "a") as f:
        for i in idx:
            t0 = time.time()
            try:
                fin, path = run(S[i], plateau, maxrounds, np.random.default_rng(i))
                rec = dict(index=i, path=path, final_support=DS.supp(fin), final_rank=len(fin), valid=F138.valid_exact(fin))
                if DS.supp(fin) <= 139 or len(fin) < 23:
                    rec["scheme"] = [[str(v) for v in r] for r in fin]
            except Exception as e:
                rec = dict(index=i, error=repr(e))
            rec["seconds"] = round(time.time() - t0, 1)
            f.write(json.dumps(rec) + "\n"); f.flush()


if __name__ == "__main__":
    main()
