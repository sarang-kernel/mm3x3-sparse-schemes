"""t18c.py -- configuration of T18 (SMT over nonlinear real arithmetic, z3 nlsat, on candidate patterns), track 3b.

T18.c1: the sign class is no longer enumerated (parent: one nlsat call per inequivalent sign class, at most 256, or a
seeded sample of 128 when there are more).  The reduction of the parent (slice1/t18_nlsat.reduce_pattern, reproduced
verbatim up to the systems) gives, for every non-binomial cell, sum_i sig_i * u^(e_i) = rhs with sig_i = (-1)^(c_i +
<J_i, b>), b in F_2^k the sign-class bits.  Here b is a vector of k Boolean unknowns and sig_i = If(parity, -1, 1) in
ONE z3 query (simplify, elim-term-ite, qfnra-nlsat; u > 0): 'unsat' decides the pattern over the reals for all
2^k sign classes at once, 'sat' gives a real point and the pattern goes to the exact rational solver.
Control: (positive) the patterns of the 5 sparsest non-binomial collection schemes must be 'sat'; (agreement) on
single-deletion patterns of non-binomial collection schemes with <= 64 sign classes the single query must agree with
the parent's per-class enumeration; (Groebner) the first such pattern that both call real-infeasible is given to the
exact solver (Groebner with nonvanishing) for up to 240 s: 'infeasible over C' validates the unsat side.
Scored: the patterns left undecided by T15 (parent) and T15.c1, CAP seconds each.

Usage: python t18c.py MID WALL CAP [control|scored|both]
"""
import glob
import json
import os
import sys
import time

import numpy as np
import z3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
import t18_nlsat as N  # noqa: E402
from patip import exact_solve, pattern_of  # noqa: E402

PS, F138, gf2_solve, int_solve = N.PS, N.F138, N.gf2_solve, N.int_solve


def reduce_bool(positions):
    """verbatim copy of t18_nlsat.reduce_pattern up to the exponent vectors; returns the affine sign data instead of
    the enumerated systems."""
    sk = [[0] * 27 for _ in range(23)]
    for t, c in positions:
        sk[t][c] = 1
    keep_t = [t for t in range(23) if any(sk[t][0:9]) and any(sk[t][9:18]) and any(sk[t][18:27])]
    sk = [sk[t] for t in keep_t]
    cells = F138.cells(sk)
    if sum(1 for cl in F138.TGT if cl in cells) < 27:
        return dict(status="infeasible", reason="target cell without a term")
    if any(len(ts) == 1 and cl not in F138.TGT for cl, ts in cells.items()):
        return dict(status="infeasible", reason="zero cell with one term")
    coords = [(t, c) for t, r in enumerate(sk) for c in range(27) if r[c]]
    pos = {tc: i for i, tc in enumerate(coords)}
    n = len(coords)
    rows, rhs, multi = [], [], []
    for cl, ts in cells.items():
        tg = cl in F138.TGT
        terms = [(pos[(t, cl[0])], pos[(t, 9 + cl[1])], pos[(t, 18 + cl[2])]) for t in ts]
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            r = [0] * n
            for a in terms[0]:
                r[a] += 1
            if len(ts) == 2:
                for a in terms[1]:
                    r[a] -= 1
            rows.append(r); rhs.append(0 if tg else 1)
        else:
            multi.append((cl, tg, terms))
    sgn = gf2_solve(rows, n, rhs)
    if sgn is None:
        return dict(status="infeasible", reason="signs of the binomial cells")
    if not multi:
        return dict(status="binomial", multi=0)
    K, rk = F138.int_kernel(rows, n)
    d = n - rk
    chars, eqs = [], []
    for cl, tg, terms in multi:
        cvec = [[sum(K[a][j] for a in tm) for j in range(d)] for tm in terms]
        if tg:
            eqs.append((tg, terms, [cv for cv in cvec])); chars += cvec
        else:
            rel = [[cv[j] - cvec[0][j] for j in range(d)] for cv in cvec]
            eqs.append((tg, terms, rel)); chars += rel[1:]
    chars = [c for c in chars if any(c)]
    if chars:
        Kc, _ = F138.int_kernel(chars, d)
        Sat, _ = F138.int_kernel([[Kc[r][c] for r in range(d)] for c in range(len(Kc[0]))], d) if Kc and Kc[0] else (None, None)
        B = [[Sat[r][c] for r in range(d)] for c in range(len(Sat[0]))] if Sat else [[int(i == j) for j in range(d)] for i in range(d)]
    else:
        B = []
    m = len(B)

    def coords_in_B(v):
        if not any(v):
            return [0] * m
        Mrows = [[B[k][j] for k in range(m)] for j in range(d)]
        sol = int_solve(Mrows, m, v)
        assert sol is not None
        return sol
    kb = PS.f2_kernel(rows, n)
    G = []
    for _, tg, terms in multi:
        for ti, tm in enumerate(terms):
            if tg:
                G.append([sum(kb[j][a] for a in tm) % 2 for j in range(len(kb))])
            elif ti > 0:
                G.append([(sum(kb[j][a] for a in tm) + sum(kb[j][a] for a in terms[0])) % 2 for j in range(len(kb))])
    idx = PS.f2_rank_cols(G, list(range(len(kb))))
    expo = [[coords_in_B(v) for v in vecs] for (_, _, vecs) in eqs]
    # affine sign data: the parent's sign of a term is (sum_{a in tm} sgn[a] + eps[a]) mod 2 with eps = sum_j b_j kb[idx_j]
    sysd = []
    for (tg, terms, vecs), ex in zip(eqs, expo):
        tl = []
        for tm in terms:
            c0 = sum(sgn[a] for a in tm) % 2
            J = [q for q, j in enumerate(idx) if sum(kb[j][a] for a in tm) % 2]
            tl.append((c0, J))
        sysd.append((tg, tl, ex))
    return dict(status="systems", sysd=sysd, moduli=m, multi=len(multi), k=len(idx), sign_classes=2 ** len(idx))


