"""T14 -- pattern crossover (strict track, Phase 11 slice 1).

For a pair of allowed schemes X, Y the union of their product sets (products of Y equal to a product of X up to
scalars dropped) defines a superpattern on <= 46 products.  A PatternIP over the positions of the union, with at most
23 products used, the necessary cell conditions and support <= BUDGET, proposes sub-patterns (largest support first,
so the least-thinned ones); each is screened by the F_2 sign system and then decided by the exact pattern solver
(Groebner with nonvanishing, own process, timeout).  No-good cuts enumerate up to MAXPAT patterns per pair.

Usage: python t14_crossover.py control SEED OUTTAG
       python t14_crossover.py scored SEED WALL_SECONDS OUTTAG
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Log, cpu_seconds, from_int, hks, rank, save_scheme, starts, support  # noqa: E402
from patip import PatternIP, exact_solve, sign_core  # noqa: E402


def pkey(r):
    out = []
    for b in range(3):
        f = [int(x) for x in r[9 * b:9 * b + 9]]
        nz = next(x for x in f if x)
        out.append(tuple(x * (1 if nz > 0 else -1) for x in f))
    return tuple(out)


def union(X, Y):
    kx = [pkey(r) for r in X]
    S = set(kx)
    prods = list(X) + [r for r in Y if pkey(r) not in S]
    return prods


def overlap(X, Y):
    return len(set(pkey(r) for r in X) & set(pkey(r) for r in Y))


def cross(X, Y, budget, wall, maxpat, log, label, control=False):
    t0 = time.time()
    U = union(X, Y)
    cand = [(t, c) for t, r in enumerate(U) for c in range(27) if r[c]]
    ip = PatternIP(cand, budget, maxp=23)
    ip.set_objective({p: -1.0 for p in cand})
    n, nsign, nsub, found, st_count = 0, 0, 0, [], {}
    status = "maxpat"
    while n < maxpat and time.time() - t0 < wall:
        pos, why = ip.solve(tlimit=max(5, min(60, wall - (time.time() - t0))))
        if pos is None:
            status = "ip_" + why
            break
        n += 1
        if sign_core(pos) is not None:
            nsign += 1
            ip.nogood(pos)
            continue
        st, sch, info = exact_solve(pos, timeout=40)
        nsub += 1
        st_count[st] = st_count.get(st, 0) + 1
        for s in sch:
            rec = dict(event="solved", label=label, support=support(s), rank=rank(s))
            if support(s) <= 139 or rank(s) <= 22:
                p, vr = save_scheme("T14", s, label, control=control)
                rec.update(saved=p, verify=vr.get("valid"))
            found.append(rec); log(**rec)
        if st in ("undecided", "timeout"):
            log(event="undecided_pattern", label=label, positions=[list(p) for p in pos])
        ip.nogood(pos)
        if control and found:
            status = "found"
            break
    else:
        if time.time() - t0 >= wall:
            status = "time"
    return dict(label=label, union_products=len(U), patterns=n, sign_rejected=nsign, solver_calls=nsub, solver_status=st_count,
                found=[(f["support"], f["rank"]) for f in found], status=status, seconds=round(time.time() - t0, 1))


def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    rng = random.Random(seed)
    S = starts()
    H = hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    sparse = [int(i) for i in np.argsort(sup, kind="stable")[:300]]
    if mode == "control":
        tag = sys.argv[3]
        log = Log(f"T14_{tag}")
        X = S["smirnov139"]
        ov = sorted(((overlap(X, from_int(H[i])), i) for i in sparse), reverse=True)
        best = next((i for o, i in ov if o < 23), None)
        Y = from_int(H[best])
        log(event="control_setup", partner=f"hks{best}", overlap=overlap(X, Y), partner_support=int(sup[best]))
        r = cross(X, Y, 139, 570, 400, log, f"ctl_smirnov_x_hks{best}", control=True)
        r["passed"] = bool(r["found"])
        log(event="control_end", cpu=round(cpu_seconds(), 1), **r)
        print(json.dumps(r))
        return
    wall, tag = float(sys.argv[3]), sys.argv[4]
    log = Log(f"T14_{tag}")
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    pairs = [(a, S[a], b, S[b]) for ia, a in enumerate(names) for b in names[ia + 1:]]
    for a in names:
        ov = sorted(((overlap(S[a], from_int(H[i])), i) for i in sparse), reverse=True)
        for o, i in [z for z in ov if z[0] < 23][:4]:
            pairs.append((a, S[a], f"hks{i}", from_int(H[i])))
    sp = sparse[:60]
    hh = []
    for x in range(len(sp)):
        for y in range(x + 1, len(sp)):
            o = overlap(from_int(H[sp[x]]), from_int(H[sp[y]]))
            if 0 < o < 23:
                hh.append((o, sp[x], sp[y]))
    hh.sort(reverse=True)
    for o, i, j in hh[:12]:
        pairs.append((f"hks{i}", from_int(H[i]), f"hks{j}", from_int(H[j])))
    only = os.environ.get("T14_ONLY")
    if only:   # continuation: re-run only the pairs whose integer program hit its time share
        keep = set(only.split(","))
        pairs = [p for p in pairs if f"{p[0]}_x_{p[2]}" in keep]
    share = wall / len(pairs)
    log(event="plan", pairs=len(pairs), share=round(share, 1))
    res = []
    t0 = time.time()
    for a, X, b, Y in pairs:
        if time.time() - t0 > wall:
            break
        r = cross(X, Y, 137, share, 50, log, f"{a}_x_{b}")
        res.append(r); log(event="pair_end", **r)
    log(event="end", cpu=round(cpu_seconds(), 1), pairs=len(res), found=sum(len(r["found"]) for r in res),
        statuses={s: sum(1 for r in res if r["status"] == s) for s in {r["status"] for r in res}})
    print(json.dumps(res))


if __name__ == "__main__":
    main()
