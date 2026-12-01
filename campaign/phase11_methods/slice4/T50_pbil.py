"""T50_pbil.py -- Phase 11 strict method T50: PBIL estimation-of-distribution over pattern bits with an exact oracle.

A probability vector p over the 23 x 27 pattern bits.  Each generation K patterns are sampled bit-wise from p; each
sample is greedily repaired (REP rounds; in each, 40 random bits are scored by the energy change of toggling them,
E = size + ALPHA * parity violations + BETA * wasted entries, as in T46, and the best improving toggle is applied);
the NB best repaired samples move p: p <- (1 - LR) p + LR * mean(best), followed by mutation (each p_e with
probability PM shifted by +-MS) and clipping to [0.01, 0.99].  p is re-initialised (smoothed allowed start pattern:
ON on the pattern, OFF elsewhere) every GRESET generations, cycling through the allowed start patterns.  Every
admissible repaired sample (no violation, no wasted entry) of support <= ORACLE_MAX not decided before is decided by
the exact sign oracle (s4lib.sign_oracle); SAT answers are verified schemes.

Usage: python T50_pbil.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402
from T46_pattern_sa import PState, ALPHA, BETA  # noqa: E402

MID = "T50"
K, NB, LR, PM, MS, REP, GRESET = 16, 2, 0.12, 0.02, 0.05, 120, 40


def repair(P, rng):
    S = PState(P)
    for _ in range(REP):
        best = None
        for _ in range(40):
            t, e = rng.randrange(23), rng.randrange(27)
            ds, dv, dw, idx, sgn = S.delta(t, e)
            dE = ds + ALPHA * dv + BETA * dw
            if best is None or dE < best[0]:
                best = (dE, t, e, dv, dw, idx, sgn)
        if best[0] >= 0:
            break
        dE, t, e, dv, dw, idx, sgn = best
        S.apply(t, e, idx, sgn)
        S.viol += dv
        S.wasted += dw
    return S


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    st = L.starts()
    oracle_max = 139 if mode == "control" else 138
    rec = L.Recorder(MID, mode, exclude=[] if mode == "control" else
                     [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")])
    if mode == "control":
        inits = [(L.pattern_of(st["smirnov139"]), 0.85, 0.03)]
    else:
        a = L.hks(150)
        inits = [(L.pattern_of(st["smirnov139"]), 0.8, 0.04), (L.pattern_of(st["laderman"]), 0.8, 0.04)] + \
                [(a[n] != 0, 0.8, 0.04) for n in rng.sample(range(len(a)), min(30, len(a)))]
    deadline = time.time() + wall
    seen = set()
    ostat = {}
    adm = {}
    gens = 0
    resets = 0
    t_hit = None
    p = None
    while time.time() < deadline:
        if p is None or gens % GRESET == 0:
            P0, on, off = inits[resets % len(inits)]
            resets += 1
            p = np.where(P0, on, off).astype(float)
        samples = []
        for _ in range(K):
            P = nrng.random(p.shape) < p
            S = repair(P, rng)
            E = S.size + ALPHA * S.viol + BETA * S.wasted
            samples.append((E, S))
            if S.viol == 0 and S.wasted == 0:
                adm[S.size] = adm.get(S.size, 0) + 1
                if S.size <= oracle_max:
                    key = S.P.tobytes()
                    if key not in seen:
                        seen.add(key)
                        Pc = S.P[S.P[:, 0:9].any(1) & S.P[:, 9:18].any(1) & S.P[:, 18:27].any(1)]
                        r, sch = L.sign_oracle(Pc, conf_budget=100000)
                        ostat[r] = ostat.get(r, 0) + 1
                        if r == "sat":
                            assert L.valid(sch)
                            rec.offer(sch)
                            rec.note(len(sch), L.support(sch))
                            if t_hit is None:
                                t_hit = time.time() - rec.t0
            if time.time() > deadline:
                break
        samples.sort(key=lambda x: x[0])
        best = np.mean([s.P.astype(float) for _, s in samples[:NB]], axis=0)
        p = (1 - LR) * p + LR * best
        mut = nrng.random(p.shape) < PM
        p[mut] += nrng.choice([-MS, MS], size=int(mut.sum()))
        p = np.clip(p, 0.01, 0.99)
        gens += 1
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, generations=gens, resets=resets, oracle=ostat, oracle_max=oracle_max,
                      admissible_samples_by_support={str(k): v for k, v in sorted(adm.items())[:15]},
                      time_to_hit=t_hit, control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "n_candidates", "generations", "oracle",
                                          "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 50)
