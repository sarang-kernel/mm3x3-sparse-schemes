"""flipbfs_rings.py -- way R11: rational flip components of family members whose coefficients involve 5, 7 or 11, with
exact degeneration limits on every state.

Breadth-first search over flips (Phase 9 flipq.neighbours: cancellation parameters plus a multiplier set) from a member
S(v) with v = 5/2, 7/2 or 11/2 (coefficients in rings with 5, 7, 11), multipliers extended to +-1, 2, 3, 4, 5, 7, 11 and
their inverses, coefficient height <= 121, under a support cap.  Every state of support <= 138 other than the start is
re-verified and classified (pattern canon, j); on every state the toric degeneration LP of Phase 10 (pv_tools.degeneration)
looks for directions sending coefficients to zero, and the limit is checked exactly.
Usage: python flipbfs_rings.py control | run START.json CAP MAXSTATES WALL OUT.json
"""
import json
import os
import sys
import time
from collections import deque
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
sys.path.insert(0, P9)
sys.path.insert(0, P10)
import flipq  # noqa
import pv_tools  # noqa

flipq.MULTS = sorted({F(s * a, b) for s in (1, -1) for a, b in [(1, 1), (2, 1), (1, 2), (3, 1), (1, 3), (4, 1), (1, 4), (5, 1), (1, 5),
                                                             (7, 1), (1, 7), (11, 1), (1, 11)]})
flipq.HMAX = 121


def rows_of(s):
    return [list(p[0]) + list(p[1]) + list(p[2]) for p in s]


def bfs(s0, cap, maxst, wall, degen=True):
    t0 = time.time()
    seen = {flipq.key_of(s0)}
    Q = deque([s0])
    hist, found, lowrank = {}, [], 0
    lim_best, lim_n, nstates = None, 0, 1
    status = "closed"
    states = [s0]
    while Q:
        if len(seen) >= maxst:
            status = "state_limit"; break
        if time.time() - t0 > wall:
            status = "wall_limit"; break
        s = Q.popleft()
        for nb in flipq.neighbours(s, cap):
            k = flipq.key_of(nb)
            if k in seen:
                continue
            seen.add(k)
            sp = flipq.supp(nb)
            hist[sp] = hist.get(sp, 0) + 1
            if len(nb) < 23:
                lowrank += 1
            elif sp <= 138:
                found.append(nb)
            Q.append(nb)
            states.append(nb)
    dres = dict(states=0, valid_limits=0, lowest=None)
    if degen:
        for s in states:
            if time.time() - t0 > 2 * wall:
                break
            sc = rows_of(s)
            try:
                r = pv_tools.degeneration(sc)
            except Exception:
                continue
            dres["states"] += 1
            if r.get("status") == 0 and r.get("vanish") and r.get("limit_valid"):
                dres["valid_limits"] += 1
                ls = r["limit_support"]
                if dres["lowest"] is None or ls < dres["lowest"]:
                    dres["lowest"] = ls
                    dres["lowest_limit"] = dict(support=ls, rank=r["limit_rank"], vanish=r["vanish"])
    return dict(status=status, states=len(seen), support_hist={str(k): v for k, v in sorted(hist.items())}, rank_reductions=lowrank,
                found=found, degeneration=dres, seconds=round(time.time() - t0, 1))


def control():
    R = load_R()
    s139 = load_txt(os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
    s0 = [(tuple(r[:9]), tuple(r[9:18]), tuple(r[18:])) for r in s139]
    out = bfs(s0, 139, 200, 120, degen=False)
    f = out.pop("found")
    out["found138"] = len(f)
    out["found_valid"] = [flipq.valid(s) for s in f]
    out["found_is_R_pattern"] = [canon_key(pattern(rows_of(s))) == canon_key(pattern(R)) for s in f]
    print(json.dumps(out))


def runb(start, cap, maxst, wall, outp):
    s0 = flipq.load_hill(start)
    assert flipq.valid(s0)
    R = load_R()
    cR = canon_key(pattern(R))
    out = bfs(s0, cap, maxst, wall)
    f = out.pop("found")
    res = []
    for s in f:
        sc = rows_of(s)
        ok = valid_exact(sc)
        j, _ = j_from_traces(sc) if ok else (None, None)
        res.append(dict(valid=ok, support=support(sc), canon_is_R=(canon_key(pattern(sc)) == cR), j=str(j), scheme=to_hill(sc)))
    out["support138"] = res
    out["start"] = start
    json.dump(out, open(outp, "w"))
    print(json.dumps({k: v for k, v in out.items() if k != "support138"}), len(res))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        a = sys.argv
        runb(a[2], int(a[3]), int(a[4]), float(a[5]), a[6])
