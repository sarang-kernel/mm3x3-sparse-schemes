"""t3lib.py -- shared kernel of the Phase 11 sub-method track 3e (configurations T21.cN .. T30.cN of the strict
continuous/numerical algorithms of slice 2).

The numerical core (Brent residual, Jacobian, LM, balancing, the slice-2 exact-landing library s2lib.land with its
factor-solve and zero-snap stages, the allowed-start loaders with their independence guard) is imported unchanged from
P11/slice2/s2lib.py.  New here:

* land2(): exact landing that first hands the SUPPORT PATTERN of the numerical solution to the exact pattern solver of
  Phase 10 (phase10_search/pattern_solver.solve_pattern: F_2 signs + torus + Groebner with nonvanishing; a returned
  scheme is verified).  This recognises a rational point anywhere on a positive-dimensional pattern variety, which is
  where the slice-2 rounding heuristics failed (T25/T27/T29 controls).  Fallbacks: the slice-2 library s2lib.land, then a
  zero-snap boundary walk (drop the smallest relative coefficient while LM keeps the residual at 0) with the pattern
  solver after every accepted zero.  The pattern solver runs in a persistent single-process worker (spawn), so a hard
  timeout can be imposed; the caller waits, so only one core is busy at a time.
* Recorder3: saving rules of this track (scored runs only: every valid scheme of support <= 138 or rank <= 22; at most 5
  support-139 schemes per configuration whose pattern is not the pattern of an allowed support-<=141 start; nothing from
  controls).
* frag_append(): one JSON line appended to P11/fragments/track3_T21_T30.jsonl (UTF-8 without BOM, never rewritten).

Independence: starts come only from s2lib.load_start (P11/starts) and s2lib.load_hks (hks_all.npy), which refuse every
other path; nothing derived from R is read.  pattern_solver imports family138 (constants and helpers only; nothing is
called on R, no 138 file is opened).
"""
import json
import os
import subprocess
import sys
import time
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P11 = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(P11))
S2 = os.path.join(P11, 'slice2')
PH10 = os.path.join(ROOT, 'campaign', 'phase10_search')
for _p in (HERE, S2):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import s2lib  # noqa: E402
from s2lib import (T, split, join, tensor, resid, res2, grad, jac, lm, balance, support, gauge_normalize,  # noqa: E402,F401
                   exact_check, hill_to_x, load_start, load_hks, hks_supports, product_set, topk_mask, START_NAMES,
                   C139, polish_on_support)

FRAG = os.environ.get('T3_FRAG') or os.path.join(P11, 'fragments', 'track3_T21_T30.jsonl')   # override: smoke tests
SCHEMES = os.environ.get('T3_SCHEMES') or os.path.join(P11, 'schemes')
OUT = os.environ.get('T3_OUT') or os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
AGENT = 'track3e'


