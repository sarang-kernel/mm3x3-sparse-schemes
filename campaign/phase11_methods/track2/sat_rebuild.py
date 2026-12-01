"""sat_rebuild.py -- way R14: complete admissibility decisions for rebuilds of R by CDCL SAT (CaDiCaL 1.5.3 via pysat).

Same question as R08 (do the kept products' supports admit freed supports with every target cell covered and no zero cell
covered exactly once, within a support budget?), decided by a different procedure: a CNF with Tseitin AND-variables for
the cell coverage, a totalizer cardinality encoding of the budget, and lexicographic symmetry breaking between the freed
products (they are interchangeable, so any solution can be sorted).  UNSAT proves, over every field, that no scheme with
that budget keeps the kept products' supports (freed products may vanish).
Modes:  k4b137  all 4465 representatives of the 4-subsets of R's products (order-2 pattern automorphism), budget 137;
        k3b138  all 901 representatives of 3-subsets, budget 138, R's own freed supports excluded: every solution found is
                checked against R's pattern under the 1,296 maps, excluded by a no-good if equivalent, else sent to the
                exact pattern solver;
        k3b137  cross-check of R08 (all 901, budget 137).
Usage: python sat_rebuild.py control | MODE OUT.jsonl [START END]
"""
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
sys.path.insert(0, P10)
from pysat.solvers import Solver  # noqa
from pysat.card import CardEnc, EncType  # noqa
from pysat.formula import IDPool  # noqa


def cnf_for(s, freed, budget, exclude_sorted=None, nogoods=(), enc=EncType.totalizer, redundant=False):
    kept = [t for t in range(len(s)) if t not in freed]
    fc, fsup = {}, 0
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
    B = budget - fsup
    if B < 0:
        return None, None, fsup
    nf = len(freed)
    pool = IDPool()
    y = [[pool.id(("y", f, c)) for c in range(27)] for f in range(nf)]
    a = [pool.id(("a", f)) for f in range(nf)]
    cl = []
    for f in range(nf):
        for c in range(27):
            cl.append([-y[f][c], a[f]])
        for sl in range(3):
            cl.append([-a[f]] + [y[f][9 * sl + e] for e in range(9)])
    zc = {}

    def z(f, cell):
        key = (f, cell)
        if key not in zc:
            i, j, k = cell
            v = pool.id(("z", f, cell))
            cl.extend([[-v, y[f][i]], [-v, y[f][9 + j]], [-v, y[f][18 + k]], [v, -y[f][i], -y[f][9 + j], -y[f][18 + k]]])
            zc[key] = v
        return zc[key]
    for cell in CELLS:
        c0 = fc.get(cell, 0)
        tg = cell in TGT
        if (tg and c0 == 0) or (not tg and c0 == 1):
            cl.append([z(f, cell) for f in range(nf)])
            if redundant:
                i, j, k = cell
                cl.append([y[f][i] for f in range(nf)])
                cl.append([y[f][9 + j] for f in range(nf)])
                cl.append([y[f][18 + k] for f in range(nf)])
        elif not tg and c0 == 0:
            zs = [z(f, cell) for f in range(nf)]
            for f in range(nf):
                cl.append([-zs[f]] + [zs[g] for g in range(nf) if g != f])
    # lexicographic order y_0 <= y_1 <= ... (bit 0 most significant)
    for f in range(nf - 1):
        X, Y = y[f], y[f + 1]
        q = [pool.id(("q", f, i)) for i in range(28)]
        cl.append([q[0]])
        for i in range(27):
            cl.append([-q[i], -X[i], Y[i]])
            cl.append([-q[i], X[i], Y[i], q[i + 1]])
            cl.append([-q[i], -X[i], -Y[i], q[i + 1]])
    allv = [v for row in y for v in row]
    card = CardEnc.atmost(lits=allv, bound=B, vpool=pool, encoding=enc)
    cl.extend(card.clauses)
    for ng in ([exclude_sorted] if exclude_sorted is not None else []) + list(nogoods):
        cl.append([-y[f][c] if ng[f][c] else y[f][c] for f in range(nf) for c in range(27)])
    return cl, y, fsup


