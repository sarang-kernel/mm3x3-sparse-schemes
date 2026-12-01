"""T31 -- Nested Monte Carlo Search (Cazenave 2009) over flip sequences (replaces MCTS/UCT, already run as P5 #15).
Level-n search: at each step of a sequence, every candidate move (sample of B) is scored by a level-(n-1) search from the
resulting state (level 0 = uniform random playout of the remaining length); the best sequence found so far is memorised and its
next move is played.  Score = minimum support along the sequence.  No tree statistics (no UCT); the outer loop re-roots at the
best state found.  Scored: the four support-139 classes in turn (equal time each).
"""
import time

import flipcore as fc
from harness import main

L, B, LEVEL = 8, 5, 2


def playout(st, n, rng, rec):
    recs, seq = [], []
    best, bl = st.supp, 0
    for k in range(n):
        pl = st.pairs()
        mv = ev = None
        for _ in range(8):
            m = st.random_move(rng, pl)
            if m is None:
                break
            e = st.eval(m)
            if e is not None:
                mv, ev = m, e
                break
        if mv is None:
            break
        recs.append(st.apply(mv, ev))
        rec.see(st)
        seq.append(mv)
        if st.supp < best:
            best, bl = st.supp, k + 1
    for r in reversed(recs):
        st.undo(r)
    rec.steps += len(seq)
    return best, seq[:bl]


def nested(level, st, n, rng, rec, deadline):
    if level == 0 or n <= 0:
        return playout(st, n, rng, rec)
    best_sc, best_seq = 10 ** 9, []
    played, recs = [], []
    for step in range(n):
        mvs = st.moves()
        rng.shuffle(mvs)
        cands = []
        for m in mvs:
            e = st.eval(m)
            if e is not None:
                cands.append((m, e))
                if len(cands) >= B:
                    break
        if not cands:
            break
        for m, e in cands:
            r = st.apply(m, e)
            rec.see(st)
            sc, seq = nested(level - 1, st, n - step - 1, rng, rec, deadline)
            here = st.supp
            st.undo(r)
            if here <= sc:
                sc, seq = here, []
            if sc < best_sc:
                best_sc, best_seq = sc, played + [m] + seq
        k = len(played)
        if len(best_seq) <= k or time.time() > deadline:
            break
        m = best_seq[k]
        recs.append(st.apply(m))
        rec.see(st)
        played.append(m)
    for r in reversed(recs):
        st.undo(r)
    return best_sc, best_seq


def search(st, rec, deadline, rng):
    it = 0
    rec.see(st)
    while time.time() < deadline and not fc.stop_requested():
        it += 1
        sc, seq = nested(LEVEL, st, L, rng, rec, deadline)
        if seq and sc <= st.supp:
            for m in seq:
                st.apply(m)
                rec.see(st)
        else:
            fc.random_walk(st, 2, rng)
            rec.see(st)
    return it


def control(st, rec, deadline, rng):
    return dict(iterations=search(st, rec, deadline, rng))


def scored(rec, deadline, rng):
    t0 = time.time()
    per = (deadline - t0) / 4
    its = {}
    for q, nm in enumerate(fc.CLASSES139):
        st = fc.State(fc.load_start(nm))
        its[nm] = search(st, rec, min(deadline, t0 + per * (q + 1)), rng)
    return dict(starts=fc.CLASSES139, iterations=its)


if __name__ == "__main__":
    main("T31", control, scored, dict(L=L, B=B, level=LEVEL, cmax=2))
