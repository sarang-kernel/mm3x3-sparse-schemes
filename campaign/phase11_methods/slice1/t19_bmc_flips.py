"""T19 -- bounded model checking of k-step flip paths mod 3 (strict track, Phase 11 slice 1).

State: 23 products x 27 coefficients over F_3 (bits n = nonzero, s = sign; value 2 = -1).  One flip step chooses a
product A, a product B != A, a permutation (X, Y, Z) of the three slots, a sign e (B.X = (-1)^e A.X, nonzero) and a
multiplier d in {1, 2}; then A.Y <- A.Y + d B.Y and B.Z <- B.Z - d (-1)^e A.Z, everything else unchanged.  This is the
flip x(x)y(x)z + x(x)y'(x)z' = x(x)(y + d y')(x)z + x(x)y'(x)(z' - d z) and preserves the tensor.  Selected factors of A
and B are copied into selector variables, updates are clauses over (old value, selected value, d, e), untouched
products have frame axioms.  Goal after k steps: support <= BUDGET (totalizer) or some product with a zero slot (rank
<= 22).  Iterative deepening k = 1..KMAX per start with CaDiCaL 1.9.5 under a conflict budget.  A model is replayed
over Z with multipliers +-1 (the shared-factor condition re-checked over Z) and the end scheme verified exactly.

Usage: python t19_bmc_flips.py control SEED OUTTAG
       python t19_bmc_flips.py scored WALL_SECONDS KMAX OUTTAG
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

from pysat.card import CardEnc, EncType, ITotalizer
from pysat.formula import IDPool
from pysat.solvers import Solver

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Log, clean, cpu_seconds, rank, save_scheme, starts, support, valid_exact  # noqa: E402

PERMS = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]
NP = 23


def vlits(n, s, val):
    """literals whose conjunction means 'coefficient == val' (val in 0, 1, 2)."""
    return [-n] if val == 0 else ([n, -s] if val == 1 else [n, s])


def build(start, k, budget):
    pool = IDPool()
    cl = []
    N = [[[pool.id(("n", t, p, c)) for c in range(27)] for p in range(NP)] for t in range(k + 1)]
    S = [[[pool.id(("s", t, p, c)) for c in range(27)] for p in range(NP)] for t in range(k + 1)]
    for t in range(k + 1):
        for p in range(NP):
            for c in range(27):
                cl.append([N[t][p][c], -S[t][p][c]])
    for p in range(NP):
        for c in range(27):
            v = int(start[p][c]) % 3
            cl.append([N[0][p][c]] if v else [-N[0][p][c]])
            cl.append([S[0][p][c]] if v == 2 else [-S[0][p][c]])
    sel = []
    for t in range(k):
        isA = [pool.id(("A", t, p)) for p in range(NP)]
        isB = [pool.id(("B", t, p)) for p in range(NP)]
        q = [pool.id(("q", t, i)) for i in range(6)]
        e = pool.id(("e", t)); g = pool.id(("g", t))
        for lits in (isA, isB, q):
            cl += CardEnc.equals(lits=lits, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses
        for p in range(NP):
            cl.append([-isA[p], -isB[p]])
        # slot indicators
        xk = [pool.id(("xk", t, kk)) for kk in range(3)]
        yk = [pool.id(("yk", t, kk)) for kk in range(3)]
        zk = [pool.id(("zk", t, kk)) for kk in range(3)]
        for kk in range(3):
            for ind, pos in ((xk, 0), (yk, 1), (zk, 2)):
                members = [q[i] for i, pm in enumerate(PERMS) if pm[pos] == kk]
                cl.append([-ind[kk]] + members)
                for mq in members:
                    cl.append([-mq, ind[kk]])
        # selected coefficients of A and B
        An = [[pool.id(("An", t, c))] for c in range(27)]; As = [[pool.id(("As", t, c))] for c in range(27)]
        Bn = [[pool.id(("Bn", t, c))] for c in range(27)]; Bs = [[pool.id(("Bs", t, c))] for c in range(27)]
        An = [a[0] for a in An]; As = [a[0] for a in As]; Bn = [a[0] for a in Bn]; Bs = [a[0] for a in Bs]
        for p in range(NP):
            for c in range(27):
                for sv_, dn, ds in ((isA[p], An[c], As[c]), (isB[p], Bn[c], Bs[c])):
                    n0, s0 = N[t][p][c], S[t][p][c]
                    cl += [[-sv_, -dn, n0], [-sv_, dn, -n0], [-sv_, -ds, s0], [-sv_, ds, -s0]]
        # shared slot: B.X = (-1)^e A.X and nonzero
        for kk in range(3):
            cl.append([-xk[kk]] + [An[9 * kk + a] for a in range(9)])
            for a in range(9):
                c = 9 * kk + a
                cl += [[-xk[kk], -An[c], Bn[c]], [-xk[kk], An[c], -Bn[c]]]
                # if nonzero: Bs = As xor e
                for x_ in (0, 1):
                    for y_ in (0, 1):
                        z_ = x_ ^ y_
                        cl.append([-xk[kk], -An[c], (As[c] if x_ == 0 else -As[c]), (e if y_ == 0 else -e), (Bs[c] if z_ else -Bs[c])])
        # role-slot indicators ua = isA & yk, ub = isB & zk
        for p in range(NP):
            for kk in range(3):
                ua = pool.id(("ua", t, p, kk)); ub = pool.id(("ub", t, p, kk))
                cl += [[-ua, isA[p]], [-ua, yk[kk]], [ua, -isA[p], -yk[kk]]]
                cl += [[-ub, isB[p]], [-ub, zk[kk]], [ub, -isB[p], -zk[kk]]]
                for a in range(9):
                    c = 9 * kk + a
                    n0, s0, n1, s1 = N[t][p][c], S[t][p][c], N[t + 1][p][c], S[t + 1][p][c]
                    # frame
                    cl += [[ua, ub, -n1, n0], [ua, ub, n1, -n0], [ua, ub, -s1, s0], [ua, ub, s1, -s0]]
                    for old in range(3):
                        for b in range(3):
                            for gv in (0, 1):
                                d = 1 if gv == 0 else 2
                                new = (old + d * b) % 3
                                pre = [-ua] + [-l for l in vlits(n0, s0, old)] + [-l for l in vlits(Bn[c], Bs[c], b)] + [g if gv == 0 else -g]
                                for l in vlits(n1, s1, new):
                                    cl.append(pre + [l])
                                for ev in (0, 1):
                                    mult = (-d * (1 if ev == 0 else -1)) % 3
                                    newb = (old + mult * b) % 3
                                    preb = [-ub] + [-l for l in vlits(n0, s0, old)] + [-l for l in vlits(An[c], As[c], b)] + \
                                        [g if gv == 0 else -g] + [e if ev == 0 else -e]
                                    for l in vlits(n1, s1, newb):
                                        cl.append(preb + [l])
        sel.append(dict(isA=isA, isB=isB, q=q, e=e, g=g))
    # goal
    allp = [N[k][p][c] for p in range(NP) for c in range(27)]
    tot = ITotalizer(lits=allp, ubound=budget + 1, top_id=pool.top)
    pool.occupy(pool.top + 1, tot.top_id)
    cl += tot.cnf.clauses
    r22 = pool.id(("r22",))
    zb = []
    for p in range(NP):
        for blk in range(3):
            z = pool.id(("zb", p, blk)); zb.append(z)
            for a in range(9):
                cl.append([-z, -N[k][p][9 * blk + a]])
    cl.append([-r22] + zb)
    cl.append([-tot.rhs[budget], r22])
    return pool, cl, sel, N, S


def replay(start, sel_vals):
    """apply the flips over Z with multipliers +-1; returns (scheme, ok, reason)."""
    s = [[F(x) for x in r] for r in start]
    for (a, b, pm, ev, gv) in sel_vals:
        X, Y, Z = pm
        eps = 1 if ev == 0 else -1
        d = 1 if gv == 0 else -1
        if any(s[b][9 * X + i] != eps * s[a][9 * X + i] for i in range(9)) or not any(s[a][9 * X:9 * X + 9]):
            return s, False, "shared factor differs over Z"
        newAY = [s[a][9 * Y + i] + d * s[b][9 * Y + i] for i in range(9)]
        newBZ = [s[b][9 * Z + i] - d * eps * s[a][9 * Z + i] for i in range(9)]
        for i in range(9):
            s[a][9 * Y + i] = newAY[i]
            s[b][9 * Z + i] = newBZ[i]
    return s, True, ""


def bmc(start, kmax, budget, wall, log, label, control=False, conflicts=100000):
    t0 = time.time()
    out = dict(label=label, budget=budget, levels=[])
    for k in range(1, kmax + 1):
        if time.time() - t0 > wall:
            out["levels"].append(dict(k=k, verdict="not_reached"))
            break
        pool, cl, sel, N, S = build(start, k, budget)
        sv = Solver(name="cadical195", bootstrap_with=cl)
        verdict = None
        while verdict is None:
            if time.time() - t0 > wall:
                verdict = "timeout"; break
            sv.conf_budget(conflicts)
            r = sv.solve_limited()
            if r is True:
                verdict = "SAT"
            elif r is False:
                verdict = "UNSAT"
        lev = dict(k=k, vars=pool.top, clauses=len(cl), verdict=verdict, t=round(time.time() - t0, 1))
        if verdict == "SAT":
            M = set(l for l in sv.get_model() if l > 0)
            vals = []
            for st in sel:
                a = next(p for p in range(NP) if st["isA"][p] in M)
                b = next(p for p in range(NP) if st["isB"][p] in M)
                pm = PERMS[next(i for i in range(6) if st["q"][i] in M)]
                vals.append((a, b, pm, int(st["e"] in M), int(st["g"] in M)))
            m3 = [[(0 if N[k][p][c] not in M else (2 if S[k][p][c] in M else 1)) for c in range(27)] for p in range(NP)]
            lev["mod3_support"] = sum(1 for r in m3 for x in r if x)
            lev["path"] = vals
            sch, ok, why = replay(start, vals)
            lev["replay_ok"] = ok
            if ok:
                sc = clean(sch)
                lev.update(z_valid=valid_exact(sc), z_support=support(sc), z_rank=rank(sc))
                if lev["z_valid"] and (lev["z_support"] <= 139 or lev["z_rank"] <= 22):
                    p_, vr = save_scheme("T19", sc, f"{label}_k{k}", control=control)
                    lev.update(saved=p_, verify=vr.get("valid"))
            else:
                lev["replay_reason"] = why
        sv.delete()
        out["levels"].append(lev)
        log(event="level", label=label, **{kk: v for kk, v in lev.items()})
        if verdict in ("SAT", "timeout"):
            break
    out["seconds"] = round(time.time() - t0, 1)
    return out


def random_flip_z(s, rng, tries=2000):
    """one random flip over Z with multiplier +-1 (entries kept in -1..1); returns the new scheme or None."""
    n = len(s)
    for _ in range(tries):
        a, b = rng.sample(range(n), 2)
        pm = rng.choice(PERMS)
        X, Y, Z = pm
        fa, fb = s[a][9 * X:9 * X + 9], s[b][9 * X:9 * X + 9]
        if not any(fa):
            continue
        for eps in (1, -1):
            if all(fb[i] == eps * fa[i] for i in range(9)):
                d = rng.choice((1, -1))
                t = [r[:] for r in s]
                for i in range(9):
                    t[a][9 * Y + i] = s[a][9 * Y + i] + d * s[b][9 * Y + i]
                    t[b][9 * Z + i] = s[b][9 * Z + i] - d * eps * s[a][9 * Z + i]
                if all(abs(x) <= 1 for r in t for x in r) and all(any(r[9 * q:9 * q + 9]) for r in t for q in range(3)):
                    return t
    return None


def main():
    mode = sys.argv[1]
    St = starts()
    if mode == "control":
        seed, tag = int(sys.argv[2]), sys.argv[3]
        rng = random.Random(seed)
        log = Log(f"T19_{tag}")
        s = [list(r) for r in St["smirnov139"]]
        for _ in range(200):
            t = s
            ok = True
            for _ in range(3):
                t = random_flip_z(t, rng)
                if t is None:
                    ok = False; break
            if ok and support(t) >= 142:
                break
        assert valid_exact(t)
        log(event="control_setup", perturbed_support=support(t))
        r = bmc(t, 3, 139, 570, log, "ctl_smirnov_3flips", control=True)
        last = r["levels"][-1]
        r["passed"] = bool(last.get("verdict") == "SAT" and last.get("z_valid") and last.get("z_support", 999) <= 139)
        log(event="control_end", cpu=round(cpu_seconds(), 1), passed=r["passed"], perturbed_support=support(t))
        print(json.dumps(r, default=str))
        return
    wall, kmax, tag = float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    log = Log(f"T19_{tag}")
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    res = []
    for nm in names:
        r = bmc(St[nm], kmax, 137, wall / len(names), log, nm)
        res.append(r)
    log(event="end", cpu=round(cpu_seconds(), 1), summary=[(r["label"], [(l["k"], l["verdict"]) for l in r["levels"]]) for r in res])
    print(json.dumps(res, default=str))


if __name__ == "__main__":
    main()
