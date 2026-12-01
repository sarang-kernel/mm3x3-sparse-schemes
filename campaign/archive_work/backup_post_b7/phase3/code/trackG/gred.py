"""Reduced global encoder: products of support 3 are monomials e_i (x) e_j (x) e_k and only ever fix one cell, so any scheme is
(n_big products of support >= 4) + (one singleton per cell where the big products' sum differs from T).  We encode only the
n_big products; the residual weight wt = #cells where (sum of bigs) != T (mod p) is counted by indicator literals.
Constraints: n_big + wt <= 23 (rank <= 23), support(bigs) + 3*wt <= B.  UNSAT => no scheme of rank <= 23 and support <= B mod p.
Loss-free symmetry breaking on the bigs: gauge (p>=3), each factor nonzero, order by (support, |u|, |v|, |w|, lex digits).
Redundant implied constraints (counting): per-product covered-target bound F(|u|,|v|,|w|); covered + residual-target >= 27;
exact links between support and factor sizes.  Cubes: 'supports_top' = exact supports of the largest m bigs (descending).
Usage: python gred.py '<json spec>'   spec: {name, p, B, nbig, [cube], [flip], [counting=true], [out_dir]}"""
import sys, os, json, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import numpy as np
from gcommon import TGT, onehot, count_vars
import gverify

FT = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ftable.npy"))

def build(p, B, nbig, cube=None, flip=None, counting=True, rank_cap=23):
    r = nbig; pool = IDPool(); C = []
    X = [[[pool.id(("x", t, c, v)) for v in range(p)] for c in range(27)] for t in range(r)]
    Z = [[-X[t][c][0] for c in range(27)] for t in range(r)]
    for t in range(r):
        for c in range(27): onehot(C, X[t][c])
        for s in range(3): C.append([Z[t][9 * s + c] for c in range(9)])
    N = [[count_vars(C, pool, [Z[t][9 * s + c] for c in range(9)], ("n", t, s)) for s in range(3)] for t in range(r)]
    ST = [count_vars(C, pool, [Z[t][c] for c in range(27)], ("st", t)) for t in range(r)]
    for t in range(r): C.append([-ST[t][3]])                       # bigs have support >= 4
    if p >= 3:                                                     # gauge
        for t in range(r):
            for off in (0, 9):
                for c in range(9):
                    for v in range(2, p): C.append([-X[t][off + c][v]] + [Z[t][off + c2] for c2 in range(c)])
    for t in range(r - 1):                                         # order: (support, |u|, |v|, |w|, lex)
        eq = pool.id(("eq", t, 0)); C.append([eq])
        for key, A1, A2 in (("S", ST[t], ST[t + 1]), ("u", N[t][0], N[t + 1][0]), ("v", N[t][1], N[t + 1][1]), ("w", N[t][2], N[t + 1][2])):
            neq = pool.id(("eqk", t, key))
            for a in range(len(A1)):
                for b in range(a): C.append([-eq, -A1[a], -A2[b]])
                C.append([-eq, -A1[a], -A2[a], neq])
            eq = neq
        for c in range(27):
            for a in range(p):
                for b in range(a): C.append([-eq, -X[t][c][a], -X[t + 1][c][b]])
            if c < 26:
                neq = pool.id(("eq", t, c + 1))
                for v in range(p): C.append([-eq, -X[t][c][v], -X[t + 1][c][v], neq])
                eq = neq
    NZ = {}; COV = [[] for _ in range(r)]
    for (i, j, k), tg in TGT.items():
        if flip is not None and (i, j, k) == tuple(flip): tg = (1 - tg) % p
        st = [pool.id(("s", i, j, k, 0, q)) for q in range(p)]
        C.append([st[0]]); [C.append([-st[q]]) for q in range(1, p)]
        for t in range(r):
            cu, cv, cw = X[t][i], X[t][9 + j], X[t][18 + k]
            pv = [pool.id(("pv", t, i, j, k, q)) for q in range(p)]
            onehot(C, pv)
            C.extend([[-cu[0], pv[0]], [-cv[0], pv[0]], [-cw[0], pv[0]]])
            for a, b, c in itertools.product(range(1, p), repeat=3): C.append([-cu[a], -cv[b], -cw[c], pv[(a * b * c) % p]])
            nst = [pool.id(("s", i, j, k, t + 1, q)) for q in range(p)]
            for q in range(p):
                for d in range(p): C.append([-st[q], -pv[d], nst[(q + d) % p]])
            onehot(C, nst); st = nst
            if tg: COV[t].append(-pv[0])
        nz = pool.id(("nz", i, j, k)); NZ[i, j, k] = nz
        C.append([-nz, -st[tg]]); C.append([nz, st[tg]])              # nz <=> residual at this cell is nonzero
        if tg: C.append([nz] + COV_last(C, pool, r, i, j, k))   # implied: a target cell is covered by a big or by a singleton
    nzl = list(NZ.values())
    C += CardEnc.atmost(lits=nzl, bound=rank_cap - r, vpool=pool, encoding=EncType.seqcounter).clauses
    zl = [Z[t][c] for t in range(r) for c in range(27)]
    C += CardEnc.atmost(lits=zl + nzl * 3, bound=B, vpool=pool, encoding=EncType.seqcounter).clauses
    if counting:
        GE, LEs, STGE = {}, {}, {}
        for t in range(r):
            cov = count_vars(C, pool, COV[t], ("cov", t)); ge = [pool.id(("covge", t, kk)) for kk in range(28)]
            for j in range(28):
                for kk in range(j + 1): C.append([-cov[j], ge[kk]])
                for kk in range(j + 1, 28): C.append([-cov[j], -ge[kk]])
            LE = []
            for s in range(3):
                le = [pool.id(("le", t, s, a)) for a in range(10)]
                for a in range(10):
                    for kk in range(a + 1): C.append([-N[t][s][kk], le[a]])
                LE.append(le)
            for a in range(1, 10):
                for b in range(1, 10):
                    for c in range(1, 10):
                        fm = int(FT[a, b, c])
                        if fm < 27: C.append([-LE[0][a], -LE[1][b], -LE[2][c], -ge[fm + 1]])
            stge = [pool.id(("stge", t, kk)) for kk in range(28)]
            for j in range(28):
                for kk in range(j + 1): C.append([-ST[t][j], stge[kk]])
                for kk in range(j + 1, 28): C.append([-ST[t][j], -stge[kk]])
            for s_ in range(3, 28):
                for f in range(3):
                    if s_ - 2 <= 9: C.append([-ST[t][s_], LE[f][s_ - 2]])
                for a in range(1, 10):
                    for f1 in range(3):
                        for f2 in range(3):
                            if f1 == f2: continue
                            rem = s_ - a - 1
                            if rem < 1: C.append([-ST[t][s_], -N[t][f1][a]])
                            elif rem <= 9: C.append([-ST[t][s_], -N[t][f1][a], LE[f2][rem]])
            for a in range(1, 10):
                for b in range(1, 10):
                    for c in range(1, 10): C.append([-N[t][0][a], -N[t][1][b], -N[t][2][c], ST[t][a + b + c]])
            GE[t] = ge; STGE[t] = stge
        tnz = [NZ[c] for c, tg in TGT.items() if tg]
        C += CardEnc.atleast(lits=[GE[t][kk] for t in range(r) for kk in range(1, 28)] + tnz, bound=27, vpool=pool, encoding=EncType.seqcounter).clauses
        C += CardEnc.atmost(lits=[STGE[t][kk] for t in range(r) for kk in range(1, 28)] + nzl * 3, bound=B, vpool=pool, encoding=EncType.seqcounter).clauses
    if cube:
        if "supports_top" in cube:
            for i, v in enumerate(cube["supports_top"]): C.append([ST[r - 1 - i][v]])
        if "supports" in cube:
            for t, v in enumerate(cube["supports"]): C.append([ST[t][v]])
    return C, X, NZ, pool

