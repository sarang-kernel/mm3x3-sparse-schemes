"""T27 -- augmented Lagrangian on a complementarity (MPCC) formulation of the support budget.

Principle: support(x) <= K holds iff there is s in {0,1}^n with s_i x_i = 0 and sum_i s_i >= n - K.  T27 relaxes s to
[0,1] and solves  min 0.5||R(x)||^2  s.t.  s_i x_i = 0 (complementarity), (n - K) - sum s <= 0,  0 <= s <= 1  by an
augmented Lagrangian method: inner problems in (x, s) by L-BFGS-B (bounds on s), outer first-order multiplier updates
nu += rho c, eta = max(0, eta + rho h) and penalty increase rho *= 2 when the complementarity violation does not halve.
Indicators start at s = 0 (budget violated, so the budget multiplier raises s first on the smallest coefficients) with
rho0 = 0.1; a start at s = 0.5, rho0 = 1 shrank whole products in development (see fragment amendment).
The final x goes to the common LM polish on its K largest coefficients and exact landing (s2lib.run_generic).
Usage: python T27_mpcc_auglag.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def solve(x, r, K, rng, deadline, outer=25, rho0=0.1, inner=200, s0=0.0):
    x = balance(np.array(x, float), r)
    n = len(x)
    s = np.full(n, s0)
    nu = np.zeros(n)
    eta = 0.0
    rho = rho0
    viol_prev = np.inf

    def fg(z):
        xx, ss = z[:n], z[n:]
        g, R = grad(xx, r)
        c = ss * xx
        h = (n - K) - ss.sum()
        mult = nu + rho * c
        hp = max(0.0, eta + rho * h)
        val = 0.5 * float(R @ R) + float(nu @ c) + 0.5 * rho * float(c @ c) + (hp * hp - eta * eta) / (2 * rho)
        gx = g + mult * ss
        gs = mult * xx - hp
        return val, np.concatenate([gx, gs])

    bounds = [(None, None)] * n + [(0.0, 1.0)] * n
    z = np.concatenate([x, s])
    for k in range(outer):
        if time.time() > deadline:
            break
        res = minimize(fg, z, jac=True, method='L-BFGS-B', bounds=bounds, options=dict(maxiter=inner))
        z = res.x
        xx, ss = z[:n], z[n:]
        c = ss * xx
        h = (n - K) - ss.sum()
        nu += rho * c
        eta = max(0.0, eta + rho * h)
        viol = max(float(np.abs(c).max()), max(h, 0.0))
        if viol > 0.5 * viol_prev:
            rho = min(rho * 2.0, 1e5)
        viol_prev = viol
        if viol < 1e-9 and res2(xx, r) < 1e-12:
            break
    return z[:n]


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 27
    run_generic('T27', mode, solve, wall, seed=seed)
