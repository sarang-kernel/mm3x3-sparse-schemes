"""tlib.py -- inputs and instruments for the Phase 11 sub-method track T01-T10 (track3a, 4 November 2026).

Inputs (all from the allowed starts; nothing derived from R is opened):
  unscr          the 8,554 collection schemes NOT screened in Phase 10 (r1[300:], r0[4522:]), by support
  sp(parts)      the 4,000 sparsest collection schemes (dump parts p0..p3), by support
  rest           the 13,376 remaining collection schemes (r0, r1)
  comp(den,cap)  flip components of the four support-139 classes over Z[1/den] with support cap (bfsdy, exact)
  bilrcomp       flip components of the six BILR schemes and Laderman over Z[1/2] (den 8), cap = start support + 2
Instruments: the Phase 10 modules (pattern_solver, screen_states, pv_tools, qpattern_rebuild, rank_deficiency), plus a
float-kernel version of the toric degeneration LP (the LP cone {K lam >= 0} does not depend on the kernel basis, and every
limit is still checked exactly) and pattern_solver calls in a subprocess with a timeout.
"""
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F

import numpy as np
import scipy.linalg
from scipy.optimize import linprog

import common as C
from common import F138, supp, clean
import pv_tools as PV  # noqa: E402
import screen_states as SS  # noqa: E402
import pattern_canon as PC  # noqa: E402
sys.path.insert(0, C.P9)
import flipq  # noqa: E402

BFS = os.path.join(C.HERE, "bfsdy.exe")
CLASSES = ["smirnov139", "laneA139", "c235e139", "classD139"]
CHILD = [0.0]  # wall seconds spent in pattern_solver subprocesses (single-threaded), added to cpu_seconds


# ------------------------------------------------------------------ inputs
def _merge_by_support(lists):
    items = []
    for name, S, rng_ in lists:
        for i in rng_:
            items.append((S.support(i), name, i, S))
    items.sort(key=lambda x: (x[0], x[1], x[2]))
    for sp_, name, i, S in items:
        yield f"{name}:{i}", S[i]


def unscr():
    r0, _ = C.hks("r0"); r1, _ = C.hks("r1")
    return _merge_by_support([("HKS_r1", r1, range(300, len(r1))), ("HKS_r0", r0, range(4522, len(r0)))])


def sp(parts=("p0", "p1", "p2", "p3")):
    L = []
    for p in parts:
        S, _ = C.hks(p)
        L.append(("HKS_" + p, S, range(len(S))))
    return _merge_by_support(L)


def rest():
    r0, _ = C.hks("r0"); r1, _ = C.hks("r1")
    return _merge_by_support([("HKS_r0", r0, range(len(r0))), ("HKS_r1", r1, range(len(r1)))])


def write_txt(s, path):
    with open(path, "w") as f:
        f.write(f"{len(s)}\n")
        for r in s:
            f.write(" ".join(str(x) for x in r) + "\n")


def run_bfs(start_rows, outdir, cap, den, maxs=300000, capn=64):
    os.makedirs(outdir, exist_ok=True)
    dump = os.path.join(outdir, "dump.txt")
    if not os.path.exists(dump):
        st = os.path.join(outdir, "start.txt")
        write_txt(start_rows, st)
        t0 = time.time()
        env = dict(os.environ, DEN=str(den), DUMP="1", CAPN=str(capn))
        r = subprocess.run([BFS, st, outdir, str(cap), str(maxs)], capture_output=True, text=True, env=env)
        CHILD[0] += time.time() - t0
        open(os.path.join(outdir, "bfs.out"), "w").write(r.stdout + r.stderr)
    return C.LazyDump(dump, den)


def comp(den, cap, classes=CLASSES):
    for nm in classes:
        D = run_bfs(C.load_start(nm), os.path.join(C.OUT, "comp", f"{nm}_d{den}_c{cap}"), cap, den)
        for i in range(len(D)):
            yield f"{nm}_d{den}_c{cap}:{i}", D[i]


