"""t14c.py -- configuration of T14 (pattern crossover), track 3b.

The unchanged slice-1 cross() (union of two schemes' products, admissible sub-patterns by the PatternIP with HiGHS,
F_2 screen, exact solver) on pairs the parent did not run: each 139 class with each of the other allowed starts
(hks142_C01, hks142_nonperfect, laderman and the six BILR schemes), plus the one pair the parent left open
(laneA139 x hks4658) with a longer share.  The integer program's per-call cap of 60 s is replaced by the pair's
remaining share.  Budget 137.

Usage: python t14c.py MID WALL OPEN_SHARE
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t14_crossover as X  # noqa: E402

DEADLINE = [0.0]


class PIP(X.PatternIP):
    def solve(self, tlimit=60, backend="highs", seed=0):
        return super().solve(max(5.0, DEADLINE[0] - time.time()), backend, seed)


X.PatternIP = PIP


def main():
    mid, wall, open_share = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    c3.patch(X, mid)
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    H = common.hks()
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    others = ["hks142_C01", "hks142_nonperfect", "laderman", "bilr_addtlone", "bilr_addtlthree", "bilr_addtltwo",
              "bilr_lad", "bilr_twofix", "bilr_zfzt"]
    pairs = [("laneA139", S["laneA139"], "hks4658", common.from_int(H[4658]))]
    pairs += [(a, S[a], b, S[b]) for a in names for b in others]
    log(event="plan", pairs=len(pairs), overlaps={f"{a}_x_{b}": X.overlap(A, B) for a, A, b, B in pairs})
    res = []
    for n_, (a, A, b, B) in enumerate(pairs):
        left = wall - (time.time() - t0)
        if left <= 5:
            break
        share = min(open_share, left) if n_ == 0 else left / (len(pairs) - n_)
        DEADLINE[0] = time.time() + share
        r = X.cross(A, B, 137, share, 50, log, f"{a}_x_{b}")
        res.append(r)
        log(event="pair_end", **r)
        print(json.dumps(r), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), pairs=len(res), found=sum(len(r["found"]) for r in res),
        statuses={s: sum(1 for r in res if r["status"] == s) for s in {r["status"] for r in res}})


if __name__ == "__main__":
    main()
