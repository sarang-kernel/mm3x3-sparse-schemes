"""Lift a mod-3 pattern to an exact rational scheme with the SAME support (for patterns that need 2, 1/2, 4 ...).
1. real solve with the zero pattern fixed (LM, several starts: residue lift + noise, then random)
2. per-term gauge: first nonzero of u and of v scaled to +-1 (scale moved into w)
3. snap U, V entries one at a time to simple values, re-solving the rest each time
4. solve W exactly over Q (linear), 5. exact check of all 729 identities
Usage: python3 lift_real.py pattern.txt out.json"""
import sys, json, itertools, numpy as np
from fractions import Fraction
from scipy.optimize import least_squares
import patsolve as P
n = 23
rows = [list(map(int, l.split())) for l in open(sys.argv[1]).read().split("\n")[1:] if l.strip()]
x3 = np.array([v for r in rows for v in r])                  # entries in {-1,0,1} meaning residues {2,0,1}
mask = x3 != 0; idx = np.where(mask)[0]
_, F, J, full = P.make(mask)
def solve_from(z0, fixed=None, iters=3000):
    fixed = fixed or {}
    free = np.array([a for a in range(len(idx)) if idx[a] not in fixed]); z = z0.copy()
    for a in range(len(idx)):
        if idx[a] in fixed: z[a] = fixed[idx[a]]
    Ff = lambda zf: F(np.concatenate([zf, z[len(free):]])[np.argsort(np.concatenate([free, [a for a in range(len(idx)) if a not in set(free)]]))])
    # simpler: explicit assembly
    fix_pos = np.array([a for a in range(len(idx)) if idx[a] in fixed], dtype=int)
    def assemble(zf):
        zz = z.copy(); zz[free] = zf; return zz
    r = least_squares(lambda zf: F(assemble(zf)), z[free], jac=lambda zf: J(assemble(zf))[:, free],
                      method='lm', max_nfev=iters, xtol=1e-15, ftol=1e-15, gtol=1e-15)
    zz = assemble(r.x); return zz, np.linalg.norm(F(zz))
rng = np.random.default_rng(0)
best = None
starts = [x3[idx].astype(float) + rng.normal(0, 0.05, len(idx)) for _ in range(8)] + [rng.normal(0, 1, len(idx)) for _ in range(40)]
for s, z0 in enumerate(starts):
    z, res = solve_from(z0)
    if res < 1e-10 and np.max(np.abs(z)) < 1e3:
        best = z; print(f"real solution found from start {s} (residual {res:.1e})"); break
if best is None: print("no real solution with this pattern"); sys.exit(1)
X = full(best).copy()                                          # (23,3,9)
for t in range(n):                                             # gauge: first nonzero of u and v -> +-1
    for s in (0, 1):
        f = X[t, s][np.abs(X[t, s]) > 1e-12][0]; sc = abs(f)
        X[t, s] /= sc; X[t, 2] *= sc
z = X.reshape(-1)[idx]
cands = sorted({sgn * Fraction(2) ** k for k in range(-5, 6) for sgn in (1, -1)}, key=lambda c: (abs(float(c)) != 1, abs(float(c))))
fixed = {}
uv = [p for p in idx if (p % 27) < 18]
order = sorted(uv, key=lambda p: -abs(abs(z[list(idx).index(p)]) - 1) < 0)
for p in uv:                                                    # snap U and V entries
    a = list(idx).index(p); val = z[a]
    for c in sorted(cands, key=lambda c: abs(float(c) - val)):
        if abs(float(c) - val) > 0.5 * max(1, abs(val)): break
        trial = dict(fixed); trial[p] = float(c)
        z2, res = solve_from(z, trial, iters=400)
        if res < 1e-10 and np.max(np.abs(z2)) < 1e4:
            fixed[p] = float(c); z = z2; break
    else:
        print(f"could not snap entry {p} (value {val:.4f})"); sys.exit(2)
print(f"snapped all {len(uv)} U/V entries; values used: {sorted({str(Fraction(v).limit_denominator(64)) for v in fixed.values()})}")
# exact W solve
from sympy import Matrix, Rational
Xq = [[[Fraction(0)] * 9 for _ in range(3)] for _ in range(n)]
for p, v in fixed.items(): t, r = divmod(p, 27); s, e = divmod(r, 9); Xq[t][s][e] = Fraction(v).limit_denominator(1 << 12)
wpos = [p for p in idx if (p % 27) >= 18]
tg = {}
for i, j, k in itertools.product(range(9), repeat=3):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3); tg[(i, j, k)] = int(ak == bi and cr == ai and cc == bj)
A = []; bvec = []
for (i, j, k), tv in tg.items():
    row = []
    for p in wpos:
        t, r = divmod(p, 27); e = r - 18
        row.append(Rational(Xq[t][0][i] * Xq[t][1][j]).limit_denominator() if e == k else 0)
    if any(row) or tv: A.append(row); bvec.append(tv)
M = Matrix(A); bb = Matrix(bvec)
try:
    sol, params = M.gauss_jordan_solve(bb)
except ValueError:
    print("W system inconsistent: no exact W for these U, V"); sys.exit(3)
sol = sol.subs({p_: 0 for p_ in params})
for p, v in zip(wpos, sol): t, r = divmod(p, 27); Xq[t][2][r - 18] = Fraction(int(v.p), int(v.q))
ok = all(sum(Xq[t][0][i] * Xq[t][1][j] * Xq[t][2][k] for t in range(n)) == tv for (i, j, k), tv in tg.items())
sup = sum(1 for t in range(n) for s in range(3) for e in range(9) if Xq[t][s][e] != 0)
print(f"exact check: {'ALL 729 IDENTITIES HOLD' if ok else 'FAILED'}; support {sup}; free W parameters set to 0: {len(params)}")
if ok:
    enc = lambda v: int(v) if v.denominator == 1 else [v.numerator, v.denominator]
    json.dump({k: [[enc(Xq[t][s][e]) for e in range(9)] for t in range(n)] for s, k in enumerate("uvw")}, open(sys.argv[2], "w"))
    print("coefficients:", sorted({str(Xq[t][s][e]) for t in range(n) for s in range(3) for e in range(9) if Xq[t][s][e] != 0}, key=lambda s: float(Fraction(s))))
