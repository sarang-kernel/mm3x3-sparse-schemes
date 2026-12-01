"""T48_es.py -- Phase 11 strict method T48: (mu, lambda) evolution strategy on flip-walk hyper-parameters.

Genome x = (log10 T_hi, log10 T_lo, logit p_plus, cap_real, log10 segments) with one self-adaptive step size per
individual (log-normal update, tau = 1/sqrt(5)).  A configuration is evaluated by EVALS exact integer walks of NSTEP
steps each from random allowed starts (integer-collection schemes with support <= 160 for the scored run), the
temperature falling geometrically from T_hi to T_lo over 'segments' restarts of the schedule, plus transitions with
probability p_plus, coefficient cap round(cap_real) in {1, 2}; fitness = mean best rank-23 support reached (lower is
better).  (mu, lambda) = (3, 8), comma selection.  Every state with support <= 139 or rank <= 22 is saved.

Usage: python T48_es.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T48"
MU, LAMBDA, EVALS, NSTEP = 3, 8, 2, 12000


def decode(x):
    th = 10 ** max(-1.5, min(1.0, x[0]))
    tl = 10 ** max(-2.0, min(0.5, x[1]))
    pp = 1.0 / (1.0 + math.exp(-max(-20, min(20, x[2]))))
    cap = 1 if x[3] < 1.5 else 2
    seg = int(round(10 ** max(0.0, min(1.5, x[4]))))
    return dict(T_hi=th, T_lo=min(tl, th), p_plus=min(0.05, pp), cap=cap, segments=max(1, seg))


def evaluate(cfg, starts, rng, rec, deadline):
    vals = []
    for _ in range(EVALS):
        s0 = rng.choice(starts)
        fs = L.FlipState(s0, cfg["cap"])
        best = fs.supp
        per = NSTEP // cfg["segments"]
        for sg in range(cfg["segments"]):
            for k in range(4):
                T = cfg["T_hi"] * (cfg["T_lo"] / cfg["T_hi"]) ** (k / 3)
                b = L.metropolis_walk(fs, rng, per // 4, T=T, p_plus=cfg["p_plus"], deadline=deadline,
                                      record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22)
                                      else None)
                if b[1] is not None:
                    best = min(best, b[0])
        if fs.rank <= 23:
            best = min(best, fs.supp)
        rec.note(23, best)
        vals.append(best)
    return sum(vals) / len(vals)


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    rec = L.Recorder(MID, mode, exclude=excl)
    if mode == "control":
        starts = L.control_states(rng, 6, "laneA139", 150)
    else:
        starts = [s for n, s in L.scored_pool(160) if n.startswith("hks")]
    tau = 1.0 / math.sqrt(5)
    parents = []
    for _ in range(MU):
        x = [rng.uniform(-0.7, 0.3), rng.uniform(-1.5, -0.3), rng.uniform(-7, -3), rng.uniform(0.6, 2.2),
             rng.uniform(0, 1)]
        parents.append((x, 0.5, None))
    deadline = time.time() + wall
    gens = 0
    history = []
    while time.time() < deadline:
        kids = []
        for _ in range(LAMBDA):
            if time.time() > deadline:
                break
            x, sig, _ = rng.choice(parents)
            sig2 = sig * math.exp(tau * rng.gauss(0, 1))
            y = [xi + sig2 * rng.gauss(0, 1) for xi in x]
            f = evaluate(decode(y), starts, rng, rec, deadline)
            kids.append((y, sig2, f))
        if len(kids) < MU:
            break
        kids.sort(key=lambda k: k[2])
        parents = kids[:MU]
        gens += 1
        history.append(dict(gen=gens, best_fitness=parents[0][2], cfg=decode(parents[0][0]), sigma=parents[0][1]))
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, generations=gens, history=history[-10:],
                      best_cfg=decode(parents[0][0]) if parents[0][2] is not None else None,
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None, n_starts=len(starts))
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "generations", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 48)
