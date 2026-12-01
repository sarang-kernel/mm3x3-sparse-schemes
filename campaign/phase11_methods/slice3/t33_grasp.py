"""T33 -- GRASP (Feo-Resende): repeated (randomised greedy construction + local search) from the allowed start pool.
Construction: LC steps, each choosing uniformly from the restricted candidate list of flips whose support change is within
alpha*(dmax-dmin) of the best (alpha drawn per iteration from {0, .1, .2, .3}).  Local search: steepest descent with a
breadth-first plateau exploration (up to PL equal-support states) to find an exit; stops at a plateau without exit.
Scored pool: hks collection schemes of support <= 150 plus the allowed start files that admit flips.
"""
import time
from collections import deque

import flipcore as fc
from harness import main, evals, hks_pool

LC, PL = 25, 300


def construct(st, rng, rec, alpha):
    for _ in range(LC):
        c = evals(st)
        if not c:
            break
        ds = [e[0] for _, e in c]
        lo, hi = min(ds), max(ds)
        rcl = [x for x in c if x[1][0] <= lo + alpha * (hi - lo)]
        mv, ev = rcl[rng.randrange(len(rcl))]
        st.apply(mv, ev)
        rec.see(st)
        rec.steps += 1


def local_search(st, rng, rec, deadline):
    while time.time() < deadline:
        c = evals(st)
        if not c:
            return st
        dmin = min(e[0] for _, e in c)
        if dmin < 0:
            pick = [x for x in c if x[1][0] == dmin]
            mv, ev = pick[rng.randrange(len(pick))]
            st.apply(mv, ev)
            rec.see(st)
            rec.steps += 1
            continue
        # plateau BFS for an exit
        seen = {hash(st.canon())}
        Q = deque([st])
        exit_state = None
        while Q and len(seen) < PL and exit_state is None:
            s = Q.popleft()
            for mv, ev in evals(s):
                if ev[0] > 0:
                    continue
                s2 = s.copy()
                s2.apply(mv, ev)
                rec.see(s2)
                rec.steps += 1
                if ev[0] < 0:
                    exit_state = s2
                    break
                h = hash(s2.canon())
                if h not in seen:
                    seen.add(h)
                    Q.append(s2)
        if exit_state is None:
            return st
        st = exit_state
    return st


def grasp(pool, rec, deadline, rng):
    its = 0
    while time.time() < deadline and not fc.stop_requested():
        prods = pool[rng.randrange(len(pool))]()
        st = fc.State(prods)
        rec.see(st)
        construct(st, rng, rec, rng.choice([0.0, 0.1, 0.2, 0.3]))
        local_search(st, rng, rec, deadline)
        its += 1
    return its


def control(st, rec, deadline, rng):
    base = st.prods()
    return dict(iterations=grasp([lambda: [list(p) for p in base]], rec, deadline, rng))


def scored(rec, deadline, rng):
    idx = hks_pool(0, 150)
    pool = [(lambda i=i: fc.hks_scheme(i)) for i in idx]
    names = [nm for nm in fc.CLASSES139 + fc.OTHER_STARTS if nm != "schoolbook" and fc.State(fc.load_start(nm)).pairs()]
    pool += [(lambda nm=nm: fc.load_start(nm)) for nm in names]
    return dict(iterations=grasp(pool, rec, deadline, rng), pool_hks=len(idx), pool_files=names)


if __name__ == "__main__":
    main("T33", control, scored, dict(LC=LC, PL=PL, alphas=[0, .1, .2, .3], cmax=2))
