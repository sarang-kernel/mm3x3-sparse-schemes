"""t19c.py -- configurations of T19 (bounded model checking of k-step flip paths mod 3), track 3b.

Runs the unchanged slice-1 encoder t19_bmc_flips.build() at ONE depth k (default 5; depths 1..4 were decided UNSAT
for the four 139 classes by the parent) for one start with the whole time budget (the parent gave each start a
quarter of 20 min for all depths, and k = 5 timed out), CaDiCaL 1.9.5 with conflict-budget slices until the wall.
A model is replayed over Z (multipliers +-1) and verified exactly, as in the parent.  Optional positive control:
the parent control with another seed (a 139 class pushed up by 3 random integer flips; BMC k = 3 must find a way
back to support <= 139 that replays to a valid scheme).

Usage: python t19c.py MID START[,START...] K BUDGET WALL [CONTROL_SEED]   (wall shared equally, unused time passed on)
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t19_bmc_flips as B  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
from common import clean, rank, support, valid_exact  # noqa: E402


def one_depth(start, k, budget, wall, log, label, mid, control=False, conflicts=100000):
    t0 = time.time()
    pool, cl, sel, N, S = B.build(start, k, budget)
    log(event="built", label=label, k=k, vars=pool.top, clauses=len(cl), t=round(time.time() - t0, 1))
    sv = Solver(name="cadical195", bootstrap_with=cl)
    verdict, slices = None, 0
    while verdict is None:
        if time.time() - t0 > wall:
            verdict = "timeout"
            break
        sv.conf_budget(conflicts)
        r = sv.solve_limited()
        slices += 1
        if r is True:
            verdict = "SAT"
        elif r is False:
            verdict = "UNSAT"
        if slices % 20 == 0:
            log(event="progress", label=label, k=k, slices=slices, t=round(time.time() - t0, 1))
    lev = dict(k=k, verdict=verdict, slices=slices, t=round(time.time() - t0, 1))
    if verdict == "SAT":
        M = set(l for l in sv.get_model() if l > 0)
        NP = B.NP
        vals = []
        for st in sel:
            a = next(p for p in range(NP) if st["isA"][p] in M)
            b = next(p for p in range(NP) if st["isB"][p] in M)
            pm = B.PERMS[next(i for i in range(6) if st["q"][i] in M)]
            vals.append((a, b, pm, int(st["e"] in M), int(st["g"] in M)))
        m3 = [[(0 if N[k][p][c] not in M else (2 if S[k][p][c] in M else 1)) for c in range(27)] for p in range(NP)]
        lev["mod3_support"] = sum(1 for r in m3 for x in r if x)
        lev["path"] = vals
        sch, ok, why = B.replay(start, vals)
        lev["replay_ok"] = ok
        if ok:
            sc = clean(sch)
            lev.update(z_valid=valid_exact(sc), z_support=support(sc), z_rank=rank(sc))
            if lev["z_valid"] and (lev["z_support"] <= 139 or lev["z_rank"] <= 22):
                p_, vr = c3.make_saver(mid)(mid, sc, f"{label}_k{k}", control=control)
                lev.update(saved=p_, verify=vr.get("valid"))
        else:
            lev["replay_reason"] = why
    sv.delete()
    log(event="level", label=label, **lev)
    return lev


def main():
    mid, name, k, budget, wall = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    cseed = int(sys.argv[6]) if len(sys.argv) > 6 else None
    c3.patch(B, mid)
    log = common.Log(mid)
    t0 = time.time()
    St = common.starts()
    if cseed is not None:
        rng = random.Random(cseed)
        s = [list(r) for r in St[name.split(",")[0]]]
        for _ in range(200):
            t = s
            ok = True
            for _ in range(3):
                t = B.random_flip_z(t, rng)
                if t is None:
                    ok = False
                    break
            if ok and support(t) >= 142:
                break
        assert valid_exact(t)
        log(event="control_setup", perturbed_support=support(t), start=name, seed=cseed)
        r = B.bmc(t, 3, 139, 400, log, f"ctl_{name.split(',')[0]}_3flips", control=True)
        last = r["levels"][-1]
        passed = bool(last.get("verdict") == "SAT" and last.get("z_valid") and last.get("z_support", 999) <= 139)
        log(event="control_end", cpu=round(c3.cpu(), 1), passed=passed, perturbed_support=support(t),
            levels=[(l["k"], l["verdict"], l.get("z_support")) for l in r["levels"]])
    names = name.split(",")
    out = []
    for i, nm in enumerate(names):
        left = (wall - (time.time() - t0)) / (len(names) - i)
        lev = one_depth(St[nm], k, budget, left, log, nm, mid)
        out.append((nm, lev["verdict"], lev["t"]))
        print(json.dumps(lev, default=str), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), k=k, budget=budget, verdicts=out)


if __name__ == "__main__":
    main()