def solve(cl, y, tlimit=None, name="cadical153"):
    with Solver(name=name, bootstrap_with=cl) as S:
        ok = S.solve()
        if not ok:
            return None
        m = set(v for v in S.get_model() if v > 0)
        return [[1 if y[f][c] in m else 0 for c in range(27)] for f in range(len(y))]


def own_sorted(s, freed):
    return sorted([[1 if s[t][c] else 0 for c in range(27)] for t in freed])


def positions(s, freed, bits):
    kept = [t for t in range(len(s)) if t not in freed]
    pos = [(t, c) for t in kept for c in range(27) if s[t][c]]
    pos += [(freed[f], c) for f in range(len(freed)) for c in range(27) if bits[f][c]]
    return sorted(pos)


def automorphisms(R):
    import pattern_canon as PC
    rows = [sum(1 << c for c in range(27) if R[t][c]) for t in range(23)]
    idx = {m: t for t, m in enumerate(rows)}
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
        seen |= {tuple(sorted(p[t] for t in fr)) for p in perms}
        reps.append(fr)
    return reps


def decide(s, freed, budget, new_pattern=False, cR=None, max_iter=50):
    t0 = time.time()
    ex = own_sorted(s, freed) if new_pattern else None
    nogoods, nR, found = [], 0, []
    for _ in range(max_iter):
        cl, y, fsup = cnf_for(s, freed, budget, ex, nogoods, redundant=True)
        if cl is None:
            return dict(sat="UNSAT", fixed_support=fsup, seconds=round(time.time() - t0, 2))
        bits = solve(cl, y)
        if bits is None:
            break
        P = positions(s, freed, bits)
        if not new_pattern:
            return dict(sat="SAT", fixed_support=fsup, pattern=P, seconds=round(time.time() - t0, 2))
        nogoods.append(bits)
        if canon_key(P) == cR:
            nR += 1
            continue
        found.append(P)
    return dict(sat="UNSAT" if not found else "SAT", fixed_support=fsup, R_equivalent_excluded=nR, other=len(found),
                patterns=found, seconds=round(time.time() - t0, 2))


def control():
    R = load_R()
    cR = canon_key(pattern(R))
    s139 = load_txt(os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
    out = {}
    r1 = decide(s139, [1, 2, 9], 138)
    out["s139_freed_1_2_9_b138"] = r1["sat"]
    out["s139_solution_is_R_pattern"] = (canon_key(r1["pattern"]) == cR) if r1["sat"] == "SAT" else None
    out["s139_b137"] = decide(s139, [1, 2, 9], 137)["sat"]
    out["R_freed_0_1_2_3_b138"] = decide(R, [0, 1, 2, 3], 138)["sat"]
    out["R_freed_0_1_2_3_b138_new"] = decide(R, [0, 1, 2], 138, new_pattern=True, cR=cR)["sat"]
    print(json.dumps(out))


def run(mode, outp, lo=0, hi=None):
    R = load_R()
    cR = canon_key(pattern(R))
    perms = automorphisms(R)
    K = 4 if mode == "k4b137" else 3
    budget = 138 if mode == "k3b138" else 137
    reps = orbit_reps(K, perms)
    hi = len(reps) if hi is None else hi
    done = set()
    if os.path.exists(outp):
        for l in open(outp):
            d = json.loads(l)
            if "freed" in d:
                done.add(tuple(d["freed"]))
    else:
        with open(outp, "a") as f:
            f.write(json.dumps(dict(header=True, mode=mode, reps=len(reps), automorphisms=perms)) + "\n")
    for fr in reps[lo:hi]:
        if tuple(fr) in done:
            continue
        r = decide(R, list(fr), budget, new_pattern=(mode == "k3b138"), cR=cR)
        r["freed"] = list(fr)
        if r.get("patterns"):
            import pattern_solver as PS
            sol = []
            for P in r["patterns"]:
                q = PS.solve_pattern(P)
                item = dict(size=len(P), status=q["status"])
                if q["status"] == "solved":
                    item["scheme"] = to_hill(q["schemes"][0])
                sol.append(item)
            r["solved"] = sol
        if "pattern" in r and mode != "k3b138":
            pass
        with open(outp, "a") as f:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        a = sys.argv
        run(a[1], a[2], int(a[3]) if len(a) > 3 else 0, int(a[4]) if len(a) > 4 else None)
