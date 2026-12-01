"""s2lib.py -- shared numerical kernel for Phase 11 strict-track slice 2 (continuous and numerical methods T21 to T30).

Conventions (hill format, identical to P11/verify.py). A scheme of rank r is three r x 9 arrays U, V, W. The Brent
residual is R[i,j,k] = sum_t U[t,i] V[t,j] W[t,k] - T[i,j,k], where T[i,j,k] = 1 exactly when i = 3x+y, j = 3y+z,
k = 3z+x. A parameter vector is x = concat(U.ravel(), V.ravel(), W.ravel()) with 27 r entries; coordinate index
c = 9 r f + 9 t + i addresses factor f (0 u, 1 v, 2 w) of product t, entry i.

Independence (strict track). Starts are read ONLY from P11/starts/*.json and the integer collection hks_all.npy; the
function allowed() refuses any other path and every name on the brief's forbidden list. No support-138 file is read.

Exact landing. land() turns a numerical solution on a support pattern into an exact rational scheme by fixing
coordinates one at a time (or in snapped batches) to the nearest simple rational and re-solving the remaining free
coordinates by Levenberg-Marquardt; a rejected value becomes tabu. The final scheme is checked by P11/verify.py.
"""
import json
import os
import sys
import time
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P11 = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(P11))
sys.path.insert(0, P11)
import verify  # noqa: E402  (P11/verify.py, the independent exact verifier)

HKS = os.path.join(ROOT, 'campaign', 'phase5', 'S5_ml_reformulations_process', 'hks', 'hks_all.npy')
OUT = os.path.join(HERE, 'out')
SCHEMES = os.path.join(P11, 'schemes')
os.makedirs(OUT, exist_ok=True)
FORBIDDEN = ('best138', 's138', 'phase8', 'phase9_more138', 'phase10_search', 'new139_flip_of_138', 'ours139',
             'family_more', 'screen_r', 'states\\r_', '138')
START_NAMES = ['smirnov139', 'laneA139', 'c235e139', 'classD139', 'hks142_C01', 'hks142_nonperfect', 'laderman',
               'bilr_addtlone', 'bilr_addtlthree', 'bilr_addtltwo', 'bilr_lad', 'bilr_twofix', 'bilr_zfzt']
C139 = START_NAMES[:4]


def allowed(path):
    p = os.path.abspath(path).lower()
    ok = p.startswith(os.path.join(P11, 'starts').lower()) or p == os.path.abspath(HKS).lower()
    if not ok or any(f in os.path.basename(p) for f in FORBIDDEN) or any(f in p for f in FORBIDDEN[:-1]):
        raise PermissionError('not an allowed strict-track start: ' + path)
    return path


def target():
    T = np.zeros((9, 9, 9))
    for x in range(3):
        for y in range(3):
            for z in range(3):
                T[3 * x + y, 3 * y + z, 3 * z + x] = 1.0
    return T


T = target()
I9 = np.eye(9)


def split(x, r):
    return x[:9 * r].reshape(r, 9), x[9 * r:18 * r].reshape(r, 9), x[18 * r:27 * r].reshape(r, 9)


def join(U, V, W):
    return np.concatenate([np.ravel(U), np.ravel(V), np.ravel(W)])


def tensor(x, r):
    U, V, W = split(x, r)
    return np.einsum('ti,tj,tk->ijk', U, V, W)


def resid(x, r):
    return (tensor(x, r) - T).ravel()


def res2(x, r):
    R = resid(x, r)
    return float(R @ R)


def grad(x, r):
    """gradient of 0.5 ||R||^2 and the residual."""
    U, V, W = split(x, r)
    R = np.einsum('ti,tj,tk->ijk', U, V, W) - T
    gU = np.einsum('ijk,tj,tk->ti', R, V, W)
    gV = np.einsum('ijk,ti,tk->tj', R, U, W)
    gW = np.einsum('ijk,ti,tj->tk', R, U, V)
    return join(gU, gV, gW), R.ravel()


