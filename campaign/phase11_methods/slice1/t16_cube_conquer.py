"""T16 -- cube-and-conquer SAT with lookahead cubing on 6-product rebuilds mod 3 (strict track, Phase 11 slice 1).

Instance: a 139 class with a 6-subset F of products freed, the other 17 fixed; the freed coefficients are F_3 values
(bits n = nonzero, s = sign, value 2 = -1) and every cell must satisfy sum_{f in F} u_fi v_fj w_fk = residual_ijk
(mod 3), the residual being the tensor minus the fixed products.  Freed products may vanish (rank drop) but a used
product has three nonzero slots; lex order on the freed products' n-vectors and sign normalisation break symmetry;
support of the freed products <= BUDGET - fixed support (totalizer).
Cubing: a lookahead tree of depth D; at each node every free n-variable is probed with unit propagation in both
polarities (failed literals are fixed), and the variable maximising |implied(x)| * |implied(-x)| (march-style product)
is branched on.  Conquer: CaDiCaL 1.9.5 under the cube's assumptions with a conflict budget per cube.
A SAT cube gives a mod-3 scheme; its support pattern is handed to the exact rational pattern solver (lift).

Usage: python t16_cube_conquer.py control SEED OUTTAG
       python t16_cube_conquer.py scored SEED WALL_SECONDS OUTTAG
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TGT, Log, clean, cpu_seconds, rank, save_scheme, starts, support  # noqa: E402
from patip import exact_solve  # noqa: E402

CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def m3(x):
    x = F(x)
    assert x.denominator == 1
    return int(x) % 3


def encode(S, freed, budget):
    fixed = [t for t in range(len(S)) if t not in freed]
    fsup = sum(1 for t in fixed for x in S[t] if x)
    res = {}
    for (i, j, k) in CELLS:
        v = (1 if (i, j, k) in TGT else 0) - sum(m3(S[t][i]) * m3(S[t][9 + j]) * m3(S[t][18 + k]) for t in fixed)
        res[(i, j, k)] = v % 3
    pool = IDPool()
    cl = []
    K = len(freed)
    n = [[pool.id(("n", f, c)) for c in range(27)] for f in range(K)]
    s = [[pool.id(("s", f, c)) for c in range(27)] for f in range(K)]
    e = [pool.id(("e", f)) for f in range(K)]
    for f in range(K):
        for c in range(27):
            cl.append([n[f][c], -s[f][c]])
            cl.append([-n[f][c], e[f]])
        for b in range(3):
            cl.append([-e[f]] + [n[f][9 * b + a] for a in range(9)])
    for (i, j, k) in CELLS:
        r = [pool.id(("r", 0, i, j, k, a)) for a in range(3)]
        cl += [[r[0]], [-r[1]], [-r[2]]]
        for f in range(K):
            a_, b_, c_ = (f, i), (f, 9 + j), (f, 18 + k)
            tn = pool.id(("tn", f, i, j, k)); ts = pool.id(("ts", f, i, j, k))
            na, nb, nc = n[f][i], n[f][9 + j], n[f][18 + k]
            sa, sb, sc = s[f][i], s[f][9 + j], s[f][18 + k]
            cl += [[-tn, na], [-tn, nb], [-tn, nc], [tn, -na, -nb, -nc]]
            for x in (0, 1):
                for y in (0, 1):
                    for z in (0, 1):
                        par = (x + y + z) % 2
                        lit = [(-sa if x else sa), (-sb if y else sb), (-sc if z else sc)]
                        cl.append(lit + ([ts] if par else [-ts]))
            nr = [pool.id(("r", f + 1, i, j, k, a)) for a in range(3)]
            cl.append(nr)
            for a in range(3):
                for b in range(a + 1, 3):
                    cl.append([-nr[a], -nr[b]])
            for a in range(3):
                cl.append([-r[a], tn, nr[a]])                       # term 0
                cl.append([-r[a], -tn, ts, nr[(a + 1) % 3]])        # term +1
                cl.append([-r[a], -tn, -ts, nr[(a + 2) % 3]])       # term -1
            r = nr
        cl.append([r[res[(i, j, k)]]])
    allp = [n[f][c] for f in range(K) for c in range(27)]
    cl += CardEnc.atmost(lits=allp, bound=budget - fsup, vpool=pool, encoding=EncType.kmtotalizer).clauses
    for f in range(K - 1):
        X, Y = n[f], n[f + 1]
        eq = pool.id(("lex", f, 0)); cl.append([eq])
        for c in range(27):
            nxt = pool.id(("lex", f, c + 1))
            cl += [[-eq, X[c], -Y[c]], [-eq, -X[c], -Y[c], nxt], [-eq, X[c], Y[c], nxt]]
            eq = nxt
    for f in range(K):
        for blk in (0, 1):
            prev = None
            for a in range(9):
                c = 9 * blk + a
                cl.append([-n[f][c], -s[f][c]] + ([prev] if prev else []))
                pv = pool.id(("pre", f, c)); cl.append([-n[f][c], pv])
                if prev:
                    cl.append([-prev, pv])
                prev = pv
    return cl, n, s, fixed, fsup


def lookahead_cubes(sv, nvars, depth, log_budget=4000):
    """returns (list of cubes, number of failed-literal prunings); a cube is a list of assumption literals."""
    out, pruned = [], [0]

    def node(cube, d):
        ok, imp = sv.propagate(assumptions=cube)
        if not ok:
            pruned[0] += 1
            return
        fixedset = set(abs(l) for l in imp)
        if d == 0:
            out.append(cube); return
        best, bv = None, -1
        cube2 = list(cube)
        for v in nvars:
            if v in fixedset:
                continue
            okp, ip = sv.propagate(assumptions=cube2 + [v])
            okn, inn = sv.propagate(assumptions=cube2 + [-v])
            if not okp and not okn:
                pruned[0] += 1
                return
            if not okp:
                cube2.append(-v); continue
            if not okn:
                cube2.append(v); continue
            sc = (len(ip) - len(imp) + 1) * (len(inn) - len(imp) + 1)
            if sc > bv:
                best, bv = v, sc
        if best is None:
            out.append(cube2); return
        node(cube2 + [best], d - 1)
        node(cube2 + [-best], d - 1)
    node([], depth)
    return out, pruned[0]


def run_instance(S, freed, budget, depth, conflicts, log, label, control):
    t0 = time.time()
    cl, n, s, fixed, fsup = encode(S, freed, budget)
    # lookahead propagation with Glucose 4 (its propagate() is ~500x faster than CaDiCaL's through pysat on this
    # formula); conquering with CaDiCaL 1.9.5
    la = Solver(name="glucose4", bootstrap_with=cl)
    nvars = [n[f][c] for f in range(len(freed)) for c in range(27)]
    cubes, pruned = lookahead_cubes(la, nvars, depth)
    la.delete()
    sv = Solver(name="cadical195", bootstrap_with=cl)
    tcube = round(time.time() - t0, 1)
    stats = dict(sat=0, unsat=0, limit=0)
    found = None
    for cube in cubes:
        sv.conf_budget(conflicts)
        r = sv.solve_limited(assumptions=cube)
        if r is True:
            stats["sat"] += 1
            M = set(l for l in sv.get_model() if l > 0)
            sch = [list(S[t]) for t in fixed]
            for f in range(len(freed)):
                sch.append([F(0) if n[f][c] not in M else (F(-1) if s[f][c] in M else F(1)) for c in range(27)])
            found = clean(sch)
            break
        elif r is False:
            stats["unsat"] += 1
        else:
            stats["limit"] += 1
    sv.delete()
    rec = dict(event="instance", label=label, freed=freed, budget=budget, cubes=len(cubes), pruned=pruned, cube_s=tcube,
               seconds=round(time.time() - t0, 1), **stats)
    if found is not None:
        msup = support(found)
        rec.update(mod3_support=msup, mod3_rank=rank(found))
        # mod-3 validity check of the model
        ok3 = all((sum(int(r[i]) * int(r[9 + j]) * int(r[18 + k]) for r in found) - (1 if (i, j, k) in TGT else 0)) % 3 == 0 for (i, j, k) in CELLS)
        rec["mod3_valid"] = ok3
        pos = [(t, c) for t, r in enumerate(found) for c in range(27) if r[c]]
        st, sch, info = exact_solve(pos, timeout=60)
        rec["lift"] = st
        for x in sch:
            if support(x) <= 139 or rank(x) <= 22:
                p, vr = save_scheme("T16", x, label, control=control)
                rec.setdefault("saved", []).append([p, vr.get("valid"), support(x), rank(x)])
    rec["verdict"] = "SAT" if found is not None else ("UNSAT" if stats["limit"] == 0 else "OPEN")
    log(**rec)
    return rec


def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    rng = random.Random(seed)
    S = starts()
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    if mode == "control":
        tag = sys.argv[3]
        log = Log(f"T16_{tag}")
        res = []
        jobs = [(nm, sorted(rng.sample(range(23), 6))) for nm in (names[0], names[0], names[1])]
        for nm, fr in jobs:
            r = run_instance(S[nm], fr, 139, 6, 200000, log, f"ctl_{nm}", True)
            res.append(r)
        passed = all(r["verdict"] == "SAT" and r.get("mod3_valid") for r in res)
        log(event="control_end", passed=passed, cpu=round(cpu_seconds(), 1))
        print(json.dumps(dict(passed=passed, res=res)))
        return
    wall, tag = float(sys.argv[3]), sys.argv[4]
    log = Log(f"T16_{tag}")
    t0 = time.time()
    res = []
    while time.time() - t0 < wall:
        nm = names[len(res) % 4]
        fr = sorted(rng.sample(range(23), 6))
        res.append(run_instance(S[nm], fr, 137, 6, 200000, log, nm, False))
    v = {}
    for r in res:
        v[r["verdict"]] = v.get(r["verdict"], 0) + 1
    log(event="end", instances=len(res), verdicts=v, cpu=round(cpu_seconds(), 1))
    print(json.dumps(dict(instances=len(res), verdicts=v)))


if __name__ == "__main__":
    main()