def COV_last(C, pool, r, i, j, k):
    """literals 'product t covers cell (i,j,k)' = not pv[t][0]; used for the implied clause nz or some product covers."""
    return [-pool.id(("pv", t, i, j, k, 0)) for t in range(r)]

def decode(model, X, NZ, p, r):
    mdl = set(l for l in model if l > 0)
    bigs = [tuple(next(v for v in range(p) if X[t][c][v] in mdl) for c in range(27)) for t in range(r)]
    rows = [list(b) for b in bigs]
    for (i, j, k), tg in TGT.items():
        s = sum(b[i] * b[9 + j] * b[18 + k] for b in bigs) % p
        d = (tg - s) % p
        assert (d != 0) == (NZ[i, j, k] in mdl), "nz indicator mismatch"
        if d:
            row = [0] * 27; row[i] = 1; row[9 + j] = 1; row[18 + k] = d; rows.append(row)
    return rows

def main():
    a = sys.argv[1]; spec = json.load(open(a)) if os.path.exists(a) else json.loads(a)
    p, B, nbig = spec["p"], spec["B"], spec["nbig"]; t0 = time.time()
    C, X, NZ, pool = build(p, B, nbig, cube=spec.get("cube"), flip=spec.get("flip"), counting=spec.get("counting", True), rank_cap=spec.get("rank_cap", 23))
    res = {"name": spec.get("name"), "p": p, "B": B, "nbig": nbig, "spec": spec, "nvars": pool.top, "nclauses": len(C), "build_s": round(time.time() - t0, 1)}
    t1 = time.time()
    with Solver(name=spec.get("solver", "cadical153"), bootstrap_with=C) as s:
        sat = s.solve(); model = s.get_model() if sat else None
    res["solve_s"] = round(time.time() - t1, 1); res["wall"] = round(time.time() - t0, 1); res["status"] = "SAT" if sat else "UNSAT"
    if sat:
        rows = decode(model, X, NZ, p, nbig)
        out_dir = spec.get("out_dir", "."); os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, f"{spec.get('name', 'sat')}_p{p}_B{B}.txt")
        with open(path, "w") as f:
            f.write(f"{len(rows)}\n")
            for t in rows: f.write(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n")
        rows2 = gverify.load(path); ok, bad, sup = gverify.check(rows2, p)
        res.update({"scheme_file": path, "rank": len(rows2), "verified": ok, "bad_identities": bad, "support": sup})
    print(json.dumps(res), flush=True)

if __name__ == "__main__":
    main()
