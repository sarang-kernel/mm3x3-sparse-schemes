"""Method 66: Groebner bases of residual systems mod p, then lift.  usage: python m66_groebner.py START SECONDS OUT
Residual systems: free a pair of products of START; pattern = the pair's own pattern with ONE nonzero deleted
(support -1, so a hit is a strict improvement); unknowns = the remaining nonzero coefficients (scaling normalised:
first u and first v entry of each freed product = 1); equations = the 729 Brent identities (most are 0 = 0).
Groebner basis over GF(3) (sympy); basis == [1] => no solution mod 3 => none over Z[1/2].  Otherwise solve mod 3 by
enumeration of the (small) variety and Hensel-lift to Q, verify independently.
Also runs the m=1 case first (pattern forced by the residual support: a rank-1 tensor has product support)."""
import os, sys, time, json, random, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, verify
import sympy as sp
from fractions import Fraction

def residual_system(fixed, pattern_rows):
    """pattern_rows: list of 27-lists with None for unknown, 0 for forced zero, Fraction for constants."""
    syms = []; rows = []
    for t, pr in enumerate(pattern_rows):
        r = []
        for c, v in enumerate(pr):
            if v is None:
                s = sp.Symbol(f"x{t}_{c}"); syms.append(s); r.append(s)
            else: r.append(sp.Rational(v))
        rows.append(r)
    R = common.residual_target(fixed)
    eqs = set()
    for (i, j, k) in common.KEYS:
        e = sp.expand(sum(r[i] * r[9 + j] * r[18 + k] for r in rows) - sp.Rational(R[(i, j, k)]))
        if e != 0: eqs.add(e)
    return syms, list(eqs), rows

def decide(fixed, pattern_rows, p=3):
    syms, eqs, rows = residual_system(fixed, pattern_rows)
    if not syms: return ("SAT" if not eqs else "UNSAT"), None
    if any(e.is_number for e in eqs): return "UNSAT", None
    def to_modp(e):   # rational coefficients (dyadic) -> GF(p) representatives
        pl = sp.Poly(e, *syms)
        d = {mon: (int(c.p) * pow(int(c.q), -1, p)) % p for mon, c in pl.terms()}
        d = {mon: v for mon, v in d.items() if v}
        return sp.Poly.from_dict(d, *syms, modulus=p) if d else None
    eqs_p = [q for q in (to_modp(e) for e in eqs) if q is not None]
    if any(q.is_ground for q in eqs_p): return "UNSAT", None
    if not eqs_p: return "SAT", None
    G = sp.groebner(eqs_p, *syms, modulus=p, order="grevlex")
    if list(G.exprs) == [1]: return "UNSAT", None
    # enumerate the variety mod p (small systems only)
    if len(syms) > 12: return "UNKNOWN(mod-p variety too large to enumerate)", None
    polys = [sp.Poly(g, *syms, modulus=p) for g in G.exprs]
    for vals in itertools.product(range(p), repeat=len(syms)):
        if all(int(pl.eval(dict(zip(syms, vals)))) % p == 0 for pl in polys):
            sol = {s: v for s, v in zip(syms, vals)}
            rows3 = []
            for r in rows:
                rr = []
                for v in r:
                    vv = v.subs(sol) if isinstance(v, sp.Basic) and v.free_symbols else v
                    vv = Fraction(int(vv.p), int(vv.q)); rr.append((vv.numerator * pow(vv.denominator, -1, p)) % p)
                rows3.append(tuple(rr))
            lifted = common.lift_mod3(common.mod3(fixed) + rows3)
            if lifted is not None: return "SAT_FULL", lifted
    return "UNSAT(mod-p solutions exist but none lifts)", None

def main():
    start, seconds, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    os.makedirs(out, exist_ok=True); log = os.path.join(out, "log.jsonl")
    S = common.the138() if start == "gate138" else common.load(start)
    n = len(S); t0 = time.time(); rng = random.Random(7)
    sup0 = common.support(S)
    # m = 1: pattern forced by residual support
    for r_ in range(n):
        fixed = [S[t] for t in range(n) if t != r_]
        R = common.residual_target(fixed)
        supp = [key for key, v in R.items() if v != 0]
        I = sorted({a for a, _, _ in supp}); J = sorted({b for _, b, _ in supp}); Kk = sorted({c for _, _, c in supp})
        pat = [None if c in I else 0 for c in range(9)] + [None if c in J else 0 for c in range(9)] + [None if c in Kk else 0 for c in range(9)]
        pat[I[0]] = 1; pat[9 + J[0]] = 1
        st, rows = decide(fixed, [pat])
        # Note (2 November 2026): the candidate in rows is not saved.  The residual is exactly the removed product, a
        # rank-one tensor, so a solution on the forced pattern can only be that product again; nothing is lost.
        common.log_jsonl(log, {"m": 1, "removed": r_, "pattern_support": len(I) + len(J) + len(Kk), "status": st, "t": round(time.time() - t0, 1)})
        if time.time() - t0 > seconds: break
    # m = 2: pair pattern minus one nonzero
    pairs = list(itertools.combinations(range(n), 2)); rng.shuffle(pairs); ndec = 0; nsat = 0
    for (a, b) in pairs:
        if time.time() - t0 > seconds: break
        fixed = [S[t] for t in range(n) if t not in (a, b)]
        base = [S[a], S[b]]
        nzpos = [(t, c) for t in range(2) for c in range(27) if base[t][c] != 0]
        for (dt, dc) in nzpos:
            if time.time() - t0 > seconds: break
            pat = []
            for t in range(2):
                pr = [None if base[t][c] != 0 else 0 for c in range(27)]
                if t == dt: pr[dc] = 0
                fu = next((c for c in range(9) if pr[c] is None), None); fv = next((c for c in range(9, 18) if pr[c] is None), None)
                if fu is None or fv is None or all(pr[c] is not None for c in range(18, 27)): pr = None
                else: pr[fu] = 1; pr[fv] = 1
                pat.append(pr)
            if any(p is None for p in pat): continue
            ts = time.time()
            try: st, rows = decide(fixed, pat)
            except Exception as e: st, rows = "ERROR:" + repr(e)[:120], None
            ndec += 1
            rec = {"m": 2, "pair": [a, b], "deleted": [dt, dc], "status": st, "dt": round(time.time() - ts, 2)}
            if rows is not None:
                p_ = os.path.join(out, f"cand_{a}_{b}_{dt}_{dc}.txt"); common.save_txt(rows, p_)
                rep = verify.verify(p_); rec["verify"] = {k: rep[k] for k in ("rank", "support", "valid")}
                if rep["valid"] and rep["support"] < sup0: nsat += 1; os.rename(p_, os.path.join(out, f"HIT_s{rep['support']}.txt"))
            common.log_jsonl(log, rec)
    json.dump({"decided_m2": ndec, "hits": nsat, "elapsed": time.time() - t0}, open(os.path.join(out, "status.json"), "w"))

if __name__ == "__main__": main()
