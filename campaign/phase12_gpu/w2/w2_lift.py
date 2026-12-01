"""w2_lift.py -- Phase 12 W2: from mod-p walk states to exact rational schemes (14 November 2026).

Input: JSON lines with fields rank, support, V (rank x 3 x 9 entries mod p, residues or signed) as written by flipgpu.py
(records.jsonl, best.jsonl).  For every distinct raw support pattern among the selected states:
  1. positions (t, 9 s + i) of the nonzero entries go to solve_pattern (campaign/phase10_search/pattern_solver.py), run in
     a child process with a wall limit; it returns only schemes that it has verified exactly (729 identities), with every
     coordinate of the pattern nonzero, so a solved pattern of support s mod p gives a rational scheme of support s;
  2. each scheme is written in the hill format {"u", "v", "w"} (an entry an int or [num, den]) and checked again by the
     self-contained verifier campaign/phase11_methods/verify.py (729 identities and 200 random products);
  3. classify_hits.classify gives rank, support, canonical pattern key, on_R_pattern, j and the trace fingerprint.
If solve_pattern is undecided, times out or errs, or the state has rank <= 22, hensel_fallback.lift (p-adic lifting on the
same pattern with rational reconstruction, status solved_hensel) is tried, each attempt in a child process with a wall limit
(--hensel-timeout), on up to six states of the pattern (the first and up to 5 more), and for rank <= 22 once more with every
coordinate as an unknown (3 column orders).  Default --limit 300 patterns per run (PREREG).
Output: OUT/w2_results.jsonl (one line per pattern) and OUT/schemes/<pattern>.json.
Usage: python w2_lift.py STATES.jsonl OUT [--max-support S] [--max-rank R] [--limit N] [--timeout SEC] [--p P]
(--p is the field of the walk states: 3 by default, 2 for the F2 run G04)
"""
import argparse, hashlib, json, os, subprocess, sys, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
CAMP = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in (("phase10_search",), ("phase11_methods",), ("phase11_methods", "audit")):
    sys.path.insert(0, os.path.join(CAMP, *sub))
sys.path.insert(0, HERE)   # hensel_fallback.py (safe-path interpreters do not add the script folder)


def positions_of(V):
    return [(t, 9 * s + i) for t, prod in enumerate(V) for s, f in enumerate(prod) for i, x in enumerate(f) if x]


def pkey(pos):
    rows = {}
    for t, c in pos:
        rows[t] = rows.get(t, 0) | (1 << c)
    return tuple(sorted(rows.values()))


def solve_one(inpath, outpath):
    """child process: solve one pattern (positions in inpath), write the result to outpath."""
    from pattern_solver import solve_pattern
    pos = [tuple(x) for x in json.load(open(inpath))]
    try:
        res = solve_pattern(pos, max_sign_patterns=4096, want=1)
        sch = [[[str(x) for x in row] for row in s] for s in res.get("schemes", [])]
        out = dict(status=res.get("status"), reason=res.get("reason"), schemes=sch)
    except Exception as e:  # reported, never hidden
        out = dict(status="error", reason=repr(e)[:300], schemes=[])
    json.dump(out, open(outpath, "w"))


def solve_with_timeout(pos, timeout, work):
    inp, outp = os.path.join(work, "_pos.json"), os.path.join(work, "_res.json")
    json.dump(pos, open(inp, "w"))
    if os.path.exists(outp):
        os.remove(outp)
    try:
        subprocess.run([sys.executable, os.path.abspath(__file__), "--solve-one", inp, outp], timeout=timeout,
                       capture_output=True, text=True)
    except subprocess.TimeoutExpired:
        return dict(status="timeout", reason=f"{timeout} s", schemes=[])
    if not os.path.exists(outp):
        return dict(status="error", reason="child exited without a result", schemes=[])
    return json.load(open(outp))


def hensel_one(inpath, outpath):
    """child process: one Hensel fallback attempt (state, p, mode in inpath), result to outpath."""
    import hensel_fallback as HF
    q = json.load(open(inpath))
    try:
        # all-coordinates mode: 3 column orders, so that the attempt usually finishes within its wall limit (code review loop V1 N8);
        # 80 digits for p = 2 and 48 otherwise, so the reconstruction bound is about the same (council round 3)
        rows, how = HF.lift(q["V"], q["p"], N=80 if q["p"] == 2 else 48, seed=q["seed"], all_coords=q["all_coords"],
                            tries=3 if q["all_coords"] else 8)
        out = dict(rows=[[str(v) for v in r] for r in rows] if rows else None, how=how)
    except Exception as e:   # recorded, never hidden
        out = dict(rows=None, how=f"fallback error {e!r}"[:300])
    json.dump(out, open(outpath, "w"))


