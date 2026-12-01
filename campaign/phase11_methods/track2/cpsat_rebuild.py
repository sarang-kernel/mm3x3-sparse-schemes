"""cpsat_rebuild.py -- way R08: pattern rebuild of R with 3 (and 4) freed products, CP-SAT admissibility + exact solver.

The 23 - K kept products keep their supports; the K freed products may take any support or vanish.  A CP-SAT model
(one worker) over the support bits of the freed products requires every target cell to keep a term and no zero cell to
keep exactly one term (necessary over every field), with total support at most BUDGET.  An infeasible model therefore
proves that no scheme over any field with support <= BUDGET keeps the supports of the kept products.  Feasible patterns
(no-good cuts, R's own pattern excluded at budget 138) go to the Phase 10 exact pattern solver (kept values free).
Usage: python cpsat_rebuild.py control | run K BUDGET OUT.jsonl [NSUB SEED] [MAXSOL]
"""
import itertools
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
sys.path.insert(0, P10)
from ortools.sat.python import cp_model  # noqa

_PS = None


def PS():
    global _PS
    if _PS is None:
        import pattern_solver
        _PS = pattern_solver
    return _PS


def admissible(s, freed, budget, maxsol=1, exclude=(), tlimit=60.0, objective=True, lin=None, need_vanish=0):
    kept = [t for t in range(len(s)) if t not in freed]
    fc = {}
    fsup = 0
    for t in kept:
        r = s[t]
        fsup += sum(1 for x in r if x)
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                fc[(i, j, k)] = fc.get((i, j, k), 0) + 1
    if budget - fsup < 0:
        return [], "infeasible", fsup, 0.0
    m = cp_model.CpModel()
    nf = len(freed)
    y = [[m.NewBoolVar(f"y{f}_{c}") for c in range(27)] for f in range(nf)]
    a = [m.NewBoolVar(f"a{f}") for f in range(nf)]
    for f in range(nf):
        for c in range(27):
            m.AddImplication(y[f][c], a[f])
        for sl in range(3):
            m.AddBoolOr([y[f][9 * sl + e] for e in range(9)] + [a[f].Not()])
    zc = {}

    def z(f, cl):
        key = (f, cl)
        if key not in zc:
            i, j, k = cl
            v = m.NewBoolVar("")
            m.AddBoolAnd([y[f][i], y[f][9 + j], y[f][18 + k]]).OnlyEnforceIf(v)
            m.AddBoolOr([y[f][i].Not(), y[f][9 + j].Not(), y[f][18 + k].Not(), v])
            zc[key] = v
        return zc[key]
    for cl in CELLS:
        c0 = fc.get(cl, 0)
        tg = cl in TGT
        if tg and c0 == 0:
            m.AddBoolOr([z(f, cl) for f in range(nf)])
        elif not tg and c0 == 1:
            m.AddBoolOr([z(f, cl) for f in range(nf)])
        elif not tg and c0 == 0:
            zs = [z(f, cl) for f in range(nf)]
            # sum in {0} or >= 2: for each f, z_f implies some other z
            for f in range(nf):
                m.AddBoolOr([zs[g] for g in range(nf) if g != f] + [zs[f].Not()])
    tot = sum(y[f][c] for f in range(nf) for c in range(27))
    m.Add(tot <= budget - fsup)
    if need_vanish:
        m.Add(sum(a) == nf - need_vanish)
    for ex in exclude:
        lits = [y[f][c].Not() if ex[f][c] else y[f][c] for f in range(nf) for c in range(27)]
        m.AddBoolOr(lits)
    if objective:
        m.Minimize(tot)
    sols = []
    status = "max solutions"
    t0 = time.time()
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = tlimit
    if lin is not None:
        solver.parameters.linearization_level = lin
    for _ in range(maxsol):
        r = solver.Solve(m)
        if r == cp_model.INFEASIBLE:
            status = "infeasible"; break
        if r not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            status = "unknown"; break
        bits = [[int(solver.Value(y[f][c])) for c in range(27)] for f in range(nf)]
        sols.append(bits)
        m.AddBoolOr([y[f][c].Not() if bits[f][c] else y[f][c] for f in range(nf) for c in range(27)])
    pats = []
    for bits in sols:
        pos = [(t, c) for t in kept for c in range(27) if s[t][c]]
        pos += [(freed[f], c) for f in range(nf) for c in range(27) if bits[f][c]]
        pats.append(sorted(pos))
    return pats, status, fsup, round(time.time() - t0, 2)


def solve_pats(pats, s0pat=None):
    out = []
    for P in pats:
        if s0pat is not None and P == s0pat:
            out.append(dict(size=len(P), status="start pattern")); continue
        r = PS().solve_pattern(P)
        item = dict(size=len(P), status=r["status"], reason=r.get("reason", ""), rank=r.get("rank"))
        if r["status"] == "solved":
            x = r["schemes"][0]
            item["scheme"] = to_hill(x)
            item["valid"] = valid_exact(x)
            item["support"] = support(x)
            item["canon_is_R"] = None
        out.append(item)
    return out


def own_bits(s, freed):
    return [[1 if s[t][c] else 0 for c in range(27)] for t in freed]


