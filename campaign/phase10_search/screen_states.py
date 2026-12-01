"""screen_states.py -- screens schemes for points of smaller support or rank on their solution varieties (Phase 10).

For every scheme of a dump file (bfsdy format: a line with the rank, then one line of 27 numerators over DEN per
product) it records
  structure     torus dimension, trivial rank, moduli, cells with three or more terms (or target cells with two or more);
  special       same-support factor pairs (two or more entries) that are proportional generically or at a rational special
                point (a new flip), and pairs that become proportional in two slots at once (a merge: rank 22), each point
                re-verified exactly; merged schemes are built and verified;
  degeneration  the largest number of coefficients that can tend to zero along the torus, and whether the limit is a valid
                scheme; for every product, whether it can vanish entirely (rank 22);
  subpattern    sub-patterns with at most BUDGET coefficients on which every target cell keeps a term and no zero cell keeps
                exactly one (necessary conditions), found by an integer program with no-good cuts; a sub-pattern whose cells
                are all binomial is solved exactly (signs over F_2, all absolute values 1) and verified, the others are listed.

Usage: python screen_states.py DUMP DEN OUT.jsonl [BUDGET] [MAXSUB] [START END]
"""
import json
import os
import sys
import time
from fractions import Fraction as F

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pv_tools as PV  # noqa: E402
from pv_tools import F138, gf2_solve  # noqa: E402


def read_dump(path, den):
    toks = open(path).read().split()
    i, out = 0, []
    while i < len(toks):
        n = int(toks[i]); i += 1
        s = []
        for _ in range(n):
            s.append([F(int(x), den) for x in toks[i:i + 27]]); i += 27
        out.append(s)
    return out


def subpatterns(s, budget, maxsol, tlimit=60):
    coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    cells = F138.cells(s)
    terms, cell_terms = [], []
    for (i, j, k), ts in cells.items():
        idx = []
        for t in ts:
            idx.append(len(terms)); terms.append((pos[(t, i)], pos[(t, 9 + j)], pos[(t, 18 + k)]))
        cell_terms.append(((i, j, k) in F138.TGT, idx))
    m = len(terms)
    zc = [ci for ci, (tg, idx) in enumerate(cell_terms) if not tg]
    nv = n + m + len(zc)
    A, lo, hi = [], [], []

    def row(entries, l, h):
        r = np.zeros(nv)
        for a, v in entries:
            r[a] += v
        A.append(r); lo.append(l); hi.append(h)
    for ti, (a, b, c) in enumerate(terms):
        for x in (a, b, c):
            row([(n + ti, 1), (x, -1)], -np.inf, 0)
        row([(n + ti, 1), (a, -1), (b, -1), (c, -1)], -2, np.inf)
    for zi, ci in enumerate(zc):
        idx = cell_terms[ci][1]
        y = n + m + zi
        row([(n + t, 1) for t in idx] + [(y, -len(idx))], -np.inf, 0)
        row([(n + t, 1) for t in idx] + [(y, -2)], 0, np.inf)
    for tg, idx in cell_terms:
        if tg:
            row([(n + t, 1) for t in idx], 1, np.inf)
    row([(i, 1) for i in range(n)], 0, budget)
    # every target cell has a term in R's patterns; the 27 target cells must be covered, also by cells absent from s
    tg_cov = sum(1 for tg, _ in cell_terms if tg)
    sols = []
    if tg_cov < 27:
        return sols, "target cell without any term"
    for _ in range(maxsol):
        cons = LinearConstraint(np.array(A), np.array(lo), np.array(hi))
        r = milp(np.concatenate([np.ones(n), np.zeros(m + len(zc))]), constraints=cons, integrality=np.ones(nv),
                 bounds=Bounds(0, 1), options={"time_limit": tlimit})
        if r.status != 0 or r.x is None:
            return sols, ("infeasible" if r.status == 2 else f"status {r.status}")
        keep = [i for i in range(n) if r.x[i] > 0.5]
        sols.append(keep)
        rr = np.zeros(nv)
        for i in range(n):
            rr[i] = 1 if i in keep else -1
        A.append(rr); lo.append(-np.inf); hi.append(len(keep) - 1)
    return sols, "max solutions"


