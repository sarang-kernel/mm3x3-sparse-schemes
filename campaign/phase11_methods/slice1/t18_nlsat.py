"""T18 -- SMT over nonlinear real arithmetic (z3 nlsat) on candidate patterns (strict track, Phase 11 slice 1).

For a pattern, the reduction of the Phase 10 pattern solver is reproduced verbatim (binomial cells: signs over F_2
and the torus x = signs * eps * t^K; remaining cells: equations in the saturated moduli u, one polynomial system per
inequivalent sign pattern).  Instead of Groebner bases, each system is decided over the reals with z3's nlsat
procedure (tactic qfnra-nlsat) with u > 0.  'unsat' for every sign pattern means no real scheme on the pattern (all
coordinates nonzero); 'sat' for some sign pattern means a real scheme exists, and the pattern is then handed to the
exact rational pattern solver.  Candidates: admissible sub-patterns at support <= 137 (integer program of
screen_states.subpatterns) of the sparsest non-binomial collection schemes and of the 139 classes, plus patterns that
other slice-1 methods left undecided.

Usage: python t18_nlsat.py control OUTTAG
       python t18_nlsat.py scored WALL_SECONDS OUTTAG
"""
import glob
import itertools
import json
import os
import sys
import time

import numpy as np
import sympy as sp
import z3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, Log, cpu_seconds, from_int, hks, rank, save_scheme, starts, support, tools10  # noqa: E402
from patip import exact_solve, pattern_of, renumber  # noqa: E402

tools10()
import pattern_solver as PS  # noqa: E402
from pv_tools import F138, gf2_solve, int_solve  # noqa: E402,F401
import screen_states as SS  # noqa: E402


def reduce_pattern(positions, max_sign_patterns=256):
    """verbatim reduction of pattern_solver.solve_pattern up to the polynomial systems (no extra conditions)."""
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
    sample = int(os.environ.get("T18_SAMPLE", "0"))
    if 2 ** len(idx) > max_sign_patterns and not sample:
        return dict(status="too_many_sign_patterns", count=2 ** len(idx), multi=len(multi), moduli=m)
    expo = [[coords_in_B(v) for v in vecs] for (_, _, vecs) in eqs]
    systems = []
    if 2 ** len(idx) > max_sign_patterns:
        # continuation mode: a seeded random sample of the sign classes (a 'sat' is conclusive, 'unsat' is not)
        import random as _r
        rg = _r.Random(18)
        combos = [tuple(rg.randint(0, 1) for _ in idx) for _ in range(sample)]
    else:
        combos = list(itertools.product((0, 1), repeat=len(idx)))
    for combo in combos:
        eps = [0] * n
        for bit, j in zip(combo, idx):
            if bit:
                eps = [(a + b) % 2 for a, b in zip(eps, kb[j])]
        sysl = []
        for (tg, terms, vecs), ex in zip(eqs, expo):
            sig = []
            for tm in terms:
                s_ = sum((sgn[a] + eps[a]) for a in tm) % 2
                sig.append(-1 if s_ else 1)
            if not tg:
                sig = [sv * sig[0] for sv in sig]
            sysl.append((sig, ex, 1 if tg else 0))   # sum_i sig_i * u^ex_i = rhs
        systems.append(sysl)
    return dict(status="systems", systems=systems, moduli=m, multi=len(multi), sampled=2 ** len(idx) > max_sign_patterns,
                sign_classes=2 ** len(idx))


def z3_decide(sysl, m, timeout_ms):
    u = [z3.Real(f"u{k}") for k in range(m)]
    s = z3.Then("simplify", "qfnra-nlsat").solver()
    s.set("timeout", int(timeout_ms))
    for k in range(m):
        s.add(u[k] > 0)
    for sig, ex, rhs in sysl:
        # multiply by the monomial that clears negative exponents (u > 0, so this is an equivalence)
        mins = [min(0, min(e[k] for e in ex)) for k in range(m)]
        terms = []
        for sv, e in zip(sig, ex):
            mon = z3.RealVal(sv)
            for k in range(m):
                p = e[k] - mins[k]
                if p:
                    mon = mon * (u[k] ** p if p > 1 else u[k])
            terms.append(mon)
        rhs_t = z3.RealVal(rhs)
        for k in range(m):
            p = -mins[k]
            if p:
                rhs_t = rhs_t * (u[k] ** p if p > 1 else u[k])
        s.add(z3.Sum(terms) == rhs_t)
    r = s.check()
    return str(r)


