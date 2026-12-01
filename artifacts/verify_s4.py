"""Independent exact verifier for 3x3 matrix-multiplication bilinear schemes (slice S4, phase 5).

Written from the definition only: C = A*B, C[r][c] = sum_k A[r][k] B[k][c].  A scheme is a list of rank-one terms
(u, v, w) with u,v,w in Q^9; the hill convention is u index 3*row+col of A, v index 3*row+col of B, w index
3*col+row of C.  The scheme is correct iff for all a,b,c in 0..8:
    sum_t u_t[a] v_t[b] w_t[c] == T[a,b,c],  T[a,b,c] = 1 iff a%3 == b//3 and b%3 == c//3 and c//3... (see tensor())
(the 729 Brent identities), which we recompute here from the product definition, and additionally we multiply 200
random integer matrix pairs through the scheme and compare with the schoolbook product.

File formats accepted:
  * text: header line (rank, optionally more tokens), then rows of 27 numbers (ints or fractions like 1/2 or -3/4)
  * hks_exp.jsonl style expression strings: 'a_ij', 'b_ij', 'c_ij' linear forms (c_ij -> w index 3*(i-1)+(j-1), i.e. the
    stated input convention of the HKS collection, where c_ij denotes the transposed slot)
Usage: python verify_s4.py scheme.txt [--mod p]
"""
import sys, re, json, random
from fractions import Fraction

def tensor():
    """T[a][b][c] from the definition C[r][c] = sum_k A[r][k]*B[k][c].  u index a=3*ra+ca, v index b=3*rb+cb,
    w index c=3*cc+rc (w indexes C transposed).  Term a_{ra ca} b_{rb cb} contributes to c_{ra cb} iff ca == rb."""
    T = {}
    for a in range(9):
        ra, ca = divmod(a, 3)
        for b in range(9):
            rb, cb = divmod(b, 3)
            for c in range(9):
                cc, rc = divmod(c, 3)
                T[(a, b, c)] = int(ca == rb and rc == ra and cc == cb)
    return T

TENSOR = tensor()

def parse_number(tok):
    return Fraction(tok)

def load_text(path):
    toks = open(path).read().split()
    # header: first token rank; skip remaining header tokens until we have 27*rank numbers at the end
    r = int(toks[0])
    nums = toks[-27 * r:]
    rows = [[parse_number(x) for x in nums[27 * i:27 * i + 27]] for i in range(r)]
    return rows

def parse_hks_expr(expr):
    """expression: product of three parenthesised linear forms in a_ij, b_ij, c_ij; returns (u,v,w)"""
    forms = re.findall(r"\(([^()]*)\)", expr)
    assert len(forms) == 3, expr
    u = [Fraction(0)] * 9; v = [Fraction(0)] * 9; w = [Fraction(0)] * 9
    for f in forms:
        for m in re.finditer(r"([+-]?)\s*(\d*)\s*\*?\s*([abc])_?(\d)(\d)", f):
            sgn, coef, var, i, j = m.groups()
            k = Fraction(coef) if coef else Fraction(1)
            if sgn == '-': k = -k
            i, j = int(i) - 1, int(j) - 1
            if var == 'a': u[3 * i + j] += k
            elif var == 'b': v[3 * i + j] += k
            else: w[3 * i + j] += k
    return u + v + w

def load_hks_jsonl(path, idx=0):
    lines = [l for l in open(path) if l.strip()]
    rec = json.loads(lines[idx])
    exprs = rec["exp"].strip().split("\n") if isinstance(rec, dict) and "exp" in rec else rec
    return [parse_hks_expr(e) for e in exprs]

def brent_check(rows, mod=None):
    """returns number of violated identities among the 729"""
    bad = 0
    for (a, b, c), t in TENSOR.items():
        s = sum(r[a] * r[9 + b] * r[18 + c] for r in rows)
        if mod is None:
            if s != t: bad += 1
        else:
            if (s - t) % mod != 0: bad += 1
    return bad

def random_product_check(rows, n=200, seed=12345, mod=None):
    rng = random.Random(seed); bad = 0
    for _ in range(n):
        A = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        B = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        C = [[sum(A[r][k] * B[k][c] for k in range(3)) for c in range(3)] for r in range(3)]
        Cs = [[Fraction(0)] * 3 for _ in range(3)]
        for r in rows:
            su = sum(r[3 * i + j] * A[i][j] for i in range(3) for j in range(3))
            sv = sum(r[9 + 3 * i + j] * B[i][j] for i in range(3) for j in range(3))
            m = su * sv
            for i in range(3):
                for j in range(3):
                    # w index 3*col+row
                    Cs[i][j] += r[18 + 3 * j + i] * m
        for i in range(3):
            for j in range(3):
                d = Cs[i][j] - C[i][j]
                if (d != 0) if mod is None else (d % mod != 0): bad += 1
    return bad

def support(rows):
    return sum(1 for r in rows for x in r if x != 0)

def verify(rows, mod=None):
    b1 = brent_check(rows, mod); b2 = random_product_check(rows, mod=mod)
    return dict(rank=len(rows), support=support(rows), brent_violations=b1, random_product_violations=b2,
                ok=(b1 == 0 and b2 == 0), mod=mod,
                max_den=max(x.denominator for r in rows for x in r) if mod is None else None)

if __name__ == "__main__":
    path = sys.argv[1]; mod = None
    if "--mod" in sys.argv: mod = int(sys.argv[sys.argv.index("--mod") + 1])
    rows = load_hks_jsonl(path) if path.endswith(".jsonl") else load_text(path)
    print(json.dumps(verify(rows, mod)))
