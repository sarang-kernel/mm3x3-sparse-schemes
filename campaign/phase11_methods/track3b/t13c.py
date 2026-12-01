"""t13c.py -- configurations of T13 (library-assembly integer program), track 3b.

Same model and solver as slice1/t13_library_assembly.assemble (unchanged: CP-SAT one worker, scalars in
{-2,-1,1,2}, the 729 exact cell equations, at most 23 products, support <= BUDGET as a hard constraint), on SMALL
libraries (a few hundred products) that a single worker can decide.
Control: products of 20 random collection schemes (seed CSEED) plus smirnov139's products, budget 139: the solver
must assemble a valid scheme of support <= 139 (a 469-product timing probe with another seed: OPTIMAL in 35 s).
Scored: a sequence of libraries L_k = products of the four 139 classes + products of the collection schemes
order[A+16k : A+16k+16] (support order), budget 137, cap CAP s each; INFEASIBLE proves that no assembly of support
<= 137 (rank <= 23, scalars in {-2,-1,1,2}) exists in L_k.

Usage: python t13c.py MID SEED CSEED WALL CAP A [BUDGET] [PER] [RANDOM_POOL]
  RANDOM_POOL > 0: blocks of PER schemes drawn at random (seed SEED) from the RANDOM_POOL sparsest instead of consecutive
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t13_library_assembly as A  # noqa: E402


def main():
    mid, seed, cseed, wall, cap, a0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), \
        float(sys.argv[5]), int(sys.argv[6])
    budget = int(sys.argv[7]) if len(sys.argv) > 7 else 137
    per = int(sys.argv[8]) if len(sys.argv) > 8 else 16
    c3.patch(A, mid)
    log = common.Log(mid)
    t0 = time.time()
    S = common.starts()
    H = common.hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = [int(i) for i in np.argsort(sup, kind="stable")]
    crng = random.Random(cseed)
    pick = crng.sample(range(len(H)), 20)
    lib = [A.norm(r) for i in pick for r in H[i]] + [A.norm(r) for r in S["smirnov139"]]
    r = A.assemble(lib, 139, 300, cseed, log, "ctl_20random_plus_smirnov", control=True)
    r["passed"] = bool(r.get("valid") and r.get("support", 999) <= 139)
    log(event="control_end", cpu=round(c3.cpu(), 1), **r)
    print(json.dumps(r), flush=True)
    base = []
    for nm in ("smirnov139", "laneA139", "c235e139", "classD139"):
        base += [A.norm(r) for r in S[nm]]
    k, stats = 0, {}
    pool_n = int(sys.argv[9]) if len(sys.argv) > 9 else 0   # T13.c2: random blocks from the pool_n sparsest
    brng = random.Random(seed)
    while time.time() - t0 < wall - 20:
        if pool_n:
            idx = sorted(brng.sample(order[:pool_n], per), key=lambda i: int(sup[i]))
        else:
            idx = order[a0 + per * k: a0 + per * (k + 1)]
        if not idx:
            break
        L = base + [A.norm(r) for i in idx for r in H[i]]
        left = wall - (time.time() - t0)
        lab = f"lib{k}_random{pool_n}" if pool_n else f"lib{k}_sparse{a0 + per * k}-{a0 + per * (k + 1) - 1}"
        rr = A.assemble(L, budget, min(cap, left), seed, log, lab)
        rr["schemes_in_library"] = [f"hks{i}" for i in idx]
        rr["support_range"] = [int(sup[idx[0]]), int(sup[idx[-1]])]
        log(event="library_end", k=k, **rr)
        stats[rr["status"]] = stats.get(rr["status"], 0) + 1
        print(json.dumps(dict(k=k, status=rr["status"], library=rr.get("library"), seconds=rr.get("seconds"))), flush=True)
        k += 1
    log(event="end", cpu=round(c3.cpu(), 1), libraries=k, statuses=stats, budget=budget,
        collection_range=[a0, a0 + per * k] if not pool_n else f"random blocks of {per} from the {pool_n} sparsest")


if __name__ == "__main__":
    main()
