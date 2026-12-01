"""T13 -- library-assembly integer program (strict track, Phase 11 slice 1).

Library: distinct rank-one products (each factor normalised so that its first nonzero is positive; the overall sign
goes into the scalar) taken from allowed schemes, plus factor-sign variants of the products of the 139 classes.
Model (CP-SAT, one worker): for every library product i and scalar value v in {-2,-1,1,2} a Boolean b_iv (at most one
per i); for every one of the 729 cells the exact linear equation sum_i sum_v v * P_i[cell] * b_iv = T[cell];
at most 23 products; support = sum_i |P_i| * (sum_v b_iv) <= BUDGET and minimised.  A solution is an exact scheme
(the equations are the 729 identities); it is re-verified with exact rationals and verify.py.

Usage: python t13_library_assembly.py control SEED WALL OUTTAG
       python t13_library_assembly.py scored SEED WALL OUTTAG [MAXSUP]
"""
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np
from ortools.sat.python import cp_model

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TGT, Log, clean, cpu_seconds, from_int, hks, rank, save_scheme, starts, support, valid_exact  # noqa: E402

VALS = (-2, -1, 1, 2)
HINT = None


def norm(r):
    r = [int(x) for x in r]
    out = []
    for b in range(3):
        f = r[9 * b:9 * b + 9]
        nz = next(x for x in f if x)
        out += [x * (1 if nz > 0 else -1) for x in f]
    return tuple(out)


def sign_variants(r):
    r = norm(r)
    facs = []
    for b in range(3):
        f = list(r[9 * b:9 * b + 9])
        idx = [e for e in range(9) if f[e]][1:]
        vs = []
        for flips in itertools.product((1, -1), repeat=len(idx)):
            g = f[:]
            for e, sg in zip(idx, flips):
                g[e] *= sg
            vs.append(g)
        facs.append(vs)
    return [tuple(a + b + c) for a in facs[0] for b in facs[1] for c in facs[2]]


def assemble(lib, budget, wall, seed, log, label, control=False):
    t0 = time.time()
    lib = sorted(set(lib))
    m = cp_model.CpModel()
    b = [[m.NewBoolVar(f"b{i}_{v}") for v in VALS] for i in range(len(lib))]
    x = []
    for i in range(len(lib)):
        xi = m.NewBoolVar(f"x{i}")
        m.Add(sum(b[i]) == xi)
        x.append(xi)
    bycell = {}
    sup = []
    for i, r in enumerate(lib):
        us = [e for e in range(9) if r[e]]; vs = [e for e in range(9) if r[9 + e]]; ws = [e for e in range(9) if r[18 + e]]
        sup.append(len(us) + len(vs) + len(ws))
        for a in us:
            for bb in vs:
                for c in ws:
                    bycell.setdefault((a, bb, c), []).append((i, r[a] * r[9 + bb] * r[18 + c]))
    for cell in [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]:
        terms = bycell.get(cell, [])
        tgt = 1 if cell in TGT else 0
        if not terms:
            if tgt:
                return dict(label=label, status="infeasible_no_term", library=len(lib))
            continue
        m.Add(sum(v * coef * b[i][vi] for (i, coef) in terms for vi, v in enumerate(VALS)) == tgt)
    m.Add(sum(x) <= 23)
    supexpr = sum(s * xi for s, xi in zip(sup, x))
    if budget is not None:
        m.Add(supexpr <= budget)
    m.Minimize(supexpr)
    if HINT:
        # amendment: warm start (solution hint) from a complete scheme of the library, not from the target
        lix = {r: i for i, r in enumerate(lib)}
        on = set()
        for r in HINT:
            nr = norm(r)
            lam = 1
            for b_ in range(3):
                f = [int(z) for z in r[9 * b_:9 * b_ + 9]]
                lam *= 1 if next(z for z in f if z) > 0 else -1
            if nr in lix:
                on.add((lix[nr], VALS.index(lam)))
        for i in range(len(lib)):
            for vi in range(4):
                m.AddHint(b[i][vi], 1 if (i, vi) in on else 0)
    sv = cp_model.CpSolver()
    sv.parameters.num_workers = 1
    sv.parameters.max_time_in_seconds = max(10.0, wall - (time.time() - t0))
    sv.parameters.random_seed = seed
    build_s = round(time.time() - t0, 1)
    st = sv.Solve(m)
    name = sv.StatusName(st)
    rec = dict(label=label, library=len(lib), status=name, build_s=build_s, seconds=round(time.time() - t0, 1))
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sch = []
        for i in range(len(lib)):
            for vi, v in enumerate(VALS):
                if sv.Value(b[i][vi]):
                    r = [F(z) for z in lib[i]]
                    sch.append([v * z for z in r[:9]] + r[9:])
        sch = clean(sch)
        rec.update(support=support(sch), rank=rank(sch), valid=valid_exact(sch), bound=sv.BestObjectiveBound())
        rec["same_as_hint"] = bool(HINT) and set(norm(r) for r in sch) == set(norm(r) for r in HINT)
        if rec["valid"] and (rec["support"] <= 139 or rec["rank"] <= 22) and not rec["same_as_hint"]:
            p, vr = save_scheme("T13", sch, label, control=control)
            rec.update(saved=p, verify=vr.get("valid"))
    log(event="assemble", **rec)
    return rec


def main():
    mode, seed, wall, tag = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    rng = random.Random(seed)
    log = Log(f"T13_{tag}")
    S = starts()
    H = hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    global HINT
    use_hint = os.environ.get("T13_HINT", "0") == "1"
    if mode == "control":
        pick = rng.sample(range(len(H)), 300)
        lib = [norm(r) for i in pick for r in H[i]] + [norm(r) for r in S["smirnov139"]]
        if use_hint:
            hb = min(pick, key=lambda i: int(sup[i]))
            HINT = [list(r) for r in H[hb]]
            log(event="hint", scheme=f"hks{hb}", support=int(sup[hb]))
        r = assemble(lib, None if use_hint else 139, wall, seed, log, "ctl_300random_plus_smirnov" + ("_hint" if use_hint else ""), control=True)
        r["passed"] = bool(r.get("valid") and r.get("support", 999) <= 139)
        log(event="control_end", cpu=round(cpu_seconds(), 1), **r)
        print(json.dumps(r))
        return
    maxsup = int(sys.argv[5]) if len(sys.argv) > 5 else 150
    idx = [int(i) for i in np.nonzero(sup <= maxsup)[0]]
    lib = set(norm(r) for i in idx for r in H[i])
    nplain = len(lib)
    for nm in ("smirnov139", "laneA139", "c235e139", "classD139"):
        for r in S[nm]:
            lib.update(sign_variants(r))
    log(event="library", schemes=len(idx), products_from_collection=nplain, total=len(lib))
    if use_hint:
        HINT = [[int(z) for z in r] for r in S["smirnov139"]]
    r = assemble(list(lib), None if use_hint else 137, wall, seed, log, f"scored_lib{len(lib)}" + ("_hint" if use_hint else ""))
    log(event="end", cpu=round(cpu_seconds(), 1), **r)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
