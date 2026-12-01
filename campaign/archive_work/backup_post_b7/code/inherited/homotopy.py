"""Continuation: drive one nonzero coefficient to 0 along the solution variety, keeping all zeros fixed."""
import json, sys, numpy as np, itertools
T = np.zeros((9, 9, 9))
for i, j, k in itertools.product(range(9), repeat=3):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    T[i, j, k] = 1.0 if (ak == bi and cr == ai and cc == bj) else 0.0
def unpack(x, n): X = x.reshape(n, 3, 9); return X[:, 0], X[:, 1], X[:, 2]
def resid(x, n):
    U, V, W = unpack(x, n); return (np.einsum('ti,tj,tk->ijk', U, V, W) - T).ravel()
def jac(x, n):
    U, V, W = unpack(x, n); J = np.zeros((729, 27 * n))
    for t in range(n):
        J[:, 27*t:27*t+9]     = np.einsum('i,j,k->ijk', np.eye(9)[0]*0+1, V[t], W[t]).reshape(9,81).T.repeat(1,axis=0) if False else np.einsum('ai,j,k->ijka', np.eye(9), V[t], W[t]).reshape(729, 9)
        J[:, 27*t+9:27*t+18]  = np.einsum('i,aj,k->ijka', U[t], np.eye(9), W[t]).reshape(729, 9)
        J[:, 27*t+18:27*t+27] = np.einsum('i,j,ak->ijka', U[t], V[t], np.eye(9)).reshape(729, 9)
    return J
def newton(x, n, free, iters=60, tol=1e-12):
    for _ in range(iters):
        r = resid(x, n); nr = np.linalg.norm(r)
        if nr < tol: return x, nr
        J = jac(x, n)[:, free]
        d = np.linalg.lstsq(J, -r, rcond=None)[0]
        x = x.copy(); x[free] += d
    return x, np.linalg.norm(resid(x, n))
def drive_to_zero(x0, n, c, steps=40):
    nz = np.where(np.abs(x0) > 1e-12)[0]; free = np.array([i for i in nz if i != c])
    x = x0.copy(); v0 = x0[c]
    for s in np.linspace(1, 0, steps + 1)[1:]:
        x[c] = s * v0
        x, nr = newton(x, n, free)
        if nr > 1e-9: return None, s
        if np.max(np.abs(x)) > 1e3: return None, s     # blew up
    return x, 0.0
if __name__ == "__main__":
    d = json.load(open(sys.argv[1])); n = len(d["u"])
    x0 = np.array([d[k][t] for t in range(n) for k in "uvw"], float).ravel()
    x0 = np.concatenate([np.concatenate([d["u"][t], d["v"][t], d["w"][t]]) for t in range(n)]).astype(float)
    assert np.linalg.norm(resid(x0, n)) < 1e-12
    nz = np.where(np.abs(x0) > 1e-12)[0]; hits = []
    for c in nz:
        x, s = drive_to_zero(x0, n, c)
        if x is not None:
            sup = int(np.sum(np.abs(x) > 1e-7)); hits.append((sup, c, x))
            print(f"coef {c}: reached 0, support now {sup}, max|coef|={np.max(np.abs(x)):.3g}", flush=True)
    print(f"{len(hits)} of {len(nz)} coefficients can be driven to zero")
    if hits:
        best = min(hits, key=lambda h: h[0]); np.save(sys.argv[2], best[2]); print("best support", best[0])
