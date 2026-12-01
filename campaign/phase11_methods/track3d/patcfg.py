"""patcfg.py -- sub-method configurations of the pattern-space slice-4 parents T46 (SA over support patterns) and
T50 (PBIL over pattern bits), both with the exact +-1 sign oracle (s4lib.sign_oracle).

Change common to both (the reason both parents failed their controls): the parents' energy E = |P| + ALPHA * viol +
BETA * wasted rewards shrinking the pattern, so annealing and greedy repair drift to small patterns with a few parity
violations.  Here the size term is a hinge, E = max(0, |P| - B) + ALPHA * viol + BETA * wasted with B = the oracle
bound (139 in the control, 138 in the scored run), so a parity-admissible pattern of size <= B is a global minimum
(E = 0), and the search moves are zero-temperature: full-neighbourhood steepest descent over all 23 x 27 single-bit
toggles with random tie-breaking (ties broken toward smaller patterns by a 0.01 * d|P| term).

T46.c1 (zero-temperature limit of the parent's annealing): cycles; each cycle takes an allowed start pattern, toggles
K random bits (K uniform in [KMIN, KMAX]) and quenches by steepest descent; every admissible local minimum of size <= B
not decided before goes to the sign oracle.
T50.c1 (PBIL with the hinge steepest-descent repair): as the parent (probability vector over the 621 bits, K samples per
generation, update toward the NB best repaired samples, mutation, periodic re-initialisation from allowed start
patterns), except that every sample is repaired by the hinge steepest descent instead of 120 rounds of best-of-40
toggles with the size-rewarding energy.

Usage: python patcfg.py CONFIG_ID control|scored OUT.json WALL_S SEED
"""
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3  # noqa: E402

L = t3.L
sys.path.insert(0, os.path.join(t3.P11, "slice4"))
from T46_pattern_sa import PState  # noqa: E402

CONFIGS = {
    "T46.c1": dict(parent="T46", ALPHA=8.0, BETA=1.0, KMIN=6, KMAX=16, NSTART=80),
    "T50.c1": dict(parent="T50", ALPHA=8.0, BETA=1.0, K=8, NB=2, LR=0.12, PM=0.02, MS=0.05, GRESET=15, ON=0.95,
                   OFF=0.01, NSTART=40),
}


def hinge_dE(S, ds, dv, dw, B, a, b):
    return (max(0, S.size + ds - B) - max(0, S.size - B)) + a * dv + b * dw


def steepest(S, B, a, b, rng, deadline=None, maxit=600):
    for it in range(maxit):
        best = None
        for t in range(S.P.shape[0]):
            for e in range(27):
                ds, dv, dw, idx, sgn = S.delta(t, e)
                dE = hinge_dE(S, ds, dv, dw, B, a, b) + 0.01 * ds
                if best is None or dE < best[0] or (dE == best[0] and rng.random() < 0.3):
                    best = (dE, t, e, dv, dw, idx, sgn)
        if best[0] >= 0:
            break
        dE, t, e, dv, dw, idx, sgn = best
        S.apply(t, e, idx, sgn)
        S.viol += dv
        S.wasted += dw
        if deadline is not None and time.time() > deadline:
            break
    return S


def start_patterns(mode, rng, n):
    st = L.starts()
    if mode == "control":
        return None
    out = [("pattern139", L.pattern_of(st["smirnov139"]))]
    for k, s in t3.other_starts():
        if len(s) == 23:
            out.append((k, L.pattern_of(s)))
    a, sup = t3.hks_all()
    idx = [i for i in range(len(a)) if sup[i] <= 150]
    for i in rng.sample(idx, n):
        out.append(("hks%d_s%d" % (i, sup[i]), a[i] != 0))
    return out


class Oracle:
    def __init__(self, rec, B):
        self.rec, self.B, self.seen, self.stat, self.adm = rec, B, set(), {}, {}
        self.t_hit = None

    def check(self, S):
        if S.viol or S.wasted:
            return None
        self.adm[S.size] = self.adm.get(S.size, 0) + 1
        if S.size > self.B:
            return None
        key = S.P.tobytes()
        if key in self.seen:
            return None
        self.seen.add(key)
        Pc = S.P[S.P[:, 0:9].any(1) & S.P[:, 9:18].any(1) & S.P[:, 18:27].any(1)]
        r, sch = L.sign_oracle(Pc, conf_budget=100000)
        self.stat[r] = self.stat.get(r, 0) + 1
        if r == "sat":
            assert L.valid(sch)
            self.rec.offer(sch)
            self.rec.note(len(sch), L.support(sch))
            if self.t_hit is None:
                self.t_hit = time.time() - self.rec.t0
        return r