def z3_bool(red, timeout_ms):
    m, k = red["moduli"], red["k"]
    u = [z3.Real(f"u{q}") for q in range(m)]
    b = [z3.Bool(f"b{q}") for q in range(k)]
    s = z3.Then("simplify", "elim-term-ite", "qfnra-nlsat").solver()
    s.set("timeout", int(timeout_ms))
    for q in range(m):
        s.add(u[q] > 0)

    def par(c0, J):
        e = z3.BoolVal(bool(c0))
        for q in J:
            e = z3.Xor(e, b[q])
        return e
    for entry in red["sysd"]:
        tg, tl, ex = entry[:3]
        rhs_val = entry[3] if len(entry) > 3 else (1 if tg else 0)
        mins = [min(0, min(e[q] for e in ex)) for q in range(m)]
        if tg:
            pars = [par(c0, J) for c0, J in tl]
        else:
            c00, J0 = tl[0]
            pars = [z3.BoolVal(False)] + [par((c0 + c00) % 2, sorted(set(J) ^ set(J0))) for c0, J in tl[1:]]
        terms = []
        for pe, e in zip(pars, ex):
            mon = z3.RealVal(1)
            for q in range(m):
                pw = e[q] - mins[q]
                if pw:
                    mon = mon * (u[q] ** pw if pw > 1 else u[q])
            terms.append(z3.If(pe, -mon, mon))
        rhs_t = z3.RealVal(rhs_val)
        for q in range(m):
            pw = -mins[q]
            if pw:
                rhs_t = rhs_t * (u[q] ** pw if pw > 1 else u[q])
        s.add(z3.Sum(terms) == rhs_t)
    return str(s.check())


def decide_bool(positions, cap, log, label, mid, control=False):
    t0 = time.time()
    red = reduce_bool(positions)
    rec = dict(label=label, support=len(positions), reduction=red["status"])
    if red["status"] != "systems":
        rec["verdict"] = {"infeasible": "infeasible", "binomial": "binomial"}.get(red["status"], "undecided")
        log(event="pattern", **rec)
        return rec
    r = z3_bool(red, cap * 1000)
    rec.update(moduli=red["moduli"], multi=red["multi"], sign_classes=red["sign_classes"], z3=r,
               seconds=round(time.time() - t0, 1))
    rec["verdict"] = {"sat": "real_feasible", "unsat": "real_infeasible"}.get(r, "unknown")
    if r == "sat":
        st, sch, info = exact_solve(positions, timeout=60)
        rec["rational"] = st
        for x in sch:
            if common.support(x) <= 139 or common.rank(x) <= 22:
                p, vr = c3.make_saver(mid)(mid, x, label, control=control)
                rec.setdefault("saved", []).append([p, vr.get("valid")])
    log(event="pattern", **rec)
    return rec


