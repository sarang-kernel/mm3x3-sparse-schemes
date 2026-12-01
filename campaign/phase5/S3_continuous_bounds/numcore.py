"""Numerical core for slice S3: Brent residual/Jacobian, LM solve, gauge fixing,
rational lift (continued fractions + LLL simultaneous Diophantine approximation),
HKS expression parser, planted-138 gate loader (gate use only)."""
import os, re, json, math
import numpy as np
from fractions import Fraction
from scipy.optimize import least_squares
from s3common import *

IDX = np.arange(729).reshape(9, 9, 9)

def unpack(x, R):
    return x[:9 * R].reshape(R, 9), x[9 * R:18 * R].reshape(R, 9), x[18 * R:].reshape(R, 9)

def pack(U, V, W):
    return np.concatenate([U.ravel(), V.ravel(), W.ravel()])

def resid(x, R):
    U, V, W = unpack(x, R)
    return (np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP).ravel()

def jac(x, R):
    U, V, W = unpack(x, R)
    VW = np.einsum('rj,rk->jkr', V, W); UW = np.einsum('ri,rk->ikr', U, W); UV = np.einsum('ri,rj->ijr', U, V)
    Ju = np.zeros((9, 9, 9, R, 9)); Jv = np.zeros((9, 9, 9, R, 9)); Jw = np.zeros((9, 9, 9, R, 9))
    for a in range(9):
        Ju[a, :, :, :, a] = VW
        Jv[:, a, :, :, a] = UW
        Jw[:, :, a, :, a] = UV
    return np.concatenate([Ju.reshape(729, 9 * R), Jv.reshape(729, 9 * R), Jw.reshape(729, 9 * R)], axis=1)

def lm_solve(x0, R, max_nfev=400, tol=1e-14, loss_fn=None):
    res = least_squares(lambda x: resid(x, R), x0, jac=lambda x: jac(x, R), method='lm',
                        max_nfev=max_nfev, xtol=tol, ftol=tol, gtol=tol)
    return res.x, float(np.linalg.norm(res.fun)), int(res.nfev)

def jtj_jtr(U, V, W, rres, extra_diag=None):
    """Structured J^T J (27R x 27R) and J^T r using Gram matrices. rres: residual tensor (9,9,9)."""
    R = U.shape[0]
    GU = U @ U.T; GV = V @ V.T; GW = W @ W.T
    I9 = np.eye(9)
    # diagonal-type blocks
    Auu = np.einsum('rs,ab->rasb', GV * GW, I9)
    Avv = np.einsum('rs,ab->rasb', GU * GW, I9)
    Aww = np.einsum('rs,ab->rasb', GU * GV, I9)
    # cross blocks: [(r,a),(s,b)]
    Auv = np.einsum('sa,rb,rs->rasb', U, V, GW)      # d/dU[r,a] d/dV[s,b]
    Auw = np.einsum('sa,rb,rs->rasb', U, W, GV)
    Avw = np.einsum('sa,rb,rs->rasb', V, W, GU)
    n = 9 * R
    H = np.zeros((3 * n, 3 * n))
    H[:n, :n] = Auu.reshape(n, n); H[n:2 * n, n:2 * n] = Avv.reshape(n, n); H[2 * n:, 2 * n:] = Aww.reshape(n, n)
    H[:n, n:2 * n] = Auv.reshape(n, n); H[n:2 * n, :n] = Auv.reshape(n, n).T
    H[:n, 2 * n:] = Auw.reshape(n, n); H[2 * n:, :n] = Auw.reshape(n, n).T
    H[n:2 * n, 2 * n:] = Avw.reshape(n, n); H[2 * n:, n:2 * n] = Avw.reshape(n, n).T
    gu = np.einsum('ajk,rj,rk->ra', rres, V, W); gv = np.einsum('iak,ri,rk->ra', rres, U, W); gw = np.einsum('ija,ri,rj->ra', rres, U, V)
    g = np.concatenate([gu.ravel(), gv.ravel(), gw.ravel()])
    return H, g

