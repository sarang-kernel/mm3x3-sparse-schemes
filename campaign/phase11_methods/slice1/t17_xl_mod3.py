"""T17 -- XL / Macaulay-matrix linearisation mod 3 of pattern-rebuild systems, with FXL branching (strict track,
Phase 11 slice 1).

Instance (S, F, D): scheme S (a 139 class), freed products F (6 of them; the other 17 keep their values mod 3), a
deletion set D of freed positions (|D| = support - 137 = 2).  Unknowns: the remaining freed coefficients, each +-1
mod 3, so x^2 = 1 and every polynomial is multilinear (monomial = set of variables, stored as a bitmask).
Equations: for every cell, fixed contribution + sum of the freed terms that survive D = target (mod 3).
XL: every equation is multiplied by all monomials of degree <= E (reduced with x^2 = 1); the Macaulay matrix is
row-reduced mod 3 with a graded monomial order (sparse incremental echelon form).  A nonzero constant row proves that
no assignment exists; rows 'x_a = c' are unit facts that are substituted before the next round.  When no fact is
left, FXL branches on the most frequent variable (x = 1 / x = -1) and recurses.  The search is complete: it returns
a solution (checked by direct evaluation) or a proof that none exists for the instance.

Usage: python t17_xl_mod3.py control SEED OUTTAG
       python t17_xl_mod3.py scored SEED WALL_SECONDS OUTTAG
"""
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TGT, Log, cpu_seconds, starts  # noqa: E402

CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]


def m3(x):
    return int(F(x)) % 3


def system(S, freed, dele, flip_cell=None):
    """returns (vars list of (t, c), list of polynomials {mask: coeff mod 3}) or (vars, None) if a constant cell fails."""
    fixed = [t for t in range(len(S)) if t not in freed]
    D = set(dele)
    var = [(t, c) for t in freed for c in range(27) if S[t][c] and (t, c) not in D]
    vix = {p: n for n, p in enumerate(var)}
    eqs = []
    for cell in CELLS:
        i, j, k = cell
        rhs = (1 if cell in TGT else 0) - sum(m3(S[t][i]) * m3(S[t][9 + j]) * m3(S[t][18 + k]) for t in fixed)
        if flip_cell is not None and cell == flip_cell:
            rhs += 1
        poly = {}
        for t in freed:
            a, b, c = (t, i), (t, 9 + j), (t, 18 + k)
            if a in vix and b in vix and c in vix:
                mk = (1 << vix[a]) | (1 << vix[b]) | (1 << vix[c])
                poly[mk] = (poly.get(mk, 0) + 1) % 3
        poly[0] = (poly.get(0, 0) - rhs) % 3
        poly = {m: v for m, v in poly.items() if v}
        if not poly:
            continue
        if list(poly) == [0]:
            return var, None
        eqs.append(poly)
    return var, eqs


def key(m):
    return (bin(m).count("1"), m)


def mul(poly, mono):
    out = {}
    for m, v in poly.items():
        mm = m ^ mono
        out[mm] = (out.get(mm, 0) + v) % 3
    return {m: v for m, v in out.items() if v}


def substitute(eqs, facts):
    """facts: dict var index -> value (+1 or -1 as 1 / 2 mod 3)."""
    fm = 0
    for a in facts:
        fm |= 1 << a
    out = []
    for poly in eqs:
        np_ = {}
        for m, v in poly.items():
            c = v
            hit = m & fm
            if hit:
                for a in facts:
                    if hit >> a & 1:
                        c = (c * facts[a]) % 3
                m = m & ~fm
            np_[m] = (np_.get(m, 0) + c) % 3
        np_ = {m: v for m, v in np_.items() if v}
        if np_:
            if list(np_) == [0]:
                return None
            out.append(np_)
    return out


