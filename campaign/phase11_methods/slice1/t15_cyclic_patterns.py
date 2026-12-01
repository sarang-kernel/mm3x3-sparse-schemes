"""T15 -- Z3-cyclic-invariant global pattern search (strict track, Phase 11 slice 1).

The tensor is invariant under the cyclic slot map (u, v, w) -> (v, w, u).  A pattern closed under it consists of m
orbits of three products (product 3o+1 is the shift of product 3o, product 3o+2 the double shift) and f fixed
products with u = v = w (3m + f products).  A PatternIP over all positions with these ties (equalities between the
positions of an orbit and between the three slots of a fixed product) and the necessary cell conditions at support
<= BUDGET proposes patterns (largest support first); each is screened by the F_2 sign system and decided by the exact
pattern solver (in-process for all-binomial patterns, otherwise pattern_job.py with a timeout).  No-good cuts.
Exception: with more than 23 products (the rank-27 schoolbook control) the Phase 10 solver does not apply, so only the
all-binomial F_2 sign solution is tried and any other pattern is recorded as 'not_binomial_or_infeasible' (undecided).

Usage: python t15_cyclic_patterns.py control OUTTAG          (schoolbook orbit structure, m = 8, f = 3, rank 27)
       python t15_cyclic_patterns.py scored WALL_SECONDS OUTTAG
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Log, cpu_seconds, rank, save_scheme, support  # noqa: E402
from patip import PatternIP, exact_solve, sign_core, binomial_solution  # noqa: E402


def ties(m, f):
    g = []
    for o in range(m):
        for c0 in range(27):
            g.append([(3 * o, c0), (3 * o + 1, (c0 - 9) % 27), (3 * o + 2, (c0 - 18) % 27)])
    for j in range(f):
        t = 3 * m + j
        for e in range(9):
            g.append([(t, e), (t, 9 + e), (t, 18 + e)])
    return g


def search(m, f, budget, wall, log, label, control=False, solver_timeout=40):
    t0 = time.time()
    n = 3 * m + f
    cand = [(t, c) for t in range(n) for c in range(27)]
    ip = PatternIP(cand, budget, maxp=n, ties=ties(m, f))
    ip.set_objective({p: -1.0 for p in cand})
    it, nsign, st_count, found = 0, 0, {}, []
    status = "time"
    while time.time() - t0 < wall:
        # amendment (registered before the scored run): CP-SAT master, per-call cap = remaining share
        pos, why = ip.solve(tlimit=max(5, wall - (time.time() - t0)), backend=os.environ.get("T15_BACKEND", "cpsat"), seed=it)
        if pos is None:
            status = "ip_" + why
            break
        it += 1
        if sign_core(pos) is not None:
            nsign += 1
            ip.nogood(pos)
            continue
        if n > 23:
            isb, sb = binomial_solution(pos)
            st, sch = ("solved", [sb]) if (isb and sb is not None) else ("not_binomial_or_infeasible", [])
        else:
            st, sch, info = exact_solve(pos, timeout=solver_timeout)
        st_count[st] = st_count.get(st, 0) + 1
        log(event="pattern", label=label, it=it, support=len(pos), status=st)
        for s in sch:
            rec = dict(event="solved", label=label, support=support(s), rank=rank(s))
            if control or support(s) <= 139 or rank(s) <= 22:
                p, vr = save_scheme("T15", s, label, control=control)
                rec.update(saved=p, verify=vr.get("valid"))
            found.append(rec); log(**rec)
        if st in ("undecided", "timeout"):
            log(event="undecided_pattern", label=label, positions=[list(p) for p in pos])
        ip.nogood(pos)
        if control and found:
            status = "found"
            break
    return dict(label=label, m=m, f=f, patterns=it, sign_rejected=nsign, solver_status=st_count, status=status,
                found=[(x["support"], x["rank"]) for x in found], seconds=round(time.time() - t0, 1))


def main():
    mode = sys.argv[1]
    if mode == "control":
        tag = sys.argv[2]
        log = Log(f"T15_{tag}")
        r = search(8, 3, 81, 570, log, "ctl_schoolbook_m8f3", control=True)
        r["passed"] = bool(r["found"])
        log(event="control_end", cpu=round(cpu_seconds(), 1), **r)
        print(json.dumps(r))
        return
    wall, tag = float(sys.argv[2]), sys.argv[3]
    log = Log(f"T15_{tag}")
    res = []
    types = [(7, 2), (6, 5), (5, 8)]
    for m, f in types:
        r = search(m, f, 137, wall / len(types), log, f"m{m}f{f}")
        res.append(r); log(event="type_end", **r)
    log(event="end", cpu=round(cpu_seconds(), 1), types=res)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
