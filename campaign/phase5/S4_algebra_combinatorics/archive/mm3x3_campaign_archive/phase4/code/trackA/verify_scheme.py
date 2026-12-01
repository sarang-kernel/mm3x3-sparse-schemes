"""Independent verification of a scheme file (header line, then r lines of 27 ints u[9] v[9] w[9]) over F_p or Z.
Nothing here imports the encoder.  Convention: u index = 3*row+col of A, v = 3*row+col of B, w index = 3*col+row of C.
Check 1: the 729 Brent identities computed from the matrix-product definition  C[x,z] = sum_y A[x,y] B[y,z].
Check 2: 200 random matrix pairs over F_p multiplied through the scheme.
Usage: python verify_scheme.py scheme.txt p      (p = 0 for exact integer/rational check)"""
import sys, random
from fractions import Fraction

def load(path):
    t = open(path).read().split(); r = int(t[0])
    vals = [Fraction(x) for x in t[1:1 + 27 * r]]
    assert len(vals) == 27 * r, "short file"
    return [vals[27 * i:27 * i + 27] for i in range(r)]

def brent_fail_count(rows, p):
    red = (lambda v: v % p) if p else (lambda v: v)
    bad = 0
    for ar in range(3):
        for ac in range(3):
            for br in range(3):
                for bc in range(3):
                    for cr in range(3):
                        for cc in range(3):
                            # coefficient of A[ar,ac] B[br,bc] in C[cr,cc] must be [ac==br][ar==cr][bc==cc]
                            want = int(ac == br and ar == cr and bc == cc)
                            i = 3 * ar + ac; j = 3 * br + bc; k = 3 * cc + cr
                            got = sum(r[i] * r[9 + j] * r[18 + k] for r in rows)
                            if red(got - want) != 0: bad += 1
    return bad

def random_check(rows, p, trials=200, seed=1):
    rng = random.Random(seed); bad = 0
    for _ in range(trials):
        A = [[rng.randrange(p) for _ in range(3)] for _ in range(3)]; B = [[rng.randrange(p) for _ in range(3)] for _ in range(3)]
        C = [[0] * 3 for _ in range(3)]
        for r in rows:
            m = sum(r[3 * x + y] * A[x][y] for x in range(3) for y in range(3)) * sum(r[9 + 3 * y + z] * B[y][z] for y in range(3) for z in range(3))
            for x in range(3):
                for z in range(3): C[x][z] += r[18 + 3 * z + x] * m
        for x in range(3):
            for z in range(3):
                if (C[x][z] - sum(A[x][y] * B[y][z] for y in range(3))) % p: bad += 1
    return bad

if __name__ == "__main__":
    rows = load(sys.argv[1]); p = int(sys.argv[2])
    b = brent_fail_count(rows, p)
    out = {"file": sys.argv[1], "rank": len(rows), "p": p, "brent_failures": b,
           "support": sum(1 for r in rows for v in r if (v % p if p else v) != 0)}
    if p: out["random_matrix_failures"] = random_check(rows, p)
    out["valid"] = (b == 0 and out.get("random_matrix_failures", 0) == 0)
    print(out)
