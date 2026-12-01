import json, os, random
from fractions import Fraction
import sympy as sp

sub = "mm3x3-submission"
files = os.listdir(sub)
print("1. Format")
print("   files in dir:", files)
d = json.load(open(os.path.join(sub, files[0]), encoding="utf-8"))
print("   keys:", sorted(d.keys()), "(expect u, v, w only)")
n = len(d["u"])
assert len(d["v"]) == n == len(d["w"]) and 1 <= n <= 40
assert all(len(r) == 9 for M in (d["u"], d["v"], d["w"]) for r in M)
def val(x):
    if isinstance(x, list):
        assert len(x) == 2 and x[1] > 0; return Fraction(x[0], x[1])
    assert isinstance(x, int) and not isinstance(x, bool); return Fraction(x)
U = [[val(x) for x in r] for r in d["u"]]; V = [[val(x) for x in r] for r in d["v"]]; W = [[val(x) for x in r] for r in d["w"]]
print(f"   rank={n}, support={sum(x!=0 for M in (U,V,W) for r in M for x in r)}, coeffs={sorted({x for M in (U,V,W) for r in M for x in r})}")

print("2. Noncommutative symbolic check (sympy, entries as non-commuting symbols)")
A = [sp.Symbol(f"a{i}", commutative=False) for i in range(9)]
B = [sp.Symbol(f"b{j}", commutative=False) for j in range(9)]
M = [sp.Add(*[U[t][i]*A[i] for i in range(9)]) * sp.Add(*[V[t][j]*B[j] for j in range(9)]) for t in range(n)]
bad = 0
for r in range(3):
    for c in range(3):
        k = 3*c + r                                    # column-major W index
        got = sp.expand(sp.Add(*[W[t][k]*M[t] for t in range(n)]))
        want = sp.expand(sp.Add(*[A[3*r+m]*B[3*m+c] for m in range(3)]))  # row-major A,B
        if sp.expand(got - want) != 0: bad += 1; print("   MISMATCH C", r, c)
print("   mismatching C entries:", bad, "/ 9")

print("3. Random integer matrices (exact arithmetic), 2000 trials")
def mul_scheme(a, b):
    m = [sum(U[t][i]*a[i] for i in range(9)) * sum(V[t][j]*b[j] for j in range(9)) for t in range(n)]
    C = [[0]*3 for _ in range(3)]
    for r in range(3):
        for c in range(3):
            C[r][c] = sum(W[t][3*c+r]*m[t] for t in range(n))
    return C
fails = 0
for _ in range(2000):
    a = [random.randint(-10**6, 10**6) for _ in range(9)]; b = [random.randint(-10**6, 10**6) for _ in range(9)]
    ref = [[sum(a[3*r+m]*b[3*m+c] for m in range(3)) for c in range(3)] for r in range(3)]
    fails += mul_scheme(a, b) != ref
print("   failures:", fails)

print("4. Random 2x2 integer-matrix entries (noncommutative ring), 300 trials")
import numpy as np
fails = 0
F0 = lambda: np.zeros((2, 2), dtype=object) + Fraction(0)
for _ in range(300):
    a = [np.random.randint(-50, 50, (2, 2)).astype(object) for _ in range(9)]; b = [np.random.randint(-50, 50, (2, 2)).astype(object) for _ in range(9)]
    m = []
    for t in range(n):
        L = F0(); R = F0()
        for i in range(9): L = L + U[t][i] * a[i]
        for j in range(9): R = R + V[t][j] * b[j]
        m.append(L.dot(R))
    for r in range(3):
        for c in range(3):
            got = F0()
            for t in range(n): got = got + W[t][3*c+r] * m[t]
            ref = sum(a[3*r+k].dot(b[3*k+c]) for k in range(3))
            fails += not all(got[p, q] == ref[p, q] for p in range(2) for q in range(2))
print("   failures:", fails)
