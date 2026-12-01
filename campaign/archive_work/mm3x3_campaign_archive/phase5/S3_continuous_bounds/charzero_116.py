"""#116/#46: field-independent (char 0) rank certificates for the 18 m=4 track-R survivors.
Residual R = sum of the 4 removed products. A rank-22 scheme sharing the other 19 products exists over a field F
iff rank_F(R) <= 3.  Survivors have all flattening ranks <= 3, so R is (after exact change of basis) a tensor in
F^a x F^b x F^c with a,b,c <= 3.  For a concise 3x3x3 tensor: rank 3 over C iff the slice pencil is simultaneously
diagonalisable, i.e. with A1 invertible, M_k = A1^{-1} A_k (k=2,3) commute and have squarefree minimal polynomials;
rank 3 over Q additionally needs all eigenvalues in Q.  Exact arithmetic (sympy over QQ).  Non-scoring (0 points)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3common import *
from numcore import load_138_GATE_ONLY
import sympy as sp

FILES = {"138": None, "C01_144": "C01_s144.txt", "flipgraph143": "scheme143_pm1_flipgraph.txt",
         "cyclic_bilr_addtlthree": "../cyclic_bilr_addtlthree.txt", "cyclic_bilr_twofix": "../cyclic_bilr_twofix.txt",
         "cyclic_bilr_zfzt": "../cyclic_bilr_zfzt.txt"}
fr = json.load(open(os.path.join(ARCH, "phase4", "logs", "trackR_filter_m2to5.json")))
surv = {k.split("|")[0]: v["survivors"] for k, v in fr.items() if k.endswith("|4") and v["survivors"]}

def tensor_of(rows):
    T = [[[sp.Integer(0)] * 9 for _ in range(9)] for _ in range(9)]
    for row in rows:
        for i in range(9):
            if row[i] == 0: continue
            for j in range(9):
                if row[9 + j] == 0: continue
                for k in range(9):
                    if row[18 + k] == 0: continue
                    T[i][j][k] += sp.Rational(row[i].numerator, row[i].denominator) * sp.Rational(row[9 + j].numerator, row[9 + j].denominator) * sp.Rational(row[18 + k].numerator, row[18 + k].denominator)
    return T

def flatten(T, slot):
    if slot == 0: return sp.Matrix(9, 81, lambda i, jk: T[i][jk // 9][jk % 9])
    if slot == 1: return sp.Matrix(9, 81, lambda j, ik: T[ik // 9][j][ik % 9])
    return sp.Matrix(9, 81, lambda k, ij: T[ij // 9][ij % 9][k])

def concise(T):
    """Return (dims, small tensor as nested lists) after exact basis change to the column spaces."""
    bases = []
    for s in range(3):
        F = flatten(T, s); cs = F.columnspace(); bases.append(sp.Matrix.hstack(*cs) if cs else sp.zeros(9, 0))
    dims = [B.shape[1] for B in bases]
    # coordinates: T = sum over (a,b,c) of C[a,b,c] * B0[:,a] (x) B1[:,b] (x) B2[:,c]; solve via pseudo-inverses (exact)
    P = [ (B.T * B).inv() * B.T for B in bases ]
    C = [[[sp.Integer(0)] * dims[2] for _ in range(dims[1])] for _ in range(dims[0])]
    for a in range(dims[0]):
        for b in range(dims[1]):
            for c in range(dims[2]):
                val = sp.Integer(0)
                for i in range(9):
                    if P[0][a, i] == 0: continue
                    for j in range(9):
                        if P[1][b, j] == 0: continue
                        for k in range(9):
                            if T[i][j][k] != 0 and P[2][c, k] != 0:
                                val += P[0][a, i] * P[1][b, j] * P[2][c, k] * T[i][j][k]
                C[a][b][c] = sp.nsimplify(val)
    return dims, C

def decide(dims, C):
    a, b, c = dims
    if max(dims) < 3:
        return "rank<=3 trivially possible (small dims) - undecided by pencil test", None
    if sorted(dims) != [3, 3, 3]:
        return f"dims {dims}: not concise 3x3x3 - undecided by pencil test", None
    A = [sp.Matrix(3, 3, lambda i, j: C[i][j][k]) for k in range(3)]
    lam = sp.symbols('l0 l1 l2'); x = sp.symbols('x')
    # find invertible combination
    import itertools
    A1 = None
    for coeffs in itertools.product([0, 1, -1, 2, 3], repeat=3):
        if all(cc == 0 for cc in coeffs): continue
        M = coeffs[0] * A[0] + coeffs[1] * A[1] + coeffs[2] * A[2]
        if M.det() != 0: A1 = M; break
    if A1 is None:
        return "singular pencil (no invertible slice combination): rank >= 4 over C requires Kronecker analysis - undecided", None
    Ai = A1.inv(); Ms = [Ai * A[k] for k in range(3)]
    commute = all((Ms[i] * Ms[j] - Ms[j] * Ms[i]).is_zero_matrix for i in range(3) for j in range(3))
    sqfree = True; rational_eigs = True; info = []
    for M in Ms:
        cp = M.charpoly(x).as_expr(); mp = sp.Poly(cp, x)
        # minimal polynomial squarefree <=> M diagonalisable over C
        # compute minimal polynomial via sympy
        minp = sp.Matrix(M).charpoly(x)  # fallback
        try:
            from sympy.matrices import Matrix
            mpoly = sp.minimal_polynomial  # not for matrices; use explicit
        except Exception: pass
        # explicit: M diagonalisable iff for squarefree part q of charpoly, q(M)=0
        g = sp.gcd(mp, mp.diff(x)); q = sp.quo(mp, g)
        qM = sum((coef * M ** i for i, coef in enumerate(reversed(q.all_coeffs()))), sp.zeros(3, 3))
        diag = qM.is_zero_matrix
        roots = sp.roots(mp, x)
        rat = all(r.is_rational for r in roots) and sum(roots.values()) == 3
        sqfree &= diag; rational_eigs &= rat
        info.append(dict(charpoly=str(cp), diagonalisable=bool(diag), rational_eigenvalues=bool(rat)))
    if commute and sqfree:
        verdict = "rank 3 over C (simultaneously diagonalisable) -> rank-22 over C sharing 19 products NOT excluded by this test"
        if rational_eigs: verdict += "; eigenvalues rational -> also over Q"
        else: verdict += "; eigenvalues irrational -> NOT rank 3 over Q (rank-22 over Q excluded)"
    else:
        verdict = "rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 sharing these 19 products EXCLUDED over Q and C"
    return verdict, dict(commute=bool(commute), slices=info)

out = {}; t0 = time.time()
for name, subs in surv.items():
    if name == "138": rows_all = load_138_GATE_ONLY()
    else:
        p = os.path.join(SCHEMES, FILES[name]); rows_all = load_scheme(os.path.normpath(p))
    assert verify_exact(rows_all, nrand=5)[0]
    for S in subs:
        rows = [rows_all[i] for i in S]
        T = tensor_of(rows)
        franks = [flatten(T, s).rank() for s in range(3)]
        rec = dict(scheme=name, subset=S, flattening_ranks=franks)
        if max(franks) > 3:
            rec["verdict"] = "GATE FAIL: flattening rank 4 -> product indexing mismatch with track R"; out[f"{name}|{S}"] = rec; print(rec, flush=True); continue
        dims, C = concise(T); rec["concise_dims"] = dims
        verdict, info = decide(dims, C); rec["verdict"] = verdict; rec["info"] = info
        out[f"{name}|{S}"] = rec; print(name, S, franks, dims, verdict, flush=True)
out["_seconds"] = time.time() - t0
json.dump(out, open(os.path.join(BASE, "charzero_116.json"), "w"), indent=1, default=str)
print("done", out["_seconds"])