def xl_round(eqs, nvar, E, row_cap=60000):
    """one XL elimination; returns ('infeasible', None) | ('facts', dict) | ('stuck', None)."""
    vars_present = 0
    for p in eqs:
        for m in p:
            vars_present |= m
    vlist = [a for a in range(nvar) if vars_present >> a & 1]
    monos = [0]
    for d in range(1, E + 1):
        for comb in itertools.combinations(vlist, d):
            mm = 0
            for a in comb:
                mm |= 1 << a
            monos.append(mm)
            if len(monos) * len(eqs) > row_cap:
                break
        if len(monos) * len(eqs) > row_cap:
            break
    piv = {}
    for p in eqs:
        for mono in monos:
            r = mul(p, mono) if mono else dict(p)
            while r:
                lead = max(r, key=key)
                if lead in piv:
                    c = r[lead]
                    pr = piv[lead]
                    for m, v in pr.items():
                        r[m] = (r.get(m, 0) - c * v) % 3
                        if r[m] == 0:
                            del r[m]
                else:
                    inv = 1 if r[lead] == 1 else 2
                    piv[lead] = {m: (v * inv) % 3 for m, v in r.items()}
                    break
            if 0 in piv:
                return "infeasible", None
    facts = {}
    for lead, r in piv.items():
        if bin(lead).count("1") == 1 and all(m in (0, lead) for m in r):
            a = lead.bit_length() - 1
            c = r.get(0, 0)
            val = (-c) % 3
            if val == 0:
                return "infeasible", None
            facts[a] = val
    return ("facts", facts) if facts else ("stuck", None)


def evaluate(eqs, assign):
    for p in eqs:
        s = 0
        for m, v in p.items():
            c = v
            a = 0
            while m:
                if m & 1:
                    c = (c * assign[a]) % 3
                m >>= 1; a += 1
            s = (s + c) % 3
        if s:
            return False
    return True


def fxl(eqs, nvar, E, deadline, stats, assign=None):
    assign = dict(assign or {})
    orig = eqs
    while True:
        if time.time() > deadline:
            return "timeout", None
        if not eqs:
            full = {a: assign.get(a, 1) for a in range(nvar)}
            return "sat", full
        st, facts = xl_round(eqs, nvar, E)
        stats["rounds"] += 1
        if st == "infeasible":
            return "unsat", None
        if st == "facts":
            assign.update(facts)
            eqs = substitute(eqs, facts)
            if eqs is None:
                return "unsat", None
            continue
        break
    cnt = {}
    for p in eqs:
        for m in p:
            a = 0
            while m:
                if m & 1:
                    cnt[a] = cnt.get(a, 0) + 1
                m >>= 1; a += 1
    v = max(cnt, key=cnt.get)
    stats["branches"] += 1
    for val in (1, 2):
        sub = substitute(eqs, {v: val})
        if sub is None:
            continue
        a2 = dict(assign); a2[v] = val
        r, sol = fxl(sub, nvar, E, deadline, stats, a2)
        if r in ("sat", "timeout"):
            return r, sol
    return "unsat", None


def solve_instance(S, freed, dele, E, seconds, flip_cell=None):
    var, eqs = system(S, freed, dele, flip_cell)
    if eqs is None:
        return dict(verdict="unsat", reason="constant cell", nvar=len(var)), var, None
    stats = dict(rounds=0, branches=0)
    t0 = time.time()
    r, sol = fxl(eqs, len(var), E, time.time() + seconds, stats)
    if r == "sat":
        ok = evaluate(eqs, sol)
        return dict(verdict="sat", checked=ok, nvar=len(var), neq=len(eqs), seconds=round(time.time() - t0, 2), **stats), var, sol
    return dict(verdict=r, nvar=len(var), neq=len(eqs), seconds=round(time.time() - t0, 2), **stats), var, None


def brute(S, freed, dele, flip_cell=None):
    var, eqs = system(S, freed, dele, flip_cell)
    if eqs is None:
        return "unsat"
    n = len(var)
    assert n <= 22
    X = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int64)   # 1 -> value -1 (=2 mod 3)
    vals = np.where(X == 1, 2, 1)
    ok = np.ones(2 ** n, dtype=bool)
    for p in eqs:
        s = np.zeros(2 ** n, dtype=np.int64)
        for m, v in p.items():
            term = np.full(2 ** n, v, dtype=np.int64)
            a = 0
            mm = m
            while mm:
                if mm & 1:
                    term = (term * vals[:, a]) % 3
                mm >>= 1; a += 1
            s = (s + term) % 3
        ok &= (s == 0)
    return "sat" if ok.any() else "unsat"