def decide(positions, per_pattern_s, log, label, control=False):
    t0 = time.time()
    red = reduce_pattern(positions, max_sign_patterns=int(os.environ.get("T18_MAXSIGN", "256")))
    rec = dict(label=label, support=len(positions), reduction=red["status"])
    if red["status"] != "systems":
        rec["verdict"] = {"infeasible": "infeasible", "binomial": "binomial"}.get(red["status"], "undecided")
        log(event="pattern", **rec)
        return rec
    m = red["moduli"]
    res = []
    for sysl in red["systems"]:
        left = per_pattern_s - (time.time() - t0)
        if left <= 0:
            res.append("unknown"); break
        res.append(z3_decide(sysl, m, left * 1000))
        if res[-1] == "sat":
            break
    rec.update(moduli=m, multi=red["multi"], sign_systems=len(red["systems"]), z3=res, seconds=round(time.time() - t0, 1))
    if "sat" in res:
        rec["verdict"] = "real_feasible"
        st, sch, info = exact_solve(positions, timeout=60)
        rec["rational"] = st
        for x in sch:
            if support(x) <= 139 or rank(x) <= 22:
                p, vr = save_scheme("T18", x, label, control=control)
                rec.setdefault("saved", []).append([p, vr.get("valid")])
    elif all(r == "unsat" for r in res) and len(res) == len(red["systems"]) and red.get("sampled"):
        rec["verdict"] = "unsat_on_sample"
        rec["sign_classes"] = red.get("sign_classes")
    elif all(r == "unsat" for r in res) and len(res) == len(red["systems"]):
        rec["verdict"] = "real_infeasible"
    else:
        rec["verdict"] = "unknown"
    log(event="pattern", **rec)
    return rec


def nonbinomial(H, order, count):
    out = []
    for i in order:
        s = H[i]
        M = (s != 0).astype(np.int32)
        cnt = np.einsum("ti,tj,tk->ijk", M[:, :9], M[:, 9:18], M[:, 18:])
        tg = np.zeros((9, 9, 9), bool)
        for c in F138.TGT:
            tg[c] = True
        if not ((cnt[tg] == 1).all() and np.isin(cnt[~tg], [0, 2]).all()):
            out.append(int(i))
            if len(out) >= count:
                break
    return out


def main():
    mode = sys.argv[1]
    H = hks()
    sup = (H != 0).reshape(len(H), -1).sum(1)
    order = np.argsort(sup, kind="stable")
    nb = nonbinomial(H, order, 60)
    if mode == "control":
        tag = sys.argv[2]
        log = Log(f"T18_{tag}")
        pos_ok = []
        for i in nb[:5]:
            r = decide(pattern_of(from_int(H[i])), 120, log, f"ctl_feasible_hks{i}", control=True)
            pos_ok.append(r["verdict"] == "real_feasible")
        # negative control: single deletions from non-binomial schemes until Groebner proves the pattern empty
        neg = None
        for i in nb[5:25]:
            P = pattern_of(from_int(H[i]))
            for p in P:
                Q = [q for q in P if q != p]
                st, sch, info = exact_solve(Q, timeout=40)
                if st == "infeasible" and "over C" in str(info.get("reason", "")):
                    r = decide(Q, 120, log, f"ctl_infeasible_hks{i}_minus_{p[0]}_{p[1]}", control=True)
                    neg = r["verdict"] == "real_infeasible"
                    break
            if neg is not None:
                break
        passed = all(pos_ok) and bool(neg)
        log(event="control_end", passed=passed, feasible_ok=pos_ok, infeasible_ok=neg, cpu=round(cpu_seconds(), 1))
        print(json.dumps(dict(passed=passed, feasible_ok=pos_ok, infeasible_ok=neg)))
        return
    wall, tag = float(sys.argv[2]), sys.argv[3]
    log = Log(f"T18_{tag}")
    t0 = time.time()
    cands = []
    for f in glob.glob(os.path.join(OUT, "T1[2-5]_*.jsonl")):
        for line in open(f):
            d = json.loads(line)
            if d.get("event") == "undecided_pattern" and len(d["positions"]) <= 137:
                cands.append((f"undecided_from_{os.path.basename(f)}", [tuple(p) for p in d["positions"]]))
    log(event="undecided_candidates", n=len(cands))
    stats = {}
    srcs = [(f"hks{i}", from_int(H[i])) for i in nb[:40]] + [(n, s) for n, s in starts().items() if n.endswith("139")]
    for name, s in srcs:
        if time.time() - t0 > wall:
            break
        sols, why = SS.subpatterns(s, 137, 5, tlimit=30)
        coords = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
        for keep in sols:
            cands.append((f"sub_{name}", [coords[i] for i in keep]))
        log(event="subpatterns", source=name, found=len(sols), stop=why)
        while cands and time.time() - t0 < wall:
            lab, P = cands.pop(0)
            r = decide(P, 60, log, lab)
            stats[r["verdict"]] = stats.get(r["verdict"], 0) + 1
    log(event="end", cpu=round(cpu_seconds(), 1), stats=stats, left=len(cands))
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
