"""T24 -- CMA-ES over GL3(R)^3 gauge parameters maximising the number of near-zero coefficients, then exact recognition.

Principle: every invertible (X, Y, Z) maps a valid scheme to a valid scheme by U_t -> X U_t Y^-1, V_t -> Y V_t Z^-1,
W_t -> Z W_t X^-1 (3x3 matrices U_t[x][y] = u_t[3x+y], V_t[y][z] = v_t[3y+z], W_t[z][x] = w_t[3z+x]).  A covariance
matrix adaptation evolution strategy (own implementation, 27 real parameters X = I + A, Y = I + B, Z = I + C) minimises
the smooth support surrogate sum_c (1 - exp(-(c / (eps * max|factor|))^2)) with a conditioning penalty (cond <= 1e3)
and a cancellation penalty 20 max(0, log(sum_t |u_t||v_t||w_t| / same at start)), annealing eps 0.3 -> 0.001.  The
smallest coefficients (relative threshold 1e-3 .. 1e-6, the first that keeps the residual below 1e-4) are set to zero
and the gauge image is landed exactly on that pattern (LM, rational recognition, P11/verify.py).
control: Smirnov's and the other three 139 classes under a random integer gauge (two elementary +-1 shears per slot,
support raised); pass = CMA-ES from the identity finds an exactly verified scheme of support <= 139.
scored: P11/starts rank-23 schemes and the hks_all.npy schemes of lowest support, from the identity and random gauges.
Usage: python T24_cmaes_gauge.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def mats(x, r):
    U, V, W = split(x, r)
    return U.reshape(r, 3, 3), V.reshape(r, 3, 3), W.reshape(r, 3, 3)


def apply_gauge(x, r, X, Y, Z):
    U, V, W = mats(x, r)
    Yi, Zi, Xi = np.linalg.inv(Y), np.linalg.inv(Z), np.linalg.inv(X)
    U2 = np.einsum('ab,tbc,cd->tad', X, U, Yi)
    V2 = np.einsum('ab,tbc,cd->tad', Y, V, Zi)
    W2 = np.einsum('ab,tbc,cd->tad', Z, W, Xi)
    return join(U2.reshape(r, 9), V2.reshape(r, 9), W2.reshape(r, 9))


def unpack(th):
    return (np.eye(3) + th[:9].reshape(3, 3), np.eye(3) + th[9:18].reshape(3, 3), np.eye(3) + th[18:].reshape(3, 3))


def rel_coeffs(x, r):
    F_ = x.reshape(3 * r, 9)
    s = np.abs(F_).max(axis=1, keepdims=True)
    return (F_ / np.maximum(s, 1e-300)).ravel()


def prod_norm(x, r):
    U, V, W = split(x, r)
    return float(np.sum(np.linalg.norm(U, axis=1) * np.linalg.norm(V, axis=1) * np.linalg.norm(W, axis=1)))


def objective(th, x, r, eps, s0=None):
    X, Y, Z = unpack(th)
    for M in (X, Y, Z):
        c = np.linalg.cond(M)
        if not np.isfinite(c) or c > 1e3:
            return 1e6
    y = apply_gauge(x, r, X, Y, Z)
    c = rel_coeffs(y, r)
    val = float(np.sum(1.0 - np.exp(-(c / eps) ** 2)))
    if s0 is not None:  # cancellation penalty: products must not blow up and cancel (added after control try 1)
        val += 20.0 * max(0.0, np.log(prod_norm(y, r) / s0))
    return val


def cmaes(f, x0, sigma0, maxevals, rng):
    n = len(x0)
    lam = 4 + int(3 * np.log(n)) + 4
    mu = lam // 2
    w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
    w /= w.sum()
    mueff = 1.0 / np.sum(w ** 2)
    cc = (4 + mueff / n) / (n + 4 + 2 * mueff / n)
    cs = (mueff + 2) / (n + mueff + 5)
    c1 = 2 / ((n + 1.3) ** 2 + mueff)
    cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff))
    damps = 1 + 2 * max(0, np.sqrt((mueff - 1) / (n + 1)) - 1) + cs
    chiN = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
    m, sigma = np.array(x0, float), sigma0
    pc, ps, C = np.zeros(n), np.zeros(n), np.eye(n)
    B, D = np.eye(n), np.ones(n)
    ev, eig_ev = 0, 0
    best = (f(m), m.copy())
    while ev < maxevals and sigma > 1e-9:
        Z_ = rng.standard_normal((lam, n))
        Y_ = (Z_ * D) @ B.T
        Xs = m + sigma * Y_
        fit = np.array([f(xx) for xx in Xs])
        ev += lam
        idx = np.argsort(fit)
        if fit[idx[0]] < best[0]:
            best = (float(fit[idx[0]]), Xs[idx[0]].copy())
        old = m
        m = w @ Xs[idx[:mu]]
        y = (m - old) / sigma
        ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * (B @ ((B.T @ y) / D))
        hsig = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * ev / lam)) / chiN < 1.4 + 2 / (n + 1)
        pc = (1 - cc) * pc + hsig * np.sqrt(cc * (2 - cc) * mueff) * y
        art = (Xs[idx[:mu]] - old) / sigma
        C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hsig) * cc * (2 - cc) * C) + cmu * (art.T * w) @ art
        sigma *= np.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1))
        if ev - eig_ev > lam / (c1 + cmu) / n / 10:
            eig_ev = ev
            C = np.triu(C) + np.triu(C, 1).T
            d2, B = np.linalg.eigh(C)
            D = np.sqrt(np.maximum(d2, 1e-20))
            if D.max() / D.min() > 1e7:
                break
    return best


def sparsify(x, r, rng, th0, deadline, plan=((0.3, 3000, 0.5), (0.1, 2000, 0.1), (0.03, 2000, 0.03),
                                             (0.01, 2000, 0.01), (0.003, 1500, 0.003), (0.001, 1500, 0.001))):
    th = np.array(th0, float)
    s0 = prod_norm(x, r)
    for eps, ne, sg in plan:
        if time.time() > deadline:
            break
        _, th = cmaes(lambda t: objective(t, x, r, eps, s0), th, sg, ne, rng)
    X, Y, Z = unpack(th)
    y = apply_gauge(x, r, X, Y, Z)
    c = rel_coeffs(y, r)
    for tau in (1e-3, 1e-4, 1e-5, 1e-6):   # smallest pattern whose zeroing keeps the residual small
        mask = np.abs(c) > tau
        if res2(np.where(mask, y, 0.0), r) < 1e-4:
            return y, mask
    return y, np.abs(c) > 1e-9


def rand_int_gauge(rng):
    G = []
    for _ in range(3):
        M = np.eye(3)
        for _ in range(2):
            a, b = rng.choice(3, 2, replace=False)
            E = np.eye(3)
            E[a, b] = rng.choice([-1, 1])
            M = M @ E
        G.append(M)
    return G


def main(mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder('T24', mode)
    deadline = time.time() + wall
    if mode == 'control':
        jobs = []
        for rep in range(20):
            for n in C139:
                x0, r = load_start(n)
                X, Y, Z = rand_int_gauge(rng)
                xg = apply_gauge(x0, r, X, Y, Z)
                assert res2(xg, r) < 1e-20
                jobs.append(('%s gauge-raised to %d' % (n, support(xg, 1e-9)), xg, r, 'identity'))
    else:
        names = [n for n in START_NAMES]
        jobs = [(n, *load_start(n), 'identity') for n in names]
        sup = hks_supports()
        for k in np.argsort(sup, kind='stable')[:60]:
            x, r = load_hks(int(k))
            jobs.append(('hks%d(s%d)' % (k, sup[k]), x, r, 'identity'))
        base = list(jobs)
        for rep in range(50):
            for lab, x, r, _ in base:
                jobs.append((lab, x, r, 'random%d' % rep))
    best_sup = {}
    for lab, x, r, how in jobs:
        if time.time() > deadline - 20:
            break
        th0 = np.zeros(27) if how == 'identity' else rng.normal(0, 0.5, 27)
        y, mask = sparsify(x, r, rng, th0, deadline)
        s0 = support(x, 1e-9)
        s1 = int(mask.sum())
        rec.event(kind='attempt', label=lab, start=how, support_in=s0, support_numeric=s1)
        best_sup[lab] = min(best_sup.get(lab, 999), s1)
        if s1 <= (139 if mode == 'control' else 141) and s1 < s0 + (1 if mode == 'control' else 0) or \
                (mode == 'scored' and s1 <= 137):
            hill, info = land(y, r, mask)
            if hill is not None:
                rec.landed(hill, info, '%s %s' % (lab, how))
            else:
                rec.event(kind='land_fail', label=lab, info=info)
    passed = mode == 'control' and any(l['valid'] and l['support'] <= 139 for l in rec.landings)
    return rec.finish(control_passed=passed, best_numeric_support=best_sup)


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    main(mode, wall, seed)
