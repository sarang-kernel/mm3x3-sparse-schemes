"""Independent exact verifier for 3x3 matrix-multiplication bilinear schemes (slice S2).

Convention (hill): u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C.
A scheme is a header line (rank) then rank rows of 27 numbers u[9] v[9] w[9]; numbers may be
integers or fractions 'p/q'.  Also accepts best138_solution.json style {u:[[..]],v:..,w:..} with
[num,den] pairs, and HKS-style expression lines '(a11+a12)*(b21-b22)*(c11+c33)' with c_ij -> w 3*(i-1)+(j-1).

Check 1: for every (A-entry i, B-entry j, C-entry k) the Brent identity derived from the
matrix-product definition C[r][c] = sum_m A[r][m] B[m][c]:
   sum_t u_t[i] v_t[j] w_t[k] == 1 iff the monomial A_i B_j contributes to C-entry addressed by k.
Check 2: 200 random integer matrix pairs multiplied through the scheme == exact product.
Both exact over Q (fractions).  Prints JSON verdict.
"""
import sys, json, re, random
from fractions import Fraction as Fr

def parse_number(tok):
    tok = tok.strip()
    if '/' in tok:
        p, q = tok.split('/'); return Fr(int(p), int(q))
    return Fr(int(tok))

def parse_hks_expr(line):
    # (a11+a12)*(b21-b22)*(c11+c33)
    parts = re.findall(r'\(([^()]*)\)', line)
    assert len(parts) == 3, line
    vecs = []
    for slot, body in zip('abc', parts):
        v = [Fr(0)] * 9
        for sgn, coef, ltr, i, j in re.findall(r'([+-]?)\s*(\d*)\s*([abc])(\d)(\d)', body):
            assert ltr == slot
            c = Fr(int(coef) if coef else 1) * (-1 if sgn == '-' else 1)
            i, j = int(i) - 1, int(j) - 1
            idx = 3 * i + j   # a_ij -> 3i+j ; b_ij -> 3i+j ; c_ij -> 3(i-1)+(j-1) (as given in task)
            v[idx] += c
        vecs.append(v)
    return vecs[0] + vecs[1] + vecs[2]

def load_scheme(path):
    txt = open(path).read()
    rows = []
    if path.endswith('.json'):
        j = json.loads(txt)
        conv = lambda x: Fr(x[0], x[1]) if isinstance(x, list) else Fr(x)
        for u, v, w in zip(j['u'], j['v'], j['w']):
            rows.append([conv(x) for x in u] + [conv(x) for x in v] + [conv(x) for x in w])
        return rows
    lines = [l.strip() for l in txt.splitlines() if l.strip() and not l.startswith('#')]
    if '*' in lines[0] and '(' in lines[0]:
        return [parse_hks_expr(l) for l in lines]
    # header = rank
    toks0 = lines[0].split()
    if len(toks0) == 1:
        lines = lines[1:]
    for l in lines:
        toks = l.split()
        if len(toks) != 27:
            raise ValueError('row with %d tokens' % len(toks))
        rows.append([parse_number(t) for t in toks])
    return rows

def brent_check(rows):
    """Derive target from the matrix product definition and compare all 729 identities."""
    # target[i][j][k]: coefficient of A_i*B_j in C-entry addressed by w-index k.
    target = {}
    for r in range(3):
        for c in range(3):
            k = 3 * c + r              # w index of C[r][c]
            for m in range(3):
                i = 3 * r + m          # A[r][m]
                j = 3 * m + c          # B[m][c]
                target[(i, j, k)] = 1
    bad = 0
    for i in range(9):
        for j in range(9):
            for k in range(9):
                s = Fr(0)
                for row in rows:
                    s += row[i] * row[9 + j] * row[18 + k]
                if s != target.get((i, j, k), 0):
                    bad += 1
    return bad

def random_check(rows, n=200, seed=12345):
    rng = random.Random(seed)
    fails = 0
    for _ in range(n):
        A = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        B = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        a = [A[r][c] for r in range(3) for c in range(3)]
        b = [B[r][c] for r in range(3) for c in range(3)]
        C = [[Fr(0)] * 3 for _ in range(3)]
        for row in rows:
            p = sum(row[i] * a[i] for i in range(9)) * sum(row[9 + j] * b[j] for j in range(9))
            if p == 0: continue
            for k in range(9):
                if row[18 + k] != 0:
                    c, r = divmod(k, 3)
                    C[r][c] += row[18 + k] * p
        for r in range(3):
            for c in range(3):
                if C[r][c] != sum(A[r][m] * B[m][c] for m in range(3)):
                    fails += 1
    return fails

def verify(path):
    rows = load_scheme(path)
    rank = len(rows)
    support = sum(1 for row in rows for x in row if x != 0)
    bad = brent_check(rows)
    rf = random_check(rows)
    dens = sorted({x.denominator for row in rows for x in row if x != 0})
    return dict(file=path, rank=rank, support=support, brent_failures=bad,
                random_product_failures=rf, valid=(bad == 0 and rf == 0), denominators=dens)

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(json.dumps(verify(p)))
