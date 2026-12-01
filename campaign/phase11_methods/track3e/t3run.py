"""t3run.py -- run ONE registered configuration of the sub-method track 3e (T21.cN .. T30.cN).

Usage: python t3run.py CONFIG_ID
Sequence: (1) append the registration line (declared config, budget, control) to fragments/track3_T21_T30.jsonl;
(2) positive control with the configuration's own parameters; (3) scored run; (4) P11/verify.py command line on every
saved scheme; (5) append the result line.  One core: BLAS threads are pinned to 1, the pattern-solver worker runs only
while the main process waits for it.
"""
import os
import sys

for _k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_k] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'slice2'))

import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import numpy as np  # noqa: E402

import t3lib as L  # noqa: E402
from t3lib import (Recorder3, land2, run_ladder, start_gen, control_gen, load_start, load_hks, hks_supports, split,  # noqa: E402
                   join, lm, res2, support, polish_on_support, START_NAMES, C139)
import T21_iht_als as M21  # noqa: E402
import T22_admm_l1 as M22  # noqa: E402
import T23_grouplasso_fista as M23  # noqa: E402
import T24_cmaes_gauge as M24  # noqa: E402
import T25_random_pattern_lm as M25  # noqa: E402
import T26_path_tracking as M26  # noqa: E402
import T27_mpcc_auglag as M27  # noqa: E402
import T28_dca_topk as M28  # noqa: E402
import T29_barrier_ipm as M29  # noqa: E402
import T30_frank_wolfe_atoms as M30  # noqa: E402

BILR = [n for n in START_NAMES if n.startswith('bilr')]
PS = None   # set in main (pattern-solver worker)


def _land(x, r, mask):
    return land2(x, r, mask, PS)


# monkeypatch the parents' landing call so that their descend()/finish() use land2
M26.land = _land
M30.land = _land


# ------------------------------------------------------------------------------------------- ladder-type methods
def ladder_method(solve_fn, start_kw, ladder, land_rungs, ctrl_sigma=0.2, per_attempt=None):
    def run(mid, mode, wall, seed):
        rng = np.random.default_rng(seed)
        rec = Recorder3(mid, mode)
        if mode == 'control':
            st = run_ladder(rec, solve_fn, wall, control_gen(rng, ctrl_sigma), (139,), (139,), PS, rng,
                            per_attempt=per_attempt)
            passed = any(l['valid'] and l['support'] <= 139 for l in rec.landings)
            what = ('dense N(0,%.2f^2) noise on all 621 coordinates of each 139 class (pattern not given), K=139, '
                    'this configuration\'s solver and landing: %d attempts, residual 0 in %d, exact landings %d '
                    '(routes %s), land failures %d') % (ctrl_sigma, st['attempts'], st['numeric_ok'][139],
                                                         st['landed'][139], _routes(rec), st['land_fail'][139])
        else:
            st = run_ladder(rec, solve_fn, wall, start_gen(rng, **start_kw), ladder, land_rungs, PS, rng,
                            per_attempt=per_attempt)
            passed, what = None, None
        return rec, dict(stats=st, control_passed=passed, control_what=what)
    return run


def _routes(rec):
    from collections import Counter
    return dict(Counter(str(l.get('route')) for l in rec.landings))


def t29_solve(x, r, K, rng, deadline, lam=0.01, shrink=0.1, its=12, rounds=1):
    x = M29.balance(np.array(x, float), r)
    p = np.maximum(x, 0) + 0.01
    q = np.maximum(-x, 0) + 0.01
    w = np.ones_like(x)
    for _ in range(rounds):
        if time.time() > deadline:
            break
        p, q = M29.newton_round(p, q, r, lam, w, deadline, mu0=1e-3, mu_min=1e-9, shrink=shrink, its=its)
        x = p - q
        w = 1.0 / (np.abs(x) + 0.05)
        w /= w.mean()
    return p - q


def t22_solve(x, r, K, rng, deadline):
    lam = float(rng.choice([0.003, 0.03]))
    return M22.solve(x, r, K, rng, deadline, rho=2.0, lam=lam)


def t28_solve(x, r, K, rng, deadline):
    return M28.solve(x, r, K, rng, deadline, outer=60, lam0=0.002, grow=1.2)


