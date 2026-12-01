"""INDEPENDENT verifier for 3x3 matrix-multiplication schemes (phase-5 slice S1).
Does not import anything from the search code.  Two checks:
 (1) all 729 Brent identities, with the target tensor derived from the matrix-product definition
     (C[r][c'] = sum_s A[r][s] B[s][c']; u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C);
 (2) 200 random integer matrix pairs multiplied through the scheme, compared with the schoolbook product.
Accepts .txt (header line, then rows of 27 numbers, ints or p/q), hill .json ({u,v,w}, ints or [num,den]),
or HKS .jsonl expressions (note of 2 November 2026: HKS expressions are not parsed by this file, whose reader raises
NotImplementedError; convert them with hks.py first).  Usage: python verify.py scheme [--maxrank 23] [--maxsupport 138]
Exit code 0 iff valid; prints a JSON report."""
import sys, json, random, re, itertools
from fractions import Fraction

def target_from_definition():
    """T[i,j,k] = 1 iff A-entry i times B-entry j contributes to C-entry k in the matrix product."""
    T = {}
    for i in range(9):
        ar, ac = divmod(i, 3)
        for j in range(9):
            br, bc = divmod(j, 3)
            for k in range(9):
                cc, cr = divmod(k, 3)          # w index 3*col+row
                T[(i, j, k)] = int(ac == br and cr == ar and cc == bc)
    return T

def parse_txt(path):
    toks = open(path).read().split()
    n = int(toks[0]); vals = [Fraction(t) for t in toks[1:1 + 27 * n]]
    if len(vals) != 27 * n: raise ValueError("file too short for declared rank")
    return [vals[27 * t:27 * t + 27] for t in range(n)]

def parse_json(path):
    d = json.load(open(path))
    cv = lambda x: Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
    n = len(d["u"]); assert len(d["v"]) == n == len(d["w"])
    return [[cv(x) for x in d["u"][t]] + [cv(x) for x in d["v"][t]] + [cv(x) for x in d["w"][t]] for t in range(n)]

def parse_hks_expr(expr):
    """HKS expression line: products as (sum a_ij)*(sum b_ij) and c_ij = sum of products."""
    raise NotImplementedError("HKS expressions are parsed by hks.py; pass a converted .txt here")

def load(path):
    return parse_json(path) if path.endswith(".json") else parse_txt(path)

def brent_check(rows, T):
    bad = 0
    for (i, j, k), tg in T.items():
        s = sum(r[i] * r[9 + j] * r[18 + k] for r in rows)
        if s != tg: bad += 1
    return bad

def random_matrix_check(rows, trials=200, seed=12345):
    rng = random.Random(seed); bad = 0
    for _ in range(trials):
        A = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        B = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        C = [[sum(A[r][s] * B[s][c] for s in range(3)) for c in range(3)] for r in range(3)]
        a = [Fraction(A[i // 3][i % 3]) for i in range(9)]
        b = [Fraction(B[j // 3][j % 3]) for j in range(9)]
        prods = [sum(r[i] * a[i] for i in range(9)) * sum(r[9 + j] * b[j] for j in range(9)) for r in rows]
        for k in range(9):
            cc, cr = divmod(k, 3)
            val = sum(r[18 + k] * p for r, p in zip(rows, prods))
            if val != C[cr][cc]: bad += 1
    return bad

def verify(path, maxrank=None, maxsupport=None):
    rows = load(path)
    T = target_from_definition()
    rep = {"file": path, "rank": len(rows), "support": sum(1 for r in rows for v in r if v != 0)}
    rep["brent_failures"] = brent_check(rows, T)
    rep["random_matrix_failures"] = random_matrix_check(rows)
    mx = max(max(abs(v.numerator), v.denominator) for r in rows for v in r)
    rep["max_abs_num_or_den"] = mx
    rep["hill_coeff_ok"] = mx <= 1_000_000
    rep["coefficients"] = sorted({str(v) for r in rows for v in r if v != 0}, key=lambda s: Fraction(s))
    rep["valid"] = rep["brent_failures"] == 0 and rep["random_matrix_failures"] == 0
    if maxrank is not None: rep["valid"] = rep["valid"] and rep["rank"] <= maxrank
    if maxsupport is not None: rep["valid"] = rep["valid"] and rep["support"] <= maxsupport
    return rep

if __name__ == "__main__":
    args = sys.argv[1:]
    mr = int(args[args.index("--maxrank") + 1]) if "--maxrank" in args else None
    ms = int(args[args.index("--maxsupport") + 1]) if "--maxsupport" in args else None
    rep = verify(args[0], mr, ms)
    print(json.dumps(rep))
    sys.exit(0 if rep["valid"] else 1)