def solve_binomial_subpattern(s, keep):
    """all cells binomial on the sub-pattern: try signs over F_2 with absolute values 1."""
    coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    sub = [[F(0)] * 27 for _ in s]
    for i in keep:
        t, c = coords[i]
        sub[t][c] = F(1)
    cl = F138.cells(sub)
    multi = [cell for cell, ts in cl.items() if not (((cell in F138.TGT) and len(ts) == 1) or ((cell not in F138.TGT) and len(ts) == 2))]
    if multi:
        return dict(binomial=False, multi_cells=len(multi))
    cs = [(t, c) for t, r in enumerate(sub) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(cs)}
    rows, rhs = [], []
    for (i, j, k), ts in cl.items():
        r = [0] * len(cs)
        for t in ts:
            for a in (pos[(t, i)], pos[(t, 9 + j)], pos[(t, 18 + k)]):
                r[a] += 1
        rows.append(r); rhs.append(0 if (i, j, k) in F138.TGT else 1)
    sg = gf2_solve(rows, len(cs), rhs)
    if sg is None:
        return dict(binomial=True, signs_solvable=False)
    for a, (t, c) in enumerate(cs):
        sub[t][c] = F(-1) if sg[a] else F(1)
    sub = [r for r in sub if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]
    return dict(binomial=True, signs_solvable=True, valid=F138.valid_exact(sub), rank=len(sub),
                support=sum(1 for r in sub for x in r if x), scheme=[[str(x) for x in r] for r in sub])


def screen(s, budget, maxsub):
    rec = {}
    st, pairs, flips, merges = PV.special_analysis(s)
    rec["support"] = sum(1 for r in s for x in r if x)
    rec.update(d=st["d"], trivial=st["trank"], moduli=st["moduli"], multi_cells=len(st["other"]), same_support_pairs=len(pairs),
               generic_prop=sum(f["generic"] for f in flips), special_prop=sum(not f["generic"] for f in flips))
    sp = []
    for f in flips:
        if not f["generic"]:
            sp.append(dict(pair=f["pair"], slot=f["slot"], valid=PV.valid_exact(f["point"])))
    rec["special"] = sp
    mg = []
    for m in merges:
        base = s if m["generic"] else m["point"]
        ok_point = PV.valid_exact(base)
        red = PV.merge_products(base, m["pair"][0], m["pair"][1], m["slots"])
        mg.append(dict(pair=m["pair"], slots=m["slots"], generic=m["generic"], point_valid=ok_point, merged_rank=len(red),
                       merged_valid=PV.valid_exact(red) if ok_point else False,
                       scheme=[[str(x) for x in r] for r in red] if ok_point else None))
    rec["merges"] = mg
    dg = PV.degeneration(s, st)
    rec["degeneration"] = dg
    if dg.get("vanish", 0) > 0:
        pv = []
        for t in range(len(s)):
            r = PV.degeneration(s, st, force_product=t)
            if r["status"] == 0:
                pv.append(dict(product=t, **r))
        rec["product_vanish"] = pv
    sols, why = subpatterns(s, budget, maxsub)
    coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    rec["subpatterns"] = dict(found=len(sols), stop=why, results=[dict(size=len(k), keep=[list(coords[i]) for i in k],
                                                                       **solve_binomial_subpattern(s, k)) for k in sols])
    return rec


def main():
    dump, den, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    budget = int(sys.argv[4]) if len(sys.argv) > 4 else 138
    maxsub = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    S = read_dump(dump, den)
    a, b = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, len(S))
    with open(outp, "a") as f:
        for i in range(a, min(b, len(S))):
            t0 = time.time()
            try:
                rec = screen(S[i], budget, maxsub)
            except Exception as e:  # recorded, not hidden
                rec = dict(error=repr(e))
            rec.update(index=i, seconds=round(time.time() - t0, 2))
            f.write(json.dumps(rec) + "\n"); f.flush()


if __name__ == "__main__":
    main()
