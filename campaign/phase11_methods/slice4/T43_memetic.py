"""T43_memetic.py -- Phase 11 strict method T43: memetic algorithm (block-exchange crossover + flip local search).

Steady-state population of exact integer schemes.  Crossover (exact, no solver): for parents A and B let D_A, D_B be
the products of each that the other lacks (compared up to sign); all subsets X of D_A and Y of D_B of size <= 4 are
enumerated and pairs with equal tensor sums (sum X = sum Y) are exchangeable blocks; the child A - X + Y is a valid
scheme by construction (the support-best proper exchange is taken).  Local search: Metropolis flip walk (T = 0.5,
LS steps, plus transitions with probability 0.002) on every child, keeping its best rank-23 state (Lamarckian).
Replacement: the child replaces the worst member if it is better and not a duplicate (canonical form).

Usage: python T43_memetic.py control|scored OUT.json [wall_seconds] [seed]
"""
import itertools
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T43"
N, LS = 10, 3000


def ptens(p):
    return np.einsum("i,j,k->ijk", np.array(p[0]), np.array(p[1]), np.array(p[2]))


def block_exchange(A, B, rng, stats):
    ka = {L.canon([p]): p for p in A}
    kb = {L.canon([p]): p for p in B}
    DA = [p for k, p in ka.items() if k not in kb]
    DB = [p for k, p in kb.items() if k not in ka]
    if not DA or not DB or len(DA) > 12 or len(DB) > 12:
        stats["no_overlap"] = stats.get("no_overlap", 0) + 1
        return None
    TA = [ptens(p) for p in DA]
    TB = [ptens(p) for p in DB]
    sums = {}
    for r in range(1, min(4, len(DB)) + 1):
        for Y in itertools.combinations(range(len(DB)), r):
            sums.setdefault(sum(TB[y] for y in Y).tobytes(), []).append(Y)
    best = None
    for r in range(1, min(4, len(DA)) + 1):
        for X in itertools.combinations(range(len(DA)), r):
            key = sum(TA[x] for x in X).tobytes()
            for Y in sums.get(key, ()):
                if len(X) == len(DA) and len(Y) == len(DB):
                    continue
                d = sum(L.support([DB[y]]) for y in Y) - sum(L.support([DA[x]]) for x in X) + 23 * (len(Y) - len(X))
                if best is None or d < best[0] or (d == best[0] and rng.random() < 0.5):
                    best = (d, X, Y)
    if best is None:
        stats["no_block"] = stats.get("no_block", 0) + 1
        return None
    stats["exchange"] = stats.get("exchange", 0) + 1
    X, Y = set(best[1]), best[2]
    rmk = set(L.canon([DA[x]]) for x in X)
    child = [p for p in A if L.canon([p]) not in rmk] + [DB[y] for y in Y]
    return child if L.valid(child) else None


def local_search(s, rng, rec):
    fs = L.FlipState(s, 1)
    b = L.metropolis_walk(fs, rng, LS, T=0.5, p_plus=0.002,
                          record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22) else None)
    return b[1] if b[1] is not None else s


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    rec = L.Recorder(MID, mode, exclude=excl)
    if mode == "control":
        pop = L.control_states(rng, N, "laneA139", 150)
    else:
        pool = L.scored_pool(150, laderman=True)
        named = [s for n, s in pool if not n.startswith("hks")]
        hk = [s for n, s in pool if n.startswith("hks")]
        pop = named + rng.sample(hk, N - len(named))
    init_sup = sorted(L.support(s) for s in pop)
    deadline = time.time() + wall
    stats = {}
    gens = 0
    t_hit = None
    while time.time() < deadline:
        A, B = rng.sample(pop, 2)
        c = block_exchange(A, B, rng, stats) or A
        c = local_search(c, rng, rec)
        rec.offer(c)
        fit = lambda s: (len(s), L.support(s))
        worst = max(range(len(pop)), key=lambda t: fit(pop[t]))
        keys = set(L.canon(s) for s in pop)
        if fit(c) <= fit(pop[worst]) and L.canon(c) not in keys:
            pop[worst] = c
        gens += 1
        for s in pop:
            rec.note(len(s), L.support(s))
        if rec.best[1] <= 139 and t_hit is None:
            t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, children=gens, crossover_stats=stats, time_to_139=t_hit,
                      initial_supports=init_sup, final_supports=sorted(L.support(s) for s in pop),
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "children", "crossover_stats", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 43)
