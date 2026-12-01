"""T44_fresh.py -- Phase 11 strict method T44: fresh-scheme generation from the schoolbook.

Each round starts from the schoolbook (rank 27, support 81) and runs an exact integer flip walk (coefficient cap 1)
in which every flip with support change d <= UP is accepted and other flips with probability P_ACC, with no plus
transitions, so the rank never increases (version 3.  Version 1 used the same acceptance but added a plus transition
whenever no flip was found, which pushed the rank back up from 25; version 2 used Metropolis on support at T = 1,
stayed near the schoolbook and made no reduction in 2.4 million steps; both failed the control); vanishing factors and two-factor coincidences are reduced at once (s4lib.FlipState), so the rank
falls 27 -> 26 -> ... as reductions occur.  When rank 23 is reached (a new exact scheme, nothing but the schoolbook
used), an annealed Metropolis descent at rank 23 (T from 1.0 to 0.25 over DESC steps, plus transitions 0.001) lowers
its support; the round's best is recorded and a new round starts.  Rank <= 22 or support <= 139 states are saved.
The walk is over Z, so no lifting step is needed.

Usage: python T44_fresh.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T44"
UP, P_ACC, MAXW, DESC = 2, 0.15, 3000000, 60000   # reduction walk acceptance (version 3)


def reduce_walk(rng, deadline):
    fs = L.FlipState(L.schoolbook(), 1)
    steps = 0
    trace = []
    while fs.rank > 23 and steps < MAXW and time.time() < deadline:
        mv = fs.random_flip(rng)
        steps += 1
        if mv is None:
            continue
        i, j, s, p, q, yi, zj = mv
        d = fs.flip_delta(i, j, p, q, yi, zj)
        if d <= UP or rng.random() < P_ACC:
            r0 = fs.rank
            fs.apply_flip(i, j, s, p, q, yi, zj)
            if fs.rank < r0:
                trace.append((fs.rank, steps, fs.supp))
    return fs, steps, trace


def descend(fs, rng, rec, deadline):
    best = (fs.supp, fs.scheme())
    n = 6
    for k in range(n):
        T = 1.0 * (0.25 / 1.0) ** (k / (n - 1))
        b = L.metropolis_walk(fs, rng, DESC // n, T=T, p_plus=0.001, deadline=deadline,
                              record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22) else None)
        if b[1] is not None and b[0] < best[0]:
            best = b
    return best


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    rec = L.Recorder(MID, mode)
    deadline = time.time() + wall
    rounds = []
    t23 = None
    while time.time() < deadline:
        fs, steps, trace = reduce_walk(rng, deadline)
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
            b = descend(fs, rng, rec, deadline)
            row["descended_support"] = b[0]
            rec.offer(b[1])
        rounds.append(row)
    res = rec.summary(mode=mode, seed=seed, rounds=rounds, time_to_rank23=t23,
                      n_rank23=sum(1 for r in rounds if r["reached_rank"] <= 23),
                      descended=sorted(r["descended_support"] for r in rounds if "descended_support" in r),
                      control_passed=(t23 is not None) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "n_candidates", "n_rank23", "descended",
                                          "time_to_rank23", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 44)
