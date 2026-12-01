"""#23 Krawczyk certification of a numerical Brent solution (gate on Laderman, perturbed then LM-polished).
Square subsystem: fix gauge coordinates (2 per product) + pattern-family coordinates; select as many independent
Brent equations by QR pivoting. Interval arithmetic in midpoint-radius form (outward rounding by 1e-15 slack).
NOTE (honest scope): certifies a zero of the chosen square subsystem in the box; a full-system exact statement still
needs the remaining equations - for a rational point we verify exactly anyway. usage: python krawczyk_23.py <scheme name>"""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3common import *
from numcore import *
from scipy.linalg import qr

name = sys.argv[1] if len(sys.argv) > 1 else "laderman"
K = load_all_known(); sch = K[name]; R = len(sch)
x_true = pack(*gauge_fix(*to_np(sch)))
rng = np.random.default_rng(0)
# numerical solution: perturb and polish with LM restricted to the support (as a hit would be)
mask = np.abs(x_true) > 1e-12
x0 = x_true + 1e-4 * rng.normal(size=x_true.shape) * mask
wts = np.where(mask, 0.0, 1e8); xs, rn, it = fast_lm(x0, R, max_iter=60, weights=wts); xs = np.where(mask, xs, 0.0)
print("numerical point resid", np.linalg.norm(resid(xs, R)), flush=True)
t0 = time.time()
# free variables: support coordinates minus gauge-fixed ones (2 per product: the max |u|, max |v| entries)
free = mask.copy()
U, V, W = unpack(xs, R)
for r in range(R):
    free[9 * r + np.argmax(np.abs(U[r]))] = False; free[9 * R + 9 * r + np.argmax(np.abs(V[r]))] = False
J = jac(xs, R)[:, free]
# remove pattern-family directions: fix additional coordinates until J has full column rank
while True:
    sv = np.linalg.svd(J, compute_uv=False); rk = int((sv > 1e-9 * sv[0]).sum())
    if rk == J.shape[1]: break
    # fix the coordinate with largest component in the smallest right singular vector
    _, _, vt = np.linalg.svd(J); v = vt[-1]; idx = np.where(free)[0][np.argmax(np.abs(v))]; free[idx] = False
    J = jac(xs, R)[:, free]
nfree = int(free.sum())
# select nfree independent equations by QR with column pivoting on J^T
_, _, piv = qr(J.T, pivoting=True); eqs = np.sort(piv[:nfree])
print("free vars", nfree, "equations", len(eqs), flush=True)
Fidx = np.where(free)[0]

def f_sq(x): return resid(x, R)[eqs]
def J_sq(x): return jac(x, R)[np.ix_(eqs, Fidx)]
# interval Jacobian over box X = xs +- rad on free coords: each entry is a product of two coordinates
def J_interval(xmid, rad):
    """mid/rad of J_sq over the box (free coords vary by +-rad; fixed coords exact)."""
    r = np.where(free, rad, 0.0)
    Jm = J_sq(xmid)
    # entry d r_e / d x_c = product of two other coordinates p*q; interval of p*q: |p|rq + |q|rp + rp rq
    # build via finite structure: J = sum over products; use generic bound: derivative wrt each coord is bilinear
    # compute radius by evaluating J at corners is exponential; use the bilinear bound entrywise:
    U, V, W = unpack(xmid, R); rU, rV, rW = unpack(r, R)
    Jr = np.zeros_like(Jm)
    cols = Fidx
    for ci, c in enumerate(cols):
        blk, rem = divmod(c, 9 * R); rr_, a = divmod(rem, 9)
        if blk == 0:   # d/dU[rr,a] -> V[rr,j]W[rr,k] at i=a
            p, q, rp, rq = V[rr_], W[rr_], rV[rr_], rW[rr_]; rows = IDX[a, :, :]
        elif blk == 1:
            p, q, rp, rq = U[rr_], W[rr_], rU[rr_], rW[rr_]; rows = IDX[:, a, :]
        else:
            p, q, rp, rq = U[rr_], V[rr_], rU[rr_], rV[rr_]; rows = IDX[:, :, a]
        bound = (np.abs(p)[:, None] * rq[None, :] + rp[:, None] * np.abs(q)[None, :] + rp[:, None] * rq[None, :]).ravel()
        full = np.zeros(729); full[rows.ravel()] = bound
        Jr[:, ci] = full[eqs]
    return Jm, Jr

ok = False
for rad in [1e-7, 1e-6, 1e-5, 1e-4]:
    Jm0 = J_sq(xs); Y = np.linalg.inv(Jm0)
    fx = f_sq(xs)
    Jm, Jr = J_interval(xs, rad)
    # K(X) = xs - Y f(xs) + (I - Y J(X)) (X - xs);   X - xs = [-rad, rad] on free coords
    M_mid = np.eye(nfree) - Y @ Jm; M_rad = np.abs(Y) @ Jr
    # (I - Y J(X)) * box: radius = (|M_mid| + M_rad) @ rad
    k_mid = xs[Fidx] - Y @ fx; k_rad = (np.abs(M_mid) + M_rad) @ (rad * np.ones(nfree)) + 1e-15
    inside = np.all(k_mid - k_rad > xs[Fidx] - rad) and np.all(k_mid + k_rad < xs[Fidx] + rad)
    contraction = float(np.max(np.sum(np.abs(M_mid) + M_rad, axis=1)))
    print(f"rad={rad:g} inside={inside} |I-YJ(X)|_inf={contraction:.3e} |Yf|={np.abs(Y@fx).max():.2e}", flush=True)
    if inside: ok = True; break
res = dict(scheme=name, resid=float(np.linalg.norm(resid(xs, R))), nfree=nfree, certified_square_subsystem=ok, rad=rad,
           seconds=time.time() - t0, note="certifies existence+uniqueness of a zero of the square subsystem in the box; exact rational verification still required for the full 729 equations")
json.dump(res, open(os.path.join(BASE, f"krawczyk_{name}.json"), "w"), indent=1); print(res)
