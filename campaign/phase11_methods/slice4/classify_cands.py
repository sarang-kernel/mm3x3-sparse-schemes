"""classify_cands.py -- triage of candidate files: exact validity (s4lib), support, rank, and whether the candidate is
equal to one of the four allowed 139 start files up to product order, product rescalings by +-1 and the diagonal
+-1 changes of basis (u[3x+y] -> a_x b_y u, v[3y+z] -> b_y c_z v, w[3z+x] -> c_z a_x w; 512 sign gauges), or up to
those maps composed with the 6 x 6 x 6 permutation-matrix changes of basis (no slot maps).  Output: one JSON line per
file.  Usage: python classify_cands.py FILE.json [...]
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

PERMS = list(itertools.permutations(range(3)))


def gauge(s, a, b, c):
    out = []
    for u, v, w in s:
        out.append((tuple(a[x] * b[y] * u[3 * x + y] for x in range(3) for y in range(3)),
                    tuple(b[y] * c[z] * v[3 * y + z] for y in range(3) for z in range(3)),
                    tuple(c[z] * a[x] * w[3 * z + x] for z in range(3) for x in range(3))))
    return out


def permute(s, P, Q, R):
    """basis permutation x -> P[x], y -> Q[y], z -> R[z] (a change of basis by permutation matrices)."""
    out = []
    for u, v, w in s:
        U = [0] * 9; V = [0] * 9; W = [0] * 9
        for x in range(3):
            for y in range(3):
                U[3 * P[x] + Q[y]] = u[3 * x + y]
                V[3 * Q[x] + R[y]] = v[3 * x + y]
                W[3 * R[x] + P[y]] = w[3 * x + y]
        out.append((tuple(U), tuple(V), tuple(W)))
    return out


SIGNS = [(a, b, c) for a in itertools.product((1, -1), repeat=3) for b in itertools.product((1, -1), repeat=3)
         for c in itertools.product((1, -1), repeat=3) if a[0] == 1 and b[0] == 1]


def classify(s, refs, perms=False):
    keys = {}
    for name, r in refs.items():
        keys[L.canon(r)] = name
    for g in SIGNS:
        k = L.canon(gauge(s, *g))
        if k in keys:
            return keys[k], "sign_gauge"
    if not perms:
        return None, None
    for P in PERMS:
        for Q in PERMS:
            for R in PERMS:
                sp = permute(s, P, Q, R)
                for g in SIGNS:
                    k = L.canon(gauge(sp, *g))
                    if k in keys:
                        return keys[k], "perm_sign_gauge"
    return None, None


if __name__ == "__main__":
    st = L.starts()
    refs = {k: st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")}
    perms = "--perms" in sys.argv
    for f in [a for a in sys.argv[1:] if not a.startswith("--")]:
        s = L.load(f)
        name, how = classify(s, refs, perms) if L.support(s) == 139 else (None, None)
        print(json.dumps(dict(file=os.path.basename(f), rank=len(s), support=L.support(s), valid=L.valid(s),
                              equal_to_start=name, via=how)))
