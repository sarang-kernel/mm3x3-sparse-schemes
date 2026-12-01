"""Shared helpers for the six-product rebuild cost estimate (Phase 12 W3, m6_estimate).

Sources (none modified; copies live next to this file):
  gf3lns_span.py   byte copy of original/m5_138/gf3lns_span.py (artifact 84275061, 7127 bytes)
  lns.py           stand-in exposing lns.TGT, verbatim target()/TGT from original/m5_138/lns.py
  ours138_mod3.txt copy of original/m5_138/ours138_mod3.txt (1274 bytes)
  pi.txt           copy of original/m5_138/pi.txt (59 bytes), the mirror involution on product indices
  rank_basis, spans_for   verbatim from original/m5_138/m5worker.py (the span bases of m5mod3)
  rank_mod, krank, kranks verbatim from reverification/kruskal_orbits/check_kruskal_orbits.py
"""
import os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEME = os.path.join(HERE, "ours138_mod3.txt")
PI = list(map(int, open(os.path.join(HERE, "pi.txt")).read().split()))


# ---- verbatim from original/m5_138/m5worker.py (text between "def rank_basis" and "S = G.load3") ----------------
def rank_basis(rows):
    M = [list(r) for r in rows]; out = []; r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c] % 3), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]; inv = M[r][c] % 3          # 1 or 2, self-inverse mod 3
        M[r] = [(x * inv) % 3 for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % 3: f = M[i][c]; M[i] = [(a - f * b) % 3 for a, b in zip(M[i], M[r])]
        r += 1
    return [M[i] for i in range(r)]
def spans_for(freed):
    m = len(freed); sp = []
    for s in range(3):
        a, b = (s + 1) % 3, (s + 2) % 3
        # flattening of R = sum of freed products along slot s: column space spanned by the slot-s rows weighted by (other1 (x) other2)
        # colspace(R_s) = image of the 9 x 81 matrix sum_t x_t (y_t (x) z_t)^T ; compute via its transpose rows
        cols = []
        for p in range(9):
            for q in range(9):
                cols.append([sum(f[9 * s + e] * f[9 * a + p] * f[9 * b + q] for f in freed) % 3 for e in range(9)])
        basis = rank_basis(cols)
        sp.append(basis if len(basis) == m else None)
    return sp
# ---- end verbatim ----------------------------------------------------------------------------------------------


# ---- verbatim from reverification/kruskal_orbits/check_kruskal_orbits.py ---------------------------------------
def rank_mod(vecs, p):
    M = [[x % p for x in v] for v in vecs]
    r = 0
    for c in range(len(M[0]) if M else 0):
        piv = next((i for i in range(r, len(M)) if M[i][c]), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], -1, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                f = M[i][c]
                M[i] = [(a - f * b) % p for a, b in zip(M[i], M[r])]
        r += 1
    return r


def krank(vecs, p):
    k = 0
    for size in range(1, len(vecs) + 1):
        if all(rank_mod([vecs[i] for i in c], p) == size for c in combinations(range(len(vecs)), size)):
            k = size
        else:
            break
    return k


def kranks(S, I, p):
    return [krank([S[i][9 * s:9 * s + 9] for i in I], p) for s in range(3)]
# ---- end verbatim ----------------------------------------------------------------------------------------------


class FastKrank:
    """Same Kruskal ranks as kranks(S, I, 3), with the independence of every product subset of size <= maxm
    precomputed once per slot (independence is closed under taking subsets)."""

    def __init__(self, S, p, maxm):
        self.ind = []
        for s in range(3):
            vec = [S[i][9 * s:9 * s + 9] for i in range(len(S))]
            d = {}
            for size in range(1, maxm + 1):
                for c in combinations(range(len(S)), size):
                    d[c] = rank_mod([vec[i] for i in c], p) == size
            self.ind.append(d)

    def kranks(self, I):
        I = tuple(sorted(I)); out = []
        for s in range(3):
            d = self.ind[s]; k = 0
            for size in range(1, len(I) + 1):
                if all(d[c] for c in combinations(I, size)):
                    k = size
                else:
                    break
            out.append(k)
        return out


def img(I, pi=PI):
    return tuple(sorted(pi[i] for i in I))


def orbit_reps(universe, pi=PI):
    """One representative per pi-orbit: the lexicographically smaller of I and pi(I) (as in check_kruskal_orbits.cover)."""
    U = set(universe)
    assert all(img(I, pi) in U for I in U), "universe not closed under pi"
    return sorted({min(I, img(I, pi)) for I in U})
