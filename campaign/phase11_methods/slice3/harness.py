"""harness.py -- common runner for slice-3 method scripts.
usage: python tXX_*.py control|scored WALL_SECONDS SEED
control: start = a support-139 class perturbed by 30 random flips (seed-dependent class); pass iff the method reaches
support <= 139 within the wall budget without being told the original.  scored: allowed starts only (see each script).
Writes results/<MID>_<phase>.json; verified schemes of support <= 138 or rank <= 22 (and, in scored runs, up to 5 support-139
states with new support patterns) go to P11/schemes/<MID>_<n>.json.
"""
import json
import os
import random
import sys
import time

import flipcore as fc

CONTROL_K = 200  # random flips applied to the 139 class to build the control start (K=30 was recovered by all in 12 s)


def main(MID, control_fn, scored_fn, params=None):
    phase, wall, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(seed)
    rec = fc.Recorder(MID + "_" + phase)
    deadline = time.time() + wall
    info = {}
    if phase == "control":
        nm, st = fc.control_state(seed, K=CONTROL_K)
        info.update(control_class=nm, control_start_support=st.supp, control_K=CONTROL_K)
        assert fc.valid_int(st.prods())
        out = control_fn(st, rec, deadline, rng) or {}
    else:
        out = scored_fn(rec, deadline, rng) or {}
    info.update(out)
    summ = rec.summary()
    summ.update(info)
    summ.update(method=MID, phase=phase, wall_budget_s=wall, seed=seed, params=params or {})
    if rec.best_prods is not None:
        summ["best_valid_int"] = fc.valid_int(rec.best_prods)
    outdir = os.path.join(fc.S3, "out", MID + "_" + phase)
    if phase == "scored":
        summ["saved"] = fc.save_candidates(MID, rec, outdir, max139=5)
    elif rec.low or rec.reduced:
        summ["saved"] = fc.save_candidates(MID, rec, outdir, max139=0)
    else:
        summ["saved"] = []
    if phase == "control":
        summ["control_passed"] = rec.best <= 139
    summ["cpu_s_total"] = round(time.process_time(), 1)
    os.makedirs(os.path.join(fc.S3, "results"), exist_ok=True)
    json.dump(summ, open(os.path.join(fc.S3, "results", "%s_%s.json" % (MID, phase)), "w"), indent=1, default=str)
    print(json.dumps({k: summ[k] for k in ("method", "phase", "best_support", "n_le138", "n_reductions", "n_distinct139",
                                           "wall_s", "cpu_s")}), flush=True)


def evals(st, skip=None):
    out = []
    for mv in st.moves():
        if skip is not None and skip(mv):
            continue
        ev = st.eval(mv)
        if ev is not None:
            out.append((mv, ev))
    return out


def hks_pool(lo, hi):
    sup = fc.hks_supports()
    return [int(i) for i in range(len(sup)) if lo <= sup[i] <= hi]