def jac(x, r):
    U, V, W = split(x, r)
    VW = np.einsum('tj,tk->tjk', V, W)
    UW = np.einsum('ti,tk->tik', U, W)
    UV = np.einsum('ti,tj->tij', U, V)
    JU = np.einsum('ab,tjk->ajktb', I9, VW).reshape(729, 9 * r)
    JV = np.einsum('ab,tik->iaktb', I9, UW).reshape(729, 9 * r)
    JW = np.einsum('ab,tij->ijatb', I9, UV).reshape(729, 9 * r)
    return np.hstack([JU, JV, JW])


def lm(x, r, free=None, iters=100, tol=1e-28, lam=1e-3, wall=None):
    """Levenberg-Marquardt on ||R||^2 over the free coordinates (others held at their current value)."""
    x = np.array(x, float)
    if free is None:
        free = np.ones(len(x), bool)
    R = resid(x, r)
    f = float(R @ R)
    t0 = time.time()
    nf = int(free.sum())
    for _ in range(iters):
        if f < tol or nf == 0:
            break
        J = jac(x, r)[:, free]
        g = J.T @ R
        H = J.T @ J
        improved = False
        while lam < 1e12:
            try:
                dx = np.linalg.solve(H + lam * np.eye(nf), -g)
            except np.linalg.LinAlgError:
                lam *= 10
                continue
            xn = x.copy()
            xn[free] += dx
            Rn = resid(xn, r)
            fn = float(Rn @ Rn)
            if fn < f:
                x, R, f = xn, Rn, fn
                lam = max(lam * 0.3, 1e-15)
                improved = True
                break
            lam *= 5
        if not improved or (wall and time.time() - t0 > wall):
            break
    return x, f


def balance(x, r):
    """rescale every product so that its three factors have equal Euclidean norm (tensor unchanged)."""
    U, V, W = [a.copy() for a in split(np.array(x, float), r)]
    a, b, c = (np.linalg.norm(M, axis=1) for M in (U, V, W))
    ok = (a > 1e-300) & (b > 1e-300) & (c > 1e-300)
    g = np.cbrt(a * b * c)
    U[ok] *= (g[ok] / a[ok])[:, None]
    V[ok] *= (g[ok] / b[ok])[:, None]
    W[ok] *= (g[ok] / c[ok])[:, None]
    return join(U, V, W)


def support(x, thr=1e-9):
    return int((np.abs(x) > thr).sum())


def normalize(x, r):
    """torus normal form: in every product the largest-modulus entry of u and of v becomes exactly 1 (w absorbs)."""
    U, V, W = [a.copy() for a in split(np.array(x, float), r)]
    for t in range(r):
        iu, iv = int(np.argmax(np.abs(U[t]))), int(np.argmax(np.abs(V[t])))
        a, b = U[t, iu], V[t, iv]
        if abs(a) > 1e-300 and abs(b) > 1e-300:
            U[t] /= a
            V[t] /= b
            W[t] *= a * b
    return join(U, V, W)


def gauge_normalize(x, r):
    """least-squares log-linear normal form under the positive torus (2 scalings per product) and the diagonal
    subgroup of GL3^3 (U -> X U Y^-1, V -> Y V Z^-1, W -> Z W X^-1 with X, Y, Z diagonal): minimises
    sum over nonzero coefficients of log|c'|^2, so a gauge image of a +-1 scheme returns to +-1 exactly."""
    x = np.array(x, float)
    nz = np.flatnonzero(np.abs(x) > 1e-12)
    ng = 2 * r + 9
    A = np.zeros((len(nz), ng))
    for row, c in enumerate(nz):
        f, rem = divmod(c, 9 * r)
        t, i = divmod(rem, 9)
        if f == 0:      # u entry A[x][y], i = 3x+y
            xx, yy = divmod(i, 3)
            A[row, t] = 1; A[row, 2 * r + xx] += 1; A[row, 2 * r + 3 + yy] -= 1
        elif f == 1:    # v entry B[y][z], i = 3y+z
            yy, zz = divmod(i, 3)
            A[row, r + t] = 1; A[row, 2 * r + 3 + yy] += 1; A[row, 2 * r + 6 + zz] -= 1
        else:           # w entry C[z][x], i = 3z+x
            zz, xx = divmod(i, 3)
            A[row, t] = -1; A[row, r + t] = -1; A[row, 2 * r + 6 + zz] += 1; A[row, 2 * r + xx] -= 1
    g = np.linalg.lstsq(A, -np.log(np.abs(x[nz])), rcond=None)[0]
    y = x.copy()
    y[nz] = x[nz] * np.exp(A @ g)
    return y


