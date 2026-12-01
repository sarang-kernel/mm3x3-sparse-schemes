"""t44cfg.py -- sub-methods T44.c1 and T44.c2 (CONFIGS; c2: accept d <= 1 or prob 0.10, descent 6 x 60k steps T 1.2 -> 0.15, plus 0.005)
of slice-4 parent T44.  T44.c1 of slice-4 parent T44 (fresh rank-23 integer schemes from the schoolbook).

Same reduction walk as the parent's scored version 3 (exact integer flips with coefficient cap 1, accept d <= 2 or with
probability 0.15, no plus transitions, reductions applied at once), with these configuration changes: walk length cap
6,000,000 steps (parent 3,000,000), control budget 15 wall minutes (parent 5; the parent's own scored run needed 473 s
wall at a partial core for the first rank-23 arrival), and a stronger descent at rank 23: 4 annealing restarts x
50,000 steps from T = 1.5 down to 0.2 with plus transitions 0.003 (parent: one pass of 60,000 steps, T 1.0 -> 0.25,
plus 0.001).  Control: any valid rank-23 scheme from the schoolbook within the control budget.

Usage: python t44cfg.py T44.c1 control|scored OUT.json WALL_S SEED
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3  # noqa: E402

L = t3.L
sys.path.insert(0, os.path.join(t3.P11, "slice4"))
import T44_fresh as P  # noqa: E402

CONFIGS = {
    "T44.c1": dict(UP=2, P_ACC=0.15, MAXW=6000000, NREST=4, DSTEPS=50000, TH=1.5, TL=0.2, PPLUS=0.003),
    # T44.c2: lower-support reduction walk (accept d <= 1 or with probability 0.10) and a longer, colder descent
    "T44.c2": dict(UP=1, P_ACC=0.10, MAXW=6000000, NREST=6, DSTEPS=60000, TH=1.2, TL=0.15, PPLUS=0.005),
}
NREST, DSTEPS, TH, TL, PPLUS = 4, 50000, 1.5, 0.2, 0.003


def configure(cid):
    global NREST, DSTEPS, TH, TL, PPLUS
    c = CONFIGS[cid]
    P.UP, P.P_ACC, P.MAXW = c["UP"], c["P_ACC"], c["MAXW"]
    NREST, DSTEPS, TH, TL, PPLUS = c["NREST"], c["DSTEPS"], c["TH"], c["TL"], c["PPLUS"]


def descend(s, rng, rec, deadline):
    best = (L.support(s), s)
    for r in range(NREST):
        fs = L.FlipState(best[1] if r % 2 else s, 1)
        for k in range(6):
            T = TH * (TL / TH) ** (k / 5)
            b = L.metropolis_walk(fs, rng, DSTEPS // 6, T=T, p_plus=PPLUS, deadline=deadline,
                                  record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22) else None)
            if b[1] is not None and b[0] < best[0]:
                best = b
        if time.time() > deadline:
            break
    return best


def main(cid, mode, out, wall, seed):
    configure(cid)
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode)
    deadline = time.time() + wall
    rounds = []
    t23 = None
    while time.time() < deadline:
        fs, steps, trace = P.reduce_walk(rng, deadline)
        row = dict(steps=steps, reached_rank=fs.rank, support_at_23=fs.supp if fs.rank <= 23 else None,
                   reductions=trace)
        if fs.rank <= 23:
            s = fs.scheme()
            assert L.valid(s)
            rec.offer(s)
            if t23 is None:
                t23 = time.time() - rec.t0
            if mode == "control":
                rounds.append(row)
                break
            b = descend(s, rng, rec, deadline)
            row["descended_support"] = b[0]
            rec.offer(b[1])
        rounds.append(row)
    t3.finish(rec, out, mode=mode, seed=seed, config=cid, rounds=rounds, time_to_hit=t23,
              n_rank23=sum(1 for r in rounds if r["reached_rank"] <= 23),
              descended=sorted(r["descended_support"] for r in rounds if "descended_support" in r),
              control_passed=(t23 is not None) if mode == "control" else None)


if __name__ == "__main__":
    main(*t3.argv())