BILR = ["bilr_addtlone", "bilr_addtlthree", "bilr_addtltwo", "bilr_lad", "bilr_twofix", "bilr_zfzt", "laderman"]


def bilrcomp(maxs=3000):
    for nm in BILR:
        s = C.load_start(nm)
        D = run_bfs(s, os.path.join(C.OUT, "comp", f"{nm}_d8_c{supp(s) + 2}"), supp(s) + 2, 8, maxs=maxs)
        for i in range(len(D)):
            yield f"{nm}_d8:{i}", D[i]


def pat_key(s):
    return PC.canon_fast([(t, c) for t, r in enumerate(s) for c in range(27) if r[c]])


def positions(s):
    return [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]


# ------------------------------------------------------------------ exact pattern solver with timeout
def run_pattern(pos, extra=None, timeout=60):
    ts = sorted({t for t, _ in pos})
    if len(ts) > 23:
        return dict(status="error", reason="more than 23 products")
    ren = {t: i for i, t in enumerate(ts)}
    pos = [(ren[t], c) for t, c in pos]
    extra = [({(ren[t], c): e for (t, c), e in dl.items()}, val) for dl, val in (extra or [])]
    fd, fin = tempfile.mkstemp(suffix=".json", dir=C.OUT); os.close(fd)
    fout = fin + ".out"
    json.dump(dict(positions=[list(p) for p in pos],
                   extra=[([[t, c, e] for (t, c), e in dl.items()], str(val)) for dl, val in (extra or [])]), open(fin, "w"))
    t0 = time.time()
    try:
        subprocess.run([sys.executable, os.path.join(C.P10, "pattern_job.py"), fin, fout], cwd=C.P10, timeout=timeout,
                       capture_output=True)
        r = json.load(open(fout)) if os.path.exists(fout) else dict(status="error", reason="no output")
    except subprocess.TimeoutExpired:
        r = dict(status="undecided", reason=f"timeout {timeout} s")
    CHILD[0] += time.time() - t0
    for f in (fin, fout):
        if os.path.exists(f):
            os.remove(f)
    if r.get("schemes"):
        r["schemes"] = [[[F(v) for v in row] for row in x] for x in r["schemes"]]
    return r


# ------------------------------------------------------------------ toric degeneration with a float kernel
def bin_struct(s):
    coords = positions(s)
    pos = {tc: i for i, tc in enumerate(coords)}
    rows, other = [], 0
    for (i, j, k), ts in F138.cells(s).items():
        tg = (i, j, k) in F138.TGT
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = np.zeros(len(coords))
            for a in (pos[(ts[0], i)], pos[(ts[0], 9 + j)], pos[(ts[0], 18 + k)]):
                r[a] += 1
            if len(ts) == 2:
                for a in (pos[(ts[1], i)], pos[(ts[1], 9 + j)], pos[(ts[1], 18 + k)]):
                    r[a] -= 1
            rows.append(r)
        else:
            other += 1
    Kf = scipy.linalg.null_space(np.array(rows)) if rows else np.eye(len(coords))
    return coords, Kf, other


def degen(Kf, weights=None, force=()):
    n, d = Kf.shape
    if d == 0:
        return None
    wgt = np.ones(n) if weights is None else weights
    c = np.concatenate([np.zeros(d), -wgt])
    A_ub = np.hstack([-Kf, np.eye(n)])
    bounds = [(None, None)] * d + [(0, 1)] * n
    for i in force:
        bounds[d + i] = (1, 1)
    r = linprog(c, A_ub=A_ub, b_ub=np.zeros(n), bounds=bounds, method="highs")
    if r.status != 0:
        return None
    w = Kf @ r.x[:d]
    V = [i for i in range(n) if w[i] > 1e-6 * max(1.0, float(np.max(w)))]
    return V or None


def limit(s, coords, V):
    lim = [r[:] for r in s]
    for i in V:
        t, c = coords[i]
        lim[t][c] = F(0)
    lim = clean(lim)
    return lim, F138.valid_exact(lim)


