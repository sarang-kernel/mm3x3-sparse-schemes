"""T29 -- log-barrier interior-point method on a reweighted l1 objective.

Principle: write x = p - q with p, q > 0 and minimise
    Phi_mu(p, q) = 0.5||R(p - q)||^2 + lam sum_i w_i (p_i + q_i) - mu sum_i (log p_i + log q_i)
by damped Newton steps (Gauss-Newton Hessian J^T J + delta I for the Brent part with Levenberg damping delta,
exact barrier Hessian), reduced to one n x n symmetric positive definite system (E^-1 + J^T J + delta I) dx = rhs with
E = diag(p^2/mu + q^2/mu); fraction-to-boundary rule 0.99 and an Armijo test keep the iterate interior; lam = 0.01,
interior offset 0.01, mu decreases 1e-3 -> 1e-9 by factor 0.3.  Outer reweighting
w_i = 1/(|x_i| + 0.05) (normalised to mean 1), two rounds, concentrates the l1 weight on small coefficients.  Final
x goes to the common LM polish on its K largest coefficients and exact landing (s2lib.run_generic).
Usage: python T29_barrier_ipm.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def phi(p, q, r, lam, w, mu):
    if np.any(p <= 0) or np.any(q <= 0):
        return np.inf
    return 0.5 * res2(p - q, r) + lam * float(w @ (p + q)) - mu * float(np.log(p).sum() + np.log(q).sum())


def newton_round(p, q, r, lam, w, deadline, mu0=1e-3, mu_min=1e-9, shrink=0.3, its=25):
    """barrier path mu0 -> mu_min; each Newton step uses the Gauss-Newton block J^T J + delta I (Levenberg damping
    delta adapted on success/failure, added after the first control-free development test showed that undamped steps
    let the quartic residual grow), fraction-to-boundary 0.99, Armijo backtracking on Phi_mu."""
    mu = mu0
    delta = 1e-2
    while mu >= mu_min:
        for _ in range(its):
            if time.time() > deadline:
                return p, q
            x = p - q
            J = jac(x, r)
            R = resid(x, r)
            JR = J.T @ R
            gp = JR + lam * w - mu / p
            gq = -JR + lam * w - mu / q
            Dp, Dq = mu / p ** 2, mu / q ** 2
            E = 1.0 / Dp + 1.0 / Dq
            A = J.T @ J + delta * np.eye(len(x))
            rhs = (-gp / Dp + gq / Dq) / E
            dx = np.linalg.solve(A + np.diag(1.0 / E), rhs)
            dp = -(gp + A @ dx) / Dp
            dq = -(gq - A @ dx) / Dq
            a = 1.0
            neg = dp < 0
            if neg.any():
                a = min(a, 0.99 * float(np.min(-p[neg] / dp[neg])))
            neg = dq < 0
            if neg.any():
                a = min(a, 0.99 * float(np.min(-q[neg] / dq[neg])))
            f0 = phi(p, q, r, lam, w, mu)
            slope = float(gp @ dp + gq @ dq)
            f1 = phi(p + a * dp, q + a * dq, r, lam, w, mu)
            if f1 <= f0 + 1e-4 * a * slope:
                p, q = p + a * dp, q + a * dq
                delta = max(delta * 0.3, 1e-10)
                if a * (np.linalg.norm(dp) + np.linalg.norm(dq)) < 1e-9:
                    break
            else:
                delta *= 5.0
                if delta > 1e8:
                    break
        mu *= shrink
    return p, q


def solve(x, r, K, rng, deadline, lam=0.01, rounds=2):
    x = balance(np.array(x, float), r)
    p = np.maximum(x, 0) + 0.01
    q = np.maximum(-x, 0) + 0.01
    w = np.ones_like(x)
    for k in range(rounds):
        if time.time() > deadline:
            break
        p, q = newton_round(p, q, r, lam, w, deadline)
        x = p - q
        w = 1.0 / (np.abs(x) + 0.05)
        w /= w.mean()
    return p - q


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 29
    run_generic('T29', mode, solve, wall, seed=seed)