def fast_lm(x0, R, max_iter=200, tol=1e-13, lam0=1e-3, mu=0.0, callback=None, weights=None):
    """LM (Nielsen gain-ratio damping) on Brent residual with structured normal equations.
    Optional Tikhonov mu*|x|^2 and per-coordinate penalty vector weights (IRLS / fixing zeros)."""
    x = x0.copy(); lam = lam0; nu = 2.0
    def fval(x, rr):
        f = (rr ** 2).sum()
        if mu: f += mu * (x ** 2).sum()
        if weights is not None: f += (weights * x ** 2).sum()
        return f
    U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP; f = fval(x, rr)
    it = 0
    for it in range(max_iter):
        H, g = jtj_jtr(U, V, W, rr)
        if mu: g = g + mu * x; H = H + mu * np.eye(len(x))
        if weights is not None: g = g + weights * x; H = H + np.diag(weights)
        d = H.diagonal() + 1e-12
        accepted = False
        for _ in range(15):
            try:
                step = np.linalg.solve(H + lam * np.diag(d), -g)
            except np.linalg.LinAlgError:
                lam *= nu; nu *= 2; continue
            xn = x + step; Un, Vn, Wn = unpack(xn, R)
            rrn = np.einsum('ri,rj,rk->ijk', Un, Vn, Wn) - T_NP; fn = fval(xn, rrn)
            pred = step @ (lam * d * step - g)      # predicted decrease (times 1/2 factors cancel)
            rho = (f - fn) / pred if pred > 0 else -1.0
            if fn < f and rho > 0:
                x, U, V, W, rr, f = xn, Un, Vn, Wn, rrn, fn
                lam *= max(1.0 / 3.0, 1.0 - (2.0 * rho - 1.0) ** 3); nu = 2.0; accepted = True; break
            lam *= nu; nu *= 2.0
            if lam > 1e16: break
        if not accepted: break
        if callback: callback(it, x, f)
        if f < 1e-28 or np.linalg.norm(step) < 1e-14: break
    return x, math.sqrt(max(f, 0.0)) if (not mu and weights is None) else float(np.linalg.norm(resid(x, R))), it + 1

def fast_lm_support(x0, R, mask, max_iter=50, lam0=1e-3, pen_idx=None, pen_mu=0.0):
    """LM restricted to the support mask (off-support coordinates held at exactly 0). Optional penalty pen_mu*x[pen_idx]^2.
    Cost per iteration ~ |S|^3."""
    S = np.where(mask)[0]; x = np.where(mask, x0, 0.0); lam = lam0; nu = 2.0
    def fval(x, rr):
        f = (rr ** 2).sum()
        if pen_idx is not None: f += pen_mu * x[pen_idx] ** 2
        return f
    U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP; f = fval(x, rr); it = 0
    for it in range(max_iter):
        H, g = jtj_jtr(U, V, W, rr); HS = H[np.ix_(S, S)]; gS = g[S]
        if pen_idx is not None:
            k = int(np.where(S == pen_idx)[0][0]); HS[k, k] += pen_mu; gS[k] += pen_mu * x[pen_idx]
        d = HS.diagonal() + 1e-12; accepted = False
        for _ in range(15):
            try: step = np.linalg.solve(HS + lam * np.diag(d), -gS)
            except np.linalg.LinAlgError: lam *= nu; nu *= 2; continue
            xn = x.copy(); xn[S] += step; Un, Vn, Wn = unpack(xn, R)
            rrn = np.einsum('ri,rj,rk->ijk', Un, Vn, Wn) - T_NP; fn = fval(xn, rrn)
            pred = step @ (lam * d * step - gS); rho = (f - fn) / pred if pred > 0 else -1.0
            if fn < f and rho > 0:
                x, U, V, W, rr, f = xn, Un, Vn, Wn, rrn, fn; lam *= max(1 / 3, 1 - (2 * rho - 1) ** 3); nu = 2.0; accepted = True; break
            lam *= nu; nu *= 2.0
            if lam > 1e16: break
        if not accepted: break
        if f < 1e-28 or np.linalg.norm(step) < 1e-14: break
    return x, float(np.linalg.norm(rr)), it + 1

