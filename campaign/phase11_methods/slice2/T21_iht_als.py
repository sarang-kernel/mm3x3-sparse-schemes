"""T21 -- iterative hard thresholding ALS (IHT-ALS) with a global support budget K.

Principle: alternate a proximal ridge ALS sweep (closed-form least squares for U, then V, then W) with a projection onto
the l0 ball {||x||_0 <= K_t} (keep the K_t largest-modulus coordinates after balancing every product), where K_t shrinks
geometrically from the dense state to K; then a few ALS sweeps restricted to the kept pattern.  The final common stage
(s2lib.run_generic) polishes on the K-support by LM and lands exactly (rational recognition + P11/verify.py).
Usage: python T21_iht_als.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403

T1 = T.reshape(9, 81)
T2 = T.transpose(1, 0, 2).reshape(9, 81)
T3 = T.transpose(2, 0, 1).reshape(9, 81)


def kr(A, B):
    return np.einsum('ta,tb->tab', A, B).reshape(A.shape[0], 81)


def als_sweep(x, r, lam, mask=None):
    U, V, W = [a.copy() for a in split(x, r)]
    mk = split(mask.astype(float), r) if mask is not None else None
    for f in range(3):
        if f == 0:
            M, Tm, old = kr(V, W), T1, U
        elif f == 1:
            M, Tm, old = kr(U, W), T2, V
        else:
            M, Tm, old = kr(U, V), T3, W
        if mk is None:
            new = np.linalg.solve(M @ M.T + lam * np.eye(r), M @ Tm.T + lam * old)
        else:
            new = np.zeros_like(old)
            for i in range(9):
                S = np.flatnonzero(mk[f][:, i] > 0)
                if len(S):
                    Ms = M[S]
                    new[S, i] = np.linalg.solve(Ms @ Ms.T + lam * np.eye(len(S)), Ms @ Tm[i] + lam * old[S, i])
        old[:] = new
    return join(U, V, W)


def solve(x, r, K, rng, deadline, iters=600, decay=0.99, inner=3):
    x = balance(np.array(x, float), r)
    Kt = max(K, support(x))
    lam = 1e-2
    for it in range(iters):
        if time.time() > deadline:
            break
        x = balance(als_sweep(x, r, lam), r)
        Kt = max(K, int(Kt * decay))
        m = topk_mask(x, Kt)
        x = np.where(m, x, 0.0)
        for _ in range(inner):
            x = als_sweep(x, r, lam, m)
        lam = max(lam * 0.98, 1e-6)
        if Kt == K and it % 20 == 0 and res2(x, r) < 1e-10:
            break
    return x


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 21
    run_generic('T21', mode, solve, wall, seed=seed)
