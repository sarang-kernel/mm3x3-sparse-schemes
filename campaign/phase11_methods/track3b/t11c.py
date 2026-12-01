"""t11c.py -- configuration of T11 (binomial-pattern XOR-SAT), track 3b.

The unchanged slice-1 encoder t11_binomial_xorsat.build() in its fixed mode (the 23-K fixed products of a 139 class as
unit clauses, K freed products with arbitrary patterns, signs and possibly empty; models = valid +-1 binomial schemes)
at budget 137, looped over random K-subsets of the four 139 classes (K = 8 by default: one instance covers C(8,6) = 28
of the parent's 6-product neighbourhoods).  CaDiCaL 1.5.3 (the parent's solver) under conflict slices with a per-instance
time cap; verdicts SAT (model decoded and verified), UNSAT, or OPEN (cap reached).
Control: the same loop at budget 139 on two K-subsets (smirnov139, laneA139; seed CSEED) must return SAT with a valid
decoded scheme.

Usage: python t11c.py MID K SEED CSEED WALL CAP [BUDGET]
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t11_binomial_xorsat as T  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def instance(S, free, B, cap, log, label, mid, control):
    t0 = time.time()
    fixed = {t: S[t] for t in range(23) if t not in free}
    pool, cl, p, s = T.build(B, fixed, symbreak=False)
    sv = Solver(name="cadical153", bootstrap_with=cl)
    verdict = None
    while verdict is None:
        if time.time() - t0 > cap:
            verdict = "OPEN"
            break
        sv.conf_budget(50000)
        r = sv.solve_limited()
        if r is True:
            verdict = "SAT"
        elif r is False:
            verdict = "UNSAT"
    rec = dict(event="instance", label=label, free=free, budget=B, verdict=verdict, seconds=round(time.time() - t0, 1))
    if verdict == "SAT":
        sch = T.decode(sv.get_model(), p, s)
        rec.update(valid=common.valid_exact(sch), support=common.support(sch), rank=common.rank(sch))
        if rec["valid"] and (rec["support"] <= 139 or rec["rank"] <= 22):
            path, vr = c3.make_saver(mid)(mid, sch, label, control=control)
            rec.update(saved=path, verify=vr.get("valid"))
    sv.delete()
    log(**rec)
    return rec


def main():
    mid, K, seed, cseed, wall, cap = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), \
        float(sys.argv[5]), float(sys.argv[6])
    B = int(sys.argv[7]) if len(sys.argv) > 7 else 137
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    crng = random.Random(cseed)
    ctl = []
    for nm in names[:2]:
        fr = sorted(crng.sample(range(23), K))
        ctl.append(instance(S[nm], fr, 139, 300, log, f"ctl_{nm}", mid, True))
    passed = all(r["verdict"] == "SAT" and r.get("valid") for r in ctl)
    log(event="control_end", passed=passed, cpu=round(c3.cpu(), 1), K=K)
    print(json.dumps(dict(control_passed=passed, ctl=[(r["verdict"], r["seconds"]) for r in ctl])), flush=True)
    rng = random.Random(seed)
    out, seen = [], set()
    while time.time() - t0 < wall - cap / 4:
        nm = names[len(out) % 4]
        fr = tuple(sorted(rng.sample(range(23), K)))
        if (nm, fr) in seen:
            continue
        seen.add((nm, fr))
        out.append(instance(S[nm], list(fr), B, min(cap, max(10, wall - (time.time() - t0))), log, nm, mid, False))
    v = {}
    for r in out:
        v[r["verdict"]] = v.get(r["verdict"], 0) + 1
    log(event="end", instances=len(out), verdicts=v, cpu=round(c3.cpu(), 1), K=K, budget=B)
    print(json.dumps(dict(instances=len(out), verdicts=v)))


if __name__ == "__main__":
    main()
