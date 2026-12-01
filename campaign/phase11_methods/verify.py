"""verify.py -- independent verifier for 3x3 matrix multiplication schemes (Phase 11).  Self-contained (no campaign
imports).  A scheme is in the hill format {"u","v","w"}: rank r rows of 9 entries each, an entry an int or [num, den];
with A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x], the scheme is valid when
sum_t u_t (x) v_t (x) w_t = sum_{x,y,z} e_(3x+y) (x) e_(3y+z) (x) e_(3z+x).
Checks: all 729 coefficient identities in exact rational arithmetic, and the product of 200 random integer matrix pairs
computed through the scheme equals the true product exactly (C = A B with C_xz = sum_t w_t[3z+x] (u_t . A)(v_t . B)).
Usage: python verify.py SCHEME.json [...]   prints one JSON line per file
"""
import json
import random
import sys
from fractions import Fraction as F


def load(path_or_dict):
    d = json.load(open(path_or_dict)) if isinstance(path_or_dict, str) else path_or_dict
    q = lambda e: F(e[0], e[1]) if isinstance(e, list) else F(e)
    return [([q(e) for e in d["u"][t]], [q(e) for e in d["v"][t]], [q(e) for e in d["w"][t]]) for t in range(len(d["u"]))]


def identities(s):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                tgt = 1 if (j // 3 == i % 3 and k // 3 == j % 3 and i // 3 == k % 3) else 0
                if sum(u[i] * v[j] * w[k] for u, v, w in s) != tgt:
                    return False
    return True


def products(s, trials=200, seed=12345):
    rng = random.Random(seed)
    for _ in range(trials):
        A = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        B = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        Cs = [[F(0)] * 3 for _ in range(3)]
        for u, v, w in s:
            m = sum(u[3 * x + y] * A[x][y] for x in range(3) for y in range(3)) * sum(v[3 * y + z] * B[y][z] for y in range(3) for z in range(3))
            if m:
                for z in range(3):
                    for x in range(3):
                        Cs[x][z] += w[3 * z + x] * m
        if any(Cs[x][z] != sum(A[x][y] * B[y][z] for y in range(3)) for x in range(3) for z in range(3)):
            return False
    return True


def check(path_or_dict):
    s = load(path_or_dict)
    s = [p for p in s if any(p[0]) and any(p[1]) and any(p[2])]
    return dict(rank=len(s), support=sum(1 for p in s for f in p for e in f if e), identities=identities(s), products=products(s))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = check(p)
        r["file"] = p
        r["valid"] = r["identities"] and r["products"]
        print(json.dumps(r))