# ------------------------------------------------------------------------------------------------------ T23 (rank 22)
def t23_run(mid, mode, wall, seed, lam1=0.0, grow=1.05):
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    gen = start_gen(np.random.default_rng(seed + 1), names=['laderman'] + BILR, hks_range=(151, 186), p_random=0.25,
                    p_hks=0.4, sigmas=(0.05, 0.1, 0.2))
    best = dict(res2=None)
    att = removed = zero = 0
    while time.time() < deadline - 10:
        att += 1
        if mode == 'control':
            name = C139[(att - 1) % 4]
            x0, r0 = load_start(name)
            t = int(rng.integers(r0))
            x, r = M23.split_product(x0, r0, rng, t)
            x = x + rng.normal(0, 0.05, x.shape)
            label = '%s split product %d +N(0.05)' % (name, t)
        else:
            label, x, r = next(gen)
        xr, t = M23.fista_remove(x, r, rng, deadline, lam1=lam1, grow=grow)
        if t is None:
            rec.event(kind='attempt', label=label, removed=None)
            continue
        removed += 1
        x2, r2 = M23.drop(xr, r, t)
        x2, f = lm(x2, r2, None, iters=300)
        if best['res2'] is None or f < best['res2']:
            best = dict(res2=float(f), label=label, rank=r2, maxabs=float(np.abs(x2).max()))
        rec.event(kind='attempt', label=label, removed=int(t), rank=r2, res2=float('%.3e' % f))
        if f < 1e-14:
            zero += 1
            for K in ([139, 150, 170] if r2 == 23 else [137, 150, 200, 27 * r2]):
                y, m, fk = polish_on_support(x2, r2, K)
                if fk < 1e-14:
                    hill, info = land2(y, r2, m, PS)
                    if hill is not None:
                        rec.landed(hill, info, label + ' K=%d' % K)
                        break
                    rec.event(kind='land_fail', label=label, K=K, info=info)
    st = dict(attempts=att, removed=removed, residual_zero=zero, best=best)
    passed = what = None
    if mode == 'control':
        passed = any(l['valid'] and l['rank'] == 23 and l['support'] <= 139 for l in rec.landings)
        what = ('valid 24-product states (one product of a 139 class split along w) + N(0,0.05^2), group lasso with '
                'lam1=%g, grow=%g: %d attempts, one product removed in %d, residual 0 after refit in %d, exact '
                'landings %d (supports %s, routes %s)') % (lam1, grow, att, removed, zero, len(rec.landings),
                                                          sorted(l['support'] for l in rec.landings), _routes(rec))
    return rec, dict(stats=st, control_passed=passed, control_what=what)


