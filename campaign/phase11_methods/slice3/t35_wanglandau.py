"""T35 -- Wang-Landau flat-histogram random walk over the flip graph with energy = support (replaces the cross-entropy method,
already run as P5 #13).  A random flip E -> E' is accepted with probability min(1, g(E)/g(E')), where ln g is learned on the
fly (ln g(E) += ln f at every step); when the visit histogram over the energies seen is flat (min >= 0.8 mean) ln f is halved.
Energies above E_top = (start support + W) are rejected; new lower energies extend the window automatically.  When ln f falls
below 1e-3 the walk restarts with ln f = 1 (keeping the state).  Scored: laneA139 and classD139 (half the time each), then
smirnov139 / c235e139 if time remains is not used (two starts only).
"""
import math
import time

import flipcore as fc
from harness import main

W, FLAT, CHECK = 12, 0.8, 4000


def wl(st, rec, deadline, rng, top):
    lng, H = {}, {}
    lnf = 1.0
    E = st.supp
    rec.see(st)
    n = 0
    halvings = 0
    pl = st.pairs()
    while time.time() < deadline and not fc.stop_requested():
        n += 1
        mv = st.random_move(rng, pl)
        if mv is not None:
            ev = st.eval(mv)
            if ev is not None:
                E2 = E + ev[0]
                if E2 <= top:
                    a = lng.get(E, 0.0) - lng.get(E2, 0.0)
                    if a >= 0 or rng.random() < math.exp(a):
                        st.apply(mv, ev)
                        rec.see(st)
                        E = E2
                        pl = st.pairs()
        lng[E] = lng.get(E, 0.0) + lnf
        H[E] = H.get(E, 0) + 1
        if n % CHECK == 0:
            vals = list(H.values())
            if len(vals) > 1 and min(vals) >= FLAT * (sum(vals) / len(vals)):
                lnf /= 2
                halvings += 1
                H = {}
                if lnf < 1e-3:
                    lnf = 1.0
                    lng = {}
    rec.steps += n
    return dict(steps=n, halvings=halvings, final_lnf=lnf, energies=sorted(lng)[:5])


def control(st, rec, deadline, rng):
    return wl(st, rec, deadline, rng, st.supp + 4)


def scored(rec, deadline, rng):
    t0 = time.time()
    per = (deadline - t0) / 2
    out = {}
    for q, nm in enumerate(["laneA139", "classD139"]):
        st = fc.State(fc.load_start(nm))
        out[nm] = wl(st, rec, min(deadline, t0 + per * (q + 1)), rng, st.supp + W)
    return out


if __name__ == "__main__":
    main("T35", control, scored, dict(W=W, flat=FLAT, check=CHECK, cmax=2))