def control():
    R = load_R()
    S139 = load_txt(os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
    assert valid_exact(S139) and support(S139) == 139
    diff = [t for t in range(23) if [bool(x) for x in S139[t]] != [bool(x) for x in R[t]]]
    out = dict(changed_products=diff)
    other = [t for t in range(23) if t not in diff]
    rng = random.Random(3)
    third = rng.choice(other)
    freed = sorted(diff + [third])[:3] if len(diff) <= 2 else diff[:3]
    pats, st, fsup, sec = admissible(S139, freed, 138, maxsol=5)
    res = solve_pats(pats)
    got = [r for r in res if r.get("valid")]
    out["control_freed"] = freed
    out["ilp"] = st
    out["patterns"] = [(r["size"], r["status"]) for r in res]
    out["solved_valid_138"] = len([r for r in got if r["support"] == 138])
    out["same_pattern_as_R"] = [pattern(from_hill(r["scheme"])) == pattern(R) for r in got]
    out["seconds"] = sec
    # control 2: budget 137 from R itself with the same three products freed
    p2, st2, _, sec2 = admissible(R, freed, 137, maxsol=1)
    out["R_same_freed_b137"] = st2
    print(json.dumps(out))


def runk(K, budget, outp, nsub=0, seed=1, maxsol=5):
    R = load_R()
    subsets = list(itertools.combinations(range(23), K))
    if nsub:
        random.Random(seed).shuffle(subsets)
        subsets = subsets[:nsub]
    done = set()
    if os.path.exists(outp):
        done = {tuple(json.loads(l)["freed"]) for l in open(outp)}
    Rpat = pattern(R)
    for fr in subsets:
        if tuple(fr) in done:
            continue
        t0 = time.time()
        ex = [own_bits(R, fr)] if budget >= 138 else []
        pats, st, fsup, sec = admissible(R, list(fr), budget, maxsol=maxsol, exclude=ex)
        res = solve_pats(pats, Rpat)
        with open(outp, "a") as f:
            f.write(json.dumps(dict(freed=list(fr), ilp=st, fixed_support=fsup, patterns=res, seconds=round(time.time() - t0, 2))) + "\n")


def automorphisms(R):
    """product permutations induced by the slot/basis permutation maps that preserve R's support pattern."""
    import pattern_canon as PC
    rows = [sum(1 << c for c in range(27) if R[t][c]) for t in range(23)]
    idx = {m: t for t, m in enumerate(rows)}
    assert len(idx) == 23
    perms = set()
    for t0, t1, t2 in PC._maps():
        img = [t0[m & 511] | t1[(m >> 9) & 511] | t2[(m >> 18) & 511] for m in rows]
        if all(x in idx for x in img):
            perms.add(tuple(idx[x] for x in img))
    return sorted(perms)


def orbit_reps(K, perms):
    seen, reps = set(), []
    for fr in itertools.combinations(range(23), K):
        if fr in seen:
            continue
        orb = {tuple(sorted(p[t] for t in fr)) for p in perms}
        seen |= orb
        reps.append(fr)
    return reps


def drive(mode, outp, nsub=0, seed=1):
    R = load_R()
    perms = automorphisms(R)
    Rpat = pattern(R)
    cR = canon_key(Rpat)
    if mode == "k3b137":
        subsets = orbit_reps(3, perms)
    elif mode == "k4b137":
        subsets = orbit_reps(4, perms)
        random.Random(seed).shuffle(subsets)
        subsets = subsets[:nsub] if nsub else subsets
    elif mode == "k3rank22":
        subsets = orbit_reps(3, perms)
        random.Random(seed).shuffle(subsets)
        subsets = subsets[:nsub] if nsub else subsets
    elif mode == "k3b138new":
        subsets = orbit_reps(3, perms)
        random.Random(seed).shuffle(subsets)
        subsets = subsets[:nsub] if nsub else subsets
    done = set()
    if os.path.exists(outp):
        done = {tuple(json.loads(l)["freed"]) for l in open(outp)}
    else:
        with open(outp, "a") as f:
            f.write(json.dumps(dict(header=True, mode=mode, automorphisms=perms, subsets=len(subsets))) + "\n")
        done = set()
    for fr in subsets:
        if tuple(fr) in done:
            continue
        t0 = time.time()
        rec = dict(freed=list(fr))
        if mode == "k3rank22":
            pats, st, fsup, sec = admissible(R, list(fr), 999, maxsol=1, objective=False, lin=2, tlimit=120, need_vanish=1)
            rec.update(ilp=st, fixed_support=fsup)
            if pats:
                rec["patterns"] = [dict(size=len(P), status="admissible (not solved)") for P in pats]
                rec["pattern_positions"] = pats
        elif mode in ("k3b137", "k4b137"):
            pats, st, fsup, sec = admissible(R, list(fr), 137, maxsol=1, objective=False, lin=2, tlimit=120)
            rec.update(ilp=st, fixed_support=fsup)
            if pats:
                pats, st2, _, _ = admissible(R, list(fr), 137, maxsol=5, objective=True, lin=2, tlimit=300)
                rec["patterns"] = solve_pats(pats)
        else:
            ex, found, nR = [], [], 0
            for _ in range(10):
                pats, st, fsup, sec = admissible(R, list(fr), 138, maxsol=1, exclude=ex, objective=False, lin=2, tlimit=120)
                if not pats:
                    break
                P = pats[0]
                bits = [[0] * 27 for _ in fr]
                for (t, c) in P:
                    if t in fr:
                        bits[fr.index(t)][c] = 1
                ex.append(bits)
                if canon_key(P) == cR:
                    nR += 1
                    continue
                found.append(P)
            rec.update(ilp=st, R_equivalent=nR, other=len(found))
            if found:
                rec["patterns"] = solve_pats(found)
        rec["seconds"] = round(time.time() - t0, 2)
        with open(outp, "a") as f:
            f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    elif sys.argv[1] == "drive":
        a = sys.argv
        drive(a[2], a[3], int(a[4]) if len(a) > 4 else 0, int(a[5]) if len(a) > 5 else 1)
    else:
        a = sys.argv
        runk(int(a[2]), int(a[3]), a[4], int(a[5]) if len(a) > 5 else 0, int(a[6]) if len(a) > 6 else 1, int(a[7]) if len(a) > 7 else 5)
