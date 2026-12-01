"""T32 -- Variable-depth search (Kernighan-Lin / ejection-chain style) over flips (replaces VNS, already run as P5 #70).
A chain applies up to D best-available flips in sequence, even uphill; every (product, slot) a flip modifies is locked for the
rest of the chain; afterwards the chain is cut at its best prefix (lowest support; a new state of equal support counts as a
plateau step).  If no prefix gains, a short random kick is applied from the best state.  Scored: the four 139 classes and hks
collection schemes of support 139-145, cycled, 90 s each.
"""
import time

import flipcore as fc
from harness import main, evals, hks_pool

D = 30


def chain(st, rng, rec, visited):
    f0 = st.supp
    locked = set()
    recs = []
    best, bk = f0, 0
    plateau_k = 0
    for k in range(D):
        cands = evals(st, skip=lambda mv: (mv[0], mv[3]) in locked or (mv[1], mv[4]) in locked)
        if not cands:
            break
        dmin = min(e[0] for _, e in cands)
        pick = [c for c in cands if c[1][0] == dmin]
        mv, ev = pick[rng.randrange(len(pick))]
        recs.append(st.apply(mv, ev))
        rec.see(st)
        rec.steps += 1
        locked.add((mv[0], mv[3]))
        locked.add((mv[1], mv[4]))
        if st.supp < best:
            best, bk = st.supp, k + 1
        elif st.supp == f0 and best == f0 and plateau_k == 0 and hash(st.canon()) not in visited:
            plateau_k = k + 1
    cut = bk if best < f0 else plateau_k
    for r in reversed(recs[cut:]):
        st.undo(r)
    return cut, best < f0


def search(st, rec, deadline, rng):
    visited = {hash(st.canon())}
    bestst = st.copy()
    rec.see(st)
    nchain = nkick = 0
    while time.time() < deadline and not fc.stop_requested():
        cut, gain = chain(st, rng, rec, visited)
        nchain += 1
        if cut:
            visited.add(hash(st.canon()))
            if st.supp <= bestst.supp:
                bestst = st.copy()
        else:
            st = bestst.copy()
            fc.random_walk(st, rng.randint(2, 5), rng)
            rec.see(st)
            nkick += 1
    return nchain, nkick


def control(st, rec, deadline, rng):
    c, k = search(st, rec, deadline, rng)
    return dict(chains=c, kicks=k)


def scored(rec, deadline, rng):
    pool = hks_pool(139, 145)
    rng.shuffle(pool)
    starts = [("start", nm) for nm in fc.CLASSES139] + [("hks", i) for i in pool]
    per = 90.0
    used = []
    q = 0
    while time.time() < deadline and not fc.stop_requested():
        kind, x = starts[q % len(starts)]
        q += 1
        st = fc.State(fc.load_start(x) if kind == "start" else fc.hks_scheme(x))
        used.append([kind, x, st.supp])
        search(st, rec, min(deadline, time.time() + per), rng)
    return dict(starts_used=used)


if __name__ == "__main__":
    main("T32", control, scored, dict(D=D, per_start_s=90, cmax=2))
