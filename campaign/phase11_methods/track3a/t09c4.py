"""t09c4.py -- T09.c4: exact decision of the open rank-22 candidate patterns of T09.c1 / T09.c2 (Phase 11, 4 November 2026).

A pattern is a set of positions (product t, coefficient c in 0..26); a scheme on it has exactly these coefficients nonzero.
  regen            re-run the rebuild IPs of T09.c1 (smirnov139, triples [0,12,14], [13,14,20]) and T09.c2 (bilr_addtlone,
                   pair [1,2]) exactly as configured there (need_vanish 1, up to 3 patterns) and save every pattern to
                   out/rank22_candidates/<n>.json
  fp N P TL        decide pattern N over F_P (all pattern coefficients nonzero, full Brent equations on the 729 cells):
                   P = 2 is a parity test (every nonzero element of F_2 is 1); odd P by CP-SAT over discrete logarithms
                   (1 worker, TL seconds)
  qbar N TL MODE   decide pattern N over Q-bar: binomial cells (one-term target, two-term zero) give the torus x = s t^K
                   (s a sign solution over F_2); the binomial lattice is checked for saturation (then every complex
                   solution lies on this one torus); the other cells become Laurent polynomials in the m moduli u; a
                   Groebner basis over QQ with a Rabinowitsch variable for prod(u) equal to {1} proves that no scheme over
                   any field of characteristic 0 has the pattern.  MODE 'full' uses all equations, 'grow' tries growing
                   subsets of the equations first (a subset with basis {1} already proves infeasibility)
  control          the same instruments on Smirnov's 139 pattern (must be feasible everywhere it is tested) and on that
                   pattern minus one coefficient (must be infeasible)
Every verdict is written to out/T09.c4.jsonl.
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import F138  # noqa: E402
import pv_tools as PV  # noqa: E402

CAND = os.path.join(C.OUT, "rank22_candidates")
LOG = os.path.join(C.OUT, "T09.c4.jsonl")


def rec(d):
    with open(LOG, "a") as f:
        f.write(json.dumps(d) + "\n")
    print(json.dumps(d)[:1500], flush=True)


def load_pattern(n):
    d = json.load(open(os.path.join(CAND, f"{n}.json")))
    return [tuple(p) for p in d["positions"]], d


def renumber(P):
    ts = sorted({t for t, _ in P})
    ren = {t: i for i, t in enumerate(ts)}
    return [(ren[t], c) for t, c in P], len(ts)


def terms_of(P):
    """cells -> list of terms (positions index of the a, b, c coefficient)."""
    P, nt = renumber(P)
    pos = {tc: i for i, tc in enumerate(P)}
    byt = {}
    for t, c in P:
        byt.setdefault(t, [[], [], []])[c // 9].append(c % 9)
    cells = {}
    for t, (A, B, Cc) in byt.items():
        for i in A:
            for j in B:
                for k in Cc:
                    cells.setdefault((i, j, k), []).append((pos[(t, i)], pos[(t, 9 + j)], pos[(t, 18 + k)]))
    return P, cells, nt


def regen():
    import qpattern_rebuild as QR
    os.makedirs(CAND, exist_ok=True)
    n = 0
    for nm, freed, tl, src in [("smirnov139", [0, 12, 14], 120, "T09.c1"), ("smirnov139", [13, 14, 20], 120, "T09.c1"),
                               ("bilr_addtlone", [1, 2], 60, "T09.c2")]:
        s = C.load_start(nm)
        t0 = time.time()
        pats, status, fs = QR.rebuild_ilp(s, freed, 999, 3, True, tlimit=tl, need_vanish=1)
        for P in pats:
            n += 1
            Pr, nt = renumber(P)
            d = dict(n=n, source=src, start=nm, freed=freed, support=len(P), products=nt, positions=[list(p) for p in P],
                     positions_renumbered=[list(p) for p in Pr], ilp_status=status)
            json.dump(d, open(os.path.join(CAND, f"{n}.json"), "w"))
        rec(dict(step="regen", start=nm, freed=freed, patterns=len(pats), sizes=[len(P) for P in pats], ilp=status,
                 seconds=round(time.time() - t0, 1)))


# ------------------------------------------------------------------ finite fields
def prim_root(p):
    for g in range(2, p):
        if len({pow(g, k, p) for k in range(p - 1)}) == p - 1:
            return g
    return 1


def fp_decide(P, p, tl):
    P, cells, nt = terms_of(P)
    TGT = F138.TGT
    if any(c not in cells for c in TGT):
        return dict(status="infeasible", reason="target cell without a term")
    if p == 2:
        bad = [c for c, ts in cells.items() if len(ts) % 2 != (1 if c in TGT else 0)]
        return dict(status="infeasible" if bad else "feasible", reason=f"{len(bad)} cells with the wrong parity of terms" if bad else
                    "every cell has the right parity (all coefficients 1)")
    from ortools.sat.python import cp_model
    g = prim_root(p)
    pw = [pow(g, k, p) for k in range(p - 1)]
    m = cp_model.CpModel()
    n = len(P)
    a = [m.NewIntVar(0, p - 2, f"a{i}") for i in range(n)]
    # gauge: rescale each product so that its first a- and b-coefficients are 1
    first = {}
    for i, (t, c) in enumerate(P):
        first.setdefault((t, c // 9), i)
    for (t, sl), i in first.items():
        if sl < 2:
            m.Add(a[i] == 0)
    for cl, ts in cells.items():
        vals = []
        for (x, y, z) in ts:
            s3 = m.NewIntVar(0, 3 * (p - 2), "")
            m.Add(s3 == a[x] + a[y] + a[z])
            e = m.NewIntVar(0, p - 2, "")
            m.AddModuloEquality(e, s3, p - 1)
            v = m.NewIntVar(1, p - 1, "")
            m.AddElement(e, pw, v)
            vals.append(v)
        tg = 1 if cl in F138.TGT else 0
        q = m.NewIntVar(0, len(vals) * (p - 1) // p + 1, "")
        m.Add(sum(vals) == tg + p * q)
    sv = cp_model.CpSolver()
    sv.parameters.num_search_workers = 1
    sv.parameters.max_time_in_seconds = tl
    st = sv.Solve(m)
    name = sv.StatusName(st)
    out = dict(status={"OPTIMAL": "feasible", "FEASIBLE": "feasible", "INFEASIBLE": "infeasible"}.get(name, "undecided"),
               solver=name, seconds=round(sv.WallTime(), 1))
    if out["status"] == "feasible":
        vals = [pw[sv.Value(x)] for x in a]
        # independent check of the F_p solution
        ok = all((sum(vals[x] * vals[y] * vals[z] for (x, y, z) in ts) - (1 if cl in F138.TGT else 0)) % p == 0 for cl, ts in cells.items())
        out["check"] = ok
        out["solution"] = vals
    return out


# ------------------------------------------------------------------ Q-bar
def qbar_system(P):
    """the moduli system of pattern_solver for one sign choice, plus the facts needed to make it a decision over C."""
    import sympy as sp
    import pattern_solver as PS
    P, nt = renumber(P)
    sk = [[0] * 27 for _ in range(nt)]
    for t, c in P:
        sk[t][c] = 1
    cells = F138.cells(sk)
    coords = [(t, c) for t, r in enumerate(sk) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    rows, rhs, multi = [], [], []
    for cl, ts in cells.items():
        tg = cl in F138.TGT
        terms = [(pos[(t, cl[0])], pos[(t, 9 + cl[1])], pos[(t, 18 + cl[2])]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * n
            for a_ in terms[0]:
                r[a_] += 1
            if len(ts) == 2:
                for a_ in terms[1]:
                    r[a_] -= 1
            rows.append(r); rhs.append(0 if tg else 1)
        else:
            multi.append((cl, tg, terms))
    info = dict(support=n, products=nt, binomial_cells=len(rows), other_cells=len(multi))
    sgn = PV.gf2_solve(rows, n, rhs)
    if sgn is None:
        info["f2_signs"] = False
        return info, None, None
    info["f2_signs"] = True
    K, rk = F138.int_kernel(rows, n)
    d = n - rk
    info.update(torus_dim=d, binomial_rank=rk)
    # saturation of the binomial row lattice: index of rowlattice(M) in its rational span = 1 iff Z^n/L is torsion-free
    H, U, rk2 = F138.col_reduce([r[:] for r in rows], n)
    Hm = sp.Matrix(H)
    from sympy.matrices.normalforms import hermite_normal_form
    try:
        hnf = hermite_normal_form(Hm.T)  # r x rows ; columns span the same lattice as rows of H
        idx = abs(hnf[:, :hnf.shape[0]].det()) if hnf.shape[1] >= hnf.shape[0] else None
    except Exception as e:  # recorded
        idx = f"error {e!r}"
    info["binomial_lattice_index"] = int(idx) if isinstance(idx, (int, sp.Integer)) else str(idx)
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
    B = [[Sat[r][c] for r in range(d)] for c in range(len(Sat[0]))] if Sat else [[int(i == j) for j in range(d)] for i in range(d)]
    m = len(B)
    info["moduli"] = m
    U_ = sp.symbols(f"u0:{max(m, 1)}")
    Z = sp.Symbol("z")

    def coords_in_B(v):
        if not any(v):
            return [0] * m
        Mrows = [[B[k][j] for k in range(m)] for j in range(d)]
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
    return info, polys, (U_[:m], Z)


def groebner_is_one(polys, U_, Z):
    import sympy as sp
    vs = sorted({v for p in polys for v in p.free_symbols}, key=lambda s: int(str(s)[1:]))
    if not vs:
        return any(p != 0 for p in polys), 0
    G = sp.groebner(list(polys) + [Z * sp.Mul(*vs) - 1], Z, *vs, order="grevlex", domain="QQ")
    return list(G.exprs) == [1], len(G.exprs)


def qbar(n, tl, mode):
    P, d = load_pattern(n) if n != "ctl" else (CTL_P, {})
    t0 = time.time()
    info, polys, var = qbar_system(P)
    out = dict(step="qbar", pattern=n, mode=mode, **info)
    if polys is None:
        out.update(status="infeasible", reason="sign system of the binomial cells has no solution over F_2 (decides Q, not C)")
        return out
    out["equations"] = len(polys)
    U_, Z = var
    if mode == "grow":
        # greedy growing subsets: start from each of the smallest equations, add the equation sharing most variables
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
                one, ng = groebner_is_one([polys[i] for i in S], U_, Z)
                tried += 1
                if one:
                    out.update(status="infeasible_over_C", reason=f"Groebner basis {{1}} for a subset of {len(S)} equations in {len(vs)} moduli",
                               subset=S, seconds=round(time.time() - t0, 1), groebner_runs=tried)
                    return out
        out.update(status="undecided", reason=f"no subset (up to 14 moduli) with basis {{1}} found", groebner_runs=tried,
                   seconds=round(time.time() - t0, 1))
        return out
    one, ng = groebner_is_one(polys, U_, Z)
    out.update(status="infeasible_over_C" if one else "feasible_over_C_or_positive_dimensional", basis_size=ng, seconds=round(time.time() - t0, 1))
    return out



def certificate(n):
    """integer certificates (target cells: each term; zero cells: each ratio x^tau_i / x^tau_0): x^tau = prod_r
    (x^row_r)^lam_r = (-1)^(lam . rhs), so the cell equation reduces to an integer identity sum(+-1) = target; D = sum - target
    != 0 proves that no scheme over any field of characteristic 0 (or p not dividing D) has the pattern.  Each lam is checked
    by exact integer arithmetic here, independently of the solver."""
    P, d = load_pattern(n) if n != "ctl" else (CTL_P, {})
    P, nt = renumber(P)
    sk = [[0] * 27 for _ in range(nt)]
    for t, c in P:
        sk[t][c] = 1
    cells = F138.cells(sk)
    coords = [(t, c) for t, r in enumerate(sk) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    nn = len(coords)
    rows, rhs, multi = [], [], []
    for cl, ts in cells.items():
        tg = cl in F138.TGT
        terms = [(pos[(t, cl[0])], pos[(t, 9 + cl[1])], pos[(t, 18 + cl[2])]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * nn
            for a_ in terms[0]:
                r[a_] += 1
            if len(ts) == 2:
                for a_ in terms[1]:
                    r[a_] -= 1
            rows.append(r); rhs.append(0 if tg else 1)
        else:
            multi.append((cl, tg, terms))
    MT = [[rows[r][i] for r in range(len(rows))] for i in range(nn)]

    def expr_sign(vec):
        """(-1)^(lam . rhs) if vec = sum lam_r row_r has an integer solution (checked exactly), else None."""
        lam = PV.int_solve(MT, len(rows), vec)
        if lam is None:
            return None, None
        lam = [int(x) for x in lam]
        assert all(sum(lam[r] * rows[r][i] for r in range(len(rows))) == vec[i] for i in range(nn))
        return (-1) ** (sum(l * h for l, h in zip(lam, rhs)) % 2), {str(r): l for r, l in enumerate(lam) if l}

    def ind(tm, sub=None):
        e = [0] * nn
        for a_ in tm:
            e[a_] += 1
        if sub is not None:
            for a_ in sub:
                e[a_] -= 1
        return e
    certs = []
    for cl, tg, terms in multi:
        # constant terms: x^tau = (-1)^(lam.rhs) on every solution of the binomial cells (over any field)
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
        # the cell reads  rest + sum_k coef_k x^rep_k = 0 ; contradiction if no live class and rest != 0, or one live class and rest == 0
        if (not live and rest != 0) or (len(live) == 1 and rest == 0):
            D = rest if not live else live[0]["coef"]
            certs.append(dict(cell=list(cl), target=tg, terms=len(terms), constant_sum=const, live_classes=len(live), D=D,
                              reduced=("constant %d = 0" % rest) if not live else ("%d * monomial = 0" % D), steps=lam_rec))
    out = dict(step="certificate", pattern=n, multi_cells=len(multi), certificate_cells=len(certs),
               D_values=sorted({c["D"] for c in certs}), status="infeasible_char0" if certs else "no_certificate")
    if n != "ctl":
        json.dump(dict(pattern=n, positions_renumbered=[list(p) for p in P], binomial_rows=len(rows), certificates=certs),
                  open(os.path.join(CAND, f"{n}_certificate.json"), "w"))
    return out


CTL_P = None


def control():
    global CTL_P
    s = C.load_start("smirnov139")
    P = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    res = {}
    for p in (2, 3, 5):
        res[f"F{p}_smirnov"] = fp_decide(P, p, 120)["status"]
    Pm = P[1:]
    for p in (2, 3, 5):
        res[f"F{p}_minus1"] = fp_decide(Pm, p, 120)["status"]
    CTL_P = P
    q = qbar("ctl", 300, "full")
    res["qbar_smirnov"] = q["status"]; res["qbar_smirnov_info"] = {k: q.get(k) for k in ("moduli", "binomial_lattice_index", "equations")}
    res["cert_smirnov"] = certificate("ctl")["status"]
    CTL_P = Pm
    res["cert_minus1"] = certificate("ctl")["status"]
    res["qbar_minus1"] = qbar("ctl", 300, "full")["status"]
    rec(dict(step="control", **res))


def main():
    cmd = sys.argv[1]
    if cmd == "regen":
        regen()
    elif cmd == "fp":
        n, p, tl = int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
        P, d = load_pattern(n)
        r = fp_decide(P, p, tl)
        sol = r.pop("solution", None)
        if sol is not None:
            json.dump(sol, open(os.path.join(CAND, f"{n}_F{p}_solution.json"), "w"))
        rec(dict(step="fp", pattern=n, p=p, **r))
    elif cmd == "qbar":
        rec(qbar(int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif cmd == "info":
        P, d = load_pattern(int(sys.argv[2]))
        info, polys, var = qbar_system(P)
        info["equations"] = None if polys is None else len(polys)
        info["vars_per_eq"] = None if polys is None else sorted(len(p.free_symbols) for p in polys)
        rec(dict(step="info", pattern=int(sys.argv[2]), **info))
    elif cmd == "cert":
        rec(certificate(int(sys.argv[2])))
    elif cmd == "control":
        control()


if __name__ == "__main__":
    main()
