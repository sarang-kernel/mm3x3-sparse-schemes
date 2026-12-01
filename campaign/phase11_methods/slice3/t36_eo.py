"""T36 -- tau-extremal optimisation (Boettcher-Percus) over flips (replaces iterated local search with plus-transition kicks,
already run as P5 #69).  Each product has fitness = -(its number of nonzeros); products are ranked worst first, rank r is drawn
with P(r) ~ r^-TAU, and a random flip that modifies that product is applied unconditionally (no acceptance test).  To stay in
the coefficient cap region the walk returns to the best state when support exceeds best + WMAX.  Scored: smirnov139 and
c235e139 (half the time each).
"""
import time

import flipcore as fc
from harness import main

TAU, WMAX = 1.4, 20


def eo(st, rec, deadline, rng):
    rec.see(st)
    best = st.copy()
    n = resets = 0
    R = len(st.P)
    wts = [(r + 1) ** -TAU for r in range(R)]
    tot = sum(wts)
    cum = []
    a = 0.0
    for x in wts:
        a += x / tot
        cum.append(a)
    while time.time() < deadline and not fc.stop_requested():
        n += 1
        order = sorted(range(R), key=lambda k: (-sum(st.nz[k]), rng.random()))
        mv = ev = None
        for _ in range(10):
            u = rng.random()
            r = next(i for i, c in enumerate(cum) if c >= u)
            ms = st.product_moves(order[r])
            rng.shuffle(ms)
            for m in ms:
                e = st.eval(m)
                if e is not None:
                    mv, ev = m, e
                    break
            if mv is not None:
                break
        if mv is None:
            st = best.copy()
            fc.random_walk(st, 3, rng)
            resets += 1
            continue
        st.apply(mv, ev)
        rec.see(st)
        if st.supp <= best.supp:
            best = st.copy()
        elif st.supp > best.supp + WMAX:
            st = best.copy()
            resets += 1
    rec.steps += n
    return dict(steps=n, resets=resets)


def control(st, rec, deadline, rng):
    return eo(st, rec, deadline, rng)


def scored(rec, deadline, rng):
    t0 = time.time()
    per = (deadline - t0) / 2
    out = {}
    for q, nm in enumerate(["smirnov139", "c235e139"]):
        out[nm] = eo(fc.State(fc.load_start(nm)), rec, min(deadline, t0 + per * (q + 1)), rng)
    return out


if __name__ == "__main__":
    main("T36", control, scored, dict(tau=TAU, wmax=WMAX, cmax=2))
