"""T46_pattern_sa.py -- Phase 11 strict method T46: simulated annealing over support patterns with an exact oracle.

State: a support pattern P (23 x 27 bits; row t = positions of u_t | v_t | w_t).  For a scheme with entries +-1 on
exactly P, cell (i, j, k) receives n = #{t : u_t[i], v_t[j], w_t[k] in P} terms of value +-1, so n must be odd on the
27 target cells and even on the 702 zero cells (parity law).  Energy E = |P| + ALPHA * (cells violating the parity
law) + BETA * (entries in rows with an empty slot).  Moves: toggle one bit; the parity change is computed
incrementally.  Annealing cycles from T0 to T1 (geometric), restarting from an allowed start pattern (the shared
pattern of the four 139 classes, Laderman's, or an integer-collection pattern).  Every admissible pattern (no
violation, no wasted entry) with |P| <= ORACLE_MAX not seen before is decided exactly by s4lib.sign_oracle (SAT over
the signs); a SAT answer is a verified scheme (support |P|, rank = number of non-empty rows) and is saved.

Usage: python T46_pattern_sa.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import math
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T46"
# version 2 (after the failed control of version 1, which used ALPHA = 1.5, CYCLE = 150000, T0 = 3.0, T1 = 0.15:
# with ALPHA * 27 < 139 the near-empty pattern has lower energy than a valid scheme, and the walk collapsed to
# patterns of 27-70 bits)
ALPHA, BETA = 8.0, 1.0
CYCLE, T0, T1 = 300000, 1.0, 0.1


class PState:
    def __init__(self, P):
        self.P = P.copy()
        self.C = L.cell_counts(self.P)
        self.viol = int(((self.C - L.T_ARR) % 2 != 0).sum())
        self.size = int(self.P.sum())
        self.rows = [[np.flatnonzero(self.P[t, 9 * s:9 * s + 9]) for s in range(3)] for t in range(self.P.shape[0])]
        self.wasted = L.wasted(self.P)

    def delta(self, t, e):
        """(d_size, d_viol, d_wasted, cells) for toggling bit (t, e)."""
        s, x = divmod(e, 9)
        on = self.P[t, e]
        sgn = -1 if on else 1
        R = self.rows[t]
        o1, o2 = R[(s + 1) % 3], R[(s + 2) % 3]
        if len(o1) and len(o2):
            if s == 0:
                idx = np.ix_([x], o1, o2)
            elif s == 1:
                idx = np.ix_(o2, [x], o1)
            else:
                idx = np.ix_(o1, o2, [x])
            cur = (self.C[idx] - L.T_ARR[idx]) % 2
            dv = int(cur.size - 2 * cur.sum())
        else:
            idx, dv = None, 0
        nr = [len(r) for r in R]
        full0 = all(nr)
        tot0 = sum(nr)
        nr[s] += sgn
        full1 = all(nr)
        tot1 = tot0 + sgn
        dw = (0 if full1 else tot1) - (0 if full0 else tot0)
        return sgn, dv, dw, idx, sgn

    def apply(self, t, e, idx, sgn):
        s, x = divmod(e, 9)
        if idx is not None:
            self.C[idx] += sgn
        self.P[t, e] = not self.P[t, e]
        self.size += sgn
        self.rows[t][s] = np.flatnonzero(self.P[t, 9 * s:9 * s + 9])

    def energy(self):
        return self.size + ALPHA * self.viol + BETA * self.wasted


def start_patterns(mode, rng):
    st = L.starts()
    if mode == "control":
        P = L.pattern_of(st["smirnov139"])
        for _ in range(10):
            t, e = rng.randrange(23), rng.randrange(27)
            P[t, e] = not P[t, e]
        return [("smirnov139_perturbed10", P)]
    out = [("pattern139", L.pattern_of(st["smirnov139"])), ("laderman", L.pattern_of(st["laderman"]))]
    a = L.hks(150)
    for n in rng.sample(range(len(a)), min(60, len(a))):
        out.append(("hks%d" % n, a[n] != 0))
    return out


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    oracle_max = 139 if mode == "control" else 138
    rec = L.Recorder(MID, mode, exclude=[] if mode == "control" else
                     [L.starts()[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")])
    starts = start_patterns(mode, rng)
    deadline = time.time() + wall
    seen = set()
    ostat = {}
    adm_hist = {}
    moves = cycles = 0
    t_hit = None
    while time.time() < deadline:
        name, P0 = starts[cycles % len(starts)] if cycles < len(starts) else rng.choice(starts)
        S = PState(P0)
        E = S.energy()
        cycles += 1
        for k in range(CYCLE):
            if (k & 1023) == 0 and time.time() > deadline:
                break
            T = T0 * (T1 / T0) ** (k / CYCLE)
            t, e = rng.randrange(23), rng.randrange(27)
            ds, dv, dw, idx, sgn = S.delta(t, e)
            dE = ds + ALPHA * dv + BETA * dw
            moves += 1
            if dE <= 0 or rng.random() < math.exp(-dE / T):
                S.apply(t, e, idx, sgn)
                S.viol += dv
                S.wasted += dw
                E += dE
                if S.viol == 0 and S.wasted == 0:
                    adm_hist[S.size] = adm_hist.get(S.size, 0) + 1
                    if S.size <= oracle_max:
                        key = S.P.tobytes()
                        if key not in seen:
                            seen.add(key)
                            Pc = S.P[S.P[:, 0:9].any(1) & S.P[:, 9:18].any(1) & S.P[:, 18:27].any(1)]
                            st, sch = L.sign_oracle(Pc, conf_budget=100000)
                            ostat[st] = ostat.get(st, 0) + 1
                            if st == "sat":
                                assert L.valid(sch)
                                rec.offer(sch)
                                rec.note(len(sch), L.support(sch))
                                if t_hit is None:
                                    t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, moves=moves, cycles=cycles, oracle=ostat, oracle_max=oracle_max,
                      admissible_visits_by_support={str(k): v for k, v in sorted(adm_hist.items())[:15]},
                      distinct_admissible_decided=len(seen), time_to_hit=t_hit,
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "n_candidates", "moves", "cycles", "oracle",
                                          "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 46)
