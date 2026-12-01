"""verify_s5.py -- INDEPENDENT exact verifier for 3x3 matmul schemes (slice S5, phase 5).

Written from scratch from the matrix-product definition; shares no code with the campaign archive.
Scheme file: header line (rank), then rank rows of 27 numbers u[9] v[9] w[9] (ints or p/q fractions).
Convention (hill): u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C.
Check 1: all 729 Brent identities exactly over Q:  sum_t u_t[i] v_t[j] w_t[k] == T[i,j,k]
         with T[i,j,k] = 1 iff i%3 == j//3 and j%3 == k//3 and k%3 == i//3.
Check 2: 200 random integer matrix pairs multiplied through the scheme, compared with the
         straightforward triple-loop product (exact Fraction arithmetic).
Also reports rank (= number of rows), support (= nonzero entries), coefficient set, and the
smallest common denominator (2-integrality), plus optional mod-p checks.
Usage: python verify_s5.py scheme.txt [--mod p]
"""
import sys, random
from fractions import Fraction

def T_entry(i, j, k):
    return 1 if (i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3) else 0

def load_scheme(path):
    rows = []
    with open(path) as fh:
        lines = [l.strip() for l in fh if l.strip() and not l.strip().startswith('#')]
    hdr = lines[0].split()
    r = int(hdr[0])
    for l in lines[1:1 + r]:
        toks = l.split()
        if len(toks) != 27:
            raise ValueError("row with %d entries (need 27)" % len(toks))
        rows.append([Fraction(t) for t in toks])
    if len(rows) != r:
        raise ValueError("header says %d rows, found %d" % (r, len(rows)))
    return rows

def brent_check(rows):
    bad = 0
    for i in range(9):
        for j in range(9):
            for k in range(9):
                s = Fraction(0)
                for t in rows:
                    if t[i] and t[9 + j] and t[18 + k]:
                        s += t[i] * t[9 + j] * t[18 + k]
                if s != T_entry(i, j, k):
                    bad += 1
    return bad

def multiply_through(rows, A, B):
    # A, B are 3x3 lists; returns C computed via the scheme (C index w = 3*col+row)
    Cflat = [Fraction(0)] * 9
    for t in rows:
        a = sum(t[3 * r + c] * A[r][c] for r in range(3) for c in range(3))
        b = sum(t[9 + 3 * r + c] * B[r][c] for r in range(3) for c in range(3))
        if a == 0 or b == 0:
            continue
        m = a * b
        for w in range(9):
            if t[18 + w]:
                Cflat[w] += t[18 + w] * m
    C = [[Cflat[3 * c + r] for c in range(3)] for r in range(3)]
    return C

def random_check(rows, n=200, seed=12345):
    rng = random.Random(seed)
    for _ in range(n):
        A = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        B = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        Cref = [[sum(A[r][m] * B[m][c] for m in range(3)) for c in range(3)] for r in range(3)]
        C = multiply_through(rows, A, B)
        if C != Cref:
            return False
    return True

def stats(rows):
    supp = sum(1 for t in rows for x in t if x != 0)
    coeffs = sorted(set(x for t in rows for x in t if x != 0))
    den = 1
    from math import lcm
    for x in coeffs:
        den = lcm(den, x.denominator)
    return supp, coeffs, den

def verify(path, mods=()):
    rows = load_scheme(path)
    bad = brent_check(rows)
    ok_rand = random_check(rows)
    supp, coeffs, den = stats(rows)
    res = {"file": path, "rank": len(rows), "support": supp, "brent_violations": bad,
           "random_200_ok": ok_rand, "common_denominator": den,
           "coeffs": [str(c) for c in coeffs], "valid": (bad == 0 and ok_rand)}
    for p in mods:
        badp = 0
        for i in range(9):
            for j in range(9):
                for k in range(9):
                    s = 0
                    for t in rows:
                        s += (t[i].numerator * pow(t[i].denominator, -1, p)) * (t[9 + j].numerator * pow(t[9 + j].denominator, -1, p)) * (t[18 + k].numerator * pow(t[18 + k].denominator, -1, p))
                    if s % p != T_entry(i, j, k) % p:
                        badp += 1
        res["mod%d_violations" % p] = badp
    return res

if __name__ == "__main__":
    import json
    mods = []
    args = [a for a in sys.argv[1:]]
    if "--mod" in args:
        i = args.index("--mod"); mods = [int(args[i + 1])]; del args[i:i + 2]
    print(json.dumps(verify(args[0], mods)))