def family_tangent(x, R, mask):
    """Orthonormal basis (in S-coordinates) of the support-preserving tangent space minus gauge directions."""
    S = np.where(mask)[0]; U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP
    H, g = jtj_jtr(U, V, W, rr); HS = H[np.ix_(S, S)]
    ev, Q = np.linalg.eigh(HS); null = Q[:, ev < 1e-8]
    G = []
    for r in range(R):
        g1 = np.zeros_like(x); g1[9 * r:9 * r + 9] = U[r]; g1[9 * R + 9 * r:9 * R + 9 * r + 9] = -V[r]; G.append(g1)
        g2 = np.zeros_like(x); g2[9 * r:9 * r + 9] = U[r]; g2[18 * R + 9 * r:18 * R + 9 * r + 9] = -W[r]; G.append(g2)
    G = np.array(G).T[S, :]; Qg, _ = np.linalg.qr(G); null = null - Qg @ (Qg.T @ null)
    u, s, vt = np.linalg.svd(null, full_matrices=False); return u[:, s > 1e-6], S

def als_step(U, V, W, reg=0.0):
    """One ALS sweep for CP rank-R fit of T_NP."""
    R = U.shape[0]
    T1 = T_NP.reshape(9, 81); T2 = T_NP.transpose(1, 0, 2).reshape(9, 81); T3 = T_NP.transpose(2, 0, 1).reshape(9, 81)
    def khatri(A, B): return np.einsum('rj,rk->rjk', A, B).reshape(R, 81)
    K = khatri(V, W); U = np.linalg.solve(K @ K.T + reg * np.eye(R), K @ T1.T)
    K = khatri(U, W); V = np.linalg.solve(K @ K.T + reg * np.eye(R), K @ T2.T)
    K = khatri(U, V); W = np.linalg.solve(K @ K.T + reg * np.eye(R), K @ T3.T)
    return U, V, W

def gauge_fix(U, V, W):
    """Scale each product so max|u|=1, max|v|=1 (sign so that the max entry is +1); push scalars into w."""
    U = U.copy(); V = V.copy(); W = W.copy()
    for r in range(U.shape[0]):
        iu = np.argmax(np.abs(U[r])); su = U[r, iu]
        iv = np.argmax(np.abs(V[r])); sv = V[r, iv]
        if abs(su) < 1e-12 or abs(sv) < 1e-12:
            continue
        U[r] /= su; V[r] /= sv; W[r] *= su * sv
    return U, V, W

def count_support(U, V, W, eps=1e-7):
    return int((np.abs(U) > eps).sum() + (np.abs(V) > eps).sum() + (np.abs(W) > eps).sum())

# ---------------------------- LLL (float, small dim) ----------------------------
def lll(B, delta=0.75):
    B = [list(map(float, b)) for b in B]
    n = len(B)
    def gs(B):
        Bs = []; mu = [[0.0] * n for _ in range(n)]
        for i in range(n):
            v = B[i][:]
            for j in range(i):
                d = sum(a * b for a, b in zip(Bs[j], Bs[j]))
                mu[i][j] = sum(a * b for a, b in zip(B[i], Bs[j])) / d if d > 0 else 0.0
                v = [a - mu[i][j] * b for a, b in zip(v, Bs[j])]
            Bs.append(v)
        return Bs, mu
    Bs, mu = gs(B); k = 1; it = 0
    while k < n and it < 20000:
        it += 1
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                B[k] = [a - q * b for a, b in zip(B[k], B[j])]
                Bs, mu = gs(B)
        nk = sum(a * a for a in Bs[k]); nk1 = sum(a * a for a in Bs[k - 1])
        if nk >= (delta - mu[k][k - 1] ** 2) * nk1:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            Bs, mu = gs(B); k = max(k - 1, 1)
    return B

