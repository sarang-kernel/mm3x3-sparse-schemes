"""interp_family.py -- way R15: exact rational interpolation of the family from finitely many members.

Nodes: R (r = 1) and the six R12 landings, which all lie on one slice of R's pattern variety (52 coordinates equal to R's,
coordinate 14 equal to r * R[14]).  Every coordinate is a rational function of r along the slice.  For each coordinate the
interpolant of smallest total degree (m, n) that passes through all nodes but one and predicts the held-out node exactly
is computed by exact linear algebra over Q (fractions); new schemes are obtained by evaluating all 138 interpolants at new
rational r, without solving any equation of the scheme, and are then verified exactly.
Usage: python interp_family.py control | run R_LIST(comma separated)
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa

R = load_R()
COORDS = pattern(R)
A_STAR = 14  # index into COORDS (the moved coordinate of R12)


def nodes(exclude=None):
    out = [(F(1), [R[t][c] for (t, c) in COORDS])]
    recs = json.load(open(os.path.join(OUT, "logs", "R12_recs.json")))
    for rec in recs:
        s = from_hill(os.path.join(SCH, rec["file"] + ".json"))
        r = F(rec["r"])
        x = [s[t][c] for (t, c) in COORDS]
        assert x[A_STAR] == r * R[COORDS[A_STAR][0]][COORDS[A_STAR][1]]
        if exclude is not None and r == exclude:
            continue
        if any(r == q for q, _ in out):
            continue
        out.append((r, x))
    return out


def solve_exact(M, b):
    n = len(M[0])
    A = [row[:] + [bb] for row, bb in zip(M, b)]
    piv_cols, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = 1 / A[r][c]
        A[r] = [v * inv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * bb for a, bb in zip(A[i], A[r])]
        piv_cols.append(c); r += 1
    for i in range(r, len(A)):
        if A[i][n] != 0:
            return None
    x = [F(0)] * n
    for i, c in enumerate(piv_cols):
        x[c] = A[i][n]
    return x


def fit(pts, m, n):
    for norm in ("const", "lead"):
        rows, rhs = [], []
        for r, y in pts:
            row = [r ** i for i in range(m + 1)]
            if norm == "const":
                row += [-y * r ** i for i in range(1, n + 1)]
                rhs.append(y)
            else:
                row += [-y * r ** i for i in range(0, n)]
                rhs.append(y * r ** n)
            rows.append(row)
        sol = solve_exact(rows, rhs)
        if sol is None:
            continue
        p = sol[:m + 1]
        q = ([F(1)] + sol[m + 1:]) if norm == "const" else (sol[m + 1:] + [F(1)])
        ok = True
        for r, y in pts:
            qv = sum(c * r ** i for i, c in enumerate(q))
            if qv == 0 or sum(c * r ** i for i, c in enumerate(p)) / qv != y:
                ok = False; break
        if ok:
            return p, q
    return None


def interpolant(pts, held):
    for tot in range(0, len(pts)):
        for n in range(0, tot + 1):
            m = tot - n
            if m + n + 1 > len(pts):
                continue
            f = fit(pts, m, n)
            if f is None:
                continue
            p, q = f
            r, y = held
            qv = sum(c * r ** i for i, c in enumerate(q))
            if qv != 0 and sum(c * r ** i for i, c in enumerate(p)) / qv == y:
                return p, q
    return None


def build(nd):
    held = nd[-1]
    train = nd[:-1]
    funcs = []
    for a in range(len(COORDS)):
        f = interpolant([(r, x[a]) for r, x in train], (held[0], held[1][a]))
        if f is None:
            return None, a
        funcs.append(f)
    return funcs, None


def evaluate(funcs, r):
    s = [[F(0)] * 27 for _ in range(23)]
    for (t, c), (p, q) in zip(COORDS, funcs):
        qv = sum(cc * r ** i for i, cc in enumerate(q))
        if qv == 0:
            return None
        s[t][c] = sum(cc * r ** i for i, cc in enumerate(p)) / qv
    return s


def control():
    """r = 3 removed from the nodes entirely, then rebuilt by interpolation and compared with R12_2."""
    nd = nodes(exclude=F(3))
    funcs, bad = build(nd)
    out = dict(nodes=[str(r) for r, _ in nd], fitted=(funcs is not None), failed_coord=bad)
    if funcs:
        s = evaluate(funcs, F(3))
        target = from_hill(os.path.join(SCH, "R12_2.json"))
        out["reconstructed_r3_equals_R12_2"] = (s == target)
        out["valid"] = valid_exact(s)
        out["max_degrees"] = [max(len(p) - 1 for p, q in funcs), max(len(q) - 1 for p, q in funcs)]
    print(json.dumps(out))


def run(rs):
    nd = nodes()
    funcs, bad = build(nd)
    if funcs is None:
        print(json.dumps(dict(error="no interpolant", coord=bad))); return
    res = []
    for r in rs:
        s = evaluate(funcs, r)
        if s is None:
            res.append(dict(r=str(r), status="pole")); continue
        if any(s[t][c] == 0 for (t, c) in COORDS):
            res.append(dict(r=str(r), status="a coordinate vanishes")); continue
        if not valid_exact(s):
            res.append(dict(r=str(r), status="invalid")); continue
        j, _ = j_from_traces(s)
        res.append(dict(r=str(r), status="valid", support=support(s), rank=len(s), j=str(j), height=height(s), scheme=to_hill(s)))
    print(json.dumps(dict(nodes=[str(r) for r, _ in nd], degrees=[max(len(p) - 1 for p, q in funcs), max(len(q) - 1 for p, q in funcs)], results=res)))


if __name__ == "__main__":
    if sys.argv[1] == "control":
        control()
    else:
        run([F(x) for x in sys.argv[2].split(",")])
