"""t15c.py -- configuration of T15 (Z3-cyclic-invariant global pattern search + exact solver), track 3b.

T15.c1: the integer-program master of the parent is replaced by a SAT master (CaDiCaL 1.9.5) over the same pattern
space: n = 3m + f products, orbit ties of slice1/t15_cyclic_patterns.ties() (unchanged) realised by variable
identification, the necessary cell conditions (every target cell has a term, no zero cell has exactly one term,
a used product has three nonempty slots, unused products allowed), support <= BUDGET (a Z3-invariant pattern has
support divisible by 3, so the totalizer bounds the representative positions by BUDGET // 3), lex order on the
orbit representatives and on the fixed products.  Each model is screened by the F_2 sign system and decided by the
exact pattern solver (patip.exact_solve, unchanged; binomial patterns in process); then a blocking clause.
For n > 23 (schoolbook control) only the all-binomial F_2 sign solution is tried, as in the parent.
Optional streamliner FACTOR_CAP: at most this many nonzeros per factor (the parent's patterns were degenerate).

Usage: python t15c.py MID control WALL                         (schoolbook structure m = 8, f = 3, rank 27 = all
                                                                 27 products used, support <= 81)
       python t15c.py MID scored WALL BUDGET TYPES [FACTOR_CAP|0] [nlsat]  (TYPES like 7x2,6x5,5x8)
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3  # noqa: E402
import common  # noqa: E402
from common import TGT  # noqa: E402
import t15_cyclic_patterns as T15  # noqa: E402
from patip import exact_solve, sign_core, binomial_solution  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.formula import IDPool  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def build(m, f, budget, factor_cap=None, all_used=False):
    n = 3 * m + f
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x
    for grp in T15.ties(m, f):
        r0 = find(grp[0])
        for g in grp[1:]:
            rg = find(g)
            if rg != r0:
                parent[rg] = r0
    pool = IDPool()
    rep = {}
    var = {}
    for t in range(n):
        for c in range(27):
            r = find((t, c))
            if r not in rep:
                rep[r] = pool.id(("p", r))
            var[(t, c)] = rep[r]
    cl = []
    e = [pool.id(("e", t)) for t in range(n)]
    for t in range(n):
        if all_used:
            cl.append([e[t]])
        for c in range(27):
            cl.append([-var[(t, c)], e[t]])
        for b in range(3):
            cl.append([-e[t]] + [var[(t, 9 * b + a)] for a in range(9)])
        if factor_cap:
            for b in range(3):
                cl += CardEnc.atmost(lits=[var[(t, 9 * b + a)] for a in range(9)], bound=factor_cap, vpool=pool,
                                     encoding=EncType.seqcounter).clauses
    y = {}
    for t in range(n):
        for (i, j, k) in CELLS:
            v = pool.id(("y", t, i, j, k))
            a, b, c = var[(t, i)], var[(t, 9 + j)], var[(t, 18 + k)]
            cl += [[-v, a], [-v, b], [-v, c], [v, -a, -b, -c]]
            y[(t, i, j, k)] = v
    for cell in CELLS:
        ys = [y[(t,) + cell] for t in range(n)]
        if cell in TGT:
            cl.append(ys)
        else:
            for t in range(n):
                cl.append([-ys[t]] + [ys[u] for u in range(n) if u != t])
    reps = sorted(set(rep.values()))
    cl += CardEnc.atmost(lits=reps, bound=budget // 3, vpool=pool, encoding=EncType.kmtotalizer).clauses
    # lex order: orbit representatives 3o, and the fixed products, on their u-part (which determines the product)

    def lex(X, Y, tag):
        eq = pool.id(("lex", tag, 0))
        cl.append([eq])
        for c in range(len(X)):
            nxt = pool.id(("lex", tag, c + 1))
            cl.append([-eq, X[c], -Y[c]])
            cl.append([-eq, -X[c], -Y[c], nxt])
            cl.append([-eq, X[c], Y[c], nxt])
            eq = nxt
    for o in range(m - 1):
        lex([var[(3 * o, c)] for c in range(27)], [var[(3 * o + 3, c)] for c in range(27)], ("o", o))
    for j in range(f - 1):
        t = 3 * m + j
        lex([var[(t, c)] for c in range(9)], [var[(t + 1, c)] for c in range(9)], ("f", j))
    return pool, cl, var, n


def search(m, f, budget, wall, log, label, mid, control=False, factor_cap=None, solver_timeout=40, all_used=False,
           nlsat=False):
    t0 = time.time()
    pool, cl, var, n = build(m, f, budget, factor_cap, all_used)
    sv = Solver(name="cadical195", bootstrap_with=cl)
    log(event="built", label=label, m=m, f=f, vars=pool.top, clauses=len(cl), t=round(time.time() - t0, 1))
    it, nsign, stc, found, status = 0, 0, {}, [], "time"
    save = c3.make_saver(mid)
    while time.time() - t0 < wall:
        sv.conf_budget(200000)
        r = sv.solve_limited()
        if r is None:
            continue
        if r is False:
            status = "unsat"
            break
        M = set(l for l in sv.get_model() if l > 0)
        pos = [(t, c) for t in range(n) for c in range(27) if var[(t, c)] in M]
        used = [t for t in range(n) if all(any((t, 9 * b + a) in set(pos) for a in range(9)) for b in range(3))]
        pos = [(t, c) for (t, c) in pos if t in used]
        it += 1
        blk = [-var[p] for p in pos] + [var[(t, c)] for t in range(n) for c in range(27) if (t, c) not in set(pos)]
        sv.add_clause(sorted(set(blk), key=abs))
        if sign_core(pos) is not None:
            nsign += 1
            log(event="pattern", label=label, it=it, support=len(pos), products=len(used), status="sign_inconsistent")
            continue
        if n > 23:
            isb, sb = binomial_solution(pos)
            st, sch = ("solved", [sb]) if (isb and sb is not None) else ("not_binomial_or_infeasible", [])
            info = {}
        elif nlsat:
            # T15.c2: subproblem decided over R by the single Boolean nlsat query of T18.c1 (t18c.decide_bool, which
            # passes real-feasible patterns on to the exact rational solver and saves any scheme it returns)
            import t18c
            rb = t18c.decide_bool(pos, 60, log, label + f"_it{it}", mid)
            st = {"real_infeasible": "infeasible_over_R", "infeasible": "infeasible", "binomial": "binomial"}.get(rb["verdict"], rb["verdict"])
            if rb["verdict"] == "real_feasible":
                st = "real_feasible_" + str(rb.get("rational"))
            if rb["verdict"] == "binomial":
                isb, sb = binomial_solution(pos)
                st, sch = ("solved", [sb]) if sb is not None else ("infeasible", [])
            else:
                sch = []
            info = {}
        else:
            st, sch, info = exact_solve(pos, timeout=solver_timeout)
        stc[st] = stc.get(st, 0) + 1
        log(event="pattern", label=label, it=it, support=len(pos), products=len(used), status=st,
            reason=str(info.get("reason", ""))[:100])
        for s in sch:
            rec = dict(event="solved", label=label, support=common.support(s), rank=common.rank(s))
            if control or common.support(s) <= 139 or common.rank(s) <= 22:
                p, vr = save(mid, s, label, control=control)
                rec.update(saved=p, verify=vr.get("valid"))
            found.append(rec)
            log(**rec)
        if st in ("undecided", "timeout", "error", "unknown") or st.startswith("real_feasible"):
            log(event="undecided_pattern", label=label, positions=[list(p) for p in pos])
        if control and found:
            status = "found"
            break
    sv.delete()
    return dict(label=label, m=m, f=f, patterns=it, sign_rejected=nsign, solver_status=stc, status=status,
                found=[(x["support"], x["rank"]) for x in found], seconds=round(time.time() - t0, 1))


def main():
    mid, mode, wall = sys.argv[1], sys.argv[2], float(sys.argv[3])
    log = common.Log(mid)
    if mode == "control":
        r = search(8, 3, 81, wall, log, "ctl_schoolbook_m8f3_rank27", mid, control=True, all_used=True)
        r["passed"] = bool(r["found"])
        log(event="control_end", cpu=round(c3.cpu(), 1), **r)
        print(json.dumps(r), flush=True)
        return
    budget, types = int(sys.argv[4]), [tuple(int(x) for x in s.split("x")) for s in sys.argv[5].split(",")]
    cap = int(sys.argv[6]) if len(sys.argv) > 6 and int(sys.argv[6]) > 0 else None
    use_nl = len(sys.argv) > 7 and sys.argv[7] == "nlsat"
    t0 = time.time()
    res = []
    for i, (m, f) in enumerate(types):
        share = (wall - (time.time() - t0)) / (len(types) - i)
        r = search(m, f, budget, share, log, f"m{m}f{f}" + (f"_cap{cap}" if cap else ""), mid, factor_cap=cap, nlsat=use_nl)
        res.append(r)
        log(event="type_end", **r)
        print(json.dumps(r), flush=True)
    log(event="end", cpu=round(c3.cpu(), 1), types=res)


if __name__ == "__main__":
    main()