def admissible(S, freed, dele):
    """necessary cell conditions on the whole pattern after deleting D."""
    D = set(dele)
    cnt = {}
    for t, r in enumerate(S):
        us = [i for i in range(9) if r[i] and (t, i) not in D]
        vs = [j for j in range(9) if r[9 + j] and (t, 9 + j) not in D]
        ws = [k for k in range(9) if r[18 + k] and (t, 18 + k) not in D]
        for i in us:
            for j in vs:
                for k in ws:
                    cnt[(i, j, k)] = cnt.get((i, j, k), 0) + 1
    if any(cnt.get(c, 0) == 0 for c in TGT):
        return False
    return not any(v == 1 and c not in TGT for c, v in cnt.items())


def main():
    mode, seed = sys.argv[1], int(sys.argv[2])
    rng = random.Random(seed)
    St = starts()
    names = ["smirnov139", "laneA139", "c235e139", "classD139"]
    if mode == "control":
        tag = sys.argv[3]
        log = Log(f"T17_{tag}")
        okA = True
        for nm in names:
            fr = sorted(rng.sample(range(23), 6))
            rec, var, sol = solve_instance(St[nm], fr, [], 1, 120)
            log(event="control_complete", start=nm, freed=fr, **rec)
            okA &= rec["verdict"] == "sat" and rec.get("checked", False)
        agree, total, mism = 0, 0, []
        for n_ in range(24):
            nm = names[n_ % 4]
            fr = sorted(rng.sample(range(23), 3))
            pos = [(t, c) for t in fr for c in range(27) if St[nm][t][c]]
            dele, flip = [], None
            if n_ % 3 == 1:      # an admissible deletion set (nontrivial instance)
                for _ in range(300):
                    dd = rng.sample(pos, 2)
                    if admissible(St[nm], fr, dd):
                        dele = dd
                        break
                else:
                    dele = rng.sample(pos, 2)
            elif n_ % 3 == 2:    # flipped right-hand side in a cell that the freed products touch
                touched = [c for c in CELLS if any(St[nm][t][c[0]] and St[nm][t][9 + c[1]] and St[nm][t][18 + c[2]] for t in fr)]
                flip = rng.choice(touched)
            rec, var, sol = solve_instance(St[nm], fr, dele, 1, 60, flip)
            b = brute(St[nm], fr, dele, flip)
            total += 1
            agree += (rec["verdict"] == b)
            if rec["verdict"] != b:
                mism.append(dict(start=nm, freed=fr, dele=dele, flip=flip, xl=rec["verdict"], brute=b))
            log(event="soundness", start=nm, freed=fr, dele=dele, flip=flip, xl=rec["verdict"], brute=b, nvar=rec.get("nvar"))
        passed = okA and agree == total
        log(event="control_end", passed=passed, complete_ok=okA, agree=agree, total=total, mismatches=mism, cpu=round(cpu_seconds(), 1))
        print(json.dumps(dict(passed=passed, complete_ok=okA, agree=agree, total=total)))
        return
    wall, tag = float(sys.argv[3]), sys.argv[4]
    log = Log(f"T17_{tag}")
    t0 = time.time()
    tested = dict(subsets=0, deletion_sets=0, admissible=0, sat=0, unsat=0, timeout=0)
    while time.time() - t0 < wall:
        nm = names[tested["subsets"] % 4]
        S = St[nm]
        fr = sorted(rng.sample(range(23), 6))
        tested["subsets"] += 1
        pos = [(t, c) for t in fr for c in range(27) if S[t][c]]
        for dele in itertools.combinations(pos, 2):
            if time.time() - t0 > wall:
                break
            tested["deletion_sets"] += 1
            if not admissible(S, fr, dele):
                continue
            tested["admissible"] += 1
            rec, var, sol = solve_instance(S, fr, list(dele), 1, 60)
            tested[rec["verdict"]] = tested.get(rec["verdict"], 0) + 1
            ev = dict(event="instance", start=nm, freed=fr, dele=[list(d) for d in dele], **rec)
            if rec["verdict"] == "sat":
                ev["mod3_solution"] = {f"{t},{c}": (1 if sol[n] == 1 else -1) for n, (t, c) in enumerate(var)}
            log(**ev)
        log(event="subset_end", start=nm, freed=fr, **tested)
    log(event="end", cpu=round(cpu_seconds(), 1), **tested)
    print(json.dumps(tested))


if __name__ == "__main__":
    main()
