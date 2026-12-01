"""t47cfg.py -- sub-method T47.c1 of slice-4 parent T47 (pattern DPLL with parity propagation and no-good learning).

Configuration: budget 138 (parent 137); universes = the supports of the 13 rank-23 start files (four 139 classes,
Laderman, two support-142 collection files, six BILR schemes), of the 62 slice-4 strict-track scheme files
(P11/schemes/T41_*, T42_1, T43_1, T45_*, T48_*, T49_*) and of all 17,376 integer-collection schemes, 10 s per universe;
values widened from {-1, 1} to Z_(2) (integers, and rationals with odd denominators), in particular {-2, ..., 2}.
Principle of the widening: reducing a scheme with entries in Z_(2) modulo 2 gives an F2 scheme whose support is the
set O of odd entries, so O satisfies the parity law; hence the DPLL over sub-patterns O of the universe U with
|O| <= budget is a complete necessary-condition search for any Z_(2) scheme of support <= budget inside U.  Each leaf
O is decided (i) by the parent's +-1 sign oracle on O and, failing that, (ii) by an exact CP-SAT model (1 worker) with
entries +-1 on O and {-2, 0, 2} on U minus O, total support <= budget.  A SAT answer is a verified scheme.

Controls: (a) the parent's: Smirnov 139 support + 20 random extra positions at budget 139 (must find the 139);
(b) for the widened oracle: an allowed scheme with entries of absolute value 2 (Smirnov 139 walked with exact cap-2
flips until a rank-23 state with a +-2 entry appears); DPLL on its support at budget = its support must reach a leaf
and the sign oracle or the CP-SAT step must return a valid scheme.

Usage: python t47cfg.py T47.c1 control|scored OUT.json WALL_S SEED
"""
import glob
import os

import numpy as np
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3  # noqa: E402

L = t3.L
sys.path.insert(0, os.path.join(t3.P11, "slice4"))
from T47_pattern_dpll import DPLL  # noqa: E402

CTL_B = []
SLICE4_SCHEMES = ["T41_*.json", "T42_*.json", "T43_*.json", "T45_*.json", "T48_*.json", "T49_*.json"]


def scheme_from_vals(U, vals):
    out = []
    for t in range(U.shape[0]):
        f = [0] * 27
        for e in range(27):
            if U[t, e]:
                f[e] = vals.get((t, e), 0)
        if any(f[0:9]) and any(f[9:18]) and any(f[18:27]):
            out.append((tuple(f[0:9]), tuple(f[9:18]), tuple(f[18:27])))
    return out


def cpsat_even(U, O, budget, tmax=60.0):
    """exact: entries +-1 on O, {-2,0,2} on U minus O, sum of products = T, support <= budget."""
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    x = {}
    nz = []
    for t in range(U.shape[0]):
        for e in range(27):
            if not U[t, e]:
                continue
            if O[t, e]:
                x[(t, e)] = m.NewIntVarFromDomain(cp_model.Domain.FromValues([-1, 1]), "o%d_%d" % (t, e))
            else:
                v = m.NewIntVarFromDomain(cp_model.Domain.FromValues([-2, 0, 2]), "e%d_%d" % (t, e))
                bnz = m.NewBoolVar("n%d_%d" % (t, e))
                m.Add(v == 0).OnlyEnforceIf(bnz.Not())
                m.Add(v != 0).OnlyEnforceIf(bnz)
                x[(t, e)] = v
                nz.append(bnz)
    m.Add(sum(nz) + int(O.sum()) <= budget)
    cells = {}
    for t in range(U.shape[0]):
        I = [i for i in range(9) if U[t, i]]
        J = [j for j in range(9) if U[t, 9 + j]]
        K = [k for k in range(9) if U[t, 18 + k]]
        for i in I:
            for j in J:
                y = m.NewIntVar(-4, 4, "")
                m.AddMultiplicationEquality(y, [x[(t, i)], x[(t, 9 + j)]])
                for k in K:
                    z = m.NewIntVar(-8, 8, "")
                    m.AddMultiplicationEquality(z, [y, x[(t, 18 + k)]])
                    cells.setdefault((i, j, k), []).append(z)
    for c in L.TGT:
        if c not in cells:
            return "unsat", None
    for c, zs in cells.items():
        m.Add(sum(zs) == int(L.T_ARR[c]))
    S = cp_model.CpSolver()
    S.parameters.num_workers = 1
    S.parameters.max_time_in_seconds = tmax
    r = S.Solve(m)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        vals = {k: int(S.Value(v)) for k, v in x.items()}
        return "sat", scheme_from_vals(U, vals)
    if r == cp_model.INFEASIBLE:
        return "unsat", None
    return "unknown", None


