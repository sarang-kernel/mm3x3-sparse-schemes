"""T22 -- ADMM on the l1-penalised Brent least-squares problem.

Principle: split min 0.5||R(x)||^2 + lam ||z||_1 subject to x = z.  x-step: one proximal block sweep (for each factor
matrix the exact minimiser of 0.5||T_(f) - F^T M||^2 + rho/2 ||F - (z - y)_F||^2, closed form); z-step: soft
thresholding of x + y at lam/rho (exact zeros); y-step: scaled dual ascent y += x - z.  lam = 0.01 is held fixed
(a continuation that raised lam until ||z||_0 <= K over-shrank the scheme in the first control try); the converged
sparse iterate z goes to the common LM polish on its K largest coefficients and exact landing (s2lib.run_generic).
Usage: python T22_admm_l1.py control|scored WALL_SECONDS [SEED]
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


def prox_sweep(x, r, rho, center):
    U, V, W = [a.copy() for a in split(x, r)]
    C = split(center, r)
    for f in range(3):
        if f == 0:
            M, Tm, F_ = kr(V, W), T1, U
        elif f == 1:
            M, Tm, F_ = kr(U, W), T2, V
        else:
            M, Tm, F_ = kr(U, V), T3, W
        F_[:] = np.linalg.solve(M @ M.T + rho * np.eye(r), M @ Tm.T + rho * C[f])
    return join(U, V, W)


def soft(a, t):
    return np.sign(a) * np.maximum(np.abs(a) - t, 0.0)


def solve(x, r, K, rng, deadline, iters=1500, rho=1.0, lam=0.01):
    """ADMM at a fixed small penalty lam (continuation removed after the first control try, see fragment amendment);
    the converged z is a shrunken l1-sparse point whose K largest coefficients give the pattern for the common polish."""
    x = balance(np.array(x, float), r)
    z = x.copy()
    y = np.zeros_like(x)
    for it in range(iters):
        if time.time() > deadline:
            break
        x = prox_sweep(x, r, rho, z - y)
        z_old = z
        z = soft(x + y, lam / rho)
        y += x - z
        if it > 50 and np.linalg.norm(z - z_old) < 1e-9 and np.linalg.norm(x - z) < 1e-7:
            break
    return z


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 22
    run_generic('T22', mode, solve, wall, seed=seed)
