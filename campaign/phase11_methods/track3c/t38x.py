"""t38x.py -- configurable stochastic tunnelling (Wenzel-Hamacher) for the T38 sub-methods.  Same algorithm as
slice3/t38_stun.py (Metropolis on f(E) = 1 - exp(-GAMMA (E - E_ref)) with an adaptive inverse temperature), with the options
the parent fixed:
  FEEDBACK  "parent"    : beta /= 1.15 when the window mean of f exceeds FT (the parent rule; it drove beta to its floor)
            "corrected" : beta *= 1.15 when the mean of f exceeds FT (cool when the walk sits high above the record),
                          beta /= 1.15 otherwise (Hamacher's schedule keeps <f> near the target)
            "fixed"     : beta = BETA0 throughout
  ANCHOR    None        : E_ref = best support so far (parent); an integer (e.g. 137) anchors the transform at the target
  BMIN/BMAX/BETA0/GAMMA/FT/ADAPT as named.
"""
import math
import time

import flipcore as fc

GAMMA, FT, ADAPT = 0.5, 0.35, 500
FEEDBACK = "corrected"
ANCHOR = None
BMIN, BMAX, BETA0 = 0.05, 200.0, 5.0
RESTART_AFTER = 0  # >0: return to the best state after this many steps without a new record


def stun(st, rec, deadline, rng):
    rec.see(st)
    Eb = st.supp
    Eref = ANCHOR if ANCHOR is not None else Eb
    beta = BETA0
    n = acc = 0
    fsum = 0.0
    pl = st.pairs()
    best = st.copy()
    since = 0
    restarts = 0
    f = lambda E: 1 - math.exp(-GAMMA * (E - Eref))
    betas = []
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
                    best = st.copy()
                    since = 0
                    if ANCHOR is None:
                        Eref = Eb
        since += 1
        if RESTART_AFTER and since > RESTART_AFTER:
            st = best.copy()
            pl = st.pairs()
            since = 0
            restarts += 1
        fsum += f(st.supp)
        if n % ADAPT == 0:
            if FEEDBACK == "parent":
                beta = beta / 1.15 if fsum / ADAPT > FT else beta * 1.15
            elif FEEDBACK == "corrected":
                beta = beta * 1.15 if fsum / ADAPT > FT else beta / 1.15
            beta = min(max(beta, BMIN), BMAX)
            fsum = 0.0
            if n % (ADAPT * 200) == 0:
                betas.append(round(beta, 3))
    rec.steps += n
    return dict(steps=n, accepted=acc, final_beta=round(beta, 3), best=Eb, restarts=restarts, beta_trace=betas[-20:])


def control(st, rec, deadline, rng):
    return stun(st, rec, deadline, rng)
