"""degenerate138.py -- can the support-138 family or the support-139 tori degenerate to a scheme of smaller support, and
does the family have special points with additional flips? (3 November 2026).  Output: results/degeneration.json.

Degeneration.  Along a path in the family (rational in a parameter e -> 0), each coefficient behaves as e^(exponent), with
exponent = a * ord(u) + b * ord(v) + (trivial direction) for the coefficient R * u^a * v^b.  Because u = 2v - 1, the
possible valuation pairs (ord u, ord v) are, up to a positive factor, (0, 0) (v tends to a value other than 0 and 1/2),
(0, 1) (v -> 0), (1, 0) (v -> 1/2) and (-1, -1) (v -> infinity).  A limit with all coefficients finite and some of them zero
needs every exponent >= 0 and some > 0; the linear program below maximises the number of positive exponents (each capped
at 1) over real trivial directions.  For the four classes of support 139 the variety of schemes with the same support
pattern is a torus (no three-term cells), and the same program runs over its whole cocharacter space.

Special points.  A flip needs two products with proportional factors in one slot.  For factors with the same support
of two or more entries, proportionality on the family is a set of equations u^alpha v^beta = c, which holds for all v,
for finitely many v, or never; single-entry factors with the same position are proportional for every v.
"""
import json
import os
import sys
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import family138 as F138  # noqa: E402

PROJ = F138.PROJ
SCH = os.path.join(PROJ, "campaign", "archive_work", "mm3x3_campaign_archive", "data", "schemes")
S139 = {"Smirnov": "smirnov.txt", "LaneA": "laneA_139.txt", "C235e": "new139b_eq_HKS_i41w163c235e.txt",
        "ClassD": "new139_classD_flip_of_hks_10a4b4dj4n.txt"}


def max_vanishing(base, D):
    """max sum z, z_i <= base_i + (D lam)_i, 0 <= z <= 1, lam free; returns (status, value)."""
    nn, dd = D.shape
    c = np.concatenate([np.zeros(dd), -np.ones(nn)])
    A_ub = np.hstack([-D, np.eye(nn)])
    r = linprog(c, A_ub=A_ub, b_ub=np.asarray(base, dtype=float), bounds=[(None, None)] * dd + [(0, 1)] * nn, method="highs")
    return int(r.status), (round(-r.fun, 6) if r.status == 0 else None)


def binomial_rows(s):
    coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    rows, tri = [], 0
    for (i, j, k), ts in F138.cells(s).items():
        tg = (i, j, k) in F138.TGT
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            row = [0] * len(coords)
            for a in (pos[(ts[0], i)], pos[(ts[0], 9 + j)], pos[(ts[0], 18 + k)]):
                row[a] += 1
            if len(ts) == 2:
                for a in (pos[(ts[1], i)], pos[(ts[1], 9 + j)], pos[(ts[1], 18 + k)]):
                    row[a] -= 1
            rows.append(row)
        else:
            tri += 1
    return coords, rows, tri


def main():
    R = F138.load_txt(F138.R_FILE)
    fam = F138.derive(R)
    coords = fam["coords"]
    eu, ev = np.array(fam["exp_u"], dtype=float), np.array(fam["exp_v"], dtype=float)
    Tm = np.array(F138.trivial_vectors(R, coords), dtype=float).T
    out = {"family138": {}}
    for name, (ou, ov) in {"v_to_generic_value": (0, 0), "v_to_0": (0, 1), "v_to_1/2": (1, 0), "v_to_infinity": (-1, -1)}.items():
        st, val = max_vanishing(eu * ou + ev * ov, Tm)
        out["family138"][name] = dict(lp_status=st, max_vanishing=val,
                                      meaning="infeasible: some coefficient must blow up" if st == 2 else "")
    out["support139"] = {}
    for name, fn in S139.items():
        s = F138.load_txt(os.path.join(SCH, fn))
        assert F138.valid_exact(s)
        cs, rows, tri = binomial_rows(s)
        K, rk = F138.int_kernel(rows, len(cs))
        D = np.array(K, dtype=float)
        trank = int(np.linalg.matrix_rank(np.array(F138.trivial_vectors(s, cs), dtype=float)))
        st, val = max_vanishing(np.zeros(len(cs)), D)
        out["support139"][name] = dict(support=len(cs), three_term_cells=tri, torus_dim=len(cs) - rk, trivial_rank=trank,
                                       lp_status=st, max_vanishing=val)
    # special points
    pos = {tc: i for i, tc in enumerate(coords)}
    single, multi = [], []
    for t in range(23):
        for t2 in range(t + 1, 23):
            for k in range(3):
                S1 = [e for e in range(9) if R[t][9 * k + e]]
                S2 = [e for e in range(9) if R[t2][9 * k + e]]
                if S1 != S2:
                    continue
                (single if len(S1) == 1 else multi).append([t, t2, k])
    out["special_points"] = dict(single_entry_pairs=single, same_support_pairs_with_two_or_more_entries=len(multi),
                                 conclusion="flip moves are the same at every v" if not multi else "see pairs")
    json.dump(out, open(os.path.join(HERE, "results", "degeneration.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
