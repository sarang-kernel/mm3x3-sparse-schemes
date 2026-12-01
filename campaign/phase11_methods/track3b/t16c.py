"""t16c.py -- configurations of T16 (cube-and-conquer SAT with lookahead cubing on rebuilds mod 3), track 3b.

Same encoder, lookahead cuber and conqueror as slice1/t16_cube_conquer.run_instance (unchanged), on smaller
instances: K freed products (default 4 instead of 6) and lookahead depth DEPTH.  Positive control first: three
budget-139 re-completions (two K-subsets of smirnov139, one of laneA139; seed CSEED) must return SAT with a valid
mod-3 completion; then the scored loop at budget 137 over random K-subsets of the four 139 classes in turn (seed
SEED), each instance decided (UNSAT = no mod-3 completion of support <= 137 of the 23-K fixed products, any
patterns for the freed ones) or left OPEN when a cube hits its conflict budget.  A SAT cube is lifted by the exact
pattern solver as in the parent.

Usage: python t16c.py MID K DEPTH CONFLICTS SEED CSEED WALL [BUDGET]
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t16_cube_conquer as C  # noqa: E402


def main():
    mid, K, depth, conf, seed, cseed, wall = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), \
        int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7])
    budget = int(sys.argv[8]) if len(sys.argv) > 8 else 137
    c3.patch(C, mid)
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    crng = random.Random(cseed)
    jobs = [(nm, sorted(crng.sample(range(23), K))) for nm in (names[0], names[0], names[1])]
    res = []
    for nm, fr in jobs:
        res.append(C.run_instance(S[nm], fr, 139, depth, conf, log, f"ctl_{nm}", True))
    passed = all(r["verdict"] == "SAT" and r.get("mod3_valid") for r in res)
    log(event="control_end", passed=passed, cpu=round(c3.cpu(), 1), K=K, depth=depth)
    print(json.dumps(dict(control_passed=passed)), flush=True)
    rng = random.Random(seed)
    seen = set()
    out = []
    while time.time() - t0 < wall:
        nm = names[len(out) % 4]
        fr = tuple(sorted(rng.sample(range(23), K)))
        if (nm, fr) in seen:
            continue
        seen.add((nm, fr))
        r = C.run_instance(S[nm], list(fr), budget, depth, conf, log, nm, False)
        out.append(r)
    v = {}
    for r in out:
        v[r["verdict"]] = v.get(r["verdict"], 0) + 1
    per = {}
    for r in out:
        per.setdefault(r["label"], {}).setdefault(r["verdict"], 0)
        per[r["label"]][r["verdict"]] += 1
    log(event="end", instances=len(out), verdicts=v, per_start=per, cpu=round(c3.cpu(), 1), K=K, budget=budget)
    print(json.dumps(dict(instances=len(out), verdicts=v)))


if __name__ == "__main__":
    main()