def universes(mode, rng, wall):
    st = L.starts()
    if mode == "control":
        P = L.pattern_of(st["smirnov139"])
        off = [(t, e) for t in range(23) for e in range(27) if not P[t, e]]
        for t, e in rng.sample(off, 20):
            P[t, e] = True
        out = [("ctl_a_smirnov139_plus20", P, 139, wall / 2)]
        fs = L.FlipState(st["smirnov139"], 2)
        for it in range(200000):
            mv = fs.random_flip(rng)
            if mv is None:
                continue
            i, j, s, p, q, yi, zj = mv
            if yi == L.Z9 or zj == L.Z9:
                continue
            fs.apply_flip(i, j, s, p, q, yi, zj, merge=False)
            if fs.supp <= 150 and any(abs(e) == 2 for pid in fs.ids for f in fs.P[pid] for e in f):
                break
        sch = fs.scheme()
        assert L.valid(sch)
        CTL_B.append(sch)
        out.append(("ctl_b_cap2_walk_s%d" % L.support(sch), L.pattern_of(sch), L.support(sch), wall / 2))
        return out
    out = []
    for k in sorted(st):
        if len(st[k]) == 23:
            out.append(("start_" + k, L.pattern_of(st[k]), 138, 10.0))
    for pat in SLICE4_SCHEMES:
        for f in sorted(glob.glob(os.path.join(t3.P11, "schemes", pat))):
            s = L.load(f)
            if len(s) == 23:
                out.append(("slice4_" + os.path.basename(f), L.pattern_of(s), 138, 10.0))
    a, sup = t3.hks_all()
    order = list(range(len(a)))
    rng.shuffle(order)
    out += [("hks%d_s%d" % (n, sup[n]), a[n] != 0, 138, 10.0) for n in order]
    return out


def main(cid, mode, out, wall, seed):
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode, thresh=139 if mode == "control" else 138,
                 exclude=[] if mode == "control" else t3.excl139())
    univ = universes(mode, rng, wall)
    deadline = time.time() + wall
    ostat = {}
    per = []
    leaves_by_size = {}
    ctl = {}
    for name, U, budget, slot in univ:
        if time.time() > deadline:
            break
        blocked = set()
        found = []

        def on_leaf(O, U=U, budget=budget):
            key = O.tobytes()
            if key in blocked:
                return
            blocked.add(key)
            n = int(O.sum())
            leaves_by_size[n] = leaves_by_size.get(n, 0) + 1
            if not L.wasted(O):
                Pc = O[O[:, 0:9].any(1) & O[:, 9:18].any(1) & O[:, 18:27].any(1)]
                res, sch = L.sign_oracle(Pc, conf_budget=100000)
                ostat["pm1_" + res] = ostat.get("pm1_" + res, 0) + 1
                if res == "sat":
                    assert L.valid(sch)
                    rec.offer(sch)
                    found.append(("pm1", L.support(sch)))
                    return
            r2, sch2 = cpsat_even(U, O, budget)
            ostat["even_" + r2] = ostat.get("even_" + r2, 0) + 1
            if r2 == "sat":
                sch2 = [p for p in sch2 if any(p[0]) and any(p[1]) and any(p[2])]
                assert L.valid(sch2)
                rec.offer(sch2)
                found.append(("even", L.support(sch2), max(abs(e) for p in sch2 for f in p for e in f)))

        D = DPLL(U, budget, rng)
        r = D.search(min(deadline, time.time() + slot), on_leaf)
        per.append(dict(universe=name, budget=budget, vars=D.n, result=r, found=found, **D.stats))
        if mode == "control":
            ctl[name] = dict(result=r, found=found, leaves=D.stats["leaves"], budget=budget)
            if name.startswith("ctl_b") and not found and D.stats["leaves"] == 0:
                ctl[name]["note"] = "no leaf"
    if mode == "control" and CTL_B:
        # direct check of the widened (CP-SAT) leaf step: odd part of the +-2 control scheme as O, its support as U
        sch = CTL_B[0]
        U = L.pattern_of(sch)
        O = np.array([[e % 2 != 0 for f in p for e in f] for p in sch], dtype=bool)
        r2, s2 = cpsat_even(U, O, L.support(sch))
        ok2 = r2 == "sat" and L.valid([p for p in s2 if any(p[0]) and any(p[1]) and any(p[2])])
        ctl["cpsat_direct"] = dict(result=r2, valid=bool(ok2), odd=int(O.sum()), support=L.support(sch),
                                   n_pm2=int(sum(1 for p in sch for f in p for e in f if abs(e) == 2)),
                                   parity_ok=L.parity_violations(O) == 0)
    from collections import Counter
    res_count = dict(Counter(u["result"] for u in per))
    nonroot = [u for u in per if u["result"] != "unsat_root"]
    passed = None
    if mode == "control":
        a_ok = any(f[0] == "pm1" and f[1] <= 139 for f in ctl.get(univ[0][0], {}).get("found", []))
        b_ok = len(univ) > 1 and len(ctl.get(univ[1][0], {}).get("found", [])) > 0
        passed = bool(a_ok and b_ok and ctl.get("cpsat_direct", {}).get("valid"))
    t3.finish(rec, out, mode=mode, seed=seed, config=cid, n_universes=len(per), n_listed=len(univ),
              results=res_count, leaves_by_size={str(k): v for k, v in sorted(leaves_by_size.items())},
              oracle=ostat, nonroot_universes=nonroot[:200], control=ctl, control_passed=passed, time_to_hit=None)


if __name__ == "__main__":
    main(*t3.argv())