DENS = (1, 2, 3, 4, 6, 8, 5, 12, 16, 9, 32, 24, 18, 27, 64)


def nearest_rat(v, dens=DENS, tau=0.02):
    """simplest rational p/q (q taken in the order of DENS) within tau*max(1,|v|) of v; else the closest one."""
    for q in dens:
        p = int(round(v * q))
        if abs(v - p / q) < tau * max(1.0, abs(v)):
            return abs(v - p / q), p, q
    best = None
    for q in dens:
        p = int(round(v * q))
        d = abs(v - p / q)
        if best is None or d < best[0] - 1e-13:
            best = (d, p, q)
    return best


def best_rat(v, snap=1e-7, maxden=4096):
    """nearest simple rational (DENS); if that is not within snap, a continued-fraction approximant with denominator
    <= maxden that matches v to 1e-11 (a coordinate already determined by earlier fixes) is preferred."""
    d, p, q = nearest_rat(v)
    if d < snap:
        return d, p, q
    fr = F(float(v)).limit_denominator(maxden)
    d2 = abs(v - fr.numerator / fr.denominator)
    if d2 < 1e-11 * max(1.0, abs(v)):
        return d2, fr.numerator, fr.denominator
    return d, p, q


def to_hill(vals, r):
    e = lambda q: int(q) if q.denominator == 1 else [q.numerator, q.denominator]
    out = {}
    for f, key in enumerate('uvw'):
        out[key] = [[e(vals[9 * r * f + 9 * t + i]) for i in range(9)] for t in range(r)]
    return out


def exact_check(hill):
    """P11/verify.py: rank, support, 729 exact identities, 200 exact random products."""
    res = verify.check(hill)
    res['valid'] = bool(res['identities'] and res['products'])
    return res


