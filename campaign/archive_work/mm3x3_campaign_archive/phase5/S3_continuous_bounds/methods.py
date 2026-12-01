"""Slice S3 method runner.  usage: python methods.py <method> <seed> <wall_seconds> [extra]
Writes runs/<method>_<seed>.jsonl ; exact hits (verified) to hits/<method>_<seed>_<n>.txt
All scored runs start from allowed starts only (random / schoolbook / Laderman / Smirnov / laneA_139 / BILR / HKS).
"""
import sys, os, json, time, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3common import *
from numcore import *

method, seed, wall = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
extra = sys.argv[4] if len(sys.argv) > 4 else ""
os.makedirs(os.path.join(BASE, "runs"), exist_ok=True); os.makedirs(os.path.join(BASE, "hits"), exist_ok=True)
LOG = open(os.path.join(BASE, "runs", f"{method}_{seed}.jsonl"), "a")
T0 = time.time(); rng = np.random.default_rng(seed)
def left(): return wall - (time.time() - T0)
def log(**kw):
    kw["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(kw) + "\n"); LOG.flush()
NHIT = [0]
def record_exact(sch, tag):
    ok, msg = verify_exact(sch, nrand=200)
    if not ok: log(event="lift_verify_fail", tag=tag, msg=msg); return False
    sup = support(sch); R = len(sch)
    log(event="exact", tag=tag, rank=R, support=sup)
    if R <= 22 or sup <= 138:
        p = os.path.join(BASE, "hits", f"{method}_{seed}_{NHIT[0]}_r{R}_s{sup}.txt"); NHIT[0] += 1
        save_scheme(sch, p); log(event="HIT", path=p, rank=R, support=sup)
    return True

KNOWN = load_all_known()
if extra.startswith("hks:"):   # allowed start: any HKS scheme, selected by id substring
    key = extra[4:]
    for hid, exp in load_hks():
        if key in hid:
            KNOWN[extra] = parse_hks_exp(exp); break
    assert extra in KNOWN, "HKS id not found"
def rand_start(R, mode):
    x0 = rng.normal(size=27 * R) * 0.7
    if mode == 1:
        mask = rng.random(27 * R) < 0.35; x0 = np.where(mask, np.sign(x0) * rng.choice([0.5, 1, 1, 2], size=27 * R), 0.0)
    if mode == 2:
        mask = rng.random(27 * R) < 0.2; x0 = np.where(mask, np.sign(x0) * rng.choice([0.5, 1, 1, 2], size=27 * R), 0.0)
    return x0

def smooth_support(x, eps=1e-3): return float((x ** 2 / (x ** 2 + eps ** 2)).sum())

def try_lift(x, R, tag, maxden=1024, tol=1e-6):
    U, V, W = unpack(x, R)
    sch = lift_scheme(U, V, W, maxden=maxden, tol=tol)
    if sch is None:
        return None
    return record_exact(sch, tag)

def polish_on_support(x, R, eps=1e-6, iters=60):
    """Zero all |x_i|<eps and re-solve LM restricted to the support (fixed zeros)."""
    mask = np.abs(x) >= eps
    xz = np.where(mask, x, 0.0)
    wts = np.where(mask, 0.0, 1e6)   # huge penalty on off-support coordinates ~ fixes them at 0
    xs, rn, it = fast_lm(xz, R, max_iter=iters, weights=wts)
    xs = np.where(mask, xs, 0.0)
    rn = np.linalg.norm(resid(xs, R))
    return xs, rn, int(mask.sum())

# =====================================================================================
if method == "m22_lmlift":
    # LM from random/sparse starts -> gauge fix -> CF+LLL rational lift -> exact verify
    R = int(extra) if extra.isdigit() else 23; n = 0
    while left() > 30:
        x0 = rand_start(R, n % 3)
        if extra == "als":   # ALS warm start (200 cheap sweeps) then LM
            U0, V0, W0 = unpack(x0, R)
            for _ in range(200): U0, V0, W0 = als_step(U0, V0, W0, reg=1e-6)
            x0 = pack(U0, V0, W0)
        xs, rn, it = fast_lm(x0, R, max_iter=600 if extra == "als" else 250)
        rec = dict(event="restart", n=n, resid=rn, it=it)
        if rn < 1e-9:
            U, V, W = gauge_fix(*unpack(xs, R)); rec["support_1e-6"] = count_support(U, V, W, 1e-6)
            r = try_lift(xs, R, f"restart{n}", maxden=4096, tol=1e-6); rec["lift"] = r
            # sparsify-then-lift: zero tiny entries and polish
            xp, rnp, sup = polish_on_support(xs, R, eps=1e-3); rec["polish_resid"] = rnp; rec["polish_support"] = sup
            if rnp < 1e-9: rec["lift_polished"] = try_lift(xp, R, f"restart{n}pol", maxden=4096, tol=1e-6)
        log(**rec); n += 1

elif method == "m82_irls":
    # IRLS toward sparsity: minimise |Brent|^2 + sum lam/(|x_i|+eps) x_i^2 ; then polish on support, lift.
    R = int(extra) if extra else 23; n = 0
    starts = ["random", "laderman", "smirnov", "laneA_139", "bilr_lad", "bilr_twofix", "bilr_addtlthree"]
    while left() > 30:
        sname = starts[n % len(starts)]
        if sname == "random": x = fast_lm(rand_start(R, 1), R, max_iter=200)[0]
        else:
            sch = KNOWN[sname]; U, V, W = to_np(sch); x = pack(U, V, W)
            if R < len(sch):   # keeps the R products of smallest norm, so it drops the product of LARGEST norm to attempt
                               # rank 22 (comment corrected 2 November 2026; it said smallest)
                nrm = [np.linalg.norm(U[r]) * np.linalg.norm(V[r]) * np.linalg.norm(W[r]) for r in range(len(sch))]
                keep = np.argsort(nrm)[: R]; x = pack(U[keep], V[keep], W[keep])
            x = x + 0.02 * rng.normal(size=x.shape)
        lam = 10 ** rng.uniform(-4, -2); eps = 1e-3; best = None
        for sweep in range(40):
            if left() < 20: break
            w = lam / (np.abs(x) + eps)
            x, rn, it = fast_lm(x, R, max_iter=15, weights=w)
            xp, rnp, sup = polish_on_support(x, R, eps=1e-2, iters=40)
            if rnp < 1e-9 and (best is None or sup < best[0]): best = (sup, xp.copy())
            lam *= 1.3
        rec = dict(event="irls_start", n=n, start=sname, best_support=(best[0] if best else None))
        if best is not None:
            rec["lift"] = try_lift(best[1], R, f"irls{n}", maxden=4096, tol=1e-6)
        log(**rec); n += 1

elif method == "m83_projgrad":
    # projected gradient onto dyadic grid with annealed projection strength; LM in between.
    R = int(extra) if extra else 23; n = 0
    grid = np.array(sorted({s * 2.0 ** k for s in (-1, 1) for k in range(-3, 4)} | {0.0}))
    def proj(x): return grid[np.abs(x[:, None] - grid[None, :]).argmin(1)]
    while left() > 30:
        x = fast_lm(rand_start(R, n % 3), R, max_iter=150)[0]
        U, V, W = gauge_fix(*unpack(x, R)); x = pack(U, V, W)
        alpha = 0.05; ok = False; rn = float(np.linalg.norm(resid(x, R))); xg = proj(x); rg = float(np.linalg.norm(resid(xg, R)))
        for step in range(60):
            if left() < 20: break
            xg = proj(x); x = (1 - alpha) * x + alpha * xg          # pull toward grid
            x, rn, it = fast_lm(x, R, max_iter=10)                   # restore feasibility
            U, V, W = gauge_fix(*unpack(x, R)); x = pack(U, V, W)
            alpha = min(0.9, alpha * 1.08)
            xg = proj(x); rg = np.linalg.norm(resid(xg, R))
            if rg < 1e-12:
                sch = np_to_exact(*unpack(xg, R), maxden=8); ok = record_exact(sch, f"pg{n}") if sch else False; break
        log(event="pg_start", n=n, final_resid=float(rn), grid_resid=float(rg), exact=ok, support_grid=int((xg != 0).sum())); n += 1

elif method == "m25_qat":
    # straight-through estimator: forward on rounded (dyadic grid) weights, gradient to latent weights; Adam.
    R = int(extra) if extra else 23; n = 0
    grid = np.array(sorted({s * 2.0 ** k for s in (-1, 1) for k in range(-3, 4)} | {0.0}))
    def proj(x): return grid[np.abs(x[:, None] - grid[None, :]).argmin(1)]
    while left() > 30:
        x = fast_lm(rand_start(R, n % 3), R, max_iter=150)[0]
        U, V, W = gauge_fix(*unpack(x, R)); x = pack(U, V, W)
        m = np.zeros_like(x); v = np.zeros_like(x); lr = 0.01; beta = 0.0; best = (1e9, None)
        for step in range(3000):
            if left() < 20: break
            beta = min(1.0, step / 2000)
            xq = (1 - beta) * x + beta * proj(x)                      # anneal to hard rounding
            U, V, W = unpack(xq, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP
            H, g = jtj_jtr(U, V, W, rr)                               # g = J^T r (gradient/2) at quantised point
            m = 0.9 * m + 0.1 * g; v = 0.999 * v + 0.001 * g * g
            x = x - lr * m / (np.sqrt(v) + 1e-8)                      # STE: apply to latent
            if step % 50 == 0:
                xg = proj(x); rg = np.linalg.norm(resid(xg, R))
                if rg < best[0]: best = (rg, xg.copy())
                if rg < 1e-12: break
        rg, xg = best
        ok = False
        if rg < 1e-12:
            sch = np_to_exact(*unpack(xg, R), maxden=8); ok = record_exact(sch, f"qat{n}") if sch else False
        log(event="qat_start", n=n, best_grid_resid=float(rg), exact=ok, support_grid=int((xg != 0).sum()) if xg is not None else None); n += 1

elif method in ("m17_riemann", "m84_quotient"):
    # Riemannian gradient / trust-region style: variables u_r,v_r on unit spheres (gauge removed), w free.
    # m17: product of spheres (retraction = normalise); m84: additionally project out the gauge directions.
    R = int(extra) if extra else 23; n = 0
    def normalise(x):
        U, V, W = unpack(x, R)
        nu = np.linalg.norm(U, axis=1, keepdims=True); nv = np.linalg.norm(V, axis=1, keepdims=True)
        return pack(U / nu, V / nv, W * nu * nv)
    while left() > 30:
        x = normalise(rand_start(R, 0)); lam = 1e-2; f = (resid(x, R) ** 2).sum()
        for it in range(400):
            if left() < 20: break
            U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP
            H, g = jtj_jtr(U, V, W, rr)
            # tangent-space projector for sphere constraints on u_r, v_r (and gauge for m84)
            P = np.eye(27 * R)
            for r in range(R):
                for off, vec in ((0, U[r]), (9 * R, V[r])):
                    sl = slice(off + 9 * r, off + 9 * r + 9); P[sl, sl] -= np.outer(vec, vec) / (vec @ vec)
            Hp = P @ H @ P; gp = P @ g
            step = np.linalg.solve(Hp + lam * (np.eye(27 * R)), -gp); step = P @ step
            xn = normalise(x + step); fn = (resid(xn, R) ** 2).sum()
            if fn < f: x, f = xn, fn; lam = max(lam / 3, 1e-12)
            else: lam *= 4
            if f < 1e-26: break
        rec = dict(event="restart", n=n, resid=math.sqrt(f), it=it)
        if f < 1e-18:
            rec["support_1e-6"] = count_support(*gauge_fix(*unpack(x, R)), 1e-6); rec["lift"] = try_lift(x, R, f"rm{n}", maxden=4096)
            xp, rnp, sup = polish_on_support(x, R, eps=1e-3); rec["polish_support"] = sup; rec["polish_resid"] = rnp
            if rnp < 1e-9: rec["lift_polished"] = try_lift(xp, R, f"rm{n}pol", maxden=4096)
        log(**rec); n += 1

elif method == "m85_deflation":
    # Deflated least squares: F(x) = |r(x)|^2 * prod_k (1 + 1/|x-a_k|^2), a_k = gauge-normalised known schemes.
    # Damped Gauss-Newton with accept/reject on F; starts near each anchor (allowed starts only).
    R = 23; n = 0
    anchors = []
    for k in ("laderman", "smirnov", "laneA_139", "bilr_lad", "bilr_twofix"):
        U, V, W = gauge_fix(*to_np(KNOWN[k])); anchors.append(pack(U, V, W))
    def normalise(x):
        U, V, W = gauge_fix(*unpack(x, R)); return pack(U, V, W)
    def F_and_grad(x):
        U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP; num = (rr ** 2).sum()
        H, g = jtj_jtr(U, V, W, rr)
        dfl = 1.0; gd = np.zeros_like(x)
        for a in anchors:
            d2 = max(((x - a) ** 2).sum(), 1e-8); fk = 1 + 1 / d2; dfl *= fk
            gd += (-2.0 / d2 ** 2) * (x - a) / fk
        gd *= dfl
        return num * dfl, dfl * 2 * g + num * gd, dfl * 2 * H, num
    while left() > 30:
        k = n % len(anchors); x = normalise(anchors[k] + 0.3 * rng.normal(size=27 * R)); lam = 1e-2
        F, grad, Hs, num = F_and_grad(x)
        for it in range(300):
            if left() < 20: break
            step = np.linalg.solve(Hs + lam * (np.diag(Hs.diagonal()) + 1e-9 * np.eye(27 * R)), -grad)
            xn = normalise(x + step); Fn, gradn, Hsn, numn = F_and_grad(xn)
            if Fn < F: x, F, grad, Hs, num = xn, Fn, gradn, Hsn, numn; lam = max(lam / 3, 1e-12)
            else: lam *= 4
            if num < 1e-26 or lam > 1e12: break
        rn = math.sqrt(num); dists = [float(np.sqrt(((x - a) ** 2).sum())) for a in anchors]
        rec = dict(event="restart", n=n, anchor=k, resid=rn, min_dist=min(dists), it=it)
        if rn < 1e-9:
            rec["support_1e-6"] = count_support(*unpack(x, R), 1e-6); rec["lift"] = try_lift(x, R, f"def{n}", maxden=4096)
            xp, rnp, sup = polish_on_support(x, R, eps=1e-3); rec["polish_support"] = sup; rec["polish_resid"] = rnp
            if rnp < 1e-9: rec["lift_polished"] = try_lift(xp, R, f"def{n}pol", maxden=4096)
        log(**rec); n += 1

elif method == "m86_homotopy":
    # parameter continuation: shrink product p of a rank-23 scheme: solve sum_{22} = T - t*p for t: 1 -> 0.
    # extra = start scheme name.  Each product in turn is the shrinking one.
    sname = extra or "laderman"; sch = KNOWN[sname]; U0, V0, W0 = to_np(sch); R = len(sch)
    def resid_t(x, Rr, Tt):
        U, V, W = unpack(x, Rr); return (np.einsum('ri,rj,rk->ijk', U, V, W) - Tt)
    def lm_t(x0, Rr, Tt, iters=60):
        x = x0.copy(); lam = 1e-3; rr = resid_t(x, Rr, Tt); f = (rr ** 2).sum()
        for it in range(iters):
            U, V, W = unpack(x, Rr); H, g = jtj_jtr(U, V, W, rr)
            for _ in range(10):
                step = np.linalg.solve(H + lam * np.diag(H.diagonal() + 1e-12), -g)
                rrn = resid_t(x + step, Rr, Tt); fn = (rrn ** 2).sum()
                if fn < f: x, rr, f = x + step, rrn, fn; lam = max(lam / 3, 1e-15); break
                lam *= 4
            else: break
            if f < 1e-28: break
        return x, math.sqrt(f)
    order = list(range(R)); rng.shuffle(order)
    for p in order:
        if left() < 60: break
        keep = [r for r in range(R) if r != p]; x = pack(U0[keep], V0[keep], W0[keep]); Rr = R - 1
        P = np.einsum('i,j,k->ijk', U0[p], V0[p], W0[p])
        t = 1.0; dt = 0.05; tmin = 1.0; fail = False; steps = 0
        while t > 1e-9 and left() > 30:
            tn = max(0.0, t - dt)
            xn, rn = lm_t(x, Rr, T_NP - tn * P, iters=40)
            if rn < 1e-9:
                x, t = xn, tn; tmin = t; dt = min(0.2, dt * 1.5); steps += 1
            else:
                dt /= 2
                if dt < 1e-6: fail = True; break
            if np.abs(x).max() > 1e6: fail = True; break
        rec = dict(event="path", start=sname, shrink_product=p, t_min=tmin, steps=steps, failed=fail, maxabs=float(np.abs(x).max()))
        if tmin <= 1e-9:
            rn = np.linalg.norm(resid(x, Rr)); rec["final_resid"] = rn
            if rn < 1e-9: rec["lift"] = try_lift(x, Rr, f"hom{sname}{p}", maxden=4096)
        log(**rec)

elif method == "m91_s3newton":
    # Z3-cyclic reduced system: R = nf fixed products (u,u,u) + no orbits {(u,v,w),(v,w,u),(w,u,v)}; R = nf + 3 no
    R = int(extra) if extra else 23
    nf = R % 3 if R % 3 else 3   # 23 -> nf=2,no=7 ; 22 -> nf=1,no=7 (also try nf=4,no=6 via seed parity)
    if R == 22 and seed % 2 == 1: nf = 4
    no = (R - nf) // 3; nred = 9 * nf + 27 * no
    def expand(y):
        F = y[:9 * nf].reshape(nf, 9); O = y[9 * nf:].reshape(no, 27)
        U = [F[i] for i in range(nf)]; V = [F[i] for i in range(nf)]; W = [F[i] for i in range(nf)]
        for o in range(no):
            u, v, w = O[o, :9], O[o, 9:18], O[o, 18:]
            U += [u, v, w]; V += [v, w, u]; W += [w, u, v]
        return np.array(U), np.array(V), np.array(W)
    # linear map P: full 27R vector = P @ y  (built once)
    P = np.zeros((27 * R, nred))
    for c in range(nred):
        e = np.zeros(nred); e[c] = 1; P[:, c] = pack(*expand(e))
    def red_lm(y, iters=300):
        lam = 1e-3; U, V, W = expand(y); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP; f = (rr ** 2).sum()
        for it in range(iters):
            H, g = jtj_jtr(U, V, W, rr); Hr = P.T @ H @ P; gr = P.T @ g
            for _ in range(10):
                step = np.linalg.solve(Hr + lam * np.diag(Hr.diagonal() + 1e-12), -gr)
                Un, Vn, Wn = expand(y + step); rrn = np.einsum('ri,rj,rk->ijk', Un, Vn, Wn) - T_NP; fn = (rrn ** 2).sum()
                if fn < f: y, U, V, W, rr, f = y + step, Un, Vn, Wn, rrn, fn; lam = max(lam / 3, 1e-15); break
                lam *= 4
            else: break
            if f < 1e-28: break
        return y, math.sqrt(f), it
    n = 0
    while left() > 30:
        y = rng.normal(size=nred) * 0.7
        if n % 2: y = np.where(rng.random(nred) < 0.4, np.sign(y) * rng.choice([0.5, 1, 1, 2], size=nred), 0.0)
        y, rn, it = red_lm(y)
        rec = dict(event="restart", n=n, nf=nf, no=no, resid=rn, it=it)
        if rn < 1e-9:
            x = pack(*expand(y)); rec["support_1e-6"] = count_support(*gauge_fix(*unpack(x, R)), 1e-6)
            rec["lift"] = try_lift(x, R, f"s3_{n}", maxden=4096)
            xp, rnp, sup = polish_on_support(x, R, eps=1e-3); rec["polish_support"] = sup; rec["polish_resid"] = rnp
            if rnp < 1e-9: rec["lift_polished"] = try_lift(xp, R, f"s3_{n}pol", maxden=4096)
        log(**rec); n += 1

elif method == "m19_grouplasso":
    # tensor-norm relaxation: |Brent|^2 + lam * sum_r |u_r||v_r||w_r| (CP-nuclear-norm surrogate), from allowed starts;
    # aims to drive one product to zero (rank 22).
    R = 23; n = 0; starts = ["laderman", "smirnov", "laneA_139", "bilr_lad", "random"]
    while left() > 30:
        sname = starts[n % len(starts)]
        if sname == "random": x = fast_lm(rand_start(R, 0), R, max_iter=200)[0]
        else: x = pack(*to_np(KNOWN[sname]))
        U, V, W = unpack(x, R)
        # balance gauge: equal norms
        for r in range(R):
            nu, nv, nw = np.linalg.norm(U[r]), np.linalg.norm(V[r]), np.linalg.norm(W[r]); s = (nu * nv * nw) ** (1 / 3)
            U[r] *= s / nu; V[r] *= s / nv; W[r] *= s / nw
        x = pack(U, V, W); lam = 10 ** rng.uniform(-3, -1); lr = 2e-3
        for it in range(1500):
            if left() < 20: break
            U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP
            H, g = jtj_jtr(U, V, W, rr)
            nu = np.linalg.norm(U, axis=1) + 1e-9; nv = np.linalg.norm(V, axis=1) + 1e-9; nw = np.linalg.norm(W, axis=1) + 1e-9
            gu = (nv * nw)[:, None] * U / nu[:, None]; gv = (nu * nw)[:, None] * V / nv[:, None]; gw = (nu * nv)[:, None] * W / nw[:, None]
            grad = 2 * g + lam * pack(gu, gv, gw)
            step = np.linalg.solve(2 * H + 1e-1 * np.eye(27 * R), -grad)      # damped Newton on the smooth part
            x = x + 0.5 * step
        U, V, W = unpack(x, R); pn = np.linalg.norm(U, axis=1) * np.linalg.norm(V, axis=1) * np.linalg.norm(W, axis=1)
        rec = dict(event="gl_start", n=n, start=sname, lam=lam, min_prodnorm=float(pn.min()), resid=float(np.linalg.norm(rr)))
        if pn.min() < 1e-3:
            keep = [r for r in range(R) if r != int(pn.argmin())]
            x22, rn22, it = fast_lm(pack(U[keep], V[keep], W[keep]), 22, max_iter=200); rec["rank22_resid"] = rn22
            if rn22 < 1e-9: rec["lift22"] = try_lift(x22, 22, f"gl22_{n}", maxden=4096)
        log(**rec); n += 1

elif method == "m24_manifold_walk":
    # Metropolis walk INSIDE the support-preserving solution family of an allowed start (extra=name):
    # tangent = null space of J restricted to support columns, gauge directions projected out; objective = smoothed
    # support of on-support coordinates (drives some toward 0). When a coordinate < 1e-4: fix to 0, re-solve, lift.
    sname = extra or "laderman"; sch = KNOWN[sname]; R = len(sch); x = pack(*gauge_fix(*to_np(sch)))
    mask = np.abs(x) > 1e-9; S = np.where(mask)[0]
    def gauge_vecs(x):
        U, V, W = unpack(x, R); G = []
        for r in range(R):
            g1 = np.zeros_like(x); g1[9 * r:9 * r + 9] = U[r]; g1[9 * R + 9 * r:9 * R + 9 * r + 9] = -V[r]; G.append(g1)
            g2 = np.zeros_like(x); g2[9 * r:9 * r + 9] = U[r]; g2[18 * R + 9 * r:18 * R + 9 * r + 9] = -W[r]; G.append(g2)
        return np.array(G).T
    def obj(x): xs = x[S]; return float((1 - xs ** 2 / (xs ** 2 + 0.05 ** 2)).sum())   # large when some |x_S| small
    def solve_on_support(x, iters=40):
        wts = np.where(mask, 0.0, 1e8); xs, rn, it = fast_lm(np.where(mask, x, 0.0), R, max_iter=iters, weights=wts)
        xs = np.where(mask, xs, 0.0); return xs, float(np.linalg.norm(resid(xs, R)))
    temp = 0.3; h = 0.2; cur = -obj(x); acc = 0; steps = 0; best_sup = int(mask.sum()); fam_dim = None
    while left() > 30:
        U, V, W = unpack(x, R); rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP
        H, g = jtj_jtr(U, V, W, rr); HS = H[np.ix_(S, S)]
        ev, Q = np.linalg.eigh(HS); null = Q[:, ev < 1e-8]
        G = gauge_vecs(x)[S, :]; Qg, _ = np.linalg.qr(G); null = null - Qg @ (Qg.T @ null)
        u, s, vt = np.linalg.svd(null, full_matrices=False); null = u[:, s > 1e-6]; fam_dim = int(null.shape[1])
        if fam_dim == 0:
            log(event="rigid", support=int(mask.sum()), msg="no pattern-preserving deformation (beyond gauge)"); break
        d = np.zeros_like(x); d[S] = null @ rng.normal(size=fam_dim); d /= np.linalg.norm(d) + 1e-12
        xn, rn = solve_on_support(x + h * d); steps += 1
        if rn > 1e-10: h *= 0.7; continue
        xn = pack(*gauge_fix(*unpack(xn, R))); new = -obj(xn)
        if new < cur or rng.random() < math.exp((cur - new) / temp):
            x, cur = xn, new; acc += 1; h = min(1.0, h * 1.1)
        temp = max(0.01, temp * 0.997)
        small = int((np.abs(x[S]) < 1e-4).sum())
        if small > 0:
            m2 = mask.copy(); m2[S[np.abs(x[S]) < 1e-4]] = False
            wts = np.where(m2, 0.0, 1e8); xp, rnp, it = fast_lm(np.where(m2, x, 0.0), R, max_iter=60, weights=wts); xp = np.where(m2, xp, 0.0)
            rnp = float(np.linalg.norm(resid(xp, R))); sup = int(m2.sum())
            rec = dict(event="vanish", steps=steps, new_support=sup, resid=rnp)
            if rnp < 1e-9:
                rec["lift"] = try_lift(xp, R, f"walk{steps}", maxden=4096)
                mask = m2; S = np.where(mask)[0]; x = pack(*gauge_fix(*unpack(xp, R))); cur = -obj(x); best_sup = min(best_sup, sup)
            log(**rec)
        if steps % 20 == 0:
            log(event="walk", steps=steps, acc=acc, fam_dim=fam_dim, minabs=float(np.abs(x[S]).min()), h=h, temp=temp, support=int(mask.sum()))
    log(event="done", best_support=best_sup, steps=steps, fam_dim=fam_dim)

elif method == "m24b_coordvanish":
    # Systematic #24: projected descent on the support-preserving solution family of an allowed start (extra=name):
    # for each on-support coordinate c, move along the family tangent in the direction decreasing |x_c|, restore
    # feasibility with support-restricted LM; if |x_c| -> 0 with x bounded, fix x_c = 0, re-solve, rational lift.
    # Records the degeneration signature (max|x| when |x_c| is smallest) for #88.
    sname = extra or "laderman"; sch = KNOWN[sname]; R = len(sch); x0 = pack(*gauge_fix(*to_np(sch)))
    mask = np.abs(x0) > 1e-9; S = list(np.where(mask)[0]); rng.shuffle(S)
    done = set()
    import glob as _g
    for f in _g.glob(os.path.join(BASE, "runs", "m24b_coordvanish_*.jsonl")):
        for l in open(f):
            try: r = json.loads(l)
            except Exception: continue
            if r.get("event") == "coord" and r.get("sname") == sname and r.get("round") == 0: done.add(r["c"])
    nround = 0
    while left() > 60:
        for c in S:
            if left() < 60: break
            if nround == 0 and c in done: continue
            x = x0.copy()
            if nround > 0:   # start from a random point of the family
                for _ in range(5):
                    Tn, Sidx = family_tangent(x, R, mask); d = np.zeros_like(x); d[Sidx] = Tn @ rng.normal(size=Tn.shape[1])
                    xn, rn, it = fast_lm_support(x + 0.3 * d / (np.linalg.norm(d) + 1e-12), R, mask, max_iter=30)
                    if rn < 1e-10: x = xn
            h = 0.2; best_abs = abs(x[c]); best_max = float(np.abs(x).max()); steps = 0
            while steps < 60 and h > 1e-4 and left() > 40:
                try: Tn, Sidx = family_tangent(x, R, mask)
                except np.linalg.LinAlgError: log(event="linalg_fail", c=int(c)); break
                if Tn.shape[1] == 0: break
                e = np.zeros(len(Sidx)); e[list(Sidx).index(c)] = 1.0
                dirS = Tn @ (Tn.T @ e); nd = np.linalg.norm(dirS)
                if nd < 1e-10: break                       # x_c is constant on the family to first order
                d = np.zeros_like(x); d[Sidx] = -np.sign(x[c]) * dirS / nd
                xn, rn, it = fast_lm_support(x + h * d, R, mask, max_iter=30); steps += 1
                if rn < 1e-10 and abs(xn[c]) < abs(x[c]) and np.abs(xn).max() < 1e4:
                    x = xn; h = min(1.0, h * 1.3); best_abs = abs(x[c]); best_max = float(np.abs(x).max())
                    if best_abs < 1e-7: break
                else: h *= 0.5
            m2 = mask.copy(); m2[c] = False
            xp, rnp, it = fast_lm_support(np.where(m2, x, 0.0), R, m2, max_iter=60)
            recd = dict(event="coord", sname=sname, round=nround, c=int(c), final_abs=float(best_abs), maxabs=best_max, fixed_resid=float(rnp), steps=steps)
            if rnp < 1e-9:
                recd["new_support"] = int(m2.sum()); recd["lift"] = try_lift(xp, R, f"cv{sname}{c}", maxden=4096)
                np.save(os.path.join(BASE, "runs", f"m24b_{sname}_c{c}.npy"), xp)
            log(**recd)
        nround += 1
    log(event="done", rounds=nround)

elif method == "m24c_extend":
    # #24 variant: allow ONE off-support coordinate f to become nonzero (pattern S+{f}) and minimise a smoothed
    # support surrogate on that family by projected descent; a finite point with >= 2 new zeros gives support-1.
    sname = extra or "smirnov"; sch = KNOWN[sname]; R = len(sch); x0 = pack(*gauge_fix(*to_np(sch)))
    mask = np.abs(x0) > 1e-9; S = np.where(mask)[0]; off = list(np.where(~mask)[0]); rng.shuffle(off)
    eps = 0.1
    def phi_grad(x):
        xs = x[S]; phi = float((xs ** 2 / (xs ** 2 + eps ** 2)).sum())
        g = np.zeros_like(x); g[S] = 2 * xs * eps ** 2 / (xs ** 2 + eps ** 2) ** 2; return phi, g
    for f in off:
        if left() < 60: break
        m2 = mask.copy(); m2[f] = True; x = x0.copy(); h = 0.2; steps = 0; fam = None
        # activate the freed coordinate: step along the tangent direction with the largest f-component (sign by seed)
        try:
            Tn, Sidx = family_tangent(x, R, m2); kf = list(Sidx).index(f); ef = Tn @ Tn[kf, :]
            if np.linalg.norm(ef) > 1e-8:
                d = np.zeros_like(x); d[Sidx] = ef / np.linalg.norm(ef) * (1 if seed % 2 else -1)
                for hh in (0.5, 0.25, 0.1, 0.05):
                    xn, rn, it = fast_lm_support(x + hh * d, R, m2, max_iter=40)
                    if rn < 1e-10 and abs(xn[f]) > 1e-4: x = xn; break
        except np.linalg.LinAlgError: pass
        phi, g = phi_grad(x)
        while steps < 40 and h > 1e-4 and left() > 40:
            try: Tn, Sidx = family_tangent(x, R, m2)
            except np.linalg.LinAlgError: break
            fam = int(Tn.shape[1])
            if fam == 0: break
            gS = g[Sidx]; dirS = Tn @ (Tn.T @ gS); nd = np.linalg.norm(dirS)
            if nd < 1e-10: break
            d = np.zeros_like(x); d[Sidx] = -dirS / nd
            xn, rn, it = fast_lm_support(x + h * d, R, m2, max_iter=30); steps += 1
            phin, gn = phi_grad(xn)
            if rn < 1e-10 and phin < phi and np.abs(xn).max() < 1e4: x, phi, g = xn, phin, gn; h = min(1.0, h * 1.3)
            else: h *= 0.5
        small = [int(c) for c in S if abs(x[c]) < 1e-6]
        recd = dict(event="ext", f=int(f), fam_dim=fam, steps=steps, phi=phi, n_small=len(small), maxabs=float(np.abs(x).max()), fval=float(abs(x[f])))
        if len(small) >= 2:
            m3 = m2.copy(); m3[small] = False
            xp, rnp, it = fast_lm_support(np.where(m3, x, 0.0), R, m3, max_iter=80); recd["fixed_resid"] = float(rnp); recd["new_support"] = int(m3.sum())
            if rnp < 1e-9: recd["lift"] = try_lift(xp, R, f"ext{sname}{f}", maxden=4096)
        log(**recd)
    log(event="done")

elif method == "m89_border20":
    # ALS/LM fit of rank-20 approximations with growing norms; record best residual and norm growth.
    R = int(extra) if extra else 20; n = 0; best = (1e9, None)
    while left() > 30:
        x = rand_start(R, 0); hist = []
        U, V, W = unpack(x, R)
        for sweep in range(200):
            if left() < 20: break
            U, V, W = als_step(U, V, W, reg=1e-8)
        x = pack(U, V, W)
        x, rn, it = fast_lm(x, R, max_iter=200, lam0=1e-6)
        U, V, W = unpack(x, R); nrm = float(np.abs(x).max())
        rec = dict(event="fit", n=n, resid=rn, maxabs=nrm, it=it)
        if rn < best[0]: best = (rn, x.copy()); np.save(os.path.join(BASE, "runs", f"m89_best_{seed}.npy"), x)
        log(**rec); n += 1
    log(event="done", best_resid=best[0])
LOG.close()
