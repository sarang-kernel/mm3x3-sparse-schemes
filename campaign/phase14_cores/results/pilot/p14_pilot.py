"""p14_pilot.py -- planning pilot for Phase 14 (core no-goods); not a scored run.  Writes one JSON line per case."""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core_nogoods as CN  # noqa: E402
from core_nogoods import r14x, SR  # noqa: E402

OUT = sys.argv[1]


def emit(**kw):
    with open(OUT, "a") as f:
        f.write(json.dumps(kw) + "\n")


R = r14x.load_txt(r14x.SCHEMES["R"])
S139 = r14x.load_txt(r14x.SCHEMES["S139"])
s139s = r14x.load_txt(os.path.join(r14x.P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))


def case(name, s, freed, budget, cap=5000, tl=1800, verify=0):
    r = CN.cegar(s, list(freed), budget, cap, tl)
    rec = dict(case=name, freed=list(freed), budget=budget, state=r["state"], patterns_seen=r["patterns_seen"], cores=r["cores"],
               residual=len(r["residual"]), core_sizes=r["core_sizes"][:50], cert_s=r["cert_s"], seconds=r["seconds"])
    if verify and r["cores"]:
        # re-run to collect the cores with their patterns, then check a few
        cl, y, _ = r14x.cnf_x(s, list(freed), budget, lex=True, redundant=True)
        from pysat.solvers import Solver
        checked, fails, n = 0, 0, 0
        with Solver(name="cadical153", bootstrap_with=cl) as S:
            top = [CN.maxvar(cl)]

            def nv():
                top[0] += 1
                return top[0]
            while n < verify and S.solve():
                m = set(v for v in S.get_model() if v > 0)
                bits = [[1 if y[f][c] in m else 0 for c in range(27)] for f in range(len(y))]
                P = [list(p) for p in SR.positions(s, list(freed), bits)]
                _, cores = CN.cert_cores(P)
                if not cores:
                    S.add_clause(r14x.nogood(y, bits))
                    continue
                k, fl, ex = CN.verify_core(s, list(freed), budget, bits, cores[0], nsamples=10)
                checked += k
                fails += len(fl)
                n += 1
                cl2, ex2 = CN.core_clause(cores[0][2], y, bits, nv)
                for e in ex2:
                    S.add_clause(e)
                S.add_clause(cl2)
        rec.update(verify_cores=n, verify_patterns=checked, verify_failures=fails)
    emit(**rec)
    return r


t0 = time.time()
emit(case="start", at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
# 1. the four SAT freed sets of R14 (Q0): plain enumeration found 1, 1, 16, 1 patterns, all refuted over every field
for fr in ([3, 8, 11, 16], [3, 8, 16, 20], [3, 8, 16, 22], [8, 16, 20, 22]):
    case("Q0", R, fr, 137, verify=5)
# 2. control: the one admissible pattern of c1 is R's own (feasible), so it must come out as residual, not as a core
r = case("c1", s139s, [1, 2, 9], 138)
# 3. the NOT_EXHAUSTED set of Q1 (more than 1000 patterns, all refuted)
case("Q1_open", R, [3, 8, 9, 16, 22], 137, verify=10)
# 4. random R k=5 sets (seed 41): plain enumeration answer time is known from Q1
rng = random.Random(41)
reps5 = SR.orbit_reps(5, SR.automorphisms(R))
for fr in rng.sample(reps5, 40):
    case("R_k5", R, fr, 137, tl=900)
# 5. random R k=6 sets (seed 43)
reps6 = SR.orbit_reps(6, SR.automorphisms(R))
for fr in rng.sample(reps6, 30):
    case("R_k6", R, fr, 137, tl=1800)
emit(case="end", seconds=round(time.time() - t0, 1))
