"""t17c.py -- configurations of T17 (XL / Macaulay linearisation mod 3 of pattern-rebuild systems), track 3b.

T17.c1 (mode 'exhaustive'): instead of sampled 6-subsets, ALL deletion sets of size 2 (every pair of the scheme's
positions, which covers every 6-subset of freed products) and all deletion sets of size 3 inside the positions
that lie on no single-term target cell (a deletion set containing such a position empties a target cell, so it is
never admissible; for an all-binomial scheme this is every target cell).  Each set is tested with the slice-1
necessary cell conditions (t17_xl_mod3.admissible, unchanged); every admissible set is passed to XL+FXL (unchanged
solve_instance) with the deletion's products plus random others as the 6 freed products.  Finally a CP-SAT model
over the deletable positions asks for an admissible deletion set of ANY size >= 1 (closure condition on the
two-term zero cells), which decides the T17 instance space at every budget <= 138 for the scheme.
Positive control: the slice-1 control (complete mod-3 re-solve with D empty, and 24 soundness instances against
brute force) re-run with seed 171.

Usage: python t17c.py MID exhaustive START[,START...] [CONTROL_SEED]
"""
import itertools
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t17_xl_mod3 as X  # noqa: E402
from common import TGT  # noqa: E402


def load(name, S, H):
    if name in S:
        return S[name]
    if name.startswith("hks"):
        return common.from_int(H[int(name[3:])])
    return S[name]


def deletable(s):
    cl = common.cells(s)
    pos = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    out = []
    for (t, c) in pos:
        bad = False
        for cell, ts in cl.items():
            if cell in TGT and len(ts) == 1 and ts[0] == t and (cell[0] == c or 9 + cell[1] == c or 18 + cell[2] == c):
                bad = True
                break
        if not bad:
            out.append((t, c))
    return pos, out, cl


def closure_cpsat(s, pos, dl, cl, tlimit=120, min_del=1):
    """is there a nonempty deletion set (any size) satisfying the necessary cell conditions?"""
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    d = {p: m.NewBoolVar(str(p)) for p in dl}
    kill = {}
    for cell, ts in cl.items():
        for t in ts:
            ps = [(t, cell[0]), (t, 9 + cell[1]), (t, 18 + cell[2])]
            if any(p not in d for p in ps) and not any(p in d for p in ps):
                kill[(t, cell)] = 0
                continue
            lits = [d[p] for p in ps if p in d]
            k = m.NewBoolVar("")
            m.AddMaxEquality(k, lits)
            kill[(t, cell)] = k
    for cell, ts in cl.items():
        alive = [(1 - kill[(t, cell)]) if not isinstance(kill[(t, cell)], int) else 1 for t in ts]
        n_alive = sum(alive) if alive else 0
        if cell in TGT:
            m.Add(n_alive >= 1)
        else:
            b = m.NewBoolVar("")
            m.Add(n_alive != 1)
    m.Add(sum(d.values()) >= min_del)
    sv = cp_model.CpSolver()
    sv.parameters.num_workers = 1
    sv.parameters.max_time_in_seconds = tlimit
    st = sv.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "feasible", [p for p in dl if sv.Value(d[p])]
    return sv.StatusName(st), None


def main():
    mid, mode, names = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    cseed = int(sys.argv[4]) if len(sys.argv) > 4 else None
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    H = common.hks()
    if cseed is not None:
        rng = random.Random(cseed)
        okA = True
        nmz = ["smirnov139", "laneA139", "c235e139", "classD139"]
        for nm in nmz:
            fr = sorted(rng.sample(range(23), 6))
            rec, var, sol = X.solve_instance(S[nm], fr, [], 1, 120)
            log(event="control_complete", start=nm, freed=fr, **rec)
            okA &= rec["verdict"] == "sat" and rec.get("checked", False)
        agree, total = 0, 0
        for n_ in range(24):
            nm = nmz[n_ % 4]
            fr = sorted(rng.sample(range(23), 3))
            pos = [(t, c) for t in fr for c in range(27) if S[nm][t][c]]
            dele, flip = [], None
            if n_ % 3 == 1:
                for _ in range(300):
                    dd = rng.sample(pos, 2)
                    if X.admissible(S[nm], fr, dd):
                        dele = dd
                        break
                else:
                    dele = rng.sample(pos, 2)
            elif n_ % 3 == 2:
                touched = [c for c in X.CELLS if any(S[nm][t][c[0]] and S[nm][t][9 + c[1]] and S[nm][t][18 + c[2]] for t in fr)]
                flip = rng.choice(touched)
            rec, var, sol = X.solve_instance(S[nm], fr, dele, 1, 60, flip)
            b = X.brute(S[nm], fr, dele, flip)
            total += 1
            agree += rec["verdict"] == b
        # closure-model control: smirnov139 plus a cancelling pair (P, -P) of products; deleting both is admissible
        s0 = common.clean(S["smirnov139"])
        P = list(s0[0])
        sP = s0 + [P, [-P[0]] + P[1:] if P[0] else [-x if i < 9 else x for i, x in enumerate(P)]]
        sP[-1] = [(-x if i < 9 else x) for i, x in enumerate(P)]
        assert common.valid_exact(sP)
        pos_, dl_, cl_ = deletable(sP)
        cst_, cset_ = closure_cpsat(sP, pos_, dl_, cl_, min_del=1)
        ok_cl = cst_ == "feasible"
        log(event="control_closure", status=cst_, deleted=len(cset_ or []), ok=ok_cl)
        log(event="control_end", passed=bool(okA and agree == total and ok_cl), complete_ok=okA, agree=agree, total=total,
            closure_ok=ok_cl, cpu=round(c3.cpu(), 1))
    rng = random.Random(17)
    summary = []
    for nm in names:
        s = common.clean(load(nm, S, H))
        pos, dl, cl = deletable(s)
        n2 = n2a = n3 = n3a = 0
        adm = []
        for D in itertools.combinations(pos, 2):
            n2 += 1
            if X.admissible(s, list(range(len(s))), list(D)):
                n2a += 1
                adm.append(D)
        for D in itertools.combinations(dl, 3):
            n3 += 1
            if X.admissible(s, list(range(len(s))), list(D)):
                n3a += 1
                adm.append(D)
        xl = []
        for D in adm[:50]:
            prods = sorted({t for t, _ in D})
            others = [t for t in range(len(s)) if t not in prods]
            fr = sorted(prods + rng.sample(others, max(0, 6 - len(prods))))
            rec, var, sol = X.solve_instance(s, fr, list(D), 1, 60)
            xl.append(dict(D=[list(p) for p in D], freed=fr, verdict=rec["verdict"]))
        cst, cset = closure_cpsat(s, pos, dl, cl, min_del=1)
        cst137, cset137 = closure_cpsat(s, pos, dl, cl, min_del=max(1, len(pos) - 137))
        r = dict(start=nm, support=len(pos), deletable_positions=len(dl), pairs=n2, pairs_admissible=n2a,
                 triples_in_deletable=n3, triples_admissible=n3a, xl=xl, any_size_closure=cst,
                 closure_to_137=cst137, closure_to_137_set=[list(p) for p in cset137] if cset137 else None,
                 closure_set=[list(p) for p in cset] if cset else None, t=round(time.time() - t0, 1))
        log(event="start_end", **r)
        summary.append(r)
        print(json.dumps(r), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), summary=[(r["start"], r["pairs_admissible"], r["triples_admissible"], r["any_size_closure"]) for r in summary])


if __name__ == "__main__":
    main()
