"""choose_control.py -- builds the shared stronger positive control C2 for the T31-T40 sub-methods (run once, before any
configuration).  Rule (declared before running): draw 8 integer-collection schemes of support 144-150 (seed 20261104,
allowed starts); run the greedy+plateau baseline (run_config.baseline_greedy, integer flips |entry| <= 2, t = +-1) for 15 s on
each; on the schemes it does NOT bring to <= 139, run two reference searches (parent GWW T40 config and STUN with the corrected
temperature feedback, 30 s each); the control set is the first 4 schemes that the baseline fails on and a reference search
brings to <= 139 (reachability shown by a run, never told to the configurations).  If fewer than 4 qualify, the set is filled
with baseline-failed schemes whose best reference value is lowest, and the target of those is that value.
Output: track3c/control_set.json (selection log in logs/choose_control.jsonl)."""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_config as RC  # noqa: E402  (installs the track3c engine as 'flipcore')
fc = RC.fc


def log(**kw):
    kw["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(HERE, "logs", "choose_control.jsonl"), "a") as f:
        f.write(json.dumps(kw, default=str) + "\n")


def run(core, M, prods, secs, seed):
    fc.configure(RC.BASE)
    rng = random.Random(seed)
    rec = fc.Recorder("cc")
    st = fc.State(prods)
    RC.call_core(M, dict(core=core), st, rec, time.time() + secs, rng)
    return rec.best, rec.best_time


def main():
    fc.configure(RC.BASE)
    sup = fc.hks_supports()
    pool = RC.harness.hks_pool(144, 150)
    rng = random.Random(20261104)
    cand = rng.sample(pool, 8)
    T40 = RC.load_module("t40_gww.py")
    T38 = RC.load_module("track3c/t38x.py")
    T38.FEEDBACK = "corrected"
    chosen, fallback = [], []
    for q, i in enumerate(cand):
        if len(chosen) >= 4:
            break
        prods = fc.hks_scheme(i)
        b0, _ = run("baseline", None, prods, 15, 100 + q)
        rec = dict(hks=int(i), support=int(sup[i]), baseline_best=b0)
        if b0 <= 139:
            rec["status"] = "baseline_reaches_139"
            log(**rec)
            continue
        b1, t1 = run("gww", T40, prods, 30, 200 + q)
        b2, t2 = run("stun", T38, prods, 30, 300 + q)
        rec.update(gww_best=b1, gww_time=t1, stun_best=b2, stun_time=t2)
        ref = min(b1, b2)
        if ref <= 139:
            rec["status"] = "chosen"
            chosen.append(dict(kind="hksidx", hks=int(i), target=139, support=int(sup[i]), baseline_best=b0, ref_best=ref))
        else:
            rec["status"] = "fallback_candidate"
            if ref < b0:
                fallback.append(dict(kind="hksidx", hks=int(i), target=int(ref), support=int(sup[i]), baseline_best=b0,
                                     ref_best=ref))
        log(**rec)
    fallback.sort(key=lambda x: x["ref_best"])
    while len(chosen) < 4 and fallback:
        chosen.append(fallback.pop(0))
    out = dict(rule=__doc__, instances=chosen, created=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(out, open(os.path.join(HERE, "control_set.json"), "w"), indent=1)
    log(event="done", n=len(chosen))


if __name__ == "__main__":
    main()