def land(x, r, free=None, tol=1e-22, max_fail=40, wall=150.0, snap=1e-7, polish_tol=1e-14):
    """Exact landing of a numerical solution supported on `free`. Returns (hill or None, info)."""
    t0 = time.time()
    x = np.array(x, float)
    if free is None:
        free = np.abs(x) > 1e-9
    free = free.copy()
    x[~free] = 0.0
    x, f = lm(x, r, free, iters=200)
    if f > polish_tol:
        return None, dict(stage='polish', res2=f)
    x = gauge_normalize(x, r)
    # stage A: direct rounding, then alternating projection (round, LM back onto the pattern variety, renormalise)
    fidx = np.flatnonzero(free)
    xa = x.copy()
    grids = ((1,), (1, 2), (1, 2, 4), (1, 2, 3, 4, 6, 8, 12))
    for k in range(12):
        for grid in grids:
            rat = {}
            for i in fidx:
                cands = [(abs(xa[i] - round(xa[i] * q) / q), int(round(xa[i] * q)), q) for q in grid]
                rat[i] = min(cands)
            xr = np.zeros_like(x)
            for i, (d, p, q) in rat.items():
                xr[i] = p / q
            if res2(xr, r) < 1e-20:
                vals = [F(rat[i][1], rat[i][2]) if i in rat else F(0) for i in range(27 * r)]
                hill = _trim(to_hill(vals, r), vals, r)
                chk = exact_check(hill)
                if chk['valid']:
                    return hill, dict(stage='exact', route='round', rounds=k, grid=grid, secs=time.time() - t0, **chk)
        xa, fa = lm(xr, r, free, iters=40)
        if fa > polish_tol:
            break
        xa = gauge_normalize(xa, r)
    # stage A2: round two factor families to a small grid and solve the third (linear in it) by least squares on the
    # pattern, then recognise it by continued fractions (denominator <= 1000); tried for each choice of solved factor
    hA2 = _factor_solve(x, r, free)
    if hA2 is not None:
        hill, chk = hA2
        return hill, dict(stage='exact', route='factor-solve', secs=time.time() - t0, **chk)
    # stage B (fallback): zero-snap -- set the smallest relative coefficient to 0 while LM keeps the residual at 0, and
    # retry integer rounding after each accepted zero (moves to a boundary point of the pattern variety; any support
    # reduction made here is reported as route 'zero-snap' with the number of zeros)
    xb, fb_mask, nz = x.copy(), free.copy(), 0
    tried = set()
    for _ in range(30):
        if time.time() - t0 > wall / 2:
            break
        P = np.flatnonzero(fb_mask)
        nrm = np.linalg.norm(xb.reshape(3 * r, 9), axis=1)
        rel = np.abs(xb[P]) / np.maximum(nrm[P // 9], 1e-300)
        cands = [int(P[k]) for k in np.argsort(rel) if int(P[k]) not in tried][:1]
        if not cands:
            break
        c = cands[0]
        tried.add(c)
        m2 = fb_mask.copy()
        m2[c] = False
        y = xb.copy()
        y[c] = 0.0
        y, fy = lm(y, r, m2, iters=40)
        if fy > polish_tol:
            continue
        xb, fb_mask, nz = gauge_normalize(y, r), m2, nz + 1
        xr = np.where(fb_mask, np.round(xb), 0.0)
        if res2(xr, r) < 1e-20:
            vals = [F(int(v)) for v in xr]
            hill = _trim(to_hill(vals, r), vals, r)
            chk = exact_check(hill)
            if chk['valid']:
                return hill, dict(stage='exact', route='zero-snap', zeros=nz, secs=time.time() - t0, **chk)
    val = {}
    tabu = set()
    fails = 0
    while True:
        open_idx = [i for i in np.flatnonzero(free) if i not in val]
        if not open_idx:
            break
        cand = sorted((best_rat(x[i], snap) + (i,)) for i in open_idx)
        cand = [(d, p, q, i) for d, p, q, i in cand if (i, p, q) not in tabu]
        if not cand:
            return None, dict(stage='tabu_exhausted', fixed=len(val), fails=fails)
        batch = [c for c in cand if c[0] < snap] or cand[:1]
        xs = x.copy()
        fr = free.copy()
        for i in val:
            fr[i] = False
        for d, p, q, i in batch:
            xs[i] = p / q
            fr[i] = False
        xs2, f2 = lm(xs, r, fr, iters=60)
        if f2 < tol:
            x = xs2
            for d, p, q, i in batch:
                val[i] = F(p, q)
        else:
            fails += 1
            if len(batch) == 1:
                d, p, q, i = batch[0]
                tabu.add((i, p, q))
            else:
                snap /= 100.0
            if fails > max_fail:
                return None, dict(stage='fail', fixed=len(val), fails=fails)
        if time.time() - t0 > wall:
            return None, dict(stage='wall', fixed=len(val), fails=fails)
    vals = [val.get(i, F(0)) for i in range(27 * r)]
    hill = _trim(to_hill(vals, r), vals, r)
    chk = exact_check(hill)
    return (hill if chk['valid'] else None), dict(stage='exact', route='sequential', fails=fails,
                                                  secs=time.time() - t0, **chk)


def _factor_solve(x, r, free, grids=((1,), (1, 2), (1, 2, 4), (1, 2, 3, 4, 6, 8))):
    n9 = 9 * r
    for solved in (2, 0, 1):
        idx_s = np.arange(solved * n9, (solved + 1) * n9)
        for grid in grids:
            xr = x.copy()
            for i in np.flatnonzero(free):
                if not (solved * n9 <= i < (solved + 1) * n9):
                    xr[i] = min((abs(x[i] - round(x[i] * q) / q), round(x[i] * q) / q) for q in grid)[1]
            xr[~free] = 0.0
            fs = free[idx_s]
            J = jac(xr, r)[:, idx_s[fs]]          # residual is affine in the solved factor family
            xr[idx_s] = 0.0
            b = -resid(xr, r)
            sol, *_ = np.linalg.lstsq(J, b, rcond=None)
            xr[idx_s[fs]] = sol
            if res2(xr, r) > 1e-18:
                continue
            vals = []
            for i in range(27 * r):
                if not free[i]:
                    vals.append(F(0))
                elif solved * n9 <= i < (solved + 1) * n9:
                    vals.append(F(float(xr[i])).limit_denominator(1000))
                else:
                    vals.append(F(xr[i]).limit_denominator(64))
            hill = _trim(to_hill(vals, r), vals, r)
            chk = exact_check(hill)
            if chk['valid']:
                return hill, chk
    return None


def _trim(hill, vals, r):
    """drop products with an all-zero factor (they contribute nothing)."""
    U, V, W = split(np.array([float(v) for v in vals]), r)
    keep = [t for t in range(r) if U[t].any() and V[t].any() and W[t].any()]
    if len(keep) < r:
        hill = {k: [hill[k][t] for t in keep] for k in 'uvw'}
    return hill


def hill_to_x(d):
    q = lambda e: e[0] / e[1] if isinstance(e, list) else float(e)
    U, V, W = (np.array([[q(e) for e in row] for row in d[k]]) for k in 'uvw')
    return join(U, V, W), len(d['u'])


def load_start(name):
    path = allowed(os.path.join(P11, 'starts', name + '.json'))
    return hill_to_x(json.load(open(path)))


_H = None


def load_hks(idx):
    global _H
    if _H is None:
        _H = np.load(allowed(HKS))
    s = _H[idx].astype(float)
    return join(s[:, :9], s[:, 9:18], s[:, 18:27]), 23


def hks_supports():
    global _H
    if _H is None:
        _H = np.load(allowed(HKS))
    return (_H != 0).sum(axis=(1, 2))


def product_set(x, r, digits=6):
    """set of rank-one tensors (scale-invariant identity of a scheme up to product order)."""
    out = set()
    for t in range(r):
        U, V, W = split(x, r)
        m = np.einsum('i,j,k->ijk', U[t], V[t], W[t]).ravel()
        if np.abs(m).max() > 1e-9:
            out.add(tuple(np.round(m, digits)))
    return frozenset(out)


def save_scheme(method_id, hill):
    """write P11/schemes/<method_id>_<n>.json with the next unused n (never overwrites)."""
    os.makedirs(SCHEMES, exist_ok=True)
    n = 1
    while True:
        path = os.path.join(SCHEMES, '%s_%d.json' % (method_id, n))
        try:
            with open(path, 'x', newline='\n') as fh:
                json.dump(hill, fh)
            return path
        except FileExistsError:
            n += 1


def dump(name, obj):
    path = os.path.join(OUT, name)
    with open(path, 'w', newline='\n') as fh:
        json.dump(obj, fh, indent=1, default=str)
    return path


class Recorder:
    """collects landings of a run; schemes of support <= 139 or rank <= 22 are saved via save_scheme."""

    def __init__(self, method_id, mode, save=True):
        self.mid, self.mode, self.save = method_id, mode, save
        self.t0, self.c0 = time.time(), time.process_time()
        self.landings, self.events = [], []
        self.seen = set()
        self.best_support, self.best_rank = None, None
        self.saved = []

    def wall(self):
        return time.time() - self.t0

    def event(self, **kw):
        kw['wall'] = round(self.wall(), 1)
        self.events.append(kw)
        print(json.dumps(kw, default=str), flush=True)

    def landed(self, hill, info, label):
        x, r = hill_to_x(hill)
        key = product_set(x, r)
        new = key not in self.seen
        self.seen.add(key)
        rec = dict(label=label, rank=info['rank'], support=info['support'], valid=info['valid'], new_in_run=new)
        if info['valid']:
            if self.best_support is None or (info['rank'], info['support']) < (self.best_rank, self.best_support):
                self.best_support, self.best_rank = info['support'], info['rank']
            if self.save and new and (info['support'] <= 139 or info['rank'] <= 22):
                rec['file'] = save_scheme(self.mid, hill)
                self.saved.append(rec['file'])
        self.landings.append(rec)
        self.event(kind='landing', **rec)
        return rec

    def finish(self, **summary):
        summary.update(method_id=self.mid, mode=self.mode, cpu_seconds=round(time.process_time() - self.c0, 1),
                       wall_seconds=round(self.wall(), 1), best_support=self.best_support, best_rank=self.best_rank,
                       schemes=self.saved, landings=self.landings, events=self.events[-400:])
        p = dump('%s_%s.json' % (self.mid, self.mode), summary)
        print('RESULT', p, flush=True)
        return summary


FRAGMENT = os.path.join(P11, 'fragments', 'slice2.jsonl')


def fragment_append(obj):
    """append ONE json line to the slice-2 fragment (append mode only; existing lines are never touched)."""
    obj = dict(obj)
    obj.setdefault('worker', 'slice2')
    obj.setdefault('ts', time.strftime('%Y-%m-%dT%H:%M:%S'))
    with open(FRAGMENT, 'a', newline='\n', encoding='utf-8') as fh:
        fh.write(json.dumps(obj, default=str) + '\n')


def topk_mask(x, K, thr=1e-12):
    a = np.abs(x)
    m = np.zeros(len(x), bool)
    idx = np.argsort(-a)[:K]
    m[idx] = a[idx] > thr
    return m


def polish_on_support(x, r, K, iters=100):
    """common final stage: keep the K largest-modulus coordinates (after gauge balancing), LM on that support."""
    x = balance(x, r)
    m = topk_mask(x, K)
    y = np.where(m, x, 0.0)
    y, f = lm(y, r, m, iters=iters)
    return y, m, f


def control_starts(rng, sigma):
    xs = [(n,) + load_start(n) for n in C139]
    while True:
        for n, x, r in xs:
            yield '%s+N(%.2f) dense' % (n, sigma), x + rng.normal(0, sigma, x.shape), r


def run_generic(mid, mode, solve, wall, seed=0, control_sigma=0.2, ladder=(139, 138, 137), land_if=1e-14,
                extra=None):
    """control: dense-noise 139 states (all 621 coordinates perturbed, so the support pattern is not given), budget
    K = 139, success = an exactly verified scheme of support <= 139.  scored: allowed starts from start_pool, support
    ladder 139 -> 138 -> 137 continued from the previous rung; exact landing at every rung <= 138."""
    rng = np.random.default_rng(seed)
    rec = Recorder(mid, mode)
    gen = control_starts(rng, control_sigma) if mode == 'control' else start_pool(rng)
    rungs = (139,) if mode == 'control' else ladder
    deadline = time.time() + wall
    stats = dict(attempts=0, numeric_ok={k: 0 for k in rungs}, best_res2={k: None for k in rungs})
    for label, x, r in gen:
        if time.time() > deadline - 5:
            break
        stats['attempts'] += 1
        cur = x
        for K in rungs:
            if time.time() > deadline:
                break
            try:
                cur = solve(cur, r, K, rng, deadline)
            except Exception as exc:  # numerical failure of one attempt is recorded, not fatal
                rec.event(kind='error', label=label, K=K, err=repr(exc)[:200])
                break
            y, m, f = polish_on_support(cur, r, K)
            b = stats['best_res2'][K]
            stats['best_res2'][K] = f if b is None else min(b, f)
            rec.event(kind='attempt', label=label, K=K, res2=float('%.3e' % f), support=int(m.sum()))
            if f > land_if:
                break
            stats['numeric_ok'][K] += 1
            cur = y
            if mode == 'control' or K <= 138:
                hill, info = land(y, r, m)
                if hill is not None:
                    rec.landed(hill, info, label + ' K=%d' % K)
                else:
                    rec.event(kind='land_fail', label=label, K=K, info=info)
                    break
    passed = mode == 'control' and any(l['valid'] and l['support'] <= 139 for l in rec.landings)
    return rec.finish(control_passed=passed, stats=stats, extra=extra or {})


def start_pool(rng, include_hks=True, sigmas=(0.1, 0.3, 0.6), p_random=0.15):
    """endless generator of allowed starting states (label, x, r): perturbed allowed schemes or random states."""
    xs = {n: load_start(n) for n in START_NAMES}
    hks_idx = []
    if include_hks:
        sup = hks_supports()
        hks_idx = list(np.flatnonzero(sup <= 150))
    while True:
        u = rng.random()
        if u < p_random:
            yield 'random', rng.normal(0, 0.6, 27 * 23), 23
            continue
        if hks_idx and u < p_random + 0.35:
            k = int(rng.choice(hks_idx))
            x, r = load_hks(k)
            name = 'hks%d' % k
        else:
            name = START_NAMES[int(rng.integers(len(START_NAMES)))]
            x, r = xs[name]
        s = float(rng.choice(sigmas))
        yield '%s+N(%.2f)' % (name, s), x + rng.normal(0, s, x.shape), r
