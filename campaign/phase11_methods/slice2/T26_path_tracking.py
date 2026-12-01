"""T26 -- path tracking on the solution varieties of allowed patterns towards coordinate vanishing, with exact landing.

Principle: for a valid scheme x with support pattern P, the pattern variety V_P = {x : R(x) = 0, x_i = 0 off P} is
followed by a predictor-corrector continuation that drives a set S of 8 small coefficients to zero: predictor = step
along the projection of the gradient of phi_S(x) = sum_{c in S} x_c^2 / ||factor containing c||^2 (torus invariant)
onto the tangent space ker J_P(x), corrector = Gauss-Newton minimum-norm steps back onto V_P; adaptive step length.
When a coefficient of S reaches 1e-9 (or 1e-6 after a full first-order step) of its factor norm it is removed from P and
the descent continues; sets whose projected gradient vanishes are blocked.  Supports <= 139 are landed exactly.
(Development change before any recorded run: single-coordinate tracking removed only 2 coordinates in 90 s, so S has
8 coordinates; see fragment amendment.)
control: the four 139 classes under one random real shear in one slot (support raised); pass = descent along the
raised pattern's variety returns to an exactly verified scheme of support <= 139.
scored: allowed schemes (P11/starts rank 23, hks_all.npy support <= 150) as given and under 1-3 random real shears.
Usage: python T26_path_tracking.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403
from T24_cmaes_gauge import apply_gauge  # noqa: E402  (gauge action only)


def factor_slice(c, r):
    f, rem = divmod(c, 9 * r)
    t = rem // 9
    s = 9 * r * f + 9 * t
    return slice(s, s + 9)


def correct(x, r, P, iters=8):
    for _ in range(iters):
        R = resid(x, r)
        f = float(R @ R)
        if f < 1e-26:
            return x, f
        J = jac(x, r)[:, P]
        dx = np.linalg.lstsq(J, -R, rcond=1e-10)[0]
        x = x.copy()
        x[P] += dx
    return x, res2(x, r)


def rel_all(x, r, P):
    F_ = x.reshape(3 * r, 9)
    n = np.linalg.norm(F_, axis=1)
    return np.abs(x[P]) / np.maximum(n[P // 9], 1e-300), n


def track(x, r, P, S, deadline, max_steps=60):
    """drive the coordinates S (subset of P) towards zero along V_P with phi = sum_{c in S} x_c^2/||factor(c)||^2;
    returns (x, list of vanished coordinates, status)."""
    h = 0.2
    pos = np.searchsorted(P, S)
    for _ in range(max_steps):
        if time.time() > deadline:
            return x, [], 'time'
        rel, n = rel_all(x, r, P)
        van = [int(P[k]) for k in pos if rel[k] < 1e-9]
        if van:
            return x, van, 'vanished'
        J = jac(x, r)[:, P]
        _, sv, Vt = np.linalg.svd(J, full_matrices=True)
        rk = int((sv > 1e-8 * sv[0]).sum())
        N = Vt[rk:].T
        g = np.zeros(len(x))
        for c in S:
            sl = factor_slice(c, r)
            nc = n[c // 9]
            g[sl] += -2 * x[c] ** 2 * x[sl] / nc ** 4
            g[c] += 2 * x[c] / nc ** 2
        gp = g[P]
        d = N @ (N.T @ gp)
        dn = np.linalg.norm(d)
        if dn < 1e-12 * max(np.linalg.norm(gp), 1e-300) or dn < 1e-14:
            return x, [], 'blocked'
        # step length: the first-order step that would zero the most-reduced coordinate of S, capped by h
        dc = d[pos]
        ratio = np.where(np.abs(dc) > 1e-300, x[S] / np.where(np.abs(dc) > 1e-300, dc, 1.0), np.inf)
        ratio = ratio[ratio > 0]
        full = float(ratio.min()) if len(ratio) else h
        step = min(full, h / dn)
        y = x.copy()
        y[P] -= step * d
        y, f = correct(y, r, P)
        rel2, _ = rel_all(y, r, P)
        if f < 1e-22 and float(np.sum(rel2[pos] ** 2)) < float(np.sum(rel[pos] ** 2)):
            x = balance(y, r)
            h = min(h * 1.5, 2.0)
            if step >= full * 0.999:
                rel3, _ = rel_all(x, r, P)
                van = [int(P[k]) for k in pos if rel3[k] < 1e-6]
                if van:
                    return x, van, 'vanished'
        else:
            h *= 0.3
            if h < 1e-6:
                return x, [], 'stalled'
    return x, [], 'steps'


def descend(x, r, rec, label, deadline, rng, land_at=139, m=8):
    P = np.flatnonzero(np.abs(x) > 1e-12)
    blocked = set()
    best = len(P)
    while time.time() < deadline:
        rel, _ = rel_all(x, r, P)
        order = [int(P[k]) for k in np.argsort(rel) if int(P[k]) not in blocked]
        if not order:
            break
        if rng.random() < 0.7:
            S = np.array(sorted(order[:m]))
        else:
            S = np.array(sorted(rng.choice(order[:4 * m], min(m, len(order)), replace=False)))
        y, van, status = track(x, r, P, S, deadline)
        if van:
            y[van] = 0.0
            P2 = np.array([c for c in P if c not in set(van)])
            mask = np.zeros(len(x), bool)
            mask[P2] = True
            y, f = lm(y, r, mask, iters=60)
            if f < 1e-22:
                x, P = y, P2
                blocked = set()
                if len(P) < best:
                    best = len(P)
                    rec.event(kind='descent', label=label, support=int(len(P)))
                if len(P) <= land_at:
                    hill, info = land(x, r, mask)
                    if hill is not None:
                        rec.landed(hill, info, label + ' support %d' % len(P))
                    else:
                        rec.event(kind='land_fail', label=label, info=info)
                continue
        blocked.update(int(c) for c in S)
    return best


def shear_gauge(rng, scale, n_slots=3):
    G = []
    slots = set(rng.choice(3, n_slots, replace=False).tolist())
    for sl in range(3):
        M = np.eye(3)
        for _ in range(1 if sl in slots else 0):
            a, b = rng.choice(3, 2, replace=False)
            E = np.eye(3)
            E[a, b] = scale * rng.choice([-1, 1]) * (0.5 + rng.random())
            M = M @ E
        G.append(M)
    return G


def main(mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder('T26', mode)
    deadline = time.time() + wall
    if mode == 'control':
        bases = [(n,) + load_start(n) for n in C139]
    else:
        bases = [(n,) + load_start(n) for n in START_NAMES]
        sup = hks_supports()
        bases += [('hks%d' % k,) + load_hks(int(k)) for k in np.flatnonzero(sup <= 150)]
    results = []
    it = 0
    while time.time() < deadline - 10:
        name, x0, r = bases[it % len(bases)] if mode == 'control' or it < len(bases) else \
            bases[int(rng.integers(len(bases)))]
        raise_it = mode == 'control' or it >= len(bases) // 2 and rng.random() < 0.6
        it += 1
        if raise_it:
            X, Y, Z = shear_gauge(rng, 0.5, n_slots=1 if mode == 'control' else int(rng.integers(1, 4)))
            x = apply_gauge(x0, r, X, Y, Z)
            label = '%s shear-raised' % name
        else:
            x = x0.copy()
            label = name
        s0 = support(x, 1e-12)
        sub_deadline = min(deadline, time.time() + (90 if mode == 'control' else 60))
        best = descend(x, r, rec, label, sub_deadline, rng)
        results.append((label, s0, best))
        rec.event(kind='attempt', label=label, support_in=s0, support_reached=best)
    passed = mode == 'control' and any(l['valid'] and l['support'] <= 139 for l in rec.landings)
    return rec.finish(control_passed=passed, attempts=len(results),
                      min_reached=min((b for _, _, b in results), default=None), results=results[-200:])


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 26
    main(mode, wall, seed)
