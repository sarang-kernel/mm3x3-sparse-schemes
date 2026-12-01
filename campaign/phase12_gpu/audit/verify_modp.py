"""verify_modp.py -- independent check of walk states mod p (Phase 12, council round 3).

Re-verifies states that are to be reported as hit137_modp or hit_rank22_modp without any code from flipgpu.py: each state
(JSON lines with rank and V, rank x 3 x 9 entries, residues mod p or signed) is contracted directly against the 3x3 matrix
multiplication tensor T[3x+y, 3y+z, 3z+x] = 1, and the support (nonzero entries mod p over the first rank products) is
recounted, as are the rows given and the effective rank (products with three nonzero factors mod p); rank_mismatch is set
when either differs from the stated rank.  Prints one JSON line per state: line number, stated rank, rows given, effective
rank, rank_mismatch, support mod p, valid mod p.
Usage: python verify_modp.py STATES.jsonl P
"""
import json
import sys

import numpy as np


def tensor():
    T = np.zeros((9, 9, 9), dtype=np.int64)
    for x in range(3):
        for y in range(3):
            for z in range(3):
                T[3 * x + y, 3 * y + z, 3 * z + x] = 1
    return T


def check(V, rank, p, T):
    rows_given = len(V)
    A = np.array(V, dtype=np.int64)[:rank] % p
    S = np.einsum("ti,tj,tk->ijk", A[:, 0], A[:, 1], A[:, 2])
    eff = int(((A != 0).any(axis=2).all(axis=1)).sum())   # products whose three factors are all nonzero mod p
    return bool(((S - T) % p == 0).all()), int((A != 0).sum()), rows_given, eff


def main():
    path, p = sys.argv[1], int(sys.argv[2])
    T = tensor()
    for n, line in enumerate(open(path), 1):
        d = json.loads(line)
        ok, sup, nrows, eff = check(d["V"], int(d["rank"]), p, T)
        print(json.dumps(dict(line=n, rank=int(d["rank"]), rows_given=nrows, effective_rank=eff, rank_mismatch=(nrows != int(d["rank"])
                              or eff != int(d["rank"])), support_modp=sup, valid_modp=ok, reported_support=d.get("support"))))


if __name__ == "__main__":
    main()
