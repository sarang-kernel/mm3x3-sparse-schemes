"""t12c.py -- configurations of T12 (logic-based Benders decomposition over support patterns), track 3b.

Runs slice1/t12_benders.benders() unchanged (CP-SAT master, one worker) with other centres, time shares, radii and
budgets.  Optional positive control first (slice-1 control with another seed: smirnov139's pattern with 3 random
deletions and 3 random additions, budget 139, radius 6).

Usage: python t12c.py MID WALL BUDGET RADIUS CENTRES [CONTROL_SEED]
  CENTRES: comma list of start names (P11/starts) and hksN, or 'sparse:A:B' = collection schemes A..B-1 in support order
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
os.environ.setdefault("T12_BACKEND", "cpsat")
import numpy as np  # noqa: E402
import common  # noqa: E402
import t12_benders as T  # noqa: E402
from patip import pattern_of  # noqa: E402

T.BACKEND = os.environ["T12_BACKEND"]
DEADLINE = [0.0]


class PIP(T.PatternIP):
    """the slice-1 master with its per-call cap of 120 s replaced by the remaining time share of the centre"""

    def solve(self, tlimit=60, backend="highs", seed=0):
        return super().solve(max(5.0, DEADLINE[0] - time.time()), backend, seed)


T.PatternIP = PIP


def main():
    mid, wall, budget, radius, spec = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    cseed = int(sys.argv[6]) if len(sys.argv) > 6 else None
    c3.patch(T, mid)
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    H = common.hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = np.argsort(sup, kind="stable")
    if cseed is not None:
        rng = random.Random(cseed)
        cen = pattern_of(S["smirnov139"])
        dele = rng.sample(cen, 3)
        add = rng.sample([p for p in T.ALL if p not in set(cen)], 3)
        pert = [p for p in cen if p not in dele] + add
        log(event="control_setup", seed=cseed, deleted=dele, added=add)
        DEADLINE[0] = time.time() + 300
        r = T.benders(pert, 139, 6, 300, log, "ctl_smirnov_pert", control=True)
        r["passed"] = bool(r["found"])
        log(event="control_end", cpu=round(c3.cpu(), 1), **r)
        print(json.dumps(r), flush=True)
    centres = []
    for item in spec.split(","):
        if item.startswith("sparse:"):
            a, b = int(item.split(":")[1]), int(item.split(":")[2])
            centres += [(f"hks{int(i)}", pattern_of(common.from_int(H[i]))) for i in order[a:b]]
        elif item.startswith("hks"):
            i = int(item[3:])
            centres.append((item, pattern_of(common.from_int(H[i]))))
        else:
            centres.append((item, pattern_of(S[item])))
    left = wall - (time.time() - t0)
    share = left / len(centres)
    log(event="setup", centres=[n for n, _ in centres], share=round(share, 1), budget=budget, radius=radius,
        centre_supports={n: len(p) for n, p in centres})
    res = []
    for name, cen in centres:
        DEADLINE[0] = time.time() + share
        r = T.benders(cen, budget, radius, share, log, name)
        res.append(r)
        log(event="centre_end", **r)
        print(json.dumps(r), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), centres=len(res),
        statuses={s: sum(1 for r in res if r["status"] == s) for s in {r["status"] for r in res}},
        found=sum(len(r["found"]) for r in res))


if __name__ == "__main__":
    main()
