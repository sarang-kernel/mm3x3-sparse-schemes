"""T42_ga.py -- Phase 11 strict method T42: genetic algorithm with product-level crossover and exact repair.

Individuals are exact integer rank-23 schemes.  Each generation produces LAM children.  Crossover: parents A, B by
tournament (size 3, lower support wins); one product b of B that is not in A is transplanted into A, four products of
A are removed (one sharing a factor with b when possible, the rest at random) and the three missing products are
re-completed exactly by SAT over Z with entries in {-1,0,1} (s4lib.sat_rebuild) at a support budget of
support(A) + SLACK.  Mutation: a short Metropolis flip walk (T = 0.3, MUT steps).  A child whose repair is UNSAT or
undecided is replaced by a mutated copy of A.  Replacement: elitist (mu + lambda) with canonical-form deduplication.
Every scheme with support <= 139 or rank <= 22 is checked exactly and saved under cand/.

Usage: python T42_ga.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T42"
MU, LAM, SLACK, MUT = 14, 6, 2, 300


def tournament(pop, rng, k=3):
    return min(rng.sample(pop, min(k, len(pop))), key=lambda s: (len(s), L.support(s)))


def crossover(A, B, rng, stats):
    keyA = set(L.canon([p]) for p in A)
    cand = [p for p in B if L.canon([p]) not in keyA]
    if not cand:
        return None
    b = rng.choice(cand)
    kb = [L.nk(f) for f in b]
    near = [t for t, p in enumerate(A) if any(L.nk(p[s]) == kb[s] for s in range(3))]
    rem = set()
    if near:
        rem.add(rng.choice(near))
    while len(rem) < 4:
        rem.add(rng.randrange(len(A)))
    kept = [p for t, p in enumerate(A) if t not in rem] + [b]
    st, sch = L.sat_rebuild(kept, 3, budget=L.support(A) + SLACK, conf_budget=60000, seed=rng.randrange(1 << 30))
    stats[st] = stats.get(st, 0) + 1
    if st == "sat" and L.valid(sch):
        return [p for p in sch if any(p[0]) and any(p[1]) and any(p[2])]
    return None


def mutate(s, rng, rec):
    fs = L.FlipState(s, 1)
    L.metropolis_walk(fs, rng, MUT, T=0.3, record=lambda f: rec.offer(f.scheme()) if f.supp <= 139 else None)
    return fs.scheme()


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    rec = L.Recorder(MID, mode, exclude=excl)
    if mode == "control":
        pop = L.control_states(rng, MU, "smirnov139", 155)
    else:
        pool = L.scored_pool(145, laderman=True)
        named = [s for n, s in pool if not n.startswith("hks")]
        hk = [s for n, s in pool if n.startswith("hks")]
        rng.shuffle(hk)
        pop = named + hk[:MU - len(named)]
        while len(pop) < MU:
            pop.append(mutate(rng.choice(named), rng, rec))
    deadline = time.time() + wall
    stats = {}
    gens = 0
    t_hit = None
    while time.time() < deadline:
        kids = []
        for _ in range(LAM):
            if time.time() > deadline:
                break
            A = tournament(pop, rng)
            B = tournament(pop, rng)
            c = crossover(A, B, rng, stats) if A is not B else None
            if c is None:
                c = A
            c = mutate(c, rng, rec)
            rec.offer(c)
            kids.append(c)
        seen = set()
        allp = []
        for s in sorted(pop + kids, key=lambda s: (len(s), L.support(s), rng.random())):
            k = L.canon(s)
            if k not in seen:
                seen.add(k)
                allp.append(s)
        pop = allp[:MU]
        while len(pop) < MU:
            pop.append(mutate(rng.choice(allp), rng, rec))
        gens += 1
        for s in pop:
            rec.note(len(s), L.support(s))
        if rec.best[1] <= 139 and t_hit is None:
            t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, generations=gens, repair_stats=stats, time_to_139=t_hit,
                      final_supports=sorted(L.support(s) for s in pop),
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "generations", "repair_stats", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 42)
