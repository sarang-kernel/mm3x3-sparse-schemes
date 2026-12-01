"""patip.py -- shared pieces for the pattern-level slice-1 methods (T12, T14, T15, T18).

PatternIP: integer program (scipy milp / HiGHS, one thread) over candidate positions (t, c) of NP products whose
feasible points are the patterns meeting the necessary cell conditions: every target cell has a term, no zero cell has
exactly one term, every used product has all three slots nonempty, at most MAXP products used, support <= budget.
Cuts can be added as linear rows over the position variables x and the term variables y.

exact_solve: the Phase 10 exact pattern solver (pattern_solver.solve_pattern) in its own process with a timeout
(pattern_job.py); returned schemes are re-verified exactly here.

sign_core: for a pattern whose F_2 sign system of binomial cells is inconsistent, a minimal inconsistent subset of the
binomial cells (deletion filter); the term sets of these cells form a combinatorial Benders cut.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PYEXE, TGT, TOOLS10, clean, valid_exact  # noqa: E402

CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


class PatternIP:
    def __init__(self, cand, budget, maxp=23, ties=None):
        self.cand = sorted(set(cand))
        self.ix = {p: n for n, p in enumerate(self.cand)}
        prods = sorted({t for t, _ in self.cand})
        self.prods = prods
        nx = len(self.cand)
        # term variables
        self.terms = []
        for t in prods:
            for (i, j, k) in CELLS:
                if (t, i) in self.ix and (t, 9 + j) in self.ix and (t, 18 + k) in self.ix:
                    self.terms.append((t, i, j, k))
        self.tix = {tm: nx + n for n, tm in enumerate(self.terms)}
        ny = len(self.terms)
        bycell = {}
        for tm in self.terms:
            bycell.setdefault(tm[1:], []).append(self.tix[tm])
        self.bycell = bycell
        zcells = [c for c in bycell if c not in TGT]
        self.zix = {c: nx + ny + n for n, c in enumerate(zcells)}
        self.aix = {t: nx + ny + len(zcells) + n for n, t in enumerate(prods)}
        self.nv = nx + ny + len(zcells) + len(prods)
        self.rows, self.lo, self.hi = [], [], []
        self.feasible_struct = all(c in bycell for c in TGT)
        R = self.add
        for tm in self.terms:
            t, i, j, k = tm
            y = self.tix[tm]
            a, b, c = self.ix[(t, i)], self.ix[(t, 9 + j)], self.ix[(t, 18 + k)]
            for x in (a, b, c):
                R([(y, 1), (x, -1)], -np.inf, 0)
            R([(y, 1), (a, -1), (b, -1), (c, -1)], -2, np.inf)
        for c in TGT:
            if c in bycell:
                R([(y, 1) for y in bycell[c]], 1, np.inf)
        for c, zi in self.zix.items():
            ys = bycell[c]
            R([(y, 1) for y in ys] + [(zi, -2)], 0, np.inf)
            R([(y, 1) for y in ys] + [(zi, -len(ys))], -np.inf, 0)
        for t in prods:
            a = self.aix[t]
            for (tt, c), x in self.ix.items():
                if tt == t:
                    R([(x, 1), (a, -1)], -np.inf, 0)
            for blk in range(3):
                xs = [self.ix[(t, 9 * blk + e)] for e in range(9) if (t, 9 * blk + e) in self.ix]
                R([(x, 1) for x in xs] + [(a, -1)], 0, np.inf)
        if len(prods) > maxp:
            R([(self.aix[t], 1) for t in prods], 0, maxp)
        R([(n, 1) for n in range(nx)], 0, budget)
        for grp in (ties or []):
            g = [self.ix[p] for p in grp if p in self.ix]
            for x in g[1:]:
                R([(g[0], 1), (x, -1)], 0, 0)
        self.obj = np.zeros(self.nv)
        self.obj[:nx] = 1.0

    def add(self, entries, lo, hi):
        self.rows.append(entries); self.lo.append(lo); self.hi.append(hi)

    def set_objective(self, coef):
        """coef: dict position -> cost (others 0) plus constant ignored."""
        self.obj = np.zeros(self.nv)
        for p, v in coef.items():
            if p in self.ix:
                self.obj[self.ix[p]] = v

    def nogood(self, positions):
        P = set(positions)
        ent = [(self.ix[p], -1) for p in self.cand if p in P] + [(self.ix[p], 1) for p in self.cand if p not in P]
        self.add(ent, 1 - len(P), np.inf)

    def term_cut(self, present_terms, absent_terms):
        """at least one of: a present term disappears, or an absent term appears."""
        ent = [(self.tix[tm], -1) for tm in present_terms if tm in self.tix] + [(self.tix[tm], 1) for tm in absent_terms if tm in self.tix]
        npres = sum(1 for tm in present_terms if tm in self.tix)
        self.add(ent, 1 - npres, np.inf)

    def hamming(self, centre, radius):
        P = set(centre)
        ent = [(self.ix[p], -1) for p in self.cand if p in P] + [(self.ix[p], 1) for p in self.cand if p not in P]
        self.add(ent, -np.inf, radius - len([p for p in self.cand if p in P]))

    def solve(self, tlimit=60, backend="highs", seed=0):
        if not self.feasible_struct:
            return None, "target cell without candidate term"
        if backend == "cpsat":
            return self.solve_cpsat(tlimit, seed)
        r_, c_, v_ = [], [], []
        for n, ent in enumerate(self.rows):
            for j, v in ent:
                r_.append(n); c_.append(j); v_.append(v)
        A = coo_matrix((v_, (r_, c_)), shape=(len(self.rows), self.nv)).tocsr()
        res = milp(self.obj, constraints=LinearConstraint(A, np.array(self.lo), np.array(self.hi)),
                   integrality=np.ones(self.nv), bounds=Bounds(0, 1),
                   options={"time_limit": tlimit, "presolve": True, "disp": False})
        if res.x is None:
            return None, ("infeasible" if res.status == 2 else f"status {res.status}")
        x = res.x
        pos = [p for p in self.cand if x[self.ix[p]] > 0.5]
        return pos, "ok"

    def solve_cpsat(self, tlimit, seed):
        """the same 0/1 program solved by CP-SAT (one worker); objective coefficients are scaled to integers."""
        from ortools.sat.python import cp_model
        m = cp_model.CpModel()
        v = [m.NewBoolVar(f"v{n}") for n in range(self.nv)]
        for ent, lo, hi in zip(self.rows, self.lo, self.hi):
            expr = sum(int(c) * v[j] for j, c in ent)
            if lo == hi:
                m.Add(expr == int(lo))
            else:
                if lo != -np.inf:
                    m.Add(expr >= int(np.ceil(lo)))
                if hi != np.inf:
                    m.Add(expr <= int(np.floor(hi)))
        obj = [(int(round(c)), v[j]) for j, c in enumerate(self.obj) if c]
        if obj:
            m.Minimize(sum(c * x for c, x in obj))
        sv = cp_model.CpSolver()
        sv.parameters.num_workers = 1
        sv.parameters.max_time_in_seconds = float(tlimit)
        sv.parameters.random_seed = int(seed)
        st = sv.Solve(m)
        if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            pos = [p for p in self.cand if sv.Value(v[self.ix[p]])]
            return pos, "ok"
        return None, {cp_model.INFEASIBLE: "infeasible", cp_model.UNKNOWN: "unknown_time"}.get(st, sv.StatusName(st))


def renumber(positions):
    ts = sorted({t for t, _ in positions})
    m = {t: n for n, t in enumerate(ts)}
    return [(m[t], c) for t, c in positions]


def cells_of(positions):
    rows = {}
    for t, c in positions:
        rows.setdefault(t, set()).add(c)
    cl = {}
    for t, S in rows.items():
        us = [c for c in S if c < 9]; vs = [c - 9 for c in S if 9 <= c < 18]; ws = [c - 18 for c in S if c >= 18]
        for i in us:
            for j in vs:
                for k in ws:
                    cl.setdefault((i, j, k), []).append(t)
    return cl


def gf2_consistent(rows, rhs, n):
    R = [(sum(1 << a for a, v in enumerate(r) if v % 2), b % 2) for r, b in zip(rows, rhs)]
    piv = {}
    for m, b in R:
        while m:
            h = m.bit_length() - 1
            if h in piv:
                pm, pb = piv[h]
                m ^= pm; b ^= pb
            else:
                piv[h] = (m, b)
                break
        if not m and b:
            return False
    return True


def binomial_rows(positions):
    cl = cells_of(positions)
    coords = sorted(set(positions))
    pos = {p: n for n, p in enumerate(coords)}
    rows, rhs, cells = [], [], []
    for cell, ts in cl.items():
        tg = cell in TGT
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * len(coords)
            for t in ts:
                for c in (cell[0], 9 + cell[1], 18 + cell[2]):
                    r[pos[(t, c)]] += 1
            rows.append(r); rhs.append(0 if tg else 1); cells.append((cell, tuple(ts)))
    return rows, rhs, cells, len(coords)


def sign_core(positions):
    """None if the F_2 sign system is consistent, else a minimal inconsistent list of (cell, products)."""
    rows, rhs, cells, n = binomial_rows(positions)
    if gf2_consistent(rows, rhs, n):
        return None
    keep = list(range(len(rows)))
    for i in list(keep):
        trial = [k for k in keep if k != i]
        if not gf2_consistent([rows[k] for k in trial], [rhs[k] for k in trial], n):
            keep = trial
    return [cells[k] for k in keep]


def core_cut(ip, core, positions_prod_map=None):
    """Benders cut from a sign core: the cells keep exactly the same term sets."""
    present, absent = [], []
    for cell, ts in core:
        i, j, k = cell
        for tm in ip.bycell.get(cell, []):
            pass
        for t in ip.prods:
            tm = (t, i, j, k)
            if tm in ip.tix:
                (present if t in ts else absent).append(tm)
    ip.term_cut(present, absent)
    return len(present), len(absent)


def binomial_solution(positions):
    """all cells binomial (target cells one term, zero cells two): the F_2 sign solution with all |x| = 1 is a scheme.
    Returns (True, scheme or None) when the pattern is all-binomial, (False, None) otherwise."""
    cl = cells_of(positions)
    if any(not ((c in TGT and len(ts) == 1) or (c not in TGT and len(ts) == 2)) for c, ts in cl.items()):
        return False, None
    if any(c not in cl for c in TGT):
        return True, None
    rows, rhs, cells, n = binomial_rows(positions)
    coords = sorted(set(positions))
    # Gaussian elimination over F_2 with back substitution
    R = [(sum(1 << a for a, v in enumerate(r) if v % 2), b % 2) for r, b in zip(rows, rhs)]
    piv = {}  # pivot bit -> (row mask, rhs), kept fully reduced (Gauss-Jordan over F_2)
    for m, b in R:
        for h, (pm, pb) in piv.items():
            if m >> h & 1:
                m ^= pm; b ^= pb
        if m == 0:
            if b:
                return True, None
            continue
        h = m.bit_length() - 1
        for k, (pm, pb) in list(piv.items()):
            if pm >> h & 1:
                piv[k] = (pm ^ m, pb ^ b)
        piv[h] = (m, b)
    x = [0] * n
    for h, (m, b) in piv.items():
        x[h] = b  # each row is pivot + free bits only; free variables set to 0
    nt = max(t for t, _ in positions) + 1
    s = [[F(0)] * 27 for _ in range(nt)]
    for a, (t, c) in enumerate(coords):
        s[t][c] = F(-1) if x[a] else F(1)
    s = clean(s)
    return True, (s if valid_exact(s) else None)


def exact_solve(positions, timeout=60):
    """runs pattern_job.py on the (renumbered, <= 23 products) pattern; returns (status, schemes, info).
    All-binomial patterns are solved in process (F_2 signs, all |x| = 1), exactly as step 2 of the pattern solver."""
    isb, sb = binomial_solution(positions)
    if isb:
        return ("solved", [sb], dict(seconds=0.0, multi=0, inprocess=True)) if sb is not None else \
            ("infeasible", [], dict(seconds=0.0, multi=0, inprocess=True, reason="signs of the binomial cells"))
    pos = renumber(positions)
    d = tempfile.mkdtemp(prefix="pj_")
    inp, outp = os.path.join(d, "in.json"), os.path.join(d, "out.json")
    json.dump(dict(positions=[list(p) for p in pos]), open(inp, "w"))
    t0 = time.time()
    try:
        subprocess.run([PYEXE, os.path.join(TOOLS10, "pattern_job.py"), inp, outp], timeout=timeout,
                       capture_output=True, env=dict(os.environ, OMP_NUM_THREADS="1"))
    except subprocess.TimeoutExpired:
        return "timeout", [], dict(seconds=round(time.time() - t0, 1))
    if not os.path.exists(outp):
        return "error", [], dict(seconds=round(time.time() - t0, 1))
    r = json.load(open(outp))
    sch = []
    for x in r.get("schemes", []) or []:
        s = clean([[F(v) for v in row] for row in x])
        if valid_exact(s):
            sch.append(s)
    info = {k: v for k, v in r.items() if k != "schemes"}
    info["seconds"] = round(time.time() - t0, 1)
    return r.get("status"), sch, info


def pattern_of(s):
    return [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
