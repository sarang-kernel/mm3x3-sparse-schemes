"""jm1986_check.py -- is R, or a member of S(v), equivalent to a scheme of Johnson and McLoughlin
(R. W. Johnson and A. M. McLoughlin, Noncommutative bilinear algorithms for 3x3 matrix multiplication,
SIAM J. Comput. 15(2) (1986) 595-603, doi:10.1137/0215043)?

Invariant. Changes of basis, rescalings, permutations of the products and the cyclic and transpose symmetries keep the rank
of every 3x3 factor matrix, and so the multiset over products of the sorted rank triples (rk A, rk B, rk C).

Table 1 of the paper (three parameters x, y, z) is transcribed below. Entry A^21_{11} is printed illegibly in the scan;
the Brent equations force it to be 0. The script
  (1) checks the transcription against the 729 Brent equations at random parameter values;
  (2) computes the rank triples at every special parameter value where a rank can drop (from the 2x2 minors:
      x in {-1, -1/2}, y in {1, 2}, z = 1) and at generic values;
  (3) compares them with R, A and the 89 classes of S(v) in schemes/.
Table 2 of the paper (one parameter) has exactly one factor matrix of rank 3 for every x, as the paper states (Section 3);
the script reports the number of rank-3 factor matrices of our schemes, which is 0, and that of Laderman's, which is 6.

Usage (from the repository root): python reverification/jm1986_check.py
"""
import collections
import itertools
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("MM3X3_ROOT") or os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "schemes"))
import verify_schemes as V  # noqa: E402


def table1(x, y, z):
    """Johnson-McLoughlin Table 1: 23 triples (A^r, B^r, C^r) of 3x3 matrices, A^r_{ij} X_ij, B^r_{kl} Y_kl, C^r_{mn}."""
    h, t, q = F(1, 3), F(2, 3), F(1, 2)
    a = 1 / (1 + x * y)
    T = [
        ([[1, 0, -1], [0, 0, 0], [0, 0, 0]], [[1, 0, 0], [0, 0, 0], [0, 0, 0]], [[1, 0, 0], [0, 0, 0], [0, 0, 0]]),
        ([[0, 0, 0], [1, 1, -1], [0, 0, 0]], [[0, 0, 0], [1, 1, 0], [0, 0, 0]], [[0, 0, 0], [1, 1, 0], [0, 0, 0]]),
        ([[1, -1, -1], [-1, 1, 1], [h, 1, 1]], [[0, 1, -1], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [1, 0, 0], [0, 0, 0]]),
        ([[0, a, 0], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [1, 0, x], [0, 0, 0]],
         [[1, z, -(1 - y) * (1 - z)], [-1, -z, (1 - y) * (1 - z)], [y, y * z, -2 * (1 - y) * (1 - z)]]),
        ([[0, -1, 0], [0, 1, 0], [h, 1, 0]], [[0, -1, 1], [-1, -1, 0], [0, 0, 0]], [[0, 0, 1], [1, 0, -1], [0, 0, 2]]),
        ([[0, 0, 1], [0, 0, -1], [0, 0, -1]], [[0, 1, -1], [0, 0, 0], [0, 1, 1]], [[0, 1, 0], [0, -1, 0], [3 * q, 3 * q, 0]]),
        ([[0, 0, 0], [0, 0, 0], [0, -1, 1]], [[0, 0, 0], [0, 1, q], [0, 0, 0]], [[0, 0, 2], [0, 0, -2], [0, 0, 2]]),
        ([[1, 0, 0], [-1, 0, 0], [0, 0, 0]], [[0, 0, -1], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [-1, 0, 0], [-1, 0, 0]]),
        ([[0, 0, 1], [0, 0, 0], [0, 0, 0]], [[1, 0, 0], [0, 0, 0], [1, 0, 0]], [[1, 1, 0], [-1, -1, 0], [1, 1, 0]]),
        ([[0, a, 0], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [y, 0, -1], [0, 0, 0]],
         [[x, x * z, -(1 + x) * (1 - z)], [-x, -x * z, (1 + x) * (1 - z)], [-1, -z, -2 * (1 + x) * (1 - z)]]),
        ([[0, 0, 0], [-1, 0, 1], [0, 0, 1]], [[-1, -h, h], [-t, -t, 0], [-1, -1, 0]], [[0, 3 * q, -1], [-3 * q, -3 * q, 0], [0, 0, 0]]),
        ([[0, 0, 0], [0, 0, 0], [-h, -1, 1]], [[0, 0, 0], [1, 1, 0], [0, 0, 0]], [[0, 0, -2], [-1, 0, 1], [0, 0, -2]]),
        ([[0, 0, -t], [-h, 0, 1], [0, 0, 1]], [[1, 1, -1], [0, 0, 0], [1, 1, 0]], [[0, 3 * q, 0], [-3 * q, -3 * q, 0], [3, 3, 0]]),
        ([[0, 0, 0], [1, 0, -1], [0, 0, 0]], [[0, 0, 0], [1, 1, 0], [1, 1, 0]], [[0, -1, 1], [0, 0, 0], [0, 0, 0]]),
        ([[0, 0, -q], [0, 0, 3 * q], [0, 0, 3 * q]], [[1, q, -q], [0, 0, 0], [1, q, -q]], [[0, 0, 0], [0, 0, 0], [-2, -2, 0]]),
        ([[0, 0, 0], [1, 0, -1], [1, 0, -1]], [[-1, -h, h], [h, h, 0], [0, 0, 0]], [[0, 0, -1], [0, 0, 0], [0, 0, 0]]),
        ([[0, -z, 0], [0, 1, 0], [0, 0, 1]], [[0, 0, 0], [-1, 0, q], [0, 0, -q]], [[0, -1, -1], [0, 1, 1], [0, 0, -2]]),
        ([[0, 0, 0], [1, 0, 0], [0, 0, 0]], [[-1, -1, 0], [0, 0, 0], [-1, -1, 0]], [[0, 0, 0], [-1, -1, 0], [-1, -1, 0]]),
        ([[0, -z, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, -1], [0, 0, -1]], [[0, -q, q], [0, q, -q], [0, -1, 1]]),
        ([[0, 0, 0], [0, 0, 0], [0, 0, -1]], [[0, 0, 0], [0, -1, -q], [0, -1, -q]], [[0, 1, -1], [0, -1, 1], [0, 0, 0]]),
        ([[0, 0, 0], [0, 0, 0], [1, 0, 0]], [[0, -1, -q], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, -t], [0, 0, -t]]),
        ([[0, z, -1], [0, -1, 1], [0, 0, 0]], [[0, 0, 0], [0, 0, 0], [0, 0, -1]], [[0, -1, 0], [0, 1, 0], [0, -1, 0]]),
        ([[0, 1, 0], [0, -1, 0], [0, -1, 0]], [[0, -1, 1], [0, -1, -1], [0, 0, 0]], [[0, 0, 1], [0, 0, -1], [0, 0, 2]]),
    ]
    return [tuple([[F(v) for v in row] for row in M] for M in prod) for prod in T]


