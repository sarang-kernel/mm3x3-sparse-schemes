"""T28 -- difference-of-convex programming (DCA) for the l0 constraint through the top-k norm.

Principle: ||x||_0 <= K  iff  ||x||_1 - |||x|||_K = 0, where |||x|||_K is the sum of the K largest moduli (a convex
norm).  T28 minimises 0.5||R(x)||^2 + lam (||x||_1 - |||x|||_K) by DCA: at each outer step the concave part
-lam |||x|||_K is replaced by its linearisation -lam <g_k, x> with g_k = sign(x_k) on the K largest coordinates, and
the resulting problem 0.5||R||^2 - lam <g_k, x> + lam ||x||_1 is solved by proximal gradient with backtracking
(soft thresholding gives exact zeros outside the kept set).  lam grows geometrically between outer steps until the
DC gap ||x||_1 - |||x|||_K vanishes.  Final x goes to the common LM polish and exact landing (s2lib.run_generic).
Usage: python T28_dca_topk.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def topk_sub(x, K):
    g = np.zeros_like(x)
    idx = np.argsort(-np.abs(x))[:K]
    g[idx] = np.sign(x[idx])
    return g


def dc_gap(x, K):
    a = np.sort(np.abs(x))[::-1]
    return float(a[K:].sum())


def solve(x, r, K, rng, deadline, outer=40, inner=150, lam0=0.005, grow=1.4, lam_max=2.0):
    x = balance(np.array(x, float), r)
    lam = lam0
    step = 0.05
    for k in range(outer):
        if time.time() > deadline:
            break
        g_k = topk_sub(x, K)
        for it in range(inner):
            gf, R = grad(x, r)
            gs = gf - lam * g_k
            f0 = 0.5 * float(R @ R) - lam * float(g_k @ x)
            while True:
                v = x - step * gs
                xn = np.sign(v) * np.maximum(np.abs(v) - step * lam, 0.0)
                d = xn - x
                fn = 0.5 * res2(xn, r) - lam * float(g_k @ xn)
                if fn <= f0 + gs @ d + 0.5 / step * (d @ d) or step < 1e-9:
                    break
                step *= 0.5
            x = xn
            step *= 1.1
            if np.linalg.norm(d) < 1e-10:
                break
        x = balance(x, r)
        if dc_gap(x, K) < 1e-12 and res2(x, r) < 1e-12:
            break
        lam = min(lam * grow, lam_max)
    return x


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 28
    run_generic('T28', mode, solve, wall, seed=seed)
