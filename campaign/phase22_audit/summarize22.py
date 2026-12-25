"""summarize22.py -- Phase 22's summary (PREREG_phase22.md Section 6).

Reads cert/xcert.jsonl (the pool's records), sample22.json, controls22.json and subset22.jsonl, and writes
RESULT_phase22.json and numbers22.tex (the paper's macros).  A row's final record is its last record other than halt.
Outcomes: checked (UNSAT, proof verified, and the subset check passed), discrepancy (sat, or rejected at the final
attempt, or a failed subset check), open (limit, crash, disk, cap, halt, or no record).  The primary bound is the one-sided
95 percent Clopper-Pearson upper bound on the rate of false UNSAT answers with x = discrepancies + open over all n rows of
the sample; the same bound is given per source.

Usage:  python summarize22.py [CERTDIR] [SUBSET.jsonl]
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R14X_SHA = "0439f9ec61f09122d912463f83cacdf02d779842644a8d51c1baa4de92cc3411"   # pinned16, 17, 20, 21 and the Phase 13 copy


def cp_upper(x, n, conf=0.95):
    """One-sided upper Clopper-Pearson bound: the p with P(Bin(n, p) <= x) = 1 - conf (bisection on the exact CDF)."""
    if x >= n:
        return 1.0
    alpha = 1 - conf
    def cdf(p):
        return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(x + 1))
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def grp(src):
    return "Q3" if src == "Q3" else src.split("_")[0]


def sgroup(s):
    return "27-36" if s <= 36 else "37-38" if s <= 38 else "39-42"


def main(certdir, subsetf):
    sample = json.load(open(os.path.join(HERE, "sample22.json")))["sample_rows"]
    ctl = json.load(open(os.path.join(HERE, "controls22.json")))
    recs = []
    for line in open(os.path.join(certdir, "xcert.jsonl")):
        try:
            recs.append(json.loads(line))
        except ValueError:
            pass                                          # a partial last line
    final, att1_rejected = {}, set()
    for r in recs:
        if r["outcome"] != "halt":
            final[(r["q"], r["key"])] = r
            if r["outcome"] == "rejected" and r["attempt"] == 1:
                att1_rejected.add((r["q"], r["key"]))
    sub = {}
    if os.path.exists(subsetf):
        for line in open(subsetf):
            try:
                o = json.loads(line)
                sub[o["key"]] = o
            except ValueError:
                pass
    rows, by = [], {}
    for p in sample:
        k = ",".join(map(str, p["freed"]))
        g = grp(p["src"])
        r = final.get(("P22_" + g, k))
        if r is None:
            out = "open"; why = "no record"
        elif r["outcome"] == "checked":
            so = sub.get(k)
            if so is None:
                out, why = "open", "subset check not run"
            elif so.get("ok") and so.get("r14x_sha256") != R14X_SHA:
                out, why = "subset_failed", "subset check ran with r14x.py %s, not the pinned %s" % (so.get("r14x_sha256"), R14X_SHA)
            elif so.get("ok"):
                out, why = "checked", None
            else:
                out, why = "subset_failed", "subset check failed: %s" % so
        elif r["outcome"] == "sat":
            out, why = "sat", "the audited formula is satisfiable: the original UNSAT answer is contradicted"
        elif r["outcome"] == "rejected" and r["attempt"] == 2:
            out, why = "rejected", "proof rejected at both attempts"
        elif r["outcome"] == "rejected":
            out, why = "open", "proof rejected at attempt 1; no second attempt"
        else:
            out, why = "open", r["outcome"] + (" (%s)" % r.get("limit") if r.get("limit") else "")
        rows.append(dict(key=k, group=g, s=p["s"], outcome=out, why=why, attempt=(r or {}).get("attempt"),
                         cpu_s=(r or {}).get("cpu_s"), proof_size=(r or {}).get("proof_size"), proof_sha256=(r or {}).get("proof_sha256")))
    def tally(rs):
        n = len(rs)
        c = {k: sum(1 for x in rs if x["outcome"] == k) for k in ("checked", "sat", "rejected", "subset_failed", "open")}
        x = n - c["checked"]                               # every row without a checked proof counts as false
        return dict(n=n, **c, not_checked=x, bound_pct=round(100 * cp_upper(x, n), 3) if n else None)
    res = dict(all=tally(rows), by_source={g: tally([x for x in rows if x["group"] == g]) for g in ("Q3", "E16", "E20")},
               by_stratum_group={sg: tally([x for x in rows if sgroup(x["s"]) == sg]) for sg in ("27-36", "37-38", "39-42")})
    cr = []
    for c in ctl:
        r = final.get(("P22_CTL", c["key"]))
        cr.append(dict(key=c["key"], outcome=(r or {}).get("outcome"),
                       dimacs_equal=(r or {}).get("build", {}).get("dimacs_sha256") == c["dimacs_sha256"],
                       proof_equal=(r or {}).get("proof_sha256") == c["proof_sha256"]))
    res["controls"] = cr
    res["controls_ok"] = all(x["outcome"] == "checked" and x["dimacs_equal"] and x["proof_equal"] for x in cr)
    res["cpu_h"] = round(sum(r.get("cpu_s") or 0 for r in recs) / 3600, 1)
    res["attempt2"] = sum(1 for r in recs if r.get("attempt") == 2 and r["outcome"] != "halt")
    res["subset_ok"] = sum(1 for o in sub.values() if o.get("ok"))
    res["subset_failed"] = sum(1 for o in sub.values() if not o.get("ok"))
    chk = [x for x in rows if x["outcome"] == "checked"]
    res["proof_size_max"] = max((x["proof_size"] or 0) for x in chk) if chk else None
    cpus = sorted(x["cpu_s"] for x in chk if x["cpu_s"] is not None)
    res["cpu_s_median"] = cpus[len(cpus) // 2] if cpus else None
    res["rows"] = rows
    json.dump(res, open(os.path.join(HERE, "RESULT_phase22.json"), "w"), indent=1)
    A = res["all"]
    res["bounds_note"] = ("one-sided 95 percent Clopper-Pearson, binomial (conservative against the hypergeometric), per orbit "
                          "representative, hash treated as random selection; the four bounds are not simultaneous; "
                          "stratum-group bounds are for the record only and are not reported in the paper")
    f = lambda v: "{:,}".format(v)
    if A["not_checked"] == 0:
        fail = "none was false"
        resulttext = ("All %s rows ended with a verified proof and passed the subset check, so the audit found no false UNSAT answer. "
                      "Treating the hash as a random selection of orbit representatives, the rate of false UNSAT answers among the "
                      "\\AuditPop{} rows is at most \\AuditBound{} percent (one-sided 95 percent Clopper--Pearson bound), and at most "
                      "\\AuditBoundQ{}, \\AuditBoundS{} and \\AuditBoundT{} percent within the three sources, each bound at 95 percent "
                      "separately; Phase 21's audit bounds the rate among its own 3,862 rows at 4.3 percent. The audit bounds an error "
                      "rate; it does not turn the unsampled answers into proofs. It used \\AuditCPU{} CPU-hours." % f(A["n"]))
    else:
        parts = []
        if A["sat"]:
            parts.append("%s contradicted the original answer (the audited formula is satisfiable)" % f(A["sat"]))
        if A["rejected"]:
            parts.append("%s had proofs rejected at both attempts" % f(A["rejected"]))
        if A["subset_failed"]:
            parts.append("%s failed the formula-identity check" % f(A["subset_failed"]))
        if A["open"]:
            parts.append("%s ended without a checked proof (limits, crashes, the CPU cap or not run; listed)" % f(A["open"]))
        fail = "%s had no checked proof%s" % (f(A["not_checked"]), ", and %s contradicted the original answer" % f(A["sat"]) if A["sat"] else "")
        withdrawn = sorted({sgroup(x["s"]) for x in rows if x["outcome"] == "sat"})
        resulttext = ("Of the %s rows, %s ended with a verified proof; %s. Counting every row without a checked proof as false, the rate "
                      "of false UNSAT answers among the \\AuditPop{} rows is at most \\AuditBound{} percent (one-sided 95 percent "
                      "Clopper--Pearson bound), and at most \\AuditBoundQ{}, \\AuditBoundS{} and \\AuditBoundT{} percent within the "
                      "three sources. The audit used \\AuditCPU{} CPU-hours." % (f(A["n"]), f(A["checked"]), "; ".join(parts)))
        if withdrawn:
            resulttext += (" Because an answer was contradicted, the tier (i) statement for the strata %s is withdrawn until those "
                           "sets are decided again." % ", ".join(withdrawn))
    B = res["by_source"]; G = res["by_stratum_group"]
    tex = ["% written by summarize22.py from RESULT_phase22.json",
           "\\newcommand{\\AuditNall}{%s}" % f(A["n"] + 69),
           "\\newcommand{\\AuditFailText}{%s}" % fail,
           "\\newcommand{\\AuditN}{%s}" % f(A["n"]),
           "\\newcommand{\\AuditPop}{43,406}",
           "\\newcommand{\\AuditChecked}{%s}" % f(A["checked"]),
           "\\newcommand{\\AuditOpen}{%s}" % f(A["open"]),
           "\\newcommand{\\AuditBound}{%.2f}" % A["bound_pct"],
           "\\newcommand{\\AuditBoundQ}{%.2f}" % B["Q3"]["bound_pct"],
           "\\newcommand{\\AuditBoundS}{%.2f}" % B["E16"]["bound_pct"],
           "\\newcommand{\\AuditBoundT}{%.2f}" % B["E20"]["bound_pct"],
           "\\newcommand{\\AuditNQ}{%s}" % f(B["Q3"]["n"]), "\\newcommand{\\AuditNS}{%s}" % f(B["E16"]["n"]),
           "\\newcommand{\\AuditNT}{%s}" % f(B["E20"]["n"]),
           "\\newcommand{\\AuditCPU}{%s}" % ("{:,.0f}".format(res["cpu_h"])),
           "\\newcommand{\\AuditGa}{%s}" % f(G["27-36"]["n"]), "\\newcommand{\\AuditGb}{%s}" % f(G["37-38"]["n"]),
           "\\newcommand{\\AuditGc}{%s}" % f(G["39-42"]["n"]),
           "\\newcommand{\\AuditResultText}{%s}" % resulttext]
    open(os.path.join(HERE, "numbers22.tex"), "w").write("\n".join(tex) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    a = sys.argv
    main(a[1] if len(a) > 1 else os.path.join(HERE, "cert"), a[2] if len(a) > 2 else os.path.join(HERE, "subset22.jsonl"))
