"""Solve the Brent equations with coefficients restricted to a support pattern, from random real starts (LM)."""
import json, sys, time, numpy as np, itertools
from scipy.optimize import least_squares
T = np.zeros((9, 9, 9))
for i, j, k in itertools.product(range(9), repeat=3):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    T[i, j, k] = float(ak == bi and cr == ai and cc == bj)
Tf = T.ravel()
def make(mask, n=23):
    idx = np.where(mask)[0]
    def full(z): x = np.zeros(27 * n); x[idx] = z; return x.reshape(n, 3, 9)
    def F(z):
        X = full(z); return np.einsum('ti,tj,tk->ijk', X[:, 0], X[:, 1], X[:, 2]).ravel() - Tf
    def J(z):
        X = full(z); U, V, W = X[:, 0], X[:, 1], X[:, 2]; Jf = np.zeros((729, n, 3, 9))
        Jf[:, :, 0, :] = np.einsum('tj,tk,ai->ijkta', V, W, np.eye(9)).reshape(729, n, 9) if False else np.einsum('tj,tk->jkt', V, W)[None].repeat(9, 0).reshape(9, 9, 9, n).transpose(0, 1, 2, 3).reshape(9, 81, n).transpose(0, 1, 2).reshape(729, n)[:, :, None] * 0 + 0
        # explicit (clear) construction
        Jf = np.zeros((9, 9, 9, n, 3, 9))
        for a in range(9):
            Jf[a, :, :, :, 0, a] = np.einsum('tj,tk->jkt', V, W)
            Jf[:, a, :, :, 1, a] = np.einsum('ti,tk->ikt', U, W)
            Jf[:, :, a, :, 2, a] = np.einsum('ti,tj->ijt', U, V)
        return Jf.reshape(729, 27 * n)[:, idx]
    return idx, F, J, full
def attempt(mask, rng, scale=0.7):
    idx, F, J, full = make(mask)
    z0 = rng.normal(0, scale, len(idx))
    r = least_squares(F, z0, jac=J, method='lm', xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=3000)
    return np.linalg.norm(r.fun), np.max(np.abs(r.x)), r.x
if __name__ == "__main__":
    d = json.load(open(sys.argv[1])); n = 23; ntries = int(sys.argv[2])
    x0 = np.concatenate([np.concatenate([d["u"][t], d["v"][t], d["w"][t]]) for t in range(n)])
    mask = x0 != 0; rng = np.random.default_rng(0); t0 = time.time(); ok = 0
    for s in range(ntries):
        res, mx, _ = attempt(mask, rng)
        good = res < 1e-9 and mx < 1e3; ok += good
        print(f"try {s}: residual {res:.2e} max|x| {mx:.2e} {'SOLVED' if good else ''}", flush=True)
    print(f"full pattern: {ok}/{ntries} random starts converged to exact schemes, {time.time()-t0:.0f}s")
