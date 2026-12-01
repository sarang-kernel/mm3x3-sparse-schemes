"""T39 -- guided local search (Voudouris-Tsang) over flips.  Features: a factor vector f (up to sign) present in slot m, with
cost c = nnz(f).  Augmented cost h = support + LAM * sum of penalties of present features, LAM = A * (start support) / 69.
Local search: best-improvement descent on h (ties broken at random); at a local minimum of h the penalty of every present
feature of maximal utility c/(1+p) is incremented.  Scored: the four support-139 classes in turn (equal time).
"""
import time

import flipcore as fc
from harness import main, evals

A = 0.15


def gls(st, rec, deadline, rng):
    rec.see(st)
    pen = {}
    lam = A * st.supp / 69.0
    n = minima = 0

    def p(m, f):
        return pen.get((m, fc.norm(f)[0]), 0)

    while time.time() < deadline and not fc.stop_requested():
        c = evals(st)
        if not c:
            break
        best, pick = None, []
        for mv, ev in c:
            i, j, m, xs, ys, t = mv
            dh = ev[0] + lam * (p(xs, ev[1]) - p(xs, st.P[i][xs]) + p(ys, ev[2]) - p(ys, st.P[j][ys]))
            if best is None or dh < best - 1e-12:
                best, pick = dh, [(mv, ev)]
            elif abs(dh - best) <= 1e-12:
                pick.append((mv, ev))
        if best < -1e-12:
            mv, ev = pick[rng.randrange(len(pick))]
            st.apply(mv, ev)
            rec.see(st)
            n += 1
        else:
            minima += 1
            feats = [(m, fc.norm(st.P[k][m])[0]) for k in range(len(st.P)) for m in range(3)]
            util = {f: fc.nnz(f[1]) / (1 + pen.get(f, 0)) for f in feats}
            umax = max(util.values())
            for f, u in util.items():
                if u >= umax - 1e-12:
                    pen[f] = pen.get(f, 0) + 1
    rec.steps += n
    return dict(moves=n, local_minima=minima, lam=round(lam, 3), penalised_features=len(pen))


def control(st, rec, deadline, rng):
    return gls(st, rec, deadline, rng)


def scored(rec, deadline, rng):
    t0 = time.time()
    per = (deadline - t0) / 4
    out = {}
    for q, nm in enumerate(fc.CLASSES139):
        out[nm] = gls(fc.State(fc.load_start(nm)), rec, min(deadline, t0 + per * (q + 1)), rng)
    return out


if __name__ == "__main__":
    main("T39", control, scored, dict(a=A, cmax=2))
