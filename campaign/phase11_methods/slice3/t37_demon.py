"""T37 -- annealed bounded demon algorithm (Creutz microcanonical Monte Carlo; Wood-Downs annealed demon) over flips (replaces
great deluge, already run as P5 #72).  A demon carries energy D >= 0; a random flip with support change d is accepted iff
d <= D, and then D -= d (the demon absorbs released support), with D capped by DMAX(t), which decreases linearly from DHI to 0
over a cycle of CYC steps; at the end of a cycle the walk restarts from the cycle's best state with a refilled demon.
Scored: the support-142 collection files and the BILR files that admit flips, and hks schemes of support 140-142, cycled.
"""
import time

import flipcore as fc
from harness import main, hks_pool

DHI, CYC = 10, 30000


def demon(st, rec, deadline, rng):
    rec.see(st)
    best = st.copy()
    n = cycles = 0
    D = DHI
    pl = st.pairs()
    while time.time() < deadline and not fc.stop_requested():
        n += 1
        k = n % CYC
        if k == 0:
            cycles += 1
            st = best.copy()
            pl = st.pairs()
            D = DHI
            continue
        dmax = DHI * (1 - k / CYC)
        mv = st.random_move(rng, pl)
        if mv is None:
            break
        ev = st.eval(mv)
        if ev is None or ev[0] > D:
            continue
        st.apply(mv, ev)
        rec.see(st)
        pl = st.pairs()
        D = min(D - ev[0], dmax)
        if st.supp <= best.supp:
            best = st.copy()
    rec.steps += n
    return dict(steps=n, cycles=cycles)


def control(st, rec, deadline, rng):
    return demon(st, rec, deadline, rng)


def scored(rec, deadline, rng):
    files = [nm for nm in ["hks142_C01", "hks142_nonperfect", "bilr_addtlthree", "bilr_twofix", "bilr_addtlone",
                           "bilr_addtltwo"]]
    starts = [("start", nm) for nm in files] + [("hks", i) for i in hks_pool(140, 142)]
    used = []
    q = 0
    per = 120.0
    while time.time() < deadline and not fc.stop_requested():
        kind, x = starts[q % len(starts)]
        q += 1
        st = fc.State(fc.load_start(x) if kind == "start" else fc.hks_scheme(x))
        if not st.pairs():
            continue
        r = demon(st, rec, min(deadline, time.time() + per), rng)
        used.append([kind, x, st.supp, r])
    return dict(starts_used=used)


if __name__ == "__main__":
    main("T37", control, scored, dict(DHI=DHI, CYC=CYC, per_start_s=120, cmax=2))
