"""T11 -- binomial-pattern XOR-SAT (strict track, Phase 11 slice 1).

Models of the CNF are exactly the schemes with at most 23 products, all coefficients +-1, in which every target cell
(i, j, k) of the tensor has exactly one term of sign +1 and every zero cell has zero or two terms of opposite signs.
Such a pattern with a consistent F_2 sign system IS a valid +-1 scheme (the cell sums are 1 and 0 exactly), so every
model is a valid scheme without any further solving.  Variables: p[t][c] (coefficient nonzero), s[t][c] (sign bit, 1 =
negative), y[t][cell] (term present = AND of three p), g[t][cell] (term present and negative, zero cells), and the XOR
chains of the g's per zero cell (parity = cell nonempty).  Support <= B by a totalizer; products may be empty (rank
<= 22 models allowed).  Global mode adds lex order on product patterns and sign normalisation (first nonzero of u and
of v positive).  Fixed mode (control) fixes given products as unit clauses.

Usage: python t11_binomial_xorsat.py global B OUTTAG
       python t11_binomial_xorsat.py fixed START_NAME B FREE_IDX_COMMA OUTTAG
"""
import json
import os
import sys
import time
from fractions import Fraction as F

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TGT, Log, clean, cpu_seconds, rank, save_scheme, starts, support, valid_exact  # noqa: E402

NP = 23
CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def build(B, fixed=None, symbreak=True):
    pool = IDPool()
    cl = []
    p = [[pool.id(("p", t, c)) for c in range(27)] for t in range(NP)]
    s = [[pool.id(("s", t, c)) for c in range(27)] for t in range(NP)]
    e = [pool.id(("e", t)) for t in range(NP)]
    for t in range(NP):
        for c in range(27):
            cl.append([p[t][c], -s[t][c]])           # zero coefficient -> sign bit 0
            cl.append([-p[t][c], e[t]])
        for blk in range(3):
            cl.append([-e[t]] + [p[t][9 * blk + a] for a in range(9)])
    y = {}
    for t in range(NP):
        for (i, j, k) in CELLS:
            v = pool.id(("y", t, i, j, k))
            a, b, c = p[t][i], p[t][9 + j], p[t][18 + k]
            cl += [[-v, a], [-v, b], [-v, c], [v, -a, -b, -c]]
            y[(t, i, j, k)] = v
    odd = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1)]
    even = [(0, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1)]

    def lits(sv, pat):
        # literals that are FALSE exactly on the assignment pat of sv (to forbid it): x if pat bit 0 else -x
        return [x if b == 0 else -x for x, b in zip(sv, pat)]
    for (i, j, k) in CELLS:
        ys = [y[(t, i, j, k)] for t in range(NP)]
        if (i, j, k) in TGT:
            cnf = CardEnc.equals(lits=ys, bound=1, vpool=pool, encoding=EncType.seqcounter)
            cl += cnf.clauses
            for t in range(NP):
                sv = [s[t][i], s[t][9 + j], s[t][18 + k]]
                for pat in odd:
                    cl.append([-ys[t]] + lits(sv, pat))
        else:
            cnf = CardEnc.atmost(lits=ys, bound=2, vpool=pool, encoding=EncType.seqcounter)
            cl += cnf.clauses
            for t in range(NP):
                cl.append([-ys[t]] + [ys[u] for u in range(NP) if u != t])
            z = pool.id(("z", i, j, k))
            cl.append([-z] + ys)
            for t in range(NP):
                cl.append([-ys[t], z])
            gs = []
            for t in range(NP):
                g = pool.id(("g", t, i, j, k))
                sv = [s[t][i], s[t][9 + j], s[t][18 + k]]
                cl.append([-g, ys[t]])
                for pat in even:
                    cl.append([-g] + lits(sv, pat))
                for pat in odd:
                    cl.append([-ys[t], g] + lits(sv, pat))
                gs.append(g)
            # XOR chain: x_0 = g_0, x_t = x_{t-1} xor g_t; final x == z
            x = gs[0]
            for t in range(1, NP):
                nx = pool.id(("x", t, i, j, k))
                a, b = x, gs[t]
                cl += [[-nx, a, b], [-nx, -a, -b], [nx, -a, b], [nx, a, -b]]
                x = nx
            cl += [[-x, z], [x, -z]]
    allp = [p[t][c] for t in range(NP) for c in range(27)]
    cnf = CardEnc.atmost(lits=allp, bound=B, vpool=pool, encoding=EncType.kmtotalizer)
    cl += cnf.clauses
    if fixed:
        for t, row in fixed.items():
            for c in range(27):
                if row[c] == 0:
                    cl.append([-p[t][c]])
                else:
                    cl.append([p[t][c]])
                    cl.append([s[t][c]] if row[c] < 0 else [-s[t][c]])
    if symbreak:
        for t in range(NP - 1):
            X, Y = p[t], p[t + 1]
            eq = pool.id(("lex", t, 0))
            cl.append([eq])
            for c in range(27):
                nxt = pool.id(("lex", t, c + 1))
                cl.append([-eq, X[c], -Y[c]])           # prefix equal -> x_c >= y_c
                cl.append([-eq, -X[c], -Y[c], nxt])
                cl.append([-eq, X[c], Y[c], nxt])
                eq = nxt
        for t in range(NP):
            for blk in (0, 1):
                prev = None
                for a in range(9):
                    c = 9 * blk + a
                    if prev is None:
                        cl.append([-p[t][c], -s[t][c]])
                    else:
                        cl.append([-p[t][c], prev, -s[t][c]])
                    n = pool.id(("pre", t, c))
                    cl.append([-p[t][c], n])
                    if prev is not None:
                        cl.append([-prev, n])
                    prev = n
    return pool, cl, p, s


def decode(model, p, s):
    ms = set(l for l in model if l > 0)
    out = []
    for t in range(NP):
        out.append([F(0) if p[t][c] not in ms else (F(-1) if s[t][c] in ms else F(1)) for c in range(27)])
    return clean(out)


def main():
    mode = sys.argv[1]
    if mode == "global":
        B, tag = int(sys.argv[2]), sys.argv[3]
        fixed, symb, start = None, True, "nothing"
    else:
        name, B, free, tag = sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")], sys.argv[5]
        S = starts()[name]
        fixed = {t: S[t] for t in range(NP) if t not in free}
        symb, start = False, f"{name} free {free}"
    log = Log(f"T11_{tag}")
    t0 = time.time()
    pool, cl, p, s = build(B, fixed, symb)
    log(event="built", vars=pool.top, clauses=len(cl), B=B, mode=mode, start=start, build_s=round(time.time() - t0, 1))
    with Solver(name="cadical153", bootstrap_with=cl) as sv:
        ok = sv.solve()
        rec = dict(event="solved", sat=ok, solve_s=round(time.time() - t0, 1), cpu=round(cpu_seconds(), 1))
        if ok:
            sch = decode(sv.get_model(), p, s)
            rec.update(valid=valid_exact(sch), support=support(sch), rank=rank(sch))
            if rec["valid"] and (rec["support"] <= 139 or rec["rank"] <= 22):
                path, vr = save_scheme("T11", sch, tag, control=(mode != "global"))
                rec.update(saved=path, verify=vr)
            else:
                json.dump([[str(x) for x in r] for r in sch], open(os.path.join(os.path.dirname(log.path), f"T11_{tag}_model.json"), "w"))
        log(**rec)
        print(json.dumps(rec))


if __name__ == "__main__":
    main()
