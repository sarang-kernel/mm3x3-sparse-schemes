"""T25 -- random-pattern Levenberg-Marquardt: Brent equations restricted to random 137-coefficient sub-patterns.

Principle: a support pattern P carries a scheme iff the Brent system with all coordinates outside P fixed to zero has a
solution; T25 samples random patterns of exactly 137 coordinates in the Hamming neighbourhood of allowed schemes'
patterns (drop s-137+k random positions of a support-s allowed scheme and add k random outside positions,
k in {0,1,2,3}), discards patterns that fail the coverage test (every one of the 27 target cells must be reachable by
some product), and runs LM on the restricted system from two initial values (the start scheme's own values plus noise,
and an N(0,1) random point).  A vanishing residual is landed exactly (P11/verify.py).
control: the full pattern of each 139 class plus 2 random extra positions (141 coordinates), random N(0,1) values;
pass = LM reaches residual 0 and an exactly verified scheme of support <= 141 is landed within 5 minutes.
Usage: python T25_random_pattern_lm.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403

CELLS = [(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)]


def covered(mask, r):
    mu, mv, mw = split(mask, r)
    for i, j, k in CELLS:
        if not np.any(mu[:, i] & mv[:, j] & mw[:, k]):
            return False
    return True


def random_pattern(base_mask, r, size, k, rng):
    inside = np.flatnonzero(base_mask)
    outside = np.flatnonzero(~base_mask)
    nd = len(inside) - size + k
    if nd < 0 or nd > len(inside):
        return None
    m = base_mask.copy()
    m[rng.choice(inside, nd, replace=False)] = False
    if k:
        m[rng.choice(outside, k, replace=False)] = True
    return m


def try_pattern(m, r, x_base, rng, deadline):
    best = (np.inf, None)
    for init in ('base', 'random'):
        if time.time() > deadline:
            break
        if init == 'base':
            x = np.where(m, x_base + rng.normal(0, 0.1, x_base.shape), 0.0)
            x[m & (x_base == 0)] = rng.normal(0, 0.5, int((m & (x_base == 0)).sum()))
        else:
            x = np.where(m, rng.normal(0, 1.0, x_base.shape), 0.0)
        x, f = lm(x, r, m, iters=80)
        if f < best[0]:
            best = (f, x)
        if f < 1e-14:
            break
    return best


def main(mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder('T25', mode)
    deadline = time.time() + wall
    bases = [(n,) + load_start(n) for n in (C139 if mode == 'control' else START_NAMES)]
    if mode == 'scored':
        sup = hks_supports()
        for kk in np.flatnonzero(sup <= 146):
            bases.append(('hks%d' % kk,) + load_hks(int(kk)))
    n_pat = n_rej = 0
    best = dict(res2=np.inf)
    while time.time() < deadline - 5:
        name, xb, r = bases[int(rng.integers(len(bases)))]
        bm = np.abs(xb) > 0
        if mode == 'control':
            m = bm.copy()
            m[rng.choice(np.flatnonzero(~bm), 2, replace=False)] = True
            k, size = 2, int(m.sum())
            f, x = try_pattern(m, r, np.zeros_like(xb), rng, deadline)  # values not given: random init only
        else:
            k = int(rng.integers(0, 4))
            size = 137
            m = random_pattern(bm, r, size, k, rng)
            if m is None or not covered(m, r):
                n_rej += 1
                continue
            f, x = try_pattern(m, r, xb, rng, deadline)
        n_pat += 1
        if f < best['res2']:
            best = dict(res2=float(f), base=name, k=k, size=size)
        if n_pat % 25 == 0:
            rec.event(kind='progress', patterns=n_pat, rejected=n_rej, best=best)
        if f < 1e-14:
            hill, info = land(x, r, m)
            if hill is not None:
                rec.landed(hill, info, '%s pattern k=%d size=%d' % (name, k, size))
            else:
                rec.event(kind='land_fail', base=name, info=info)
    passed = mode == 'control' and any(l['valid'] and l['support'] <= 141 for l in rec.landings)
    return rec.finish(control_passed=passed, patterns_tested=n_pat, patterns_rejected_coverage=n_rej, best=best)


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    main(mode, wall, seed)
