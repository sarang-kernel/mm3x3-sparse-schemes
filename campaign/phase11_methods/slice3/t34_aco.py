"""T34 -- MAX-MIN ant system over flip moves.
Each ant walks LA flips from the colony base state; a flip is chosen with probability proportional to
tau(feature)^ALPHA * exp(-BETA * delta_support), feature = (pivot slot m, shared factor up to sign, receiving slot xs).
After each iteration pheromone evaporates (rho) and the iteration-best ant deposits Q/(1 + best - 130) on the features of its
walk up to its best point; tau is clamped to [TMIN, TMAX].  The base moves to the iteration-best state when that is not worse.
Scored: one colony per support-139 class (equal time), pheromone reset per colony.
"""
import math
import time

import flipcore as fc
from harness import main, evals

NA, LA, ALPHA, BETA, RHO, Q, TMIN, TMAX = 8, 30, 1.0, 1.2, 0.1, 1.0, 0.05, 5.0


def feat(st, mv):
    i, j, m, xs, ys, t = mv
    return (m, fc.norm(st.P[i][m])[0], xs)


def ant(st, tau, rng, rec):
    recs, fs = [], []
    best, bk = st.supp, 0
    for k in range(LA):
        c = evals(st)
        if not c:
            break
        w = [tau.get(feat(st, mv), 1.0) ** ALPHA * math.exp(-BETA * ev[0]) for mv, ev in c]
        r = rng.random() * sum(w)
        acc = 0.0
        for (mv, ev), x in zip(c, w):
            acc += x
            if acc >= r:
                break
        fs.append(feat(st, mv))
        recs.append(st.apply(mv, ev))
        rec.see(st)
        rec.steps += 1
        if st.supp < best:
            best, bk = st.supp, k + 1
    end = st.copy() if False else None
    # state at best point
    for r in reversed(recs[bk:]):
        st.undo(r)
    bstate = st.copy()
    for r in reversed(recs[:bk]):
        st.undo(r)
    return best, fs[:bk] if bk else fs, bstate


def colony(st, rec, deadline, rng):
    tau = {}
    base = st.copy()
    rec.see(base)
    its = 0
    while time.time() < deadline and not fc.stop_requested():
        its += 1
        res = [ant(base, tau, rng, rec) for _ in range(NA)]
        best, fs, bstate = min(res, key=lambda x: (x[0], rng.random()))
        for k in list(tau):
            tau[k] = max(TMIN, tau[k] * (1 - RHO))
        dep = Q / (1 + max(0, best - 130))
        for f in fs:
            tau[f] = min(TMAX, tau.get(f, 1.0) * (1 - RHO) + dep)
        if best <= base.supp:
            base = bstate
    return its


def control(st, rec, deadline, rng):
    return dict(iterations=colony(st, rec, deadline, rng))


def scored(rec, deadline, rng):
    t0 = time.time()
    per = (deadline - t0) / 4
    its = {}
    for q, nm in enumerate(fc.CLASSES139):
        its[nm] = colony(fc.State(fc.load_start(nm)), rec, min(deadline, t0 + per * (q + 1)), rng)
    return dict(iterations=its)


if __name__ == "__main__":
    main("T34", control, scored, dict(NA=NA, LA=LA, alpha=ALPHA, beta=BETA, rho=RHO, Q=Q, tmin=TMIN, tmax=TMAX, cmax=2))