def frag_append(obj):
    obj = dict(obj)
    obj.setdefault('worker', AGENT)
    obj.setdefault('ts', time.strftime('%Y-%m-%dT%H:%M:%S'))
    line = json.dumps(obj, default=str, ensure_ascii=False)
    with open(FRAG, 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(line + '\n')


# ----------------------------------------------------------------------------------------------- pattern-solver worker
class PSWorker:
    """one persistent worker process (t3psworker.py, anonymous pipes) for pattern_solver.solve_pattern, with a hard
    timeout per call (the worker is killed and restarted on timeout).  The caller blocks while the worker runs."""

    def __init__(self):
        self.proc = None
        self.q = None
        self.calls = self.timeouts = self.solved = self.restarts = 0
        self.cpu = 0.0
        self.wall = 0.0

    def _reader(self, proc, q):
        for line in proc.stdout:
            q.put(line)
        q.put(None)

    def _ensure(self):
        if self.proc is None or self.proc.poll() is not None:
            import queue
            import threading
            t0 = time.time()
            self.proc = subprocess.Popen([sys.executable, '-u', os.path.join(HERE, 't3psworker.py')],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                         text=True, cwd=HERE)
            self.q = queue.Queue()
            threading.Thread(target=self._reader, args=(self.proc, self.q), daemon=True).start()
            self.restarts += 1
            try:
                line = self.q.get(timeout=600)
                self.cpu += json.loads(line).get('cpu', 0.0) if line else 0.0
            except Exception:  # noqa: BLE001
                self.cpu += time.time() - t0
            self.wall += time.time() - t0

    def solve(self, positions, timeout=60.0, max_sign_patterns=1024):
        import queue
        self._ensure()
        t0 = time.time()
        try:
            self.proc.stdin.write(json.dumps(dict(positions=[list(p) for p in positions],
                                                  max_sign_patterns=max_sign_patterns)) + '\n')
            self.proc.stdin.flush()
            line = self.q.get(timeout=timeout)
            r = json.loads(line) if line else dict(status='error', err='worker ended')
            self.cpu += r.get('cpu', 0.0)
        except queue.Empty:
            self.close()
            self.timeouts += 1
            self.cpu += time.time() - t0   # upper bound: the worker was busy for the whole timeout
            r = dict(status='timeout')
        except Exception as exc:  # noqa: BLE001
            self.close()
            r = dict(status='error', err=repr(exc)[:200])
        self.calls += 1
        self.solved += r.get('status') == 'solved'
        self.wall += time.time() - t0
        return r

    def close(self):
        if self.proc is not None:
            try:
                self.proc.kill()
            except Exception:  # noqa: BLE001
                pass
            self.proc = None

    def stats(self):
        return dict(calls=self.calls, solved=self.solved, timeouts=self.timeouts, restarts=self.restarts,
                    cpu=round(self.cpu, 1), wall=round(self.wall, 1))


# -------------------------------------------------------------------------------------------------------- landing
def positions_of(mask, r):
    pos = []
    for c in np.flatnonzero(mask):
        f, rem = divmod(int(c), 9 * r)
        t, i = divmod(rem, 9)
        pos.append((t, 9 * f + i))
    return pos


def rows_to_hill(rows):
    e = lambda q: int(q) if q.denominator == 1 else [q.numerator, q.denominator]  # noqa: E731
    return {'u': [[e(q) for q in row[0:9]] for row in rows], 'v': [[e(q) for q in row[9:18]] for row in rows],
            'w': [[e(q) for q in row[18:27]] for row in rows]}


def rel_coeff(x, r):
    nrm = np.linalg.norm(x.reshape(3 * r, 9), axis=1)
    return np.abs(x) / np.maximum(np.repeat(nrm, 9), 1e-300)


def _ps_land(x, r, mask, ps, timeout):
    if r > 23:
        return None, dict(status='rank>23')
    res = ps.solve(positions_of(mask, r), timeout=timeout)
    if res.get('status') == 'solved':
        for sc in res['schemes']:
            rows = [[F(v) for v in row] for row in sc]
            hill = rows_to_hill(rows)
            chk = exact_check(hill)
            if chk['valid']:
                return hill, chk
    return None, dict(status=res.get('status'), reason=str(res.get('reason'))[:80])


def land2(x, r, mask, ps, wall=150.0, ps_timeout=60.0, zero_snaps=6, s2_wall=45.0):
    """exact landing of a numerical solution supported on mask; returns (hill or None, info)."""
    t0 = time.time()
    tries = []
    x = np.where(mask, np.array(x, float), 0.0)
    x, f = lm(x, r, mask, iters=200)
    if f > 1e-14:
        return None, dict(stage='polish', res2=f)
    m = mask & (rel_coeff(x, r) > 1e-8)          # numerically vanished coordinates leave the pattern
    if m.sum() < mask.sum():
        y, fy = lm(np.where(m, x, 0.0), r, m, iters=100)
        if fy < 1e-14:
            x, mask = y, m
    hill, inf = _ps_land(x, r, mask, ps, ps_timeout)
    tries.append(('pattern-solver', int(mask.sum()), inf.get('status', 'solved')))
    if hill is not None:
        return hill, dict(stage='exact', route='pattern-solver', secs=round(time.time() - t0, 1), tries=tries, **inf)
    hill, inf2 = s2lib.land(x, r, mask, wall=min(s2_wall, max(5.0, wall - (time.time() - t0))))
    tries.append(('s2lib.land', inf2.get('stage'), inf2.get('route')))
    if hill is not None:
        out = dict(inf2)
        out['route'] = 's2lib.' + str(inf2.get('route'))
        out['tries'] = tries
        return hill, out
    xb, mb = x.copy(), mask.copy()
    for z in range(zero_snaps):
        if time.time() - t0 > wall:
            break
        P = np.flatnonzero(mb)
        rel = rel_coeff(xb, r)[P]
        ok = False
        for k in np.argsort(rel)[:4]:
            c = int(P[k])
            m2 = mb.copy()
            m2[c] = False
            y = xb.copy()
            y[c] = 0.0
            y, fy = lm(y, r, m2, iters=40)
            if fy < 1e-14:
                xb, mb, ok = y, m2, True
                break
        if not ok:
            tries.append(('zero-snap', z, 'blocked'))
            break
        hill, inf = _ps_land(xb, r, mb, ps, ps_timeout)
        tries.append(('zero-snap+pattern-solver', int(mb.sum()), inf.get('status', 'solved')))
        if hill is not None:
            return hill, dict(stage='exact', route='zero-snap+pattern-solver', zeros=z + 1,
                              secs=round(time.time() - t0, 1), tries=tries, **inf)
    return None, dict(stage='fail', tries=tries, secs=round(time.time() - t0, 1))


# -------------------------------------------------------------------------------------------------------- recorder
def pattern_key(x, r):
    """pattern invariant under product order, the 6 slot maps and the permutations of the three bases: the sorted
    multiset of per-product factor weights (sorted triples) and the histogram of term counts over the 729 cells
    (target and zero cells separately).  Different invariants => the patterns are not related by those maps."""
    m = (np.abs(np.asarray(x, float)) > 1e-12)
    U, V, W = split(m, r)
    keep = [t for t in range(r) if U[t].any() and V[t].any() and W[t].any()]
    shapes = tuple(sorted(tuple(sorted((int(U[t].sum()), int(V[t].sum()), int(W[t].sum())))) for t in keep))
    C = np.einsum('ti,tj,tk->ijk', U[keep].astype(float), V[keep].astype(float), W[keep].astype(float))
    tg = T > 0
    h1 = tuple(np.bincount(C[tg].astype(int), minlength=8)[:8].tolist())
    h0 = tuple(np.bincount(C[~tg].astype(int), minlength=8)[:8].tolist())
    return (shapes, h1, h0)


_START_KEYS = None


def start_pattern_keys():
    """pattern invariants of every allowed start of support <= 141 (P11/starts and hks_all.npy)."""
    global _START_KEYS
    if _START_KEYS is None:
        keys = set()
        for n in START_NAMES:
            x, r = load_start(n)
            keys.add(pattern_key(x, r))
        sup = hks_supports()
        for k in np.flatnonzero(sup <= 141):
            x, r = load_hks(int(k))
            keys.add(pattern_key(x, r))
        _START_KEYS = keys
    return _START_KEYS


class Recorder3:
    def __init__(self, mid, mode, max139=5):
        self.mid, self.mode, self.max139 = mid, mode, max139
        self.t0, self.c0 = time.time(), time.process_time()
        self.landings, self.events, self.saved = [], [], []
        self.seen = set()
        self.best_support = self.best_rank = None
        self.n139 = 0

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
        pk = pattern_key(x, r)
        start_pat = pk in start_pattern_keys()
        rec = dict(label=label, rank=info['rank'], support=info['support'], valid=info['valid'], new_in_run=new,
                   start_pattern=start_pat, route=info.get('route'))
        if info['valid']:
            if self.best_support is None or (info['rank'], info['support']) < (self.best_rank, self.best_support):
                self.best_support, self.best_rank = info['support'], info['rank']
            if self.mode == 'scored' and new:
                if info['support'] <= 138 or info['rank'] <= 22:
                    rec['file'] = save_scheme(self.mid, hill)
                elif info['support'] == 139 and not start_pat and self.n139 < self.max139:
                    rec['file'] = save_scheme(self.mid, hill)
                    self.n139 += 1
                if 'file' in rec:
                    self.saved.append(rec['file'])
        self.landings.append(rec)
        self.event(kind='landing', **rec)
        return rec

    def summary(self):
        return dict(cpu_seconds=round(time.process_time() - self.c0, 1), wall_seconds=round(self.wall(), 1),
                    best_support=self.best_support, best_rank=self.best_rank, schemes=self.saved,
                    landings=self.landings, events=self.events[-300:])


def save_scheme(mid, hill):
    os.makedirs(SCHEMES, exist_ok=True)
    n = 1
    while True:
        path = os.path.join(SCHEMES, '%s_%d.json' % (mid, n))
        try:
            with open(path, 'x', encoding='utf-8', newline='\n') as fh:
                json.dump(hill, fh)
            return path
        except FileExistsError:
            n += 1


def verify_files(paths):
    """P11/verify.py command line on saved files (one subprocess)."""
    if not paths:
        return []
    out = subprocess.run([sys.executable, os.path.join(P11, 'verify.py')] + list(paths), capture_output=True,
                         text=True, timeout=1800)
    res = []
    for line in out.stdout.splitlines():
        try:
            res.append(json.loads(line))
        except ValueError:
            pass
    return res


# ---------------------------------------------------------------------------------------------- start generators
def start_gen(rng, names=START_NAMES, hks_range=(0, 150), p_random=0.15, p_hks=0.35, sigmas=(0.1, 0.3, 0.6),
              random_sigma=0.6):
    """endless generator (label, x, r) of perturbed allowed schemes or random Gaussian states."""
    xs = {n: load_start(n) for n in names}
    hks_idx = []
    if hks_range is not None:
        sup = hks_supports()
        hks_idx = list(np.flatnonzero((sup >= hks_range[0]) & (sup <= hks_range[1])))
    while True:
        u = rng.random()
        if u < p_random or (not xs and not hks_idx):
            yield 'random', rng.normal(0, random_sigma, 27 * 23), 23
            continue
        if hks_idx and (u < p_random + p_hks or not xs):
            k = int(rng.choice(hks_idx))
            x, r = load_hks(k)
            name = 'hks%d(s%d)' % (k, support(x))
        else:
            name = list(xs)[int(rng.integers(len(xs)))]
            x, r = xs[name]
        s = float(rng.choice(sigmas))
        yield '%s+N(%.2f)' % (name, s), x + rng.normal(0, s, x.shape), r


def control_gen(rng, sigma):
    xs = [(n,) + load_start(n) for n in C139]
    while True:
        for n, x, r in xs:
            yield '%s+N(%.2f) dense' % (n, sigma), x + rng.normal(0, sigma, x.shape), r


def run_ladder(rec, solve, wall, gen, ladder, land_rungs, ps, rng, land_if=1e-14, per_attempt=None):
    """for each start: solve at K for K in ladder (continued from the previous rung), LM polish on the K largest,
    exact landing (land2) at the rungs in land_rungs."""
    deadline = time.time() + wall
    stats = dict(attempts=0, numeric_ok={k: 0 for k in ladder}, best_res2={k: None for k in ladder},
                 landed={k: 0 for k in ladder}, land_fail={k: 0 for k in ladder})
    for label, x, r in gen:
        if time.time() > deadline - 5:
            break
        stats['attempts'] += 1
        dl = deadline if per_attempt is None else min(deadline, time.time() + per_attempt)
        cur = x
        for K in ladder:
            if time.time() > dl:
                break
            try:
                cur = solve(cur, r, K, rng, dl)
            except Exception as exc:  # noqa: BLE001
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
            if K in land_rungs:
                hill, info = land2(y, r, m, ps)
                if hill is not None:
                    rec.landed(hill, info, label + ' K=%d' % K)
                    stats['landed'][K] += 1
                else:
                    stats['land_fail'][K] += 1
                    rec.event(kind='land_fail', label=label, K=K, info=info)
    return stats
