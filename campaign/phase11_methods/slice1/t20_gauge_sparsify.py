"""T20 -- integer gauge sparsification over GL3(Z)^3 plus exact toric degeneration (strict track, Phase 11 slice 1).

The symmetry (A, B, C) -> (P A Q^-1, Q B R^-1, R C P^-1) (A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x])
maps schemes to schemes.  With P, Q, R unimodular integer matrices the image is again an integer scheme.  A local search
over (P, Q, R), each kept with entries in {-1, 0, 1} (inverses are integral since det = +-1 and are carried along),
moves by left multiplication with elementary transvections I +- e_ij and steepest descent on the support of the image,
sideways moves allowed with a tabu list, restarts from random gauges.  The best image of every scheme is kept; images
of support <= 142 are then given to the exact toric degeneration LP (pv_tools.degeneration) to see whether coefficients
can vanish along the solution torus with a valid limit.  Everything is integer / exact; images are re-verified exactly.

Usage: python t20_gauge_sparsify.py control SEED OUTTAG
       python t20_gauge_sparsify.py scored SEED WALL_SECONDS OUTTAG
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Log, clean, cpu_seconds, from_int, hks, rank, save_scheme, starts, support, tools10, valid_exact  # noqa: E402

I3 = np.eye(3, dtype=np.int64)
MOVES = [(m, i, j, s) for m in range(3) for i in range(3) for j in range(3) if i != j for s in (1, -1)]


def to_mats(s):
    """scheme rows (27 ints) -> arrays A, B, C of shape (r, 3, 3) with A[t][x][y] = u[3x+y], B[t][y][z], C[t][z][x]."""
    X = np.array([[int(x) for x in r] for r in s], dtype=np.int64)
    return X[:, 0:9].reshape(-1, 3, 3), X[:, 9:18].reshape(-1, 3, 3), X[:, 18:27].reshape(-1, 3, 3)


def from_mats(A, B, C):
    return np.concatenate([A.reshape(-1, 9), B.reshape(-1, 9), C.reshape(-1, 9)], axis=1)


def image(A, B, C, G):
    (P, Pi), (Q, Qi), (R, Ri) = G
    return P @ A @ Qi, Q @ B @ Ri, R @ C @ Pi


def sup_of(A, B, C, G):
    a, b, c = image(A, B, C, G)
    return int(np.count_nonzero(a) + np.count_nonzero(b) + np.count_nonzero(c))


def elem(i, j, s):
    E = I3.copy(); E[i, j] = s
    Ei = I3.copy(); Ei[i, j] = -s
    return E, Ei


def apply_move(G, mv):
    m, i, j, s = mv
    E, Ei = elem(i, j, s)
    G = list(G)
    M, Mi = G[m]
    N = E @ M
    if np.abs(N).max() > 1:
        return None
    G[m] = (N, Mi @ Ei)
    return tuple(G)


def ident():
    return ((I3.copy(), I3.copy()), (I3.copy(), I3.copy()), (I3.copy(), I3.copy()))


def random_gauge(rng, steps):
    G = ident()
    for _ in range(steps):
        for _ in range(20):
            H = apply_move(G, rng.choice(MOVES))
            if H is not None:
                G = H
                break
    return G


def descend(A, B, C, G, rng, max_steps=200, patience=25):
    cur = sup_of(A, B, C, G)
    best, bestG = cur, G
    tabu, stall = [], 0
    for _ in range(max_steps):
        cand = []
        for mv in MOVES:
            H = apply_move(G, mv)
            if H is None:
                continue
            key = tuple(int(x) for M in H for x in M[0].ravel())
            if key in tabu:
                continue
            cand.append((sup_of(A, B, C, H), rng.random(), key, H))
        if not cand:
            break
        cand.sort(key=lambda z: (z[0], z[1]))
        v, _, key, H = cand[0]
        if v > cur:
            break
        G, cur = H, v
        tabu.append(key); tabu = tabu[-30:]
        if v < best:
            best, bestG, stall = v, H, 0
        else:
            stall += 1
            if stall >= patience:
                break
    return best, bestG


def sparsify(s, rng, restarts=4, walk=4):
    A, B, C = to_mats(s)
    best, bestG = descend(A, B, C, ident(), rng)
    for _ in range(restarts):
        v, G = descend(A, B, C, random_gauge(rng, walk), rng)
        if v < best:
            best, bestG = v, G
    a, b, c = image(A, B, C, bestG)
    return best, from_mats(a, b, c), bestG


def degeneration_check(sch):
    tools10()
    import pv_tools as PV
    s = [[F(int(x)) for x in r] for r in sch]
    d = PV.degeneration(s)
    return dict(vanish=d.get("vanish"), limit_valid=d.get("limit_valid"), limit_support=d.get("limit_support"), limit_rank=d.get("limit_rank"))


def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    rng = random.Random(seed)
    if mode == "control":
        tag = sys.argv[3]
        log = Log(f"T20_{tag}")
        S = starts()
        res = []
        for name in ("smirnov139", "laneA139"):
            s = S[name]
            A, B, C = to_mats(s)
            G0 = random_gauge(rng, 8)
            a, b, c = image(A, B, C, G0)
            s2 = from_mats(a, b, c)
            sup0 = int(np.count_nonzero(s2))
            assert valid_exact(from_int(s2))
            best, img, G = sparsify(s2, rng)
            ok = valid_exact(from_int(img))
            rec = dict(event="control", start=name, gauged_support=sup0, recovered_support=best, valid=ok, passed=bool(ok and best <= 139))
            if rec["passed"]:
                p, vr = save_scheme("T20", from_int(img), f"ctl_{name}", control=True)
                rec.update(saved=p, verify_valid=vr.get("valid"))
            log(**rec); res.append(rec)
            print(json.dumps(rec))
        log(event="end", cpu=round(cpu_seconds(), 1))
        return
    wall, tag = float(sys.argv[3]), sys.argv[4]
    log = Log(f"T20_{tag}")
    t0 = time.time()
    H = hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = list(np.argsort(sup, kind="stable"))
    S = starts()
    queue = [(n, S[n]) for n in ("smirnov139", "laneA139", "c235e139", "classD139") if n in S]
    queue += [(f"hks{int(i)}", H[i]) for i in order]
    done, improved, best_overall, deg = 0, 0, None, 0
    hist = {}
    for name, s in queue:
        if time.time() - t0 > wall:
            break
        s0 = int(np.count_nonzero(np.array([[int(x) for x in r] for r in s])))
        best, img, G = sparsify(s, rng, restarts=2, walk=3)
        done += 1
        hist[best] = hist.get(best, 0) + 1
        if best < s0:
            improved += 1
        if best_overall is None or best < best_overall[0]:
            best_overall = (best, name)
        rec = None
        if best < s0:
            sch = from_int(img)
            ok = valid_exact(sch)
            rec = dict(event="improved", name=name, start_support=s0, best=best, valid=ok)
            if ok and best <= 139:
                p, vr = save_scheme("T20", sch, name)
                rec.update(saved=p, verify_valid=vr.get("valid"))
            if ok and best <= 142 and deg < 40:
                rec["degeneration"] = degeneration_check(img); deg += 1
            log(**rec)
        if done % 200 == 0:
            log(event="progress", done=done, improved=improved, best=best_overall, hist=hist, cpu=round(cpu_seconds(), 1))
    log(event="end", done=done, improved=improved, best=best_overall, hist=hist, cpu=round(cpu_seconds(), 1), wall=round(time.time() - t0, 1))
    print(json.dumps(dict(done=done, improved=improved, best=best_overall, hist=hist)))


if __name__ == "__main__":
    main()