# ------------------------------------------------------------------------------------------- T24 (random gauges)
def t24_run(mid, mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    jobs = []
    if mode == 'control':
        for rep in range(30):
            for n in C139:
                x0, r = load_start(n)
                X, Y, Z = M24.rand_int_gauge(rng)
                xg = M24.apply_gauge(x0, r, X, Y, Z)
                jobs.append(('%s gauge-raised to %d' % (n, support(xg, 1e-9)), xg, r, 0.0))
    else:
        base = [(n,) + load_start(n) for n in START_NAMES]
        sup = hks_supports()
        base += [('hks%d(s%d)' % (k, sup[k]),) + load_hks(int(k)) for k in np.argsort(sup, kind='stable')[:20]]
        for rep in range(40):
            order = rng.permutation(len(base))
            for i in order:
                lab, x, r = base[i]
                jobs.append((lab, x, r, float(rng.choice([0.25, 0.5]))))
    best_num = {}
    n_att = 0
    for lab, x, r, s in jobs:
        if time.time() > deadline - 20:
            break
        n_att += 1
        th0 = np.zeros(27) if s == 0.0 else rng.normal(0, s, 27)
        y, mask = M24.sparsify(x, r, rng, th0, deadline)
        s0, s1 = support(x, 1e-9), int(mask.sum())
        best_num[lab] = min(best_num.get(lab, 9999), s1)
        rec.event(kind='attempt', label=lab, gauge_sigma=s, support_in=s0, support_numeric=s1)
        if s1 <= 140:
            hill, info = land2(y, r, mask, PS)
            if hill is not None:
                rec.landed(hill, info, '%s gauge sigma %.2f' % (lab, s))
            else:
                rec.event(kind='land_fail', label=lab, info=info)
    st = dict(attempts=n_att, best_numeric_support=best_num)
    passed = what = None
    if mode == 'control':
        passed = any(l['valid'] and l['support'] <= 139 for l in rec.landings)
        what = ('the four 139 classes under random integer gauges (two +-1 shears per slot, support raised), CMA-ES '
                'from the identity, landing land2: %d states, numeric supports reached %s, exact landings %d (supports '
                '%s)') % (n_att, sorted(best_num.values()), len(rec.landings),
                          sorted(l['support'] for l in rec.landings))
    return rec, dict(stats=st, control_passed=passed, control_what=what)


# ------------------------------------------------------------------------------------------- T25 (random patterns)
def admissible(mask, r):
    mu, mv, mw = split(mask.astype(float), r)
    if not ((mu.sum(1) > 0) & (mv.sum(1) > 0) & (mw.sum(1) > 0)).all():
        return False
    C = np.einsum('ti,tj,tk->ijk', mu, mv, mw)
    tg = L.T > 0
    return bool(np.all(C[tg] >= 1) and not np.any(C[~tg] == 1))


def _cells(mask, r):
    mu, mv, mw = split(mask.astype(float), r)
    return mu, mv, mw, np.einsum('ti,tj,tk->ijk', mu, mv, mw)


TG = L.T > 0


def repair(m, r, rng, maxdepth=16):
    """make a pattern admissible by dropping, for a random zero cell with exactly one term, one random coordinate of
    that term; None if a target cell loses its last term or a product loses a factor."""
    for _ in range(maxdepth):
        mu, mv, mw, C = _cells(m, r)
        if not ((mu.sum(1) > 0) & (mv.sum(1) > 0) & (mw.sum(1) > 0)).all():
            return None
        if np.any(C[TG] < 1):
            return None
        bad = np.argwhere((C == 1) & ~TG)
        if len(bad) == 0:
            return m
        i, j, k = bad[int(rng.integers(len(bad)))]
        ts = np.flatnonzero((mu[:, i] > 0) & (mv[:, j] > 0) & (mw[:, k] > 0))
        t = int(ts[0])
        f = int(rng.integers(3))
        c = 9 * r * f + 9 * t + (i, j, k)[f]
        m = m.copy()
        m[c] = False
    return None


def admissible_pattern(base_mask, r, size, k, rng, tries=200, min_size=128):
    """random admissible pattern near base_mask: k admissible outside additions, then random drops each followed by
    the repair closure, until the size is <= size (accepted down to min_size)."""
    m = base_mask.copy()
    outside = np.flatnonzero(~m)
    added = att = 0
    while added < k and att < 100:
        att += 1
        c = int(rng.choice(outside))
        if m[c]:
            continue
        m2 = m.copy()
        m2[c] = True
        m2 = repair(m2, r, rng)
        if m2 is not None and m2[c]:
            m, added = m2, added + 1
    for _ in range(tries):
        if m.sum() <= size:
            break
        c = int(rng.choice(np.flatnonzero(m)))
        m2 = m.copy()
        m2[c] = False
        m2 = repair(m2, r, rng)
        if m2 is not None and m2.sum() >= min_size:
            m = m2
    if m.sum() > size or not admissible(m, r):
        return None
    return m


def t25_run(mid, mode, wall, seed, sampler='parent', sizes=(137, 138), hks_max=146):
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    bases = [(n,) + load_start(n) for n in (C139 if mode == 'control' else START_NAMES)]
    if mode == 'scored':
        sup = hks_supports()
        bases += [('hks%d' % kk,) + load_hks(int(kk)) for kk in np.flatnonzero(sup <= hks_max)]
    n_pat = n_rej = n_zero = 0
    best = dict(res2=np.inf)
    by_size = {}
    while time.time() < deadline - 5:
        name, xb, r = bases[int(rng.integers(len(bases)))]
        bm = np.abs(xb) > 0
        if mode == 'control':
            m = bm.copy()
            m[rng.choice(np.flatnonzero(~bm), 2, replace=False)] = True
            k, size = 2, int(m.sum())
            f, x = M25.try_pattern(m, r, np.zeros_like(xb), rng, deadline)
        else:
            k = int(rng.integers(0, 4))
            size = int(rng.choice(sizes))
            if sampler == 'parent':
                m = M25.random_pattern(bm, r, size, k, rng)
                ok = m is not None and M25.covered(m, r)
            else:
                m = admissible_pattern(bm, r, size, k, rng)
                ok = m is not None
            if not ok:
                n_rej += 1
                continue
            f, x = M25.try_pattern(m, r, xb, rng, deadline)
        n_pat += 1
        bs = by_size.setdefault(size, [0, np.inf])
        bs[0] += 1
        bs[1] = min(bs[1], float(f))
        if f < best['res2']:
            best = dict(res2=float(f), base=name, k=k, size=size)
        if n_pat % 25 == 0:
            rec.event(kind='progress', patterns=n_pat, rejected=n_rej, best=best)
        if f < 1e-14:
            n_zero += 1
            hill, info = land2(x, r, m, PS)
            if hill is not None:
                rec.landed(hill, info, '%s pattern k=%d size=%d' % (name, k, size))
            else:
                rec.event(kind='land_fail', base=name, info=info)
    st = dict(patterns_solved_by_lm=n_pat, patterns_rejected=n_rej, residual_zero=n_zero, best=best,
              by_size={str(a): [b[0], b[1]] for a, b in by_size.items()})
    passed = what = None
    if mode == 'control':
        passed = any(l['valid'] and l['support'] <= 141 for l in rec.landings)
        what = ('full pattern of each 139 class plus 2 random extra positions (141 coordinates), random N(0,0.5^2) '
                'and N(0,1) values, LM then land2: %d patterns, residual 0 in %d, exact landings %d (supports %s, '
                'routes %s)') % (n_pat, n_zero, len(rec.landings), sorted(l['support'] for l in rec.landings),
                                 _routes(rec))
    return rec, dict(stats=st, control_passed=passed, control_what=what)


# ------------------------------------------------------------------------------------------- T26 (path tracking)
def t26_run(mid, mode, wall, seed, variant='raised', m_set=8, sub=75):
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    if mode == 'control':
        bases = [(n,) + load_start(n) for n in C139]
    elif variant == 'raised':
        sup = hks_supports()
        bases = [(n,) + load_start(n) for n in START_NAMES]
        bases += [('hks%d' % k,) + load_hks(int(k)) for k in np.flatnonzero(sup <= 150)]
    else:
        sup = hks_supports()
        bases = [('hks%d(s%d)' % (k, sup[k]),) + load_hks(int(k)) for k in np.flatnonzero((sup >= 151) & (sup <= 186))]
    results = []
    it = 0
    while time.time() < deadline - 10:
        if mode == 'control':
            name, x0, r = bases[it % len(bases)]
        else:
            name, x0, r = bases[int(rng.integers(len(bases)))]
        it += 1
        if mode == 'control' or variant == 'raised':
            ns = 1 if mode == 'control' else int(rng.integers(1, 4))
            X, Y, Z = M26.shear_gauge(rng, 0.5, n_slots=ns)
            x = M24.apply_gauge(x0, r, X, Y, Z)
            label = '%s shear-raised (%d slot%s)' % (name, ns, 's' if ns > 1 else '')
        else:
            x = x0.copy()
            label = name
        s0 = support(x, 1e-12)
        best = M26.descend(x, r, rec, label, min(deadline, time.time() + (90 if mode == 'control' else sub)), rng,
                           land_at=139, m=m_set)
        results.append((label, s0, best))
        rec.event(kind='attempt', label=label, support_in=s0, support_reached=best)
    st = dict(attempts=len(results), min_reached=min((b for _, _, b in results), default=None),
              reductions=sum(1 for _, a, b in results if b < a), results=results[-100:])
    passed = what = None
    if mode == 'control':
        passed = any(l['valid'] and l['support'] <= 139 for l in rec.landings)
        what = ('each 139 class under one random real shear in one slot (support raised), descent with set size %d, '
                'landing land2: %d descents, supports in -> reached %s, exact landings %d (supports %s)') % (
            m_set, len(results), [(a, b) for _, a, b in results], len(rec.landings),
            sorted(l['support'] for l in rec.landings))
    return rec, dict(stats=st, control_passed=passed, control_what=what)


# ------------------------------------------------------------------------------------------- T30 (Frank-Wolfe)
def t30_run(mid, mode, wall, seed, budget=138, m_range=(6, 10), hks_range=(147, 170)):
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    if mode == 'control':
        bases = [(nm,) + load_start(nm) for nm in C139]
    else:
        sup = hks_supports()
        bases = [(nm,) + load_start(nm) for nm in START_NAMES]
        idx = np.flatnonzero((sup >= hks_range[0]) & (sup <= hks_range[1]))
        bases += [('hks%d(s%d)' % (k, sup[k]),) + load_hks(int(k)) for k in rng.choice(idx, 400, replace=False)]
    n = 0
    best = dict(res2=np.inf)
    while time.time() < deadline - 10:
        n += 1
        nm, x0, r0 = bases[(n - 1) % len(bases)] if mode == 'control' else bases[int(rng.integers(len(bases)))]
        m_rm = 4 if mode == 'control' else int(rng.integers(m_range[0], m_range[1]))
        rm = rng.choice(r0, m_rm, replace=False)
        keep = [t for t in range(r0) if t not in rm]
        U, V, W = split(x0, r0)
        xf = join(U[keep], V[keep], W[keep])
        bud = 139 if mode == 'control' else budget
        x, r, f = M30.build(xf, len(keep), m_rm, bud, rng, min(deadline, time.time() + 90))
        if x is None:
            continue
        f2 = M30.finish(x, r, rec, '%s minus %d' % (nm, m_rm), bud)
        if f2 < best['res2']:
            best = dict(res2=float(f2), label='%s minus %d' % (nm, m_rm))
    st = dict(attempts=n, best=best)
    passed = what = None
    if mode == 'control':
        passed = any(l['valid'] and l['support'] <= 139 and l['rank'] <= 23 for l in rec.landings)
        what = ('re-completion of each 139 class with 4 random products removed, budget 139, landing land2: %d '
                'attempts, exact landings %d (supports %s)') % (n, len(rec.landings),
                                                               sorted(l['support'] for l in rec.landings))
    return rec, dict(stats=st, control_passed=passed, control_what=what)


def t29_solve_lam003(x, r, K, rng, deadline):
    return t29_solve(x, r, K, rng, deadline, lam=0.003)


def t30b_run(mid, mode, wall, seed):
    """from-nothing FW (rank 23, support cap 138, 150 s per build, 80 LMO starts) alternating with re-completion of
    Laderman / BILR schemes with 10-12 products removed at budget 138; control as parent T30."""
    if mode == 'control':
        return t30_run(mid, mode, wall, seed)
    rng = np.random.default_rng(seed)
    rec = Recorder3(mid, mode)
    deadline = time.time() + wall
    bases = [(nm,) + load_start(nm) for nm in ['laderman'] + BILR]
    lmo0 = M30.lmo
    M30.lmo = lambda G, cap, rng_, starts=80, sweeps=12: lmo0(G, cap, rng_, starts=starts, sweeps=sweeps)
    n = 0
    best = dict(res2=np.inf)
    while time.time() < deadline - 10:
        n += 1
        if n % 2 == 1:
            x, r, f = M30.build(None, 0, 23, 138, rng, min(deadline, time.time() + 150), rounds=120)
            label = 'from nothing'
        else:
            nm, x0, r0 = bases[int(rng.integers(len(bases)))]
            m_rm = int(rng.integers(10, 13))
            rm = rng.choice(r0, m_rm, replace=False)
            keep = [t for t in range(r0) if t not in rm]
            U, V, W = split(x0, r0)
            x, r, f = M30.build(join(U[keep], V[keep], W[keep]), len(keep), m_rm, 138, rng,
                                min(deadline, time.time() + 120))
            label = '%s minus %d' % (nm, m_rm)
        if x is None:
            continue
        f2 = M30.finish(x, r, rec, label, 138)
        if f2 < best['res2']:
            best = dict(res2=float(f2), label=label, fw_res2=float(f))
    M30.lmo = lmo0
    return rec, dict(stats=dict(attempts=n, best=best), control_passed=None, control_what=None)


# ------------------------------------------------------------------------------------------------- configurations
LANDTXT = ('exact landing land2 (t3lib): the support pattern of the numerical solution goes to the Phase-10 exact pattern '
           'solver (signs over F_2, torus, Groebner with nonvanishing; 60 s timeout), then the slice-2 library '
           's2lib.land (rounding, factor-solve, zero-snap, sequential), then a zero-snap boundary walk with the pattern '
           'solver after each zero')
DENSE_CTRL = ('dense-noise recovery: each 139 class + N(0,0.2^2) on all 621 coordinates (pattern not given), K=139, the '
              'configuration\'s own solver parameters and land2; pass = an exactly verified (P11/verify.py) scheme of '
              'support <= 139 within the control wall')
HKS_HI = 'hks_all.npy schemes of support 151-186 (16,179 schemes; parent runs used only support <= 150 / <= 146)'

CONFIGS = {
    'T25.c1': dict(
        parent='T25', fn=lambda mid, mode, wall, seed: t25_run(mid, mode, wall, seed, 'parent', (137, 138), 146),
        control_min=5, scored_min=12, seed=2511,
        config='parent algorithm and parent pattern sampler unchanged (drop/add k=0..3 positions, coverage test, LM '
               'from base+N(0,0.1^2) and N(0,1)); NEW: ' + LANDTXT + '; pattern sizes 137 AND 138 (budget-138 rung '
               'added, parent sampled 137 only); seed 2511',
        start='patterns derived from the 13 P11/starts schemes and hks_all.npy schemes of support <= 146',
        control='as parent T25: full pattern of each 139 class + 2 random extra positions (141 coordinates), values '
                'not given (random N(0,0.5^2)/N(0,1)); pass = LM residual 0 and an exactly verified scheme of support '
                '<= 141 within the control wall'),
    'T27.c1': dict(
        parent='T27', fn=ladder_method(M27.solve, dict(), (139, 138, 137), (139, 138, 137)),
        control_min=5, scored_min=12, seed=2711,
        config='parent MPCC augmented Lagrangian unchanged (s0=0, rho0=0.1, 25 outer, L-BFGS-B 200 inner); NEW: '
               + LANDTXT + '; landing at every rung 139/138/137 (parent landed only at <=138), support-139 landings '
               'kept as diagnostics (<=5 saved if not a start pattern); seed 2711',
        start='parent pool: P11/starts (13 rank-23), hks_all.npy support <= 150, random N(0,0.6^2); scheme starts + '
              'N(0,s^2), s in {0.1,0.3,0.6}; ladder 139 -> 138 -> 137',
        control=DENSE_CTRL),
    'T29.c1': dict(
        parent='T29', fn=ladder_method(t29_solve, dict(), (139, 138, 137), (139, 138, 137), per_attempt=240),
        control_min=5, scored_min=12, seed=2911,
        config='log-barrier interior point on reweighted l1 with a faster barrier schedule: mu 1e-3 -> 1e-9 by factor '
               '0.1 (parent 0.3), 12 Newton steps per mu level (parent 25), ONE reweighting round (parent 2), lam '
               '0.01, Levenberg-damped Gauss-Newton block as parent; NEW: ' + LANDTXT + '; landing at every rung; '
               'per-attempt cap 240 s; seed 2911',
        start='parent pool: P11/starts, hks_all.npy support <= 150, random; + N(0,s^2), s in {0.1,0.3,0.6}; ladder '
              '139 -> 138 -> 137',
        control=DENSE_CTRL),
    'T24.c1': dict(
        parent='T24', fn=t24_run, control_min=4, scored_min=13, seed=2411,
        config='parent CMA-ES gauge sparsifier unchanged (cancellation penalty, cond <= 1e3, eps 0.3 -> 0.001); '
               'scored run consists ONLY of the random-gauge restarts the parent declared but never reached: every '
               'job starts CMA-ES at a random gauge X,Y,Z = I + N(0,s^2), s in {0.25,0.5}; landing (land2) whenever '
               'the numeric support is <= 140; seed 2411',
        start='the 13 P11/starts schemes and the 20 lowest-support hks_all.npy schemes (139-143), random order, each '
              'from fresh random gauges',
        control='as parent T24 try 2: the four 139 classes under random integer gauges (two +-1 shears per slot, '
                'support raised), CMA-ES from the identity; pass = an exactly verified scheme of support <= 139'),
    'T26.c1': dict(
        parent='T26', fn=lambda mid, mode, wall, seed: t26_run(mid, mode, wall, seed, 'raised', 8, 75),
        control_min=4.5, scored_min=12.5, seed=2611,
        config='parent path tracker unchanged (set size 8, tangent predictor, Gauss-Newton corrector); scored run '
               'consists ONLY of the shear-raised descents the parent declared but did not reach: every start is '
               'raised by 1-3 random real shears (size 0.25-0.75, random slots) before the descent; 75 s per descent; '
               'NEW: ' + LANDTXT + ' at every support <= 139 reached; seed 2611',
        start='13 P11/starts schemes and hks_all.npy schemes of support <= 150, each under fresh random real shears',
        control='as parent T26: each 139 class under one random real shear in one slot (support raised), descent '
                'along the raised pattern variety; pass = an exactly verified scheme of support <= 139'),
    'T21.c1': dict(
        parent='T21', fn=ladder_method(M21.solve, dict(names=['laderman'] + BILR, hks_range=(151, 186),
                                                       p_random=0.15, p_hks=0.6, sigmas=(0.05, 0.1)),
                                       (139, 138, 137), (139, 138, 137)),
        control_min=4, scored_min=13, seed=2111,
        config='parent IHT-ALS unchanged (decay 0.99, 600 iterations, 3 inner masked sweeps); NEW: current exact '
               'landing (' + LANDTXT + ') at every rung 139/138/137; starts outside the parent pool: ' + HKS_HI +
               ', Laderman and the six BILR schemes, small noise s in {0.05,0.1}, 15% random states; seed 2111',
        start=HKS_HI + '; P11/starts laderman, bilr_*; random N(0,0.6^2); ladder 139 -> 138 -> 137',
        control=DENSE_CTRL),
    'T22.c1': dict(
        parent='T22', fn=ladder_method(t22_solve, dict(names=START_NAMES, hks_range=(151, 186), p_random=0.3,
                                                       p_hks=0.4, sigmas=(0.1, 0.3)),
                                       (139, 138, 137), (139, 138, 137)),
        control_min=4, scored_min=13, seed=2211,
        config='ADMM l1 splitting with other penalties and step: lam drawn per attempt from {0.003, 0.03} (parent '
               'fixed 0.01), rho 2.0 (parent 1.0); NEW: ' + LANDTXT + ' at every rung; starts: all P11/starts, '
               + HKS_HI + ', 30% random states; seed 2211',
        start='P11/starts (13), ' + HKS_HI + ', random N(0,0.6^2); + N(0,s^2), s in {0.1,0.3}; ladder 139->138->137',
        control=DENSE_CTRL + ' (lam drawn from {0.003,0.03}, rho 2)'),
    'T23.c1': dict(
        parent='T23', fn=lambda mid, mode, wall, seed: t23_run(mid, mode, wall, seed, lam1=0.0, grow=1.05),
        control_min=4, scored_min=13, seed=2311,
        config='group-lasso FISTA with pure group penalty (lam1 = 0, parent 1e-3) and faster continuation (lam_g x1.05 '
               'every 5 iterations, parent 1.03), LM refit 300 iterations; NEW: ' + LANDTXT + '; rank-22 target from '
               'starts outside the parent pool (Laderman, BILR, ' + HKS_HI + ', random); seed 2311',
        start='rank-23: P11/starts laderman and bilr_* + N(0,s^2) s in {0.05,0.1,0.2}, ' + HKS_HI + ', random '
              'N(0,0.6^2); target rank 22 (any support)',
        control='as parent T23 with this configuration\'s penalties: one product of each 139 class split along w '
                '(valid 24-product state) + N(0,0.05^2); pass = one product removed and an exactly verified rank-23 '
                'scheme of support <= 139'),
    'T27.c2': dict(
        parent='T27', fn=ladder_method(lambda x, r, K, rng, dl: M27.solve(x, r, K, rng, dl, outer=40, rho0=1.0, inner=150),
                                       dict(names=START_NAMES, hks_range=(151, 186), p_random=0.2, p_hks=0.5,
                                            sigmas=(0.05, 0.15)),
                                       (139, 138, 137), (139, 138, 137)),
        control_min=4, scored_min=13, seed=2721,
        config='MPCC augmented Lagrangian with other penalty settings: rho0 = 1.0 (parent 0.1), 40 outer iterations '
               '(parent 25), L-BFGS-B 150 inner (parent 200), s0 = 0; landing land2 at every rung; starts outside the '
               'parent pool: ' + HKS_HI + ' with small noise s in {0.05,0.15}, all P11/starts, 20% random; seed 2721',
        start='P11/starts (13), ' + HKS_HI + ', random N(0,0.6^2); ladder 139 -> 138 -> 137',
        control=DENSE_CTRL + ' (rho0 = 1.0, 40 outer)'),
    'T26.c2': dict(
        parent='T26', fn=lambda mid, mode, wall, seed: t26_run(mid, mode, wall, seed, 'unraised_hi', 4, 60),
        control_min=4, scored_min=13, seed=2621,
        config='path tracking with vanishing-set size 4 (parent 8) on UNRAISED integer-collection schemes of support '
               '151-186 (larger pattern varieties than the parent\'s support <= 150 starts, which were all blocked); '
               '60 s per descent; landing land2 at every support <= 139 reached; seed 2621',
        start=HKS_HI + ', as given (no gauge raise)',
        control='as parent T26 with set size 4: each 139 class under one random real shear in one slot, descent; '
                'pass = an exactly verified scheme of support <= 139'),
    'T28.c1': dict(
        parent='T28', fn=ladder_method(t28_solve, dict(names=START_NAMES, hks_range=(151, 186), p_random=0.2,
                                                       p_hks=0.45, sigmas=(0.05, 0.2)),
                                       (138, 137), (138, 137)),
        control_min=4, scored_min=13, seed=2811,
        config='DCA top-k with slower penalty continuation (lam0 0.002, x1.2 per outer step, 60 outer; parent 0.005, '
               'x1.4, 40) and the support budget applied directly at 138 then 137 (no 139 rung); starts include '
               + HKS_HI + '; landing land2; seed 2811',
        start='P11/starts (13), ' + HKS_HI + ', random; + N(0,s^2), s in {0.05,0.2}; ladder 138 -> 137',
        control=DENSE_CTRL + ' (DCA with this configuration\'s lam schedule)'),
    'T30.c1': dict(
        parent='T30', fn=lambda mid, mode, wall, seed: t30_run(mid, mode, wall, seed, 138, (6, 10), (147, 170)),
        control_min=4, scored_min=13, seed=3011,
        config='Frank-Wolfe re-completion at budget 138 (parent 137) with m in {6..9} products removed (parent 5-8), '
               'bases: P11/starts and 400 random hks_all.npy schemes of support 147-170 (parent: support <= 146); no '
               'from-nothing runs; landing land2; seed 3011',
        start='P11/starts (13) and 400 hks_all.npy schemes of support 147-170, m in {6,7,8,9} random products removed',
        control='as parent T30: re-completion of each 139 class with 4 random products removed, budget 139; pass = an '
                'exactly verified rank-23 scheme of support <= 139'),
    'T29.c2': dict(
        parent='T29', fn=ladder_method(t29_solve_lam003, dict(names=['laderman', 'hks142_C01', 'hks142_nonperfect'] + BILR,
                                                              hks_range=(151, 186), p_random=0.15, p_hks=0.55,
                                                              sigmas=(0.05, 0.1)),
                                       (139, 138, 137), (139, 138, 137), per_attempt=240),
        control_min=4, scored_min=13, seed=2921,
        config='barrier interior point with the fast schedule of T29.c1 and a smaller l1 weight lam = 0.003 (parent '
               'and T29.c1: 0.01); starts outside the parent pool: ' + HKS_HI + ', Laderman, BILR, the two 142s, small '
               'noise s in {0.05,0.1}; landing land2 at every rung; seed 2921',
        start=HKS_HI + '; P11/starts laderman, bilr_*, hks142_*; random; ladder 139 -> 138 -> 137',
        control=DENSE_CTRL + ' (lam = 0.003, fast schedule)'),
    'T30.c2': dict(
        parent='T30', fn=t30b_run, control_min=4, scored_min=13, seed=3021,
        config='Frank-Wolfe with a stronger oracle (80 LMO starts, parent 40) alternating (a) from-nothing builds at '
               'rank 23, support cap 138, 120 rounds / 150 s each, and (b) re-completion of Laderman and the six BILR '
               'schemes with 10-12 products removed at budget 138 (parent: 5-8 removed, budget 137, sparse bases); '
               'landing land2; seed 3021',
        start='nothing (a); P11/starts laderman, bilr_* with 10-12 products removed (b)',
        control='as parent T30: re-completion of each 139 class with 4 random products removed, budget 139; pass = an '
                'exactly verified rank-23 scheme of support <= 139'),
}
ALGO = {'T21': 'iterative hard thresholding ALS', 'T22': 'ADMM on the l1-penalised Brent least squares',
        'T23': 'group-lasso FISTA on whole products (rank 22)', 'T24': 'CMA-ES over GL3(R)^3 gauges',
        'T25': 'random-pattern Levenberg-Marquardt', 'T26': 'path tracking on pattern varieties',
        'T27': 'augmented Lagrangian on an MPCC formulation', 'T28': 'DCA with the top-k norm',
        'T29': 'log-barrier interior point on reweighted l1', 'T30': 'Frank-Wolfe over sparse rank-one atoms'}


def main(cid):
    global PS
    cfg = CONFIGS[cid]
    budget = dict(wall_minutes=cfg['control_min'] + cfg['scored_min'], control_wall_minutes=cfg['control_min'],
                  scored_wall_minutes=cfg['scored_min'], cores=1, seeds=[cfg['seed']],
                  note='landing of a numerical solution found just before a deadline may overrun by <= 2.5 min')
    L.frag_append(dict(track='submethod', method_id=cid, parent=cfg['parent'], algorithm=ALGO[cfg['parent']],
                       config=cfg['config'], start=cfg['start'], independent=True, budget=budget,
                       positive_control=cfg['control'], closest_previous=cfg['parent'] + ' (parent run, slice 2)',
                       code='track3e/t3run.py %s (t3lib.py)' % cid, outcome='registered'))
    PS = L.PSWorker()
    c_all0 = time.process_time()
    L.start_pattern_keys()
    out = dict(method_id=cid)
    try:
        rc, xc = cfg['fn'](cid, 'control', 60 * cfg['control_min'], cfg['seed'])
        out['control'] = dict(rc.summary(), **xc)
        cpu_c = rc.summary()['cpu_seconds']
        ps_c = PS.stats()
        rs, xs = cfg['fn'](cid, 'scored', 60 * cfg['scored_min'], cfg['seed'] + 1)
        out['scored'] = dict(rs.summary(), **xs)
        out['pattern_solver_worker'] = PS.stats()
        err = None
    except Exception:  # noqa: BLE001
        err = traceback.format_exc()
        out['error'] = err
        rs, xs, cpu_c, ps_c = None, None, None, PS.stats()
    PS.close()
    cpu_main = time.process_time() - c_all0
    path = os.path.join(L.OUT, '%s.json' % cid)
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1, default=str)
    saved = rs.saved if rs is not None else []
    ver = L.verify_files(saved)
    allv = all(v.get('valid') for v in ver) and len(ver) == len(saved)
    if err is not None:
        line = dict(track='submethod', method_id=cid, parent=cfg['parent'], outcome='not_runnable',
                    best_support=None, best_rank=None,
                    positive_control=dict(passed=bool(out.get('control', {}).get('control_passed')),
                                          what=str(out.get('control', {}).get('control_what'))),
                    cpu_seconds=round(cpu_main + PS.cpu, 1), schemes=[], verified=False, points=0,
                    files=['track3e/out/%s.json' % cid, 'track3e/out/%s.log' % cid], notes='run error: ' + err[-600:])
        L.frag_append(line)
        return
    cpass = bool(out['control']['control_passed'])
    sc = out['scored']
    bs, br = sc['best_support'], sc['best_rank']
    if br is not None and br <= 22:
        outcome = 'hit_rank22'
    elif bs is not None and br == 23 and bs <= 137:
        outcome = 'hit137'
    elif bs is not None and br == 23 and bs == 138:
        outcome = 'support138_unclassified'
    elif bs is not None:
        outcome = 'best_support_%d' % bs
    else:
        outcome = 'timeout'
    if not cpass and outcome in ('timeout',) or (not cpass and outcome.startswith('best_support')):
        outcome = 'control_failed' if outcome == 'timeout' else outcome
    sup_land = sorted((l['support'], l['rank']) for l in sc['landings'])
    notes = ('scored %.1f min wall (%.1f CPU-s main process); stats %s; scored landings (support, rank) %s; '
             'saved %d scheme(s); pattern-solver worker %s (CPU included in cpu_seconds)') % (
        sc['wall_seconds'] / 60, sc['cpu_seconds'], json.dumps(sc.get('stats'), default=str)[:900], sup_land[:40],
        len(saved), json.dumps(out['pattern_solver_worker']))
    line = dict(track='submethod', method_id=cid, parent=cfg['parent'], outcome=outcome, best_support=bs,
                best_rank=br, positive_control=dict(passed=cpass, what=out['control']['control_what']),
                cpu_seconds=round(cpu_main + PS.cpu, 1), cpu_seconds_control=round(cpu_c + ps_c['cpu'], 1),
                cpu_seconds_scored=round(cpu_main - cpu_c + PS.cpu - ps_c['cpu'], 1),
                wall_seconds_control=out['control']['wall_seconds'], wall_seconds_scored=sc['wall_seconds'],
                schemes=saved, verified=allv if saved else False, verify_cli=ver, points=0,
                files=['track3e/out/%s.json' % cid, 'track3e/out/%s.log' % cid], notes=notes)
    L.frag_append(line)
    print('DONE', cid, outcome, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