def descend_fast(s, tries, rng, max_steps=40, sub_maxsol=3, use_sub=True, sub_timeout=60, deadline=None):
    path, cur = [supp(s)], s
    for _ in range(max_steps):
        if deadline and time.time() > deadline:
            break
        coords, Kf, _ = bin_struct(cur)
        n = len(coords)
        moved, seen = False, set()
        for k in range(tries + 1):
            V = degen(Kf, None if k == 0 else rng.uniform(0.2, 1.0, n))
            if not V or tuple(V) in seen:
                continue
            seen.add(tuple(V))
            lim, ok = limit(cur, coords, V)
            if ok:
                cur, moved = lim, True
                path.append(supp(cur))
                break
        if not moved and use_sub:
            sols, why = SS.subpatterns(cur, supp(cur) - 1, sub_maxsol, tlimit=30)
            pos = positions(cur)
            for keep in sols:
                r = run_pattern([pos[i] for i in keep], timeout=sub_timeout)
                if r["status"] == "solved":
                    cur, moved = clean(r["schemes"][0]), True
                    path.append(supp(cur))
                    break
        if not moved:
            break
    return cur, path


# ------------------------------------------------------------------ special points and flips
def special_conditions(s, a, b, k):
    S = [e for e in range(9) if s[a][9 * k + e]]
    e0, out = S[0], []
    for e in S[1:]:
        dl = {}
        for (t, ee, sg) in ((a, e, 1), (b, e, -1), (a, e0, -1), (b, e0, 1)):
            dl[(t, 9 * k + ee)] = dl.get((t, 9 * k + ee), 0) + sg
        out.append((dl, F(1)))
    return out


def as_flip(s):
    return [(tuple(r[0:9]), tuple(r[9:18]), tuple(r[18:27])) for r in s]


def from_flip(s):
    return [list(a) + list(b) + list(c) for a, b, c in s]


def explore(x, cap, depth, maxstates, run, tag, deadline=None):
    """breadth-first rational flips (flipq.neighbours) from x; every scheme of support <= 139 or rank < 23 is kept."""
    seen = {flipq.key_of(as_flip(x))}
    frontier, nst, low = [as_flip(x)], 1, None
    for _ in range(depth):
        nxt = []
        for s in frontier:
            for nb in flipq.neighbours(s, cap):
                k = flipq.key_of(nb)
                if k in seen:
                    continue
                seen.add(k); nst += 1
                sp_ = flipq.supp(nb)
                if len(nb) == 23:
                    low = sp_ if low is None else min(low, sp_)
                if sp_ <= 139 or len(nb) < 23:
                    rows = from_flip(nb)
                    if F138.valid_exact(rows):
                        run.see(rows, tag)
                nxt.append(nb)
                if nst >= maxstates or (deadline and time.time() > deadline):
                    return nst, low, "limit"
        frontier = nxt
    return nst, low, "depth"


# ------------------------------------------------------------------ rank-24/25 test objects for positive controls
def split_product(s, t, seed=1):
    """replace product t = a (x) b (x) c by a (x) b (x) c1 + a (x) b (x) c2 with c1 + c2 = c (rank + 1, same tensor)."""
    rng = random.Random(seed)
    a, b, c = s[t][0:9], s[t][9:18], s[t][18:27]
    nz = [e for e in range(9) if c[e]]
    c1 = [F(0)] * 9
    for e in nz[: max(1, len(nz) // 2)]:
        c1[e] = c[e]
    c2 = [c[e] - c1[e] for e in range(9)]
    if not any(c2):
        c1 = [x / 2 for x in c]; c2 = c1[:]
    out = [r[:] for i, r in enumerate(s) if i != t]
    out.append(a + b + c1); out.append(a + b + c2)
    return out


def add_cancelling_pair(s):
    a = [F(0)] * 9; b = [F(0)] * 9; c = [F(0)] * 9
    a[0] = F(1); a[4] = F(1); b[1] = F(1); b[8] = F(-1); c[2] = F(1); c[3] = F(1)
    return [r[:] for r in s] + [a + b + c, a + b + [-x for x in c]]