def hensel_with_timeout(V, p, seed, all_coords, timeout, work):
    inp, outp = os.path.join(work, "_h_in.json"), os.path.join(work, "_h_out.json")
    json.dump(dict(V=V, p=p, seed=seed, all_coords=all_coords), open(inp, "w"))
    if os.path.exists(outp):
        os.remove(outp)
    try:
        subprocess.run([sys.executable, os.path.abspath(__file__), "--hensel-one", inp, outp], timeout=timeout,
                       capture_output=True, text=True)
    except subprocess.TimeoutExpired:
        return None, f"fallback timeout {timeout} s"
    if not os.path.exists(outp):
        return None, "fallback child exited without a result"
    r = json.load(open(outp))
    return r["rows"], r["how"]


def to_hill(rows):
    def e(x):
        x = F(x)
        return x.numerator if x.denominator == 1 else [x.numerator, x.denominator]
    rows = [r for r in rows if any(F(v) for v in r[0:9]) and any(F(v) for v in r[9:18]) and any(F(v) for v in r[18:27])]
    return dict(u=[[e(v) for v in r[0:9]] for r in rows], v=[[e(v) for v in r[9:18]] for r in rows],
                w=[[e(v) for v in r[18:27]] for r in rows])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("states"); ap.add_argument("out")
    ap.add_argument("--max-support", type=int, default=999); ap.add_argument("--max-rank", type=int, default=23)
    ap.add_argument("--limit", type=int, default=300, help="patterns per run (PREREG: at most 300)")
    ap.add_argument("--timeout", type=float, default=600)
    ap.add_argument("--p", type=int, default=3, help="field of the walk states (for the Hensel fallback)")
    ap.add_argument("--hensel-timeout", type=float, default=300, help="wall limit of one fallback attempt")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "schemes"), exist_ok=True)
    import verify as VF
    import classify_hits as CH
    RK = CH.r_key()
    pats = {}
    for line in open(a.states, encoding="utf-8-sig"):
        d = json.loads(line)
        if d["rank"] > a.max_rank or d["support"] > a.max_support:
            continue
        pos = positions_of(d["V"][: d["rank"]])
        k = pkey(pos)
        if k not in pats:
            pats[k] = dict(pos=pos, count=0, first=d, more=[])
        elif len(pats[k]["more"]) < 5:   # up to 5 further states of the pattern for the fallback
            pats[k]["more"].append(d["V"][: d["rank"]])
        pats[k]["count"] += 1
    order = sorted(pats.items(), key=lambda kv: (kv[1]["first"]["rank"], kv[1]["first"]["support"]))
    print(json.dumps(dict(distinct_patterns=len(pats))), flush=True)
    outf = open(os.path.join(a.out, "w2_results.jsonl"), "w")
    for n, (k, P) in enumerate(order[: a.limit]):
        t0 = time.time(); d = P["first"]
        res = solve_with_timeout(P["pos"], a.timeout, a.out)
        exact_status, exact_reason = res["status"], res.get("reason")
        if (res["status"] in ("undecided", "timeout", "error") or d["rank"] <= 22) and not res["schemes"]:
            # councils 1-2: residue-guided fallback, in a child process with a wall limit, on the first state and up to 5
            # further states of the pattern; for rank <= 22 also with every coordinate as an unknown
            attempts = [(d["V"][: d["rank"]], False)] + [(Vm, False) for Vm in P["more"]]
            if d["rank"] <= 22:
                attempts += [(d["V"][: d["rank"]], True)]
            rows, hows = None, []
            for ai, (Va, allc) in enumerate(attempts):
                rows, how = hensel_with_timeout(Va, a.p, ai, allc, a.hensel_timeout, a.out)
                hows.append(f"[{ai}{' all' if allc else ''}] {how}")
                if rows:
                    break
            how = " | ".join(hows)[-600:]
            if rows:
                res = dict(status="solved_hensel", reason=how, schemes=[[[str(v) for v in r] for r in rows]])
            else:
                res = dict(status=res["status"], reason=f"{res.get('reason')}; Hensel fallback: {how}", schemes=[])
        row = dict(pattern=hashlib.sha256(repr(k).encode()).hexdigest()[:16], states=P["count"], rank_modp=d["rank"],
                   support_modp=d["support"], start=d.get("start"), p=a.p, status=res["status"],
                   exact_pattern_status=exact_status, exact_reason=exact_reason, reason=res.get("reason"),
                   seconds=round(time.time() - t0, 1))
        if res["schemes"]:
            path = os.path.join(a.out, "schemes", f"{row['pattern']}.json")
            json.dump(to_hill(res["schemes"][0]), open(path, "w"))
            row["scheme"] = os.path.relpath(path, a.out)
            try:
                row["verify"] = VF.check(path)
                if not (row["verify"]["identities"] and row["verify"]["products"]):
                    row["status"] = "verify_failed"
                else:
                    row["classify"] = CH.classify(path, RK)
            except Exception as e:   # recorded, never hidden
                row["status"] = "check_error"; row["error"] = repr(e)[:300]
        outf.write(json.dumps(row, default=str) + "\n"); outf.flush()
        print(json.dumps({k2: row.get(k2) for k2 in ("pattern", "states", "rank_modp", "support_modp", "status", "verify", "seconds")}),
              flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--solve-one":
        solve_one(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "--hensel-one":
        hensel_one(sys.argv[2], sys.argv[3])
    else:
        main()
