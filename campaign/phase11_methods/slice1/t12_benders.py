"""T12 -- logic-based Benders decomposition over support patterns (strict track, Phase 11 slice 1).

Master: PatternIP over all 23 x 27 positions with the necessary cell conditions, support <= BUDGET and Hamming
distance <= RADIUS from a centre pattern; objective = Hamming distance to the centre (closest patterns first).
Subproblem: (1) the F_2 sign system of the binomial cells; if inconsistent, a minimal inconsistent set of binomial
cells is found by a deletion filter and the master receives the combinatorial Benders cut "these cells do not all keep
exactly these term sets"; (2) otherwise the exact pattern solver (Groebner with nonvanishing, own process, timeout):
solved -> scheme verified and saved, then a no-good; infeasible or undecided -> no-good (undecided patterns logged).
The loop ends when the master is infeasible (every pattern within the radius is excluded, by valid cuts only if no
pattern was undecided) or when the centre's time share is used.

Usage: python t12_benders.py control SEED OUTTAG
       python t12_benders.py scored SEED WALL_SECONDS OUTTAG
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Log, cpu_seconds, hks, from_int, rank, save_scheme, starts, support  # noqa: E402
from patip import PatternIP, core_cut, exact_solve, pattern_of, sign_core  # noqa: E402

ALL = [(t, c) for t in range(23) for c in range(27)]
BACKEND = os.environ.get("T12_BACKEND", "highs")  # "highs" (registered) or "cpsat" (amendment, same 0/1 model)


def benders(centre, budget, radius, wall, log, label, control=False, solver_timeout=45):
    t0 = time.time()
    ip = PatternIP(ALL, budget)
    ip.hamming(centre, radius)
    P = set(centre)
    ip.set_objective({p: (-1.0 if p in P else 1.0) for p in ALL})
    it, cuts_core, cuts_ng, undecided, found = 0, 0, 0, 0, []
    status = "time"
    while time.time() - t0 < wall:
        pos, why = ip.solve(tlimit=max(5, min(120, wall - (time.time() - t0))), backend=BACKEND, seed=it)
        it += 1
        if pos is None:
            status = "master_" + why
            break
        sup = len(pos)
        dist = len(P.symmetric_difference(pos))
        core = sign_core(pos)
        if core is not None:
            npres, nabs = core_cut(ip, core)
            cuts_core += 1
            log(event="core", label=label, it=it, support=sup, dist=dist, core_cells=len(core), cut_terms=npres + nabs)
            continue
        st, sch, info = exact_solve(pos, timeout=solver_timeout)
        log(event="sub", label=label, it=it, support=sup, dist=dist, status=st, info={k: info.get(k) for k in ("reason", "multi", "moduli", "seconds")})
        if st == "undecided" or st == "timeout" or st == "error":
            undecided += 1
            log(event="undecided_pattern", label=label, positions=pos)
        for s in sch:
            rec = dict(event="solved", label=label, support=support(s), rank=rank(s))
            if support(s) <= 139 or rank(s) <= 22:
                p, vr = save_scheme("T12", s, label, control=control)
                rec.update(saved=p, verify=vr.get("valid"))
            found.append(rec); log(**rec)
        ip.nogood(pos); cuts_ng += 1
        if control and found:
            status = "found"
            break
    return dict(label=label, status=status, iterations=it, core_cuts=cuts_core, nogoods=cuts_ng, undecided=undecided,
                found=[(f["support"], f["rank"]) for f in found], seconds=round(time.time() - t0, 1))


def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    rng = random.Random(seed)
    S = starts()
    if mode == "control":
        tag = sys.argv[3]
        log = Log(f"T12_{tag}")
        cen = pattern_of(S["smirnov139"])
        dele = rng.sample(cen, 3)
        addable = [p for p in ALL if p not in set(cen)]
        add = rng.sample(addable, 3)
        pert = [p for p in cen if p not in dele] + add
        log(event="control_setup", deleted=dele, added=add)
        r = benders(pert, 139, 6, 570, log, "ctl_smirnov_pert", control=True)
        r["passed"] = bool(r["found"])
        log(event="control_end", cpu=round(cpu_seconds(), 1), **r)
        print(json.dumps(r))
        return
    wall, tag = float(sys.argv[3]), sys.argv[4]
    log = Log(f"T12_{tag}")
    H = hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = np.argsort(sup, kind="stable")[:16]
    centres = [(n, pattern_of(S[n])) for n in ("smirnov139", "laneA139", "c235e139", "classD139")]
    centres += [(f"hks{int(i)}", pattern_of(from_int(H[i]))) for i in order]
    share = wall / len(centres)
    res = []
    for name, cen in centres:
        r = benders(cen, 137, 6, share, log, name)
        res.append(r); log(event="centre_end", **r)
    log(event="end", cpu=round(cpu_seconds(), 1), centres=len(res),
        statuses={s: sum(1 for r in res if r["status"] == s) for s in {r["status"] for r in res}},
        found=sum(len(r["found"]) for r in res))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
