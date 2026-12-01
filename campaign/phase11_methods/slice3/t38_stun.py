"""T38 -- stochastic tunnelling (Wenzel-Hamacher 1999) over flips (replaces record-to-record travel, a configuration of the
great-deluge / threshold-accepting family already run as P5 #72).  Metropolis on the transformed energy
f(E) = 1 - exp(-GAMMA (E - E_best)), E_best = best support so far, so that the landscape above the record is flattened and the
walk tunnels through barriers; the inverse temperature beta is adapted every ADAPT steps so that the mean f stays near FT
(Hamacher's adaptive schedule).  Scored: hks collection schemes of support 140-146 (sorted by support), 120 s each.
"""
import math
import time

import flipcore as fc
from harness import main, hks_pool

GAMMA, FT, ADAPT = 0.5, 0.35, 500


def stun(st, rec, deadline, rng):
    rec.see(st)
    Eb = st.supp
    beta = 5.0
    n = acc = 0
    fsum = 0.0
    pl = st.pairs()
    f = lambda E: 1 - math.exp(-GAMMA * (E - Eb))
    while time.time() < deadline and not fc.stop_requested():
        n += 1
        mv = st.random_move(rng, pl)
        if mv is None:
            break
        ev = st.eval(mv)
        if ev is not None:
            E, E2 = st.supp, st.supp + ev[0]
            dfx = f(E2) - f(E)
            if dfx <= 0 or rng.random() < math.exp(-beta * dfx):
                st.apply(mv, ev)
                rec.see(st)
                pl = st.pairs()
                acc += 1
                if st.supp < Eb:
                    Eb = st.supp
        fsum += f(st.supp)
        if n % ADAPT == 0:
            if fsum / ADAPT > FT:
                beta /= 1.15
            else:
                beta *= 1.15
            beta = min(max(beta, 0.05), 200)
            fsum = 0.0
    rec.steps += n
    return dict(steps=n, accepted=acc, final_beta=round(beta, 3), best=Eb)


def control(st, rec, deadline, rng):
    return stun(st, rec, deadline, rng)


def scored(rec, deadline, rng):
    sup = fc.hks_supports()
    idx = sorted(hks_pool(140, 146), key=lambda i: (int(sup[i]), rng.random()))
    used = []
    for i in idx:
        if time.time() >= deadline or fc.stop_requested():
            break
        st = fc.State(fc.hks_scheme(i))
        if not st.pairs():
            continue
        r = stun(st, rec, min(deadline, time.time() + 120.0), rng)
        used.append([i, int(sup[i]), r])
    return dict(starts_used=used)


if __name__ == "__main__":
    main("T38", control, scored, dict(gamma=GAMMA, f_target=FT, adapt=ADAPT, per_start_s=120, cmax=2))