def brent_failures(T):
    """Cells of sum_r A^r_ij B^r_kl C^r_mn = delta_ni delta_jk delta_lm that fail (the paper's equation (7))."""
    bad = 0
    for i, j, k, l, m, n in itertools.product(range(3), repeat=6):
        s = sum(A[i][j] * B[k][l] * C[m][n] for A, B, C in T)
        bad += s != (1 if (n == i and j == k and l == m) else 0)
    return bad


def rank(vals):
    """Rank of a 3x3 matrix given as 9 Fractions, row-major (exact Gaussian elimination)."""
    M = [list(vals[3 * i:3 * i + 3]) for i in range(3)]
    r = 0
    for c in range(3):
        p = next((i for i in range(r, 3) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(3):
            if i != r and M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def profile_jm(T):
    return collections.Counter(tuple(sorted(rank([e for row in M for e in row]) for M in prod)) for prod in T)


def profile_rows(rows):
    """Rows of 27 coefficients (u, v, w); the 3x3 layout of each factor does not change its rank."""
    return collections.Counter(tuple(sorted(rank(r[9 * s:9 * s + 9]) for s in range(3))) for r in rows)


def main():
    random.seed(1986)
    for _ in range(5):
        p = [F(random.randint(-9, 9), random.randint(1, 9)) for _ in range(3)]
        if 1 + p[0] * p[1] == 0:
            continue
        assert brent_failures(table1(*p)) == 0, p
    print("Table 1 transcription: all 729 Brent equations hold at 5 random parameter points")
    gen = [F(7, 3), F(-5, 11), F(13, 4)]
    profiles = []
    for X in (F(-1), F(-1, 2), gen[0]):
        for Y in (F(1), F(2), gen[1]):
            for Z in (F(1), gen[2]):
                if 1 + X * Y == 0:
                    continue
                T = table1(X, Y, Z)
                assert brent_failures(T) == 0
                profiles.append(profile_jm(T))
    jm111 = max(c[(1, 1, 1)] for c in profiles)
    jm122 = sorted({c[(1, 2, 2)] for c in profiles})
    print("Table 1: at most %d products of rank type (1,1,1); products of type (1,2,2): %s" % (jm111, jm122))
    files = ["R_support138.txt", "A_support138.txt", "Laderman_support153.txt"]
    for f in files + ["s138_89_rational_classes.json"]:
        for label, rows in V.load(os.path.join(ROOT, "schemes", f)):
            c = profile_rows(rows)
            r3 = sum(1 for r in rows for s in range(3) if rank(r[9 * s:9 * s + 9]) == 3)
            print("%-50s (1,1,1): %2d  (1,2,2): %d  rank-3 factors: %d" % (label, c[(1, 1, 1)], c[(1, 2, 2)], r3))


if __name__ == "__main__":
    main()
