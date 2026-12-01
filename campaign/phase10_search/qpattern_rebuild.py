"""qpattern_rebuild.py -- pattern-level rebuild of a scheme over Q (Phase 10, 3 November 2026).

The products outside a freed set keep their support; the freed products may take any support (or vanish, which lowers
the rank).  An integer program enumerates the supports of the freed products for which every target cell has a term and
no zero cell has exactly one term, with total support at most BUDGET (no-good cuts, up to MAXSOL patterns, smallest
first).  Each pattern is then solved over Q by pattern_solver.solve_pattern, in which the kept products may also change
their values (only their supports are fixed).  Found schemes are verified exactly.

The integer program is a relaxation (it ignores signs and the polynomial conditions), so an infeasible program proves
that no scheme over any field has such a pattern, while a feasible one only produces candidates.

With NEED_VANISH = m, exactly m freed products must vanish (rank 23 - m), which turns the search into a rank-reduction test;
an infeasible program then proves that no scheme of that rank over any field keeps the supports of the other products.

Usage: python qpattern_rebuild.py START.txt OUT.jsonl K BUDGET [MAXSOL] [SUBSETS] [SEED] [ALLOW_VANISH] [NEED_VANISH]
       SUBSETS random K-subsets of the products (all subsets if SUBSETS = 0).
"""
import itertools
import json
import os
import random
import sys
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pattern_solver as PS  # noqa: E402
from pv_tools import F138  # noqa: E402

TGT = F138.TGT
CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def rebuild_ilp(s, freed, budget, maxsol, allow_vanish, tlimit=120, need_vanish=0):
    kept = [t for t in range(len(s)) if t not in freed]
    fixed_count = {}
    fixed_sup = 0
    for t in kept:
        r = s[t]
        fixed_sup += sum(1 for x in r if x)
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                fixed_count[(i, j, k)] = fixed_count.get((i, j, k), 0) + 1
    nf = len(freed)
    # variables: y[f][27], a[f] (product present), z[f][729], w[cell] for zero cells with fixed count 0
    ny = 27 * nf
    na = nf
    nz = 729 * nf
    wcells = [c for c in CELLS if c not in TGT and fixed_count.get(c, 0) == 0]
    widx = {c: i for i, c in enumerate(wcells)}
    nv = ny + na + nz + len(wcells)
    Y = lambda f, c: 27 * f + c
    A_ = lambda f: ny + f
    Z = lambda f, ci: ny + na + 729 * f + ci
    W = lambda c: ny + na + nz + widx[c]
    rows, lo, hi = [], [], []

    def add(entries, l, h):
        rows.append(entries); lo.append(l); hi.append(h)
    for f in range(nf):
        for ci, (i, j, k) in enumerate(CELLS):
            for c in (i, 9 + j, 18 + k):
                add([(Z(f, ci), 1), (Y(f, c), -1)], -np.inf, 0)
            add([(Z(f, ci), 1), (Y(f, i), -1), (Y(f, 9 + j), -1), (Y(f, 18 + k), -1)], -2, np.inf)
        for sl in range(3):
            add([(Y(f, 9 * sl + e), 1) for e in range(9)] + [(A_(f), -1)], 0, np.inf)
            add([(Y(f, 9 * sl + e), 1) for e in range(9)] + [(A_(f), -9)], -np.inf, 0)
        if not allow_vanish:
            add([(A_(f), 1)], 1, 1)
    for ci, c in enumerate(CELLS):
        fc = fixed_count.get(c, 0)
        ent = [(Z(f, ci), 1) for f in range(nf)]
        if c in TGT:
            if fc == 0:
                add(ent, 1, np.inf)
        else:
            if fc == 1:
                add(ent, 1, np.inf)
            elif fc == 0:
                add(ent + [(W(c), -nf)], -np.inf, 0)
                add(ent + [(W(c), -2)], 0, np.inf)
    add([(Y(f, c), 1) for f in range(nf) for c in range(27)], -np.inf, budget - fixed_sup)
    if need_vanish:
        add([(A_(f), 1) for f in range(nf)], nf - need_vanish, nf - need_vanish)
    M = lil_matrix((len(rows), nv))
    for r_, ent in enumerate(rows):
        for v, x in ent:
            M[r_, v] += x
    cost = np.zeros(nv)
    cost[:ny] = 1
    sols, status = [], "max solutions"
    cuts_rows, cuts_lo, cuts_hi = [], [], []
    for _ in range(maxsol):
        if cuts_rows:
            Mc = lil_matrix((len(cuts_rows), nv))
            for r_, ent in enumerate(cuts_rows):
                for v, x in ent:
                    Mc[r_, v] += x
            cons = [LinearConstraint(M.tocsr(), np.array(lo), np.array(hi)), LinearConstraint(Mc.tocsr(), np.array(cuts_lo), np.array(cuts_hi))]
        else:
            cons = [LinearConstraint(M.tocsr(), np.array(lo), np.array(hi))]
        r = milp(cost, constraints=cons, integrality=np.ones(nv), bounds=Bounds(0, 1), options={"time_limit": tlimit})
        if r.status != 0 or r.x is None:
            status = "infeasible" if r.status == 2 else f"status {r.status}"
            break
        ys = [v for v in range(ny) if r.x[v] > 0.5]
        sols.append(ys)
        cuts_rows.append([(v, 1 if v in ys else -1) for v in range(ny)]); cuts_lo.append(-np.inf); cuts_hi.append(len(ys) - 1)
    pats = []
    for ys in sols:
        pos = [(t, c) for t in kept for c in range(27) if s[t][c]]
        pos += [(freed[v // 27], v % 27) for v in ys]
        pats.append(sorted(pos))
    return pats, status, fixed_sup


def main():
    start, outp, K, budget = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    maxsol = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    nsub = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    allow_vanish = (sys.argv[8] == "1") if len(sys.argv) > 8 else True
    need_vanish = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    s = F138.load_txt(start)
    subsets = list(itertools.combinations(range(len(s)), K))
    if nsub:
        random.Random(seed).shuffle(subsets)
        subsets = subsets[:nsub]
    done = set()
    if os.path.exists(outp):
        done = {tuple(d["freed"]) for d in map(json.loads, open(outp))}
    for fr in subsets:
        if tuple(fr) in done:
            continue
        t0 = time.time()
        pats, status, fsup = rebuild_ilp(s, list(fr), budget, maxsol, allow_vanish, need_vanish=need_vanish)
        res = []
        for P in pats:
            r = PS.solve_pattern(P)
            item = dict(size=len(P), status=r["status"], reason=r.get("reason", ""), rank=r.get("rank"))
            if r["status"] == "solved":
                x = r["schemes"][0]
                item["scheme"] = [[str(v) for v in row] for row in x]
                item["valid"] = F138.valid_exact(x)
            res.append(item)
        with open(outp, "a") as f:
            f.write(json.dumps(dict(freed=list(fr), ilp=status, fixed_support=fsup, patterns=res, seconds=round(time.time() - t0, 1))) + "\n")


if __name__ == "__main__":
    main()
