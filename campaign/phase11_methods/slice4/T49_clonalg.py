"""T49_clonalg.py -- Phase 11 strict method T49: clonal selection algorithm (CLONALG).

(Replaces the plan's 'hyper-heuristic selecting low-level heuristics', which duplicates P5 #73, a UCB1 hyper-heuristic
over move types.)

Repertoire of N exact integer schemes, affinity f = -(support + 30 * (rank - 23)).  Each generation: the NSEL best are
cloned, the clone count of the r-th best (r = 1, 2, ...) being round(BETA * N / r); each clone is hypermutated by m
random exact moves (flips with support increase <= +1 accepted, plus transitions with probability 0.03, reductions
automatic), where m = 1 + round(MMAX * (1 - exp(-RHO * d))) and d = (support - best support) / 10 grows as affinity
falls (better antibodies mutate less); the repertoire becomes the N best distinct members of old + clones; receptor
editing then replaces the D worst by fresh material (integer-collection schemes for the scored run).  Every state with
support <= 139 or rank <= 22 met during hypermutation is checked and saved.

Usage: python T49_clonalg.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T49"
N, NSEL, BETA, MMAX, RHO, D = 12, 5, 0.5, 60, 1.0, 2


def hypermutate(s, m, rng, rec):
    fs = L.FlipState(s, 1)
    best = (fs.rank, fs.supp, fs.scheme())
    for _ in range(m * 4):
        if rng.random() < 0.03 and fs.rank < 24:
            mv = fs.random_plus(rng)
            if mv is not None:
                fs.apply_plus(mv)
            continue
        mv = fs.random_flip(rng)
        if mv is None:
            continue
        i, j, sl, p, q, yi, zj = mv
        if fs.flip_delta(i, j, p, q, yi, zj) > 1:
            continue
        fs.apply_flip(i, j, sl, p, q, yi, zj)
        if fs.rank <= 23:
            rec.note(fs.rank, fs.supp)
            if fs.supp <= 139 or fs.rank <= 22:
                rec.offer(fs.scheme())
            if (fs.rank, fs.supp) < best[:2]:
                best = (fs.rank, fs.supp, fs.scheme())
        m -= 1
        if m <= 0:
            break
    # a clone is the final state if it is rank 23, else its best rank-23 state on the way
    return fs.scheme() if fs.rank <= 23 else best[2]


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    rec = L.Recorder(MID, mode, exclude=excl)
    if mode == "control":
        rep = L.control_states(rng, N, "laneA139", 150)
        fresh = lambda: L.control_states(rng, 1, "laneA139", 150)[0]
    else:
        pool = L.scored_pool(155, laderman=True)
        named = [s for n, s in pool if not n.startswith("hks")]
        hk = [s for n, s in pool if n.startswith("hks")]
        rep = named + rng.sample(hk, N - len(named))
        fresh = lambda: rng.choice(hk)
    fit = lambda s: (len(s), L.support(s))
    deadline = time.time() + wall
    gens = 0
    edits = 0
    trace = []
    while time.time() < deadline:
        rep.sort(key=fit)
        b0 = L.support(rep[0])
        clones = []
        for r, s in enumerate(rep[:NSEL]):
            nc = max(1, int(round(BETA * N / (r + 1))))
            dd = (L.support(s) - b0) / 10.0
            m = 1 + int(round(MMAX * (1 - math.exp(-RHO * dd)))) + (r == 0) * rng.randrange(3)
            for _ in range(nc):
                clones.append(hypermutate(s, m + rng.randrange(4), rng, rec))
                if time.time() > deadline:
                    break
        seen = set()
        new = []
        for s in sorted(rep + clones, key=lambda s: (fit(s), rng.random())):
            k = L.canon(s)
            if k not in seen:
                seen.add(k)
                new.append(s)
        rep = new[:N]
        for k in range(D):
            rep[-1 - k] = fresh()
            edits += 1
        gens += 1
        trace.append(L.support(sorted(rep, key=fit)[0]))
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, generations=gens, receptor_edits=edits, best_trace=trace[-20:],
                      final_supports=sorted(L.support(s) for s in rep),
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "generations", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 49)
