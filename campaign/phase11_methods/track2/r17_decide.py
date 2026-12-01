"""r17_decide.py -- way R17: exact decision of the three admissible rank-21 patterns of R14 (k = 4, budget 137).

Adapted from track3a/t09c4.py (T09.c4: qbar_system, groebner_is_one, certificate), with three changes: patterns are passed
directly; saturation of the binomial row lattice is checked by exact lattice membership (every basis vector of the
saturation, the integer kernel of the torus exponent matrix K^T, must be an integer combination of the binomial rows); the
certificate step also records, for every multi-term cell, how its terms reduce.
  certificate  for each cell with >= 3 terms (zero cell) or >= 2 terms (target cell): every term monomial x^tau with tau in
               the integer row lattice of the binomial cells equals (-1)^(lam . rhs) on every solution of the binomial cells,
               over any field; terms whose ratio lies in the lattice merge.  A cell that reduces to nonzero constant = 0, or
               to D * monomial = 0 with no constant, is a contradiction over every field of characteristic 0 or p not
               dividing D.  Each lam is re-checked by exact integer arithmetic.
  qbar         torus-reduced moduli system for one sign solution (if the binomial signs are solvable over F_2), Groebner
               basis over QQ with a Rabinowitsch variable for prod(u); with a saturated lattice, basis {1} proves that no
               scheme over any field of characteristic 0 has the pattern.  'grow' mode tries growing subsets first.
Usage: python r17_decide.py control | run
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2core import *  # noqa
sys.path.insert(0, P9)
sys.path.insert(0, P10)
import family138 as F138  # noqa
import pv_tools as PV  # noqa


def renumber(P):
    ts = sorted({t for t, _ in P})
    ren = {t: i for i, t in enumerate(ts)}
    return [(ren[t], c) for t, c in P], len(ts)


def binomial_data(P):
    P, nt = renumber(P)
    sk = [[0] * 27 for _ in range(nt)]
    for t, c in P:
        sk[t][c] = 1
    cl = F138.cells(sk)
    coords = [(t, c) for t, r in enumerate(sk) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    rows, rhs, multi = [], [], []
    for cell, ts in cl.items():
        tg = cell in F138.TGT
        terms = [(pos[(t, cell[0])], pos[(t, 9 + cell[1])], pos[(t, 18 + cell[2])]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * n
            for a_ in terms[0]:
                r[a_] += 1
            if len(ts) == 2:
                for a_ in terms[1]:
                    r[a_] -= 1
            rows.append(r); rhs.append(0 if tg else 1)
        else:
            multi.append((cell, tg, terms))
    tgt_missing = [c for c in F138.TGT if c not in cl]
    single_zero = [c for c, ts in cl.items() if len(ts) == 1 and c not in F138.TGT]
    return dict(P=P, nt=nt, coords=coords, n=n, rows=rows, rhs=rhs, multi=multi, tgt_missing=tgt_missing, single_zero=single_zero)


def saturated(rows, n):
    K, rk = F138.int_kernel(rows, n)
    d = n - rk
    if d == 0:
        return True, K, d, rk
    KT = [[K[a][j] for a in range(n)] for j in range(d)]
    Sat, _ = F138.int_kernel(KT, n)          # basis of {x : K^T x = 0} = saturation of the row lattice
    MT = [[rows[r][i] for r in range(len(rows))] for i in range(n)]
    for c in range(len(Sat[0])):
        vec = [Sat[i][c] for i in range(n)]
        if PV.int_solve(MT, len(rows), vec) is None:
            return False, K, d, rk
    return True, K, d, rk


def certificate(P):
    B = binomial_data(P)
    rows, rhs, n, coords = B["rows"], B["rhs"], B["n"], B["coords"]
    MT = [[rows[r][i] for r in range(len(rows))] for i in range(n)]

    def expr_sign(vec):
        lam = PV.int_solve(MT, len(rows), vec)
        if lam is None:
            return None, None
        lam = [int(x) for x in lam]
        assert all(sum(lam[r] * rows[r][i] for r in range(len(rows))) == vec[i] for i in range(n))
        return (-1) ** (sum(l * h for l, h in zip(lam, rhs)) % 2), {str(r): l for r, l in enumerate(lam) if l}

    def ind(tm, sub=None):
        e = [0] * n
        for a_ in tm:
            e[a_] += 1
        if sub is not None:
            for a_ in sub:
                e[a_] -= 1
        return e
    certs, summary = [], []
    for cl, tg, terms in B["multi"]:
        const, classes, lam_rec = 0, [], []
        for tm in terms:
            sg, lam = expr_sign(ind(tm))
            if sg is not None:
                const += sg; lam_rec.append(dict(term=[list(coords[a_]) for a_ in tm], constant=sg, lam=lam)); continue
            for cls in classes:
                sg2, lam2 = expr_sign(ind(tm, cls["rep"]))
                if sg2 is not None:
                    cls["coef"] += sg2; cls["members"] += 1
                    lam_rec.append(dict(term=[list(coords[a_]) for a_ in tm], ratio_to=[list(coords[a_]) for a_ in cls["rep"]], ratio=sg2, lam=lam2))
                    break
            else:
                classes.append(dict(rep=tm, coef=1, members=1))
        rest = const - (1 if tg else 0)
        live = [c for c in classes if c["coef"] != 0]
        summary.append(dict(cell=list(cl), target=tg, terms=len(terms), constant_sum=const, classes=len(classes), live=len(live)))
        if (not live and rest != 0) or (len(live) == 1 and rest == 0):
            D = rest if not live else live[0]["coef"]
            certs.append(dict(cell=list(cl), target=tg, terms=len(terms), constant_sum=const, live_classes=len(live), D=D,
                              reduced=("constant %d = 0" % rest) if not live else ("%d * monomial = 0" % D), steps=lam_rec))
    return dict(status="infeasible_char0" if certs else "no_certificate", certificate_cells=len(certs), D_values=sorted({c["D"] for c in certs}),
                multi_cells=len(B["multi"]), binomial_rows=len(rows), positions_renumbered=[list(p) for p in B["P"]], certificates=certs, cell_summary=summary)


def qbar_system(P):
    import sympy as sp
    B = binomial_data(P)
    rows, rhs, n, multi = B["rows"], B["rhs"], B["n"], B["multi"]
    info = dict(support=n, products=B["nt"], binomial_cells=len(rows), other_cells=len(multi))
    sat, K, d, rk = saturated(rows, n)
    info.update(torus_dim=d, binomial_rank=rk, binomial_lattice_saturated=sat)
    sgn = PV.gf2_solve(rows, n, rhs)
    info["f2_signs"] = sgn is not None
    if sgn is None:
        # over C the signs are absorbed by the torus: use any integer solution of x^row = +-1 in exponent-of-(-1) form
        # (complex: x^row = -1 is solvable by t = i^...); solve over Z/2 fails, so take the system with phases: x = e * t^K
        # where e_a = exp(i pi w_a) and w solves rows . w = rhs over Q (rational w always exists if rhs in the row span mod 2 fails)
        return info, None, None, None
    chars, eqs = [], []
    for cl, tg, terms in multi:
        cvec = [[sum(K[a_][j] for a_ in tm) for j in range(d)] for tm in terms]
        if tg:
            eqs.append((tg, terms, cvec)); chars += cvec
        else:
            rel = [[cv[j] - cvec[0][j] for j in range(d)] for cv in cvec]
            eqs.append((tg, terms, rel)); chars += rel[1:]
    chars = [c for c in chars if any(c)]
    Kc, _ = F138.int_kernel(chars, d)
    Sat, _ = F138.int_kernel([[Kc[r][c] for r in range(d)] for c in range(len(Kc[0]))], d) if Kc and Kc[0] else (None, None)
    Bm = [[Sat[r][c] for r in range(d)] for c in range(len(Sat[0]))] if Sat else [[int(i == j) for j in range(d)] for i in range(d)]
    m = len(Bm)
    info["moduli"] = m
    U_ = sp.symbols(f"u0:{max(m, 1)}")
    Z = sp.Symbol("z")

    def coords_in_B(v):
        if not any(v):
            return [0] * m
        Mrows = [[Bm[k][j] for k in range(m)] for j in range(d)]
        sol = PV.int_solve(Mrows, m, v)
        assert sol is not None
        return sol
    polys = []
    for (tg, terms, vecs) in eqs:
        ex = [coords_in_B(v) for v in vecs]
        sig = [(-1 if sum(sgn[a_] for a_ in tm) % 2 else 1) for tm in terms]
        if not tg:
            sig = [sv * sig[0] for sv in sig]
        expr = sum(sv * sp.Mul(*[U_[k] ** e[k] for k in range(m)]) for sv, e in zip(sig, ex)) - (1 if tg else 0)
        num, _ = sp.fraction(sp.together(expr))
        num = sp.expand(num)
        if num != 0:
            polys.append(num)
    return info, polys, U_[:m], Z


def groebner_is_one(polys, Z):
    import sympy as sp
    vs = sorted({v for p in polys for v in p.free_symbols}, key=lambda s: int(str(s)[1:]))
    if not vs:
        return any(p != 0 for p in polys), 0
    G = sp.groebner(list(polys) + [Z * sp.Mul(*vs) - 1], Z, *vs, order="grevlex", domain="QQ")
    return list(G.exprs) == [1], len(G.exprs)


def qbar(P, mode="full", tl=600):
    t0 = time.time()
    info, polys, U_, Z = qbar_system(P)
    out = dict(mode=mode, **info)
    if polys is None:
        out.update(status="no_real_signs", reason="binomial sign system unsolvable over F_2 (excludes real and rational schemes, not complex ones)")
        return out
    out["equations"] = len(polys)
    if mode == "grow":
        order = sorted(range(len(polys)), key=lambda i: len(polys[i].free_symbols))
        tried = 0
        for s0 in order[:6]:
            S, vs = [s0], set(polys[s0].free_symbols)
            while len(S) < len(polys) and time.time() - t0 < tl:
                rest = [i for i in range(len(polys)) if i not in S]
                j = max(rest, key=lambda i: (len(polys[i].free_symbols & vs) - 0.5 * len(polys[i].free_symbols - vs)))
                S.append(j); vs |= polys[j].free_symbols
                if len(vs) > 14:
                    break
                one, ng = groebner_is_one([polys[i] for i in S], Z)
                tried += 1
                if one:
                    out.update(status="infeasible_over_C" if info["binomial_lattice_saturated"] else "infeasible_on_this_torus",
                               reason=f"Groebner basis {{1}} for a subset of {len(S)} equations in {len(vs)} moduli", subset=S,
                               seconds=round(time.time() - t0, 1), groebner_runs=tried)
                    return out
        out.update(status="undecided", groebner_runs=tried, seconds=round(time.time() - t0, 1))
        return out
    one, ng = groebner_is_one(polys, Z)
    st = ("infeasible_over_C" if info["binomial_lattice_saturated"] else "infeasible_on_this_torus") if one else "not_one"
    out.update(status=st, basis_size=ng, seconds=round(time.time() - t0, 1))
    return out


def control():
    R = load_R()
    P = pattern(R)
    res = dict(R_certificate=certificate(P)["status"])
    q = qbar(P, "full")
    res["R_qbar"] = {k: q.get(k) for k in ("status", "moduli", "equations", "binomial_lattice_saturated", "f2_signs", "seconds")}
    Pm = P[1:]
    c = certificate(Pm)
    res["R_minus_first_certificate"] = c["status"]
    res["R_minus_first_D"] = c["D_values"]
    print(json.dumps(res))


def run():
    pats = json.load(open(os.path.join(OUT, "logs", "R14_k4_sat_patterns.json")))
    freed = [[3, 8, 11, 16], [3, 8, 16, 20], [3, 8, 16, 22]]
    allres = []
    for i, P in enumerate(pats):
        P = [tuple(x) for x in P]
        t0 = time.time()
        c = certificate(P)
        res = dict(index=i + 1, freed=freed[i], support=len(P), products=len({t for t, _ in P}), certificate=c["status"],
                   certificate_cells=c["certificate_cells"], D_values=c["D_values"], multi_cells=c["multi_cells"])
        json.dump(dict(freed=freed[i], positions=[list(p) for p in P], **c), open(os.path.join(OUT, "logs", f"R17_{i + 1}_certificate.json"), "w"))
        q = qbar(P, "grow", 600)
        res["qbar_grow"] = {k: q.get(k) for k in ("status", "reason", "moduli", "equations", "binomial_lattice_saturated", "f2_signs", "torus_dim", "seconds")}
        if q["status"] in ("undecided",):
            qf = qbar(P, "full")
            res["qbar_full"] = {k: qf.get(k) for k in ("status", "basis_size", "seconds")}
        res["seconds"] = round(time.time() - t0, 1)
        allres.append(res)
        print(json.dumps(res), flush=True)
    json.dump(allres, open(os.path.join(OUT, "logs", "R17_results.json"), "w"))


if __name__ == "__main__":
    control() if sys.argv[1] == "control" else run()
