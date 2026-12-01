"""descent.py -- iterated toric descent with exact verification (Phase 10, 3 November 2026).

From a scheme, the degeneration linear program of pv_tools gives a direction along the torus of its support pattern in
which some coefficients tend to zero while the others stay fixed; when the limit is a valid scheme (checked exactly) the
descent continues from it.  When the maximal direction gives no valid limit, TRIES further directions are taken from
randomly weighted objectives.  When no direction helps, the sub-pattern integer program of screen_states looks for
admissible sub-patterns of smaller support and pattern_solver solves them over Q.  The run records the support after each
step and keeps every scheme of support at most KEEP.

Usage: python descent.py DUMP DEN OUT.jsonl [TRIES] [KEEP] [START END]
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pattern_solver as PS  # noqa: E402
import pv_tools as PV  # noqa: E402
import screen_states as SS  # noqa: E402
from pv_tools import F138  # noqa: E402


def supp(s):
    return sum(1 for r in s for x in r if x)


def clean(s):
    return [r for r in s if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]


def directions(s, st, tries, rng):
    K = np.array(st["K"], dtype=float)
    n, d = K.shape
    for k in range(tries + 1):
        wgt = np.ones(n) if k == 0 else rng.uniform(0.2, 1.0, n)
        c = np.concatenate([np.zeros(d), -wgt])
        A_ub = np.hstack([-K, np.eye(n)])
        r = linprog(c, A_ub=A_ub, b_ub=np.zeros(n), bounds=[(None, None)] * d + [(0, 1)] * n, method="highs")
        if r.status != 0:
            continue
        w = K @ r.x[:d]
        V = [i for i in range(n) if w[i] > 1e-7]
        if V:
            yield V


def descend(s, tries, rng, max_steps=40):
    path = [supp(s)]
    cur = s
    for _ in range(max_steps):
        st = PV.structure(cur)
        moved = False
        seen = set()
        for V in directions(cur, st, tries, rng):
            key = tuple(V)
            if key in seen:
                continue
            seen.add(key)
            lim = [r[:] for r in cur]
            for i in V:
                t, c = st["coords"][i]
                lim[t][c] = F(0)
            lim = clean(lim)
            if F138.valid_exact(lim):
                cur = lim; moved = True
                path.append(supp(cur))
                break
        if moved:
            continue
        sols, why = SS.subpatterns(cur, supp(cur) - 1, 3)
        for keep in sols:
            coords = [(t, c) for t, r in enumerate(cur) for c in range(27) if r[c]]
            r = PS.solve_pattern([coords[i] for i in keep])
            if r["status"] == "solved":
                cur = clean(r["schemes"][0]); moved = True
                path.append(supp(cur))
                break
        if not moved:
            break
    return cur, path


def main():
    dump, den, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    tries = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    keep = int(sys.argv[5]) if len(sys.argv) > 5 else 139
    S = SS.read_dump(dump, den)
    a, b = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, len(S))
    rng = random.Random(7)
    with open(outp, "a") as f:
        for i in range(a, min(b, len(S))):
            t0 = time.time()
            try:
                fin, path = descend(S[i], tries, np.random.default_rng(i))
                rec = dict(index=i, path=path, final_support=supp(fin), final_rank=len(fin), valid=F138.valid_exact(fin))
                if supp(fin) <= keep or len(fin) < 23:
                    rec["scheme"] = [[str(v) for v in r] for r in fin]
            except Exception as e:
                rec = dict(index=i, error=repr(e))
            rec["seconds"] = round(time.time() - t0, 1)
            f.write(json.dumps(rec) + "\n"); f.flush()


if __name__ == "__main__":
    main()
