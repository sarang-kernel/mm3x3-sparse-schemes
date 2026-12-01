"""T23 -- group-lasso FISTA on whole products (rank-22 attempt).

Principle: minimise 0.5||R(x)||^2 + lam_g sum_t ||(u_t, v_t, w_t)||_2 + lam_1 ||x||_1 by accelerated proximal gradient
(FISTA with backtracking and adaptive restart).  The group prox shrinks a whole product and sets it exactly to zero
when its block norm falls below the threshold, so continuation on lam_g removes products one at a time; a small l1 term
keeps the survivors sparse enough to land.  Products are re-balanced before every prox (tensor unchanged, penalty
non-increasing).  After a product is removed, the remaining r-1 products are refitted without penalty by LM.
control: a valid 24-product state (one product of a 139 class split along w, u(x)v(x)w = u(x)v(x)w1 + u(x)v(x)(w-w1),
then N(0,0.05^2) on all coordinates); pass = the method removes one product and lands an exactly verified rank-23
scheme.  scored: allowed 23-product starts (perturbed) and random states; one product removed; rank-22 refit;
best residual recorded; exact landing if the refit residual vanishes.
Usage: python T23_grouplasso_fista.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def prox(x, r, a_g, a_1, alive):
    y = np.sign(x) * np.maximum(np.abs(x) - a_1, 0.0)
    U, V, W = [m.copy() for m in split(y, r)]
    B = np.hstack([U, V, W])
    n = np.linalg.norm(B, axis=1)
    s = np.where(n > a_g, 1.0 - a_g / np.maximum(n, 1e-300), 0.0)
    s[~alive] = 0.0
    B *= s[:, None]
    return join(B[:, :9], B[:, 9:18], B[:, 18:]), n


def fista_remove(x, r, rng, deadline, lam1=1e-3, lam_g0=1e-3, grow=1.03, iters=6000):
    """continuation on lam_g until exactly one product block is zero; returns (x, index of removed product)."""
    x = balance(np.array(x, float), r)
    alive = np.ones(r, bool)
    lam_g, step = lam_g0, 0.05
    z, xprev, tk = x.copy(), x.copy(), 1.0
    for it in range(iters):
        if time.time() > deadline:
            return x, None
        z = balance(z, r)
        g, R = grad(z, r)
        f0 = 0.5 * float(R @ R)
        while True:
            xn, n = prox(z - step * g, r, step * lam_g, step * lam1, alive)
            d = xn - z
            fn = 0.5 * res2(xn, r)
            if fn <= f0 + g @ d + 0.5 / step * (d @ d) or step < 1e-8:
                break
            step *= 0.5
        U, V, W = split(xn, r)
        dead = [t for t in range(r) if alive[t] and not (U[t].any() and V[t].any() and W[t].any())]
        if dead:
            return xn, dead[0]
        tk1 = 0.5 * (1 + np.sqrt(1 + 4 * tk * tk))
        if fn > f0 + 1e-12:  # adaptive restart
            tk1, z = 1.0, xn.copy()
        else:
            z = xn + (tk - 1) / tk1 * (xn - xprev)
        xprev, tk = xn, tk1
        step *= 1.2
        lam_g *= grow if it % 5 == 0 else 1.0
    return x, None


def drop(x, r, t):
    U, V, W = split(x, r)
    keep = [s for s in range(r) if s != t]
    return join(U[keep], V[keep], W[keep]), r - 1


def split_product(x, r, rng, t):
    U, V, W = split(x, r)
    w1 = rng.normal(0, 0.5, 9)
    U2 = np.vstack([U, U[t]])
    V2 = np.vstack([V, V[t]])
    W2 = np.vstack([W, W[t] - w1])
    W2[t] = w1
    return join(U2, V2, W2), r + 1


def main(mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder('T23', mode)
    deadline = time.time() + wall
    best = dict(res2=None, label=None)
    attempts = 0
    while time.time() < deadline - 10:
        attempts += 1
        if mode == 'control':
            name = C139[(attempts - 1) % 4]
            x0, r0 = load_start(name)
            t = int(rng.integers(r0))
            x, r = split_product(x0, r0, rng, t)
            assert res2(x, r) < 1e-20
            x = x + rng.normal(0, 0.05, x.shape)
            label = '%s split product %d +N(0.05)' % (name, t)
        else:
            label, x, r = next(POOL)
        xr, t = fista_remove(x, r, rng, deadline)
        if t is None:
            rec.event(kind='attempt', label=label, removed=None)
            continue
        x2, r2 = drop(xr, r, t)
        x2, f = lm(x2, r2, None, iters=200)
        b = best['res2']
        if b is None or f < b:
            best = dict(res2=f, label=label, maxnorm=float(np.abs(x2).max()))
        rec.event(kind='attempt', label=label, removed=int(t), rank=r2, res2=float('%.3e' % f),
                  maxabs=float('%.3g' % np.abs(x2).max()))
        if f < 1e-14:
            for K in ([139, 150, 170] if r2 == 23 else [137, 150, 200, 27 * r2]):
                y, m, fk = polish_on_support(x2, r2, K)
                if fk < 1e-14:
                    hill, info = land(y, r2, m)
                    if hill is not None:
                        rec.landed(hill, info, label + ' K=%d' % K)
                        break
                    rec.event(kind='land_fail', label=label, K=K, info=info)
    passed = mode == 'control' and any(l['valid'] and l['rank'] == 23 for l in rec.landings)
    return rec.finish(control_passed=passed, attempts=attempts, best_rank22_res2=best if mode == 'scored' else None,
                      best=best)


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 23
    POOL = start_pool(np.random.default_rng(seed + 1), sigmas=(0.05, 0.1, 0.2))
    main(mode, wall, seed)
