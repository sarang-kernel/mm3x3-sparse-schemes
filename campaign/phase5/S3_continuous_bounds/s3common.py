"""S3 common: independent exact verifier for 3x3 matmul schemes (hill convention),
scheme I/O, support, scoreboard logging.  Written from scratch for slice S3 (phase 5).

Convention: scheme = list of R rows of 27 rationals (u[9] v[9] w[9]).
u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C.
Brent: sum_r u_r[i] v_r[j] w_r[k] = T[i,j,k], T[i,j,k]=1 iff i%3==j//3 and j%3==k//3 and k%3==i//3.
"""
import os, json, time, random
from fractions import Fraction
import numpy as np

BASE = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S3_continuous_bounds"
ARCH = os.path.join(BASE, "archive", "mm3x3_campaign_archive")
SCHEMES = os.path.join(ARCH, "data", "schemes")

def target_tensor():
    T = np.zeros((9, 9, 9))
    for i in range(9):
        for j in range(9):
            for k in range(9):
                if i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3:
                    T[i, j, k] = 1.0
    return T

T_NP = target_tensor()

def parse_num(s):
    s = s.strip()
    if "/" in s:
        a, b = s.split("/")
        return Fraction(int(a), int(b))
    return Fraction(int(s))

def load_scheme(path):
    lines = [l for l in open(path).read().splitlines() if l.strip()]
    first = lines[0].split()
    if len(first) == 1:  # header = rank
        rows = lines[1:]
    else:
        rows = lines
    sch = []
    for l in rows:
        toks = l.split()
        if len(toks) != 27:
            raise ValueError(f"row with {len(toks)} tokens in {path}")
        sch.append([parse_num(t) for t in toks])
    return sch

def save_scheme(sch, path):
    with open(path, "w") as f:
        f.write(f"{len(sch)}\n")
        for row in sch:
            f.write(" ".join(str(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}" for x in row) + "\n")

def support(sch):
    return sum(1 for row in sch for x in row if x != 0)

def to_np(sch):
    R = len(sch)
    X = np.array([[float(x) for x in row] for row in sch])
    return X[:, :9], X[:, 9:18], X[:, 18:]

def brent_residual_np(U, V, W):
    return np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP

# --------------------------------------------------------------------------
# INDEPENDENT EXACT VERIFIER
# --------------------------------------------------------------------------
def verify_exact(sch, nrand=200, seed=12345):
    """Return (ok, msg). Exact rational arithmetic.
    (1) all 729 Brent identities recomputed from the matrix-product definition
        (T[i,j,k] derived from A[a,b]*B[b,c] -> C[a,c] with the hill index map).
    (2) nrand random integer matrix pairs multiplied via the scheme and compared to A@B."""
    R = len(sch)
    for row in sch:
        if len(row) != 27 or not all(isinstance(x, Fraction) for x in row):
            return False, "bad row"
    # Build target from the matrix product definition rather than the closed form
    Tdef = {}
    for a in range(3):
        for b in range(3):
            for c in range(3):
                i = 3 * a + b        # A[a,b]
                j = 3 * b + c        # B[b,c]
                k = 3 * c + a        # C[a,c] stored as 3*col+row
                Tdef[(i, j, k)] = 1
    for i in range(9):
        for j in range(9):
            for k in range(9):
                s = Fraction(0)
                for row in sch:
                    if row[i] and row[9 + j] and row[18 + k]:
                        s += row[i] * row[9 + j] * row[18 + k]
                if s != Tdef.get((i, j, k), 0):
                    return False, f"Brent identity fails at ({i},{j},{k}): got {s}"
    rng = random.Random(seed)
    for t in range(nrand):
        Am = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        Bm = [[rng.randint(-50, 50) for _ in range(3)] for _ in range(3)]
        Cm = [[Fraction(0)] * 3 for _ in range(3)]
        for row in sch:
            la = sum(row[3 * a + b] * Am[a][b] for a in range(3) for b in range(3))
            lb = sum(row[9 + 3 * b + c] * Bm[b][c] for b in range(3) for c in range(3))
            p = la * lb
            if p == 0:
                continue
            for c in range(3):
                for a in range(3):
                    w = row[18 + 3 * c + a]
                    if w:
                        Cm[a][c] += w * p
        for a in range(3):
            for c in range(3):
                ref = sum(Am[a][b] * Bm[b][c] for b in range(3))
                if Cm[a][c] != ref:
                    return False, f"random matrix test {t} fails at C[{a},{c}]"
    return True, f"OK rank={R} support={support(sch)}"

def np_to_exact(U, V, W, maxden=64, tol=1e-6):
    """Try to recognise float arrays as rationals with denominator <= maxden; None on failure."""
    sch = []
    for r in range(U.shape[0]):
        row = []
        for x in list(U[r]) + list(V[r]) + list(W[r]):
            f = Fraction(float(x)).limit_denominator(maxden)
            if abs(float(f) - x) > tol:
                return None
            row.append(f)
        sch.append(row)
    return sch

# --------------------------------------------------------------------------
# HKS collection parsing: expressions with a_ij, b_ij, c_ij ; c_ij -> w index 3*(i-1)+(j-1)
# --------------------------------------------------------------------------
def parse_hks_expr_line(obj):
    """obj: dict from hks_exp.jsonl. Returns scheme rows if parsable else None.
    Expected: list of products, each with 'a','b','c' linear-form strings or similar."""
    raise NotImplementedError

# --------------------------------------------------------------------------
# scoreboard
# --------------------------------------------------------------------------
SCOREBOARD = os.path.join(BASE, "scoreboard_S3.jsonl")

def log_method(method, decision, gate, budget, best_result, points, seconds, notes):
    rec = dict(method=method, decision=decision, gate=gate, budget=budget, best_result=best_result,
               points=points, seconds=round(seconds, 1), notes=notes, ts=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(SCOREBOARD, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec

def load_all_known():
    """Allowed start schemes: laderman, smirnov, laneA_139, cyclic BILR, school."""
    out = {}
    for n in ["laderman", "smirnov", "laneA_139", "school", "C01_s144"]:
        p = os.path.join(SCHEMES, n + ".txt")
        if os.path.exists(p):
            out[n] = load_scheme(p)
    for n in ["lad", "addtlone", "addtltwo", "addtlthree", "twofix", "zfzt"]:
        p = os.path.join(ARCH, "data", f"cyclic_bilr_{n}.txt")
        if os.path.exists(p):
            out["bilr_" + n] = load_scheme(p)
    return out