def lll_rationalize(x, K=1e6, qmax=4096, tol=None):
    """Simultaneous Diophantine approximation: find integer q<=qmax and integer p with q*x ~ p.
    Returns list of Fractions p_i/q or None."""
    x = np.asarray(x, float); n = len(x)
    if tol is None: tol = 1e-7
    eps = 1.0 / qmax
    B = [[eps] + list(K * x)]
    for i in range(n):
        row = [0.0] * (n + 1); row[i + 1] = -K; B.append(row)
    Br = lll(B)
    for b in Br:
        q = round(b[0] / eps)
        if q == 0: continue
        p = [round(xi * q) for xi in x]
        if all(abs(xi * q - pi) <= tol * abs(q) for xi, pi in zip(x, p)) and abs(q) <= qmax:
            fr = [Fraction(int(pi), int(q)) for pi in p]
            return fr
    return None

def cf_rationalize(x, maxden=1024, tol=1e-7):
    out = []
    for xi in x:
        f = Fraction(float(xi)).limit_denominator(maxden)
        if abs(float(f) - xi) > tol: return None
        out.append(f)
    return out

def lift_scheme(U, V, W, maxden=1024, tol=1e-7, use_lll=True):
    """Gauge-fix then recognise every row as rationals. Returns exact scheme or None."""
    U, V, W = gauge_fix(U, V, W)
    sch = []
    for r in range(U.shape[0]):
        row = []
        for vec in (U[r], V[r], W[r]):
            fr = cf_rationalize(vec, maxden, tol)
            if fr is None and use_lll:
                fr = lll_rationalize(vec, qmax=maxden, tol=tol)
            if fr is None: return None
            row += fr
        sch.append(row)
    return sch

def lift_and_verify(U, V, W, **kw):
    sch = lift_scheme(U, V, W, **kw)
    if sch is None: return None, "lift failed"
    ok, msg = verify_exact(sch, nrand=200)
    return (sch if ok else None), msg

# ---------------------------- HKS expression parser ----------------------------
_term = re.compile(r'([+-]?)\s*(\d*)\*?([abc])(\d)(\d)')
def parse_linear(s):
    v = [Fraction(0)] * 9; letter = None
    s = s.strip().strip('()')
    for sign, coef, let, i, j in _term.findall(s):
        c = Fraction(int(coef) if coef else 1); c = -c if sign == '-' else c
        i = int(i) - 1; j = int(j) - 1; letter = let
        idx = 3 * i + j   # a_ij,b_ij row-major; c_ij -> w index 3*(i-1)+(j-1) per task note
        v[idx] += c
    return v, letter

def parse_hks_exp(exp):
    rows = []
    for line in exp.strip().splitlines():
        parts = re.findall(r'\(([^()]*)\)', line)
        if len(parts) != 3: raise ValueError(line)
        u, _ = parse_linear(parts[0]); v, _ = parse_linear(parts[1]); w, _ = parse_linear(parts[2])
        rows.append(u + v + w)
    return rows

def load_hks(limit=None):
    import tarfile
    hk = os.path.join(ARCH, "data", "hks_3x3_rank23_collection.tgz")
    out = []
    with tarfile.open(hk) as t:
        for m in t.getmembers():
            if m.name.endswith("hks_exp.jsonl"):
                f = t.extractfile(m)
                for line in f:
                    o = json.loads(line); out.append((o["id"], o["exp"]))
                    if limit and len(out) >= limit: break
    return out

# ---------------------------- gate-only loader of the 138 ----------------------------
def load_138_GATE_ONLY():
    j = json.load(open(os.path.join(SCHEMES, "best138_solution.json")))
    def fr(x): return Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
    return [[fr(x) for x in j["u"][r]] + [fr(x) for x in j["v"][r]] + [fr(x) for x in j["w"][r]] for r in range(len(j["u"]))]

def sch_to_np(sch):
    return to_np(sch)
