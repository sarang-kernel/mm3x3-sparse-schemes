"""T40 -- Go With the Winners (Aldous-Vazirani 1994) over the flip graph (replaces scatter search / path relinking, already
run as P5 #74).  N walkers perform S unbiased random flips each, restricted to the level set {support <= LEVEL}; then the level
is lowered by one, walkers above it are removed and replaced by copies of random survivors.  No temperature and no Boltzmann
reweighting (differs from population annealing, P5 #108).  If no walker reaches the next level within STALL stages the level is
raised by RAISE and the population re-diversified.  Scored population: hks collection schemes of support 139-145 and the four
139 classes.
"""
import time

import flipcore as fc
from harness import main, hks_pool

N, S, STALL, RAISE = 16, 150, 6, 4


def walk(st, level, rng, rec):
    pl = st.pairs()
    for _ in range(S):
        mv = st.random_move(rng, pl)
        if mv is None:
            return
        ev = st.eval(mv)
        if ev is None or st.supp + ev[0] > level:
            continue
        st.apply(mv, ev)
        rec.see(st)
        pl = st.pairs()
    rec.steps += S


def gww(pop, rec, deadline, rng):
    level = max(s.supp for s in pop)
    for s in pop:
        rec.see(s)
    stages = stall = raises = 0
    lowest = level
    while time.time() < deadline and not fc.stop_requested():
        stages += 1
        for s in pop:
            walk(s, level, rng, rec)
        surv = [s for s in pop if s.supp <= level - 1]
        if surv:
            level -= 1
            lowest = min(lowest, level)
            pop = [s if s.supp <= level else surv[rng.randrange(len(surv))].copy() for s in pop]
            stall = 0
        else:
            stall += 1
            if stall >= STALL:
                level += RAISE
                raises += 1
                stall = 0
    return dict(stages=stages, raises=raises, lowest_level=lowest)


def control(st, rec, deadline, rng):
    return gww([st.copy() for _ in range(N)], rec, deadline, rng)


def scored(rec, deadline, rng):
    idx = hks_pool(139, 145)
    sts = [fc.State(fc.load_start(nm)) for nm in fc.CLASSES139] + [fc.State(fc.hks_scheme(i)) for i in idx]
    sts = [s for s in sts if s.pairs()]
    t0 = time.time()
    out = []
    rounds = 0
    while time.time() < deadline and not fc.stop_requested():
        rng.shuffle(sts)
        pop = [s.copy() for s in sts[:N]]
        r = gww(pop, rec, min(deadline, time.time() + 180.0), rng)
        out.append(r)
        rounds += 1
    return dict(rounds=out, pool=len(sts))


if __name__ == "__main__":
    main("T40", control, scored, dict(N=N, S=S, stall=STALL, raise_=RAISE, round_s=180, cmax=2))
