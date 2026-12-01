"""t18neg.py -- negative part of the T18.c1 positive control (track 3b), with an independent certificate.

Candidates: single deletions and single additions (seeded sample) of the patterns of non-binomial collection schemes.
For a candidate whose reduction (t18_nlsat.reduce_pattern, unchanged) reaches the polynomial systems with at most 64
sign classes and at most 4 moduli, every sign-class system is certified empty independently of z3: with no moduli
by exact integer arithmetic (sum of signs != rhs), otherwise by a sympy Groebner basis over Q of the cleared
equations plus z * prod(u) - 1 (basis [1] = no complex solution with all u nonzero).  A candidate whose classes are
ALL certified empty is a certified real-infeasible pattern; the single Boolean z3 query of T18.c1 must return unsat on
it.  Passed if at least one certified pattern is found and the single query says unsat on every certified pattern
(up to 3), and agrees with the enumeration on every candidate examined.

Usage: python t18neg.py MID WALL
"""
import json
import os
import random
import sys
import time

import numpy as np
import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t18_nlsat as N  # noqa: E402
import t18c  # noqa: E402
from patip import pattern_of  # noqa: E402


def certify_empty(sysl, m):
    if m == 0:
        return all(sum(sig) != rhs for sig, ex, rhs in sysl)
    u = sp.symbols(f"u0:{m}")
    z = sp.Symbol("z")
    polys = []
    for sig, ex, rhs in sysl:
        mins = [min(0, min(e[k] for e in ex)) for k in range(m)]
        lhs = sum(sv * sp.Mul(*[u[k] ** (e[k] - mins[k]) for k in range(m)]) for sv, e in zip(sig, ex))
        rh = rhs * sp.Mul(*[u[k] ** (-mins[k]) for k in range(m)])
        polys.append(sp.expand(lhs - rh))
    polys.append(z * sp.Mul(*u) - 1)
    G = sp.groebner(polys, *u, z, order="grevlex", domain="QQ")
    return list(G.exprs) == [1]


def main():
    mid, wall = sys.argv[1], float(sys.argv[2])
    log = common.Log(mid)
    t0 = time.time()
    H = common.hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = np.argsort(sup, kind="stable")
    nb = N.nonbinomial(H, order, 60)
    rng = random.Random(181)
    examined, agree, certified, bool_unsat = 0, 0, [], 0
    for i in nb[:60]:
        if time.time() - t0 > wall or len(certified) >= 3:
            break
        P = pattern_of(common.from_int(H[i]))
        Ps = set(P)
        cands = [("minus", p, [q for q in P if q != p]) for p in P]
        adds = [(t, c) for t in range(23) for c in range(27) if (t, c) not in Ps]
        cands += [("plus", p, P + [p]) for p in rng.sample(adds, 120)]
        rng.shuffle(cands)
        for kind, p, Q in cands:
            if time.time() - t0 > wall or len(certified) >= 3:
                break
            red = N.reduce_pattern(Q, max_sign_patterns=64)
            if red["status"] != "systems" or red["moduli"] > 4:
                continue
            try:
                cert = all(certify_empty(sy, red["moduli"]) for sy in red["systems"])
            except Exception as ex:   # noqa: BLE001
                log(event="certify_error", scheme=f"hks{i}", kind=kind, p=p, error=str(ex)[:200])
                continue
            per = [N.z3_decide(sy, red["moduli"], 20000) for sy in red["systems"]]
            enum = "real_feasible" if "sat" in per else ("real_infeasible" if all(x == "unsat" for x in per) else "unknown")
            rb = t18c.decide_bool(Q, 30, log, f"neg_hks{i}_{kind}_{p[0]}_{p[1]}", mid, control=True)
            examined += 1
            agree += rb["verdict"] == enum
            rec = dict(event="neg_candidate", scheme=f"hks{i}", kind=kind, position=p, sign_classes=len(red["systems"]),
                       moduli=red["moduli"], certified_empty=cert, enumeration=enum, single_query=rb["verdict"])
            log(**rec)
            if cert:
                certified.append(rec)
                bool_unsat += rb["verdict"] == "real_infeasible"
    # part B (system level): perturb the right-hand side of one equation of a real-feasible pattern's reduced system
    # (target cell 1 -> 0, -1 or 2; zero cell 0 -> 1); keep a perturbation only if EVERY sign class of the perturbed
    # system is certified empty by Groebner / arithmetic; the single Boolean query on the perturbed system must be unsat
    sys_cert, sys_unsat, sys_tried = 0, 0, 0
    srcs = [pattern_of(common.from_int(H[i])) for i in nb[:40]]
    for P in srcs:
        if time.time() - t0 > wall + 240 or sys_cert >= 6:
            break
        red = N.reduce_pattern(P, max_sign_patterns=64)
        rb = t18c.reduce_bool(P)
        if red["status"] != "systems" or rb["status"] != "systems" or red["moduli"] == 0:
            continue
        for j in range(len(rb["sysd"])):
            tg = rb["sysd"][j][0]
            for newr in ((0, -1, 2) if tg else (1, -1)):
                if time.time() - t0 > wall + 240 or sys_cert >= 6:
                    break
                syss = [[(sig, ex, (newr if q == j else rh)) for q, (sig, ex, rh) in enumerate(sy)] for sy in red["systems"]]
                sys_tried += 1
                try:
                    cert = all(certify_empty(sy, red["moduli"]) for sy in syss)
                except Exception:   # noqa: BLE001
                    continue
                if not cert:
                    continue
                rb2 = dict(rb)
                rb2["sysd"] = [tuple(e[:3]) + ((newr,) if q == j else ()) for q, e in enumerate(rb["sysd"])]
                v = t18c.z3_bool(rb2, 30000)
                sys_cert += 1
                sys_unsat += v == "unsat"
                log(event="neg_system", equation=j, target=tg, new_rhs=newr, sign_classes=len(syss), moduli=red["moduli"],
                    certified_empty=True, single_query=v)
    log(event="neg_system_summary", tried=sys_tried, certified=sys_cert, single_query_unsat=sys_unsat)
    passed = (bool(certified) and bool_unsat == len(certified) and agree == examined) or \
        (sys_cert > 0 and sys_unsat == sys_cert and agree == examined)
    log(event="control_end", part="negative", passed=passed, examined=examined, agree=agree, certified=len(certified),
        single_query_unsat_on_certified=bool_unsat, system_level_certified=sys_cert, system_level_unsat=sys_unsat,
        cpu=round(c3.cpu(), 1))
    print(json.dumps(dict(passed=passed, examined=examined, agree=agree, certified=len(certified), unsat=bool_unsat)))


if __name__ == "__main__":
    main()