def main():
    mid, wall, cap = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    mode = sys.argv[4] if len(sys.argv) > 4 else "both"
    log = common.Log(mid)
    t0 = time.time()
    if mode != "scored":
        control(mid, log)
    if mode != "control":
        scored(mid, log, wall, cap, t0)


def control(mid, log):
    H = common.hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = np.argsort(sup, kind="stable")
    nb = N.nonbinomial(H, order, 60)
    pos_ok = []
    for i in nb[:5]:
        r = decide_bool(pattern_of(common.from_int(H[i])), 60, log, f"ctl_feasible_hks{i}", mid, control=True)
        pos_ok.append(r["verdict"] == "real_feasible")
    agree, total, neg_pat = 0, 0, None
    tc = time.time()
    for i in nb[:40]:
        if total >= 12 or time.time() - tc > 200:
            break
        P = pattern_of(common.from_int(H[i]))
        for p in P:
            if total >= 12 or time.time() - tc > 200:
                break
            Q = [q for q in P if q != p]
            red = N.reduce_pattern(Q, max_sign_patterns=64)
            if red["status"] != "systems":
                continue
            per = [N.z3_decide(sy, red["moduli"], 20000) for sy in red["systems"]]
            enum = "real_feasible" if "sat" in per else ("real_infeasible" if all(x == "unsat" for x in per) else "unknown")
            rb = decide_bool(Q, 30, log, f"ctl_agree_hks{i}_minus_{p[0]}_{p[1]}", mid, control=True)
            total += 1
            agree += rb["verdict"] == enum
            log(event="control_agree", scheme=f"hks{i}", deleted=p, enumeration=enum, single_query=rb["verdict"],
                sign_classes=len(red["systems"]))
            if neg_pat is None and enum == "real_infeasible" and rb["verdict"] == "real_infeasible":
                neg_pat = (f"hks{i}_minus_{p[0]}_{p[1]}", Q)
    groebner = None
    if neg_pat is not None:
        st, sch, info = exact_solve(neg_pat[1], timeout=240)
        groebner = dict(pattern=neg_pat[0], status=st, reason=str(info.get("reason", ""))[:120], seconds=info.get("seconds"))
    passed = bool(all(pos_ok) and total > 0 and agree == total and groebner and groebner["status"] == "infeasible")
    log(event="control_end", passed=passed, feasible_ok=pos_ok, agree=agree, total=total, groebner=groebner,
        cpu=round(c3.cpu(), 1))
    print(json.dumps(dict(passed=passed, feasible_ok=pos_ok, agree=agree, total=total, groebner=groebner)), flush=True)


def scored(mid, log, wall, cap, t0):
    cands = []
    srcs = [os.path.join(c3.SLICE1, "out", "T15_scored.jsonl")] + glob.glob(os.path.join(c3.OUT3, "T15.c*.jsonl"))
    for f in srcs:
        if not os.path.exists(f):
            continue
        for line in open(f):
            d = json.loads(line)
            if d.get("event") == "undecided_pattern" and len(d["positions"]) <= 137:
                cands.append((f"undecided_from_{os.path.basename(f)}", [tuple(p) for p in d["positions"]]))
    log(event="candidates", n=len(cands))
    stats = {}
    for n_, (lab, P) in enumerate(cands):
        left = wall - (time.time() - t0)
        if left <= 5:
            break
        r = decide_bool(P, min(cap, left / (len(cands) - n_) * 1.5), log, f"{lab}_{n_}", mid)
        stats[r["verdict"]] = stats.get(r["verdict"], 0) + 1
        print(json.dumps(dict(n=n_, verdict=r["verdict"], sign_classes=r.get("sign_classes"), seconds=r.get("seconds"))), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), stats=stats, candidates=len(cands))


if __name__ == "__main__":
    main()
