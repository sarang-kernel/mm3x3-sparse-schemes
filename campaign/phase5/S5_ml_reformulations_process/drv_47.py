"""#47 Matrix-pencil / simultaneous-diagonalisation view: the 9 slices T_k (9x9) of the 3x3 matmul tensor.
Jennrich is exact only for rank <= 9 (and the slices span rank-23 structure), so it is used heuristically: generalised eigenvectors of
random pencils (M1, M2) = (sum a_k T_k, sum b_k T_k) seed 9 of the 23 rank-one terms; the rest are random; ALS (least squares) drives the
residual to ~0; converged decompositions are gauge-normalised, sparsified by an L1 proximal pass, rounded to dyadics (den <= 8), and verified
exactly with verify_s5.  Also run: plain ALS from random init as control.  Budget: 20 min wall (declared).  Start: nothing (random)."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction
import s5lib, verify_s5
OUT = os.path.join(s5lib.BASE, "runs_47"); os.makedirs(OUT, exist_ok=True)
WALL = 20 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
R = 23
T = np.zeros((9, 9, 9))
for i in range(9):
    for j in range(9):
        for k in range(9):
            T[i, j, k] = float((i % 3) == (j // 3) and (j % 3) == (k // 3) and (k % 3) == (i // 3))
rng = np.random.default_rng(47)
def jennrich_init():
    a = rng.standard_normal(9); b = rng.standard_normal(9)
    M1 = np.einsum("ijk,k->ij", T, a); M2 = np.einsum("ijk,k->ij", T, b)
    # generalised eigenvectors of M1 x = lam M2 x  (M2 invertible generically?) -> use pinv
    A = np.linalg.pinv(M2) @ M1
    w, vec = np.linalg.eig(A)
    U = np.real(vec.T)                     # 9 candidate u-directions
    Bm = np.linalg.pinv(M2.T) @ M1.T
    w2, vec2 = np.linalg.eig(Bm); V = np.real(vec2.T)
    Uf = np.vstack([U, rng.standard_normal((R - 9, 9))]); Vf = np.vstack([V, rng.standard_normal((R - 9, 9))])
    Wf = rng.standard_normal((R, 9))
    return Uf, Vf, Wf
def als(U, V, W, iters=400, l1=0.0, tol=1e-10):
    Tm = [T.reshape(9, 81), np.transpose(T, (1, 0, 2)).reshape(9, 81), np.transpose(T, (2, 0, 1)).reshape(9, 81)]
    def khatri(A, B):
        return np.einsum("ri,rj->rij", A, B).reshape(R, 81)
    for it in range(iters):
        for mode in range(3):
            if mode == 0: K = khatri(V, W)
            elif mode == 1: K = khatri(U, W)
            else: K = khatri(U, V)
            G = K @ K.T + 1e-9 * np.eye(R)
            F = np.linalg.solve(G, K @ Tm[mode].T).T   # 9 x R
            if l1 > 0: F = np.sign(F) * np.maximum(np.abs(F) - l1, 0)
            if mode == 0: U = F.T
            elif mode == 1: V = F.T
            else: W = F.T
        if it % 20 == 0:
            res = np.linalg.norm(np.einsum("ri,rj,rk->ijk", U, V, W) - T)
            if res < tol: break
    res = np.linalg.norm(np.einsum("ri,rj,rk->ijk", U, V, W) - T)
    return U, V, W, res
def gauge(U, V, W):
    U = U.copy(); V = V.copy(); W = W.copy()
    for r in range(R):
        for F in (U, V):
            m = F[r][np.argmax(np.abs(F[r]))]
            if abs(m) > 1e-12:
                F[r] /= m
        W[r] = W[r] * 1.0
    # recompute W exactly from (U,V) by least squares for the given U,V
    K = np.einsum("ri,rj->rij", U, V).reshape(R, 81)
    # Corrected 2 November 2026: lstsq already returns W with one row per product (23 x 9); a trailing .T made it
    # 9 x 23, so try_round would have failed.  In the logged run no attempt converged (0 of 1,079), so this branch
    # was never reached and no recorded result changes.
    Wn = np.linalg.lstsq(K.T, np.transpose(T, (2, 0, 1)).reshape(9, 81).T, rcond=None)[0]
    return U, V, Wn
def try_round(U, V, W):
    rows = []
    for r in range(R):
        row = []
        for x in list(U[r]) + list(V[r]) + list(W[r]):
            best = None
            for den in (1, 2, 4, 8):
                num = round(x * den)
                if abs(num / den - x) < 2e-3 and abs(num) <= 64:
                    best = Fraction(int(num), den); break
            if best is None: return None
            row.append(best)
        rows.append(row)
    return rows
stats = {"attempts": 0, "converged": 0, "rounded_candidates": 0, "exact": 0, "best_res": 9.0, "supports_float": []}
hits = []
mode_i = 0
while time.time() < t0 + WALL - 20:
    jen = (mode_i % 2 == 0); mode_i += 1
    if jen: U, V, W = jennrich_init()
    else: U, V, W = (rng.standard_normal((R, 9)) for _ in range(3))
    U, V, W, res = als(U, V, W, iters=1500)
    stats["attempts"] += 1; stats["best_res"] = min(stats["best_res"], float(res))
    if res < 1e-6:
        stats["converged"] += 1
        # sparsify gently then re-polish
        U2, V2, W2, res2 = als(U, V, W, iters=100, l1=2e-3)
        U2, V2, W2, res2 = als(U2, V2, W2, iters=100)
        Ug, Vg, Wg = gauge(U2, V2, W2)
        sf = int((np.abs(Ug) > 1e-6).sum() + (np.abs(Vg) > 1e-6).sum() + (np.abs(Wg) > 1e-6).sum())
        stats["supports_float"].append(sf)
        rows = try_round(Ug, Vg, Wg)
        if rows is not None:
            stats["rounded_candidates"] += 1
            fn = os.path.join(OUT, "cand_%d.txt" % stats["attempts"])
            with open(fn, "w") as fh:
                fh.write("23\n")
                for row in rows: fh.write(" ".join(str(x) for x in row) + "\n")
            v = verify_s5.verify(fn)
            if v["valid"]:
                stats["exact"] += 1; hits.append((fn, v["support"])); say("EXACT", fn, v["support"])
    if stats["attempts"] % 5 == 0: say(stats["attempts"], "conv", stats["converged"], "res", round(float(res), 8), "float supports", stats["supports_float"][-5:])
json.dump({"stats": stats, "hits": hits, "seconds": time.time() - t0}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done", stats)