def control_pattern(rng):
    st = L.starts()
    P = L.pattern_of(st["smirnov139"]).copy()
    for _ in range(10):
        t, e = rng.randrange(23), rng.randrange(27)
        P[t, e] = not P[t, e]
    return P


def run_t46(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    B = 139 if mode == "control" else 138
    rec = t3.Rec(cid, mode, exclude=[] if mode == "control" else t3.excl139())
    orc = Oracle(rec, B)
    a, b = cfg["ALPHA"], cfg["BETA"]
    if mode == "control":
        P0 = control_pattern(rng)
        starts = [("smirnov139_perturbed10", P0)]
    else:
        starts = start_patterns(mode, rng, cfg["NSTART"])
    deadline = time.time() + wall
    cycles = 0
    ends = {}
    while time.time() < deadline:
        name, P = starts[cycles % len(starts)]
        P = P.copy()
        if mode != "control":
            for _ in range(rng.randint(cfg["KMIN"], cfg["KMAX"])):
                t, e = rng.randrange(P.shape[0]), rng.randrange(27)
                P[t, e] = not P[t, e]
        S = steepest(PState(P), B, a, b, rng, deadline)
        cycles += 1
        key = (S.viol, S.wasted)
        ends[str(key)] = ends.get(str(key), 0) + 1
        orc.check(S)
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, cycles=cycles, oracle=orc.stat, oracle_max=B,
                     admissible_minima_by_support={str(k): v for k, v in sorted(orc.adm.items())[:20]},
                     end_states_viol_wasted=dict(sorted(ends.items(), key=lambda kv: -kv[1])[:12]),
                     distinct_admissible_decided=len(orc.seen), time_to_hit=orc.t_hit, n_starts=len(starts),
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


def run_t50(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    B = 139 if mode == "control" else 138
    rec = t3.Rec(cid, mode, exclude=[] if mode == "control" else t3.excl139())
    orc = Oracle(rec, B)
    a, b = cfg["ALPHA"], cfg["BETA"]
    st = L.starts()
    if mode == "control":
        inits = [L.pattern_of(st["smirnov139"])]
    else:
        inits = [P for n, P in start_patterns(mode, rng, cfg["NSTART"])]
    deadline = time.time() + wall
    gens = resets = 0
    p = None
    while time.time() < deadline:
        if p is None or gens % cfg["GRESET"] == 0:
            P0 = inits[resets % len(inits)]
            resets += 1
            p = np.where(P0, cfg["ON"], cfg["OFF"]).astype(float)
        samples = []
        for _ in range(cfg["K"]):
            P = nrng.random(p.shape) < p
            S = steepest(PState(P), B, a, b, rng, deadline)
            E = max(0, S.size - B) + a * S.viol + b * S.wasted
            samples.append((E, S.size, S))
            orc.check(S)
            if time.time() > deadline or (mode == "control" and rec.best[1] <= 139):
                break
        samples.sort(key=lambda x: (x[0], x[1]))
        best = np.mean([s.P.astype(float) for _, _, s in samples[:cfg["NB"]]], axis=0)
        p = (1 - cfg["LR"]) * p + cfg["LR"] * best
        mut = nrng.random(p.shape) < cfg["PM"]
        p[mut] += nrng.choice([-cfg["MS"], cfg["MS"]], size=int(mut.sum()))
        p = np.clip(p, 0.01, 0.99)
        gens += 1
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, generations=gens, resets=resets, oracle=orc.stat,
                     oracle_max=B, admissible_samples_by_support={str(k): v for k, v in sorted(orc.adm.items())[:20]},
                     distinct_admissible_decided=len(orc.seen), time_to_hit=orc.t_hit,
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


RUN = dict(T46=run_t46, T50=run_t50)

if __name__ == "__main__":
    cid, mode, out, wall, seed = t3.argv()
    cfg = CONFIGS[cid]
    RUN[cfg["parent"]](cid, cfg, mode, out, wall, seed)
