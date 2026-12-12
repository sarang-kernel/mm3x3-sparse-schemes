"""fill_r21.py -- fills the placeholders @@R21: ...@@ of the paper's Phase 21 texts from Phase 21's records (campaign mm3x3).

Usage:
  python fill_r21.py --report STRATA21.json --log driver21.log [--xcert xcert.jsonl] [--ledger FRAGMENT.jsonl ...]
                     [--entry METHOD=NUMBER ...] [--out-dir DIR] [--notes NOTES.md] FILE [FILE ...]
  python fill_r21.py --spec > fill_r21_spec.md

STRATA21.json is the final report of summarize21.py (results/strata21_<stamp>.json), driver21.log the driver's log, xcert.jsonl
the pool's records (cert/xcert.jsonl), FRAGMENT.jsonl a ledger fragment or the ledger itself (P21.strata and any later Phase 21
entry). --entry gives the ledger number of an entry whose line carries no 'entry' field (for example --entry P21.strata=643).
Each FILE (p25.md, the final-build edits, RESULT_phase21.md, ...) is written to DIR with every placeholder that the records
decide replaced; the others are left in place and listed in NOTES.md with the reason. Placeholders whose value needs judgement
(the failure paragraph, the paragraph on what follows) are never filled; the notes give the facts collected for them.

A placeholder is matched to its spec entry by the beginning of its text: either its description as written in p25.md or an
identifier in square brackets, for example @@R21: [k6.complete_ranges] ...@@. Every placeholder must match exactly one entry.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys

PH = re.compile(r"@@R21: ([^@]*)@@")
STRATA = (42, 41, 40, 39)
# Q3's credited rows per stratum (UNSAT, ALL_REFUTED), from Phase 20's final report strata20_20261208T121628Z.json
# (strata[s].status, s = 39 to 42, where every decided row is Q3's); Phase 21's rows are the stratum's rows less these.
Q3 = {39: (1003, 197), 40: (462, 110), 41: (111, 75), 42: (20, 10)}
FIRST = 27                                  # lowest removed support of a freed sextuple of R


# ---------------------------------------------------------------------------------------------------- formatting
def n(x):
    return f"{x:,}"


def f1(x, d=2):
    return f"{x:,.{d}f}".rstrip("0").rstrip(".") if isinstance(x, float) else n(x)


def when(stamp, year=False):
    t = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    return f"{t:%H:%M:%S} UTC on {t.day} {t:%B}" + (f" {t.year}" if year else "")


def day(stamp):
    t = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    return f"{t.day} {t:%B} {t.year}"


def ranges(xs):
    xs = sorted(xs); out = []; i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
            j += 1
        out += [str(xs[i])] if i == j else ([str(xs[i]), str(xs[j])] if j == i + 1 else [f"{xs[i]} to {xs[j]}"])
        i = j + 1
    return out[0] if len(out) == 1 else ", ".join(out[:-1]) + " and " + out[-1]


def andlist(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


# ---------------------------------------------------------------------------------------------------- records
class Data:
    def __init__(self, a):
        self.R = json.load(open(a.report, encoding="utf-8")); self.report_path = a.report
        self.log = [l.rstrip("\n") for l in open(a.log, encoding="utf-8")] if a.log else []
        self.X = []
        if a.xcert:
            self.X = [json.loads(l) for l in open(a.xcert, encoding="utf-8") if l.strip()]
        self.last = {}
        for r in self.X:
            self.last[r["job"]] = r                         # the last attempt's record is the job's outcome
        self.L = [json.loads(l) for f in (a.ledger or []) for l in open(f, encoding="utf-8") if l.strip()]
        self.E = {}
        for e in self.L:
            if "entry" in e:
                self.E[e["method_id"]] = e["entry"]
        for kv in a.entry or []:
            k, v = kv.split("=", 1); self.E[k] = int(v)
        self.p21 = self.R["phase21"]
        self.S = self.R["strata"]

    def ledger(self, mid):
        es = [e for e in self.L if e.get("method_id") == mid]
        return es[-1] if es else None

    def stratum(self, s):
        S = self.S[str(s)]; st = S["status"]; q3u, q3a = Q3[s]
        und = S.get("undecided_by_reason") or {}
        notrun = {k: v["sets"] for k, v in und.items() if "no row" in k or "not run" in k}
        undec = {k: v["sets"] for k, v in und.items() if k not in notrun}
        return dict(U=st.get("UNSAT", 0) - q3u, A=st.get("ALL_REFUTED", 0) - q3a, tiers=S.get("tiers") or {},
                    run=S["source"].get("p21", 0) + sum(undec.values()), undec=undec, notrun=notrun,
                    complete=bool(S.get("complete")), statement=S.get("statement"), reps=S["representatives"])

    def complete(self, s):
        S = self.S[str(s)]
        if s == 38 and not S.get("complete"):           # Phase 20's entry with E21_P20's rows beside it (PREREG_phase21 Section 7)
            return bool((S.get("phase21_p20") or {}).get("all_phase20_undecided_now_decided"))
        return bool(S.get("complete"))

    def hits(self):
        p = self.p21
        return (p.get("hit_files") or []) + (p.get("solved_rows") or []) + (p.get("invalid_solved") or []) + \
               (self.R.get("hit_files") or []) + (self.R.get("solved_rows") or [])

    def combined(self):
        return all(self.complete(s) for s in range(FIRST, 43)) and not self.hits() and not self.p21.get("veto") \
               and not self.p21.get("errors")

    def events(self):
        out = []
        for l in self.log:
            m = re.match(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (.*)$", l)
            if m:
                out.append((m.group(1), m.group(2)))
        return out


def label(k):
    return k.replace("undecided: ", "").replace(" (Phase 21 row)", "").replace(" (Phase 20 row)", "").replace("_", " ")


# ---------------------------------------------------------------------------------------------------- values
def v_driver_end(D):
    ev = [t for t, x in D.events() if x.startswith("driver end")]
    return (when(ev[-1], True), "") if ev else (None, "driver21.log has no 'driver end' line yet")


def v_end_date(D):
    ev = [t for t, x in D.events() if x.startswith("driver end")]
    return (day(ev[-1]), "") if ev else (None, "driver21.log has no 'driver end' line yet")


def v_entry(D):
    e = D.E.get("P21.strata")
    return (f"entry {e} (P21.strata)", "") if e else (None, "no ledger number for P21.strata (give --entry P21.strata=N)")


def v_entry_num(D):
    e = D.E.get("P21.strata")
    return (str(e), "") if e else (None, "no ledger number for P21.strata (give --entry P21.strata=N)")


def v_hard(D):
    H = D.p21.get("hard") or {}
    if not all(H.get(str(s), {}).get("final") for s in STRATA):
        return None, "E21_H is not final at every stratum"
    dec = [f"{H[str(s)]['decided']} of {H[str(s)]['sets']}" for s in (39, 40, 41, 42)]
    und = {s: H[str(s)]["undecided"] for s in (39, 40, 41, 42) if H[str(s)]["undecided"]}
    hs = [H[str(s)]["h"] for s in (39, 40, 41, 42)]
    mism = [s for s in (39, 40, 41, 42) if H[str(s)].get("c2_mismatch")]
    u = (D.p21["folders"].get("E21_H") or {}).get("status", {}).get("UNSAT", 0)
    tot = sum(H[str(s)]["decided"] for s in (39, 40, 41, 42))
    t = (f"decisions on {andlist(dec)} known-hard sets at $s$ = 39, 40, 41 and 42, {n(u)} of them UNSAT and {n(tot - u)} ALL_REFUTED with "
         f"checked proofs")
    if und:
        t += "; undecided were " + "; ".join(f"{len(v)} at $s$ = {s}" for s, v in und.items())
    t += (f", so that $h_s$ = 0 at every stratum" if not any(hs) else
          ", so that $h_s$ = " + ", ".join(f"{h} at {s}" for s, h in zip((39, 40, 41, 42), hs)))
    t += (", with no disagreement with C2_Q3" if not mism else f", with a disagreement with C2_Q3 at $s$ = {ranges(mism)}")
    return t, ""


def v_reach(D):
    H = D.p21.get("hard") or {}
    pos = [s for s in (39, 40, 41, 42) if H.get(str(s), {}).get("h")]
    if not pos:
        return "every stratum kept a reachable statement, and no decision was needed", ""
    return None, f"h_s > 0 at s = {pos}: the decisions (run or skip) and their ledger entries need reading"


def cell(field, s):
    def f(D):
        x = D.stratum(s)
        if field == "run":
            return n(x["run"]), ""
        if field == "U":
            return n(x["U"]), ""
        if field == "A":
            note = "" if x["A"] == x["tiers"].get("checked", x["A"]) else f"ALL_REFUTED rows {x['A']} differ from tier (iii) {x['tiers'].get('checked')}"
            return n(x["A"]), note
        if field == "undec":
            return ("0" if not x["undec"] else "; ".join(f"{n(v)} ({label(k)})" for k, v in x["undec"].items())), ""
        if field == "notrun":
            return ("0" if not x["notrun"] else "; ".join(f"{n(v)} ({label(k)})" for k, v in x["notrun"].items())), ""
        if field == "complete":
            return ("yes" if x["complete"] else "no"), ""
    return f


def v_table_sentence(D):
    comp = [s for s in STRATA if D.stratum(s)["complete"]]
    op = [s for s in STRATA if s not in comp]
    if not op:
        return "that all four strata 39 to 42 are complete", ""
    left = [f"{n(k)} {'set' if k == 1 else 'sets'} at $s$ = {s}" if i == 0 else f"{n(k)} at $s$ = {s}"
            for i, (s, k) in enumerate((s, sum(D.stratum(s)['undec'].values()) + sum(D.stratum(s)['notrun'].values())) for s in sorted(op))]
    t = (f"that the strata {ranges(comp)} are complete" if len(comp) > 1 else f"that the stratum {comp[0]} is complete") if comp else "that no stratum is complete"
    return t + " and that " + andlist(left) + " have no deciding row", ""


def v_tiers(D):
    parts = []
    for s in STRATA:
        t = D.stratum(s)["tiers"]
        parts.append(f"at $s$ = {s}, {n(t.get('one_solver', 0))} in tier (i), {n(t.get('two_solver', 0))} in tier (ii) and "
                     f"{n(t.get('checked', 0))} in tier (iii)")
    return "; ".join(parts), ""


def v_hits(D):
    h = D.hits()
    return (": no block produced a SOLVED row of support at most 137", "") if not h else (None, f"{len(h)} hit or SOLVED records: read them")


def pool_stats(D):
    jobs = collections.Counter(r["mode"] for r in D.last.values())
    out = collections.Counter(r["outcome"] for r in D.last.values())
    tail = sum(1 for r in D.last.values() if r.get("pass_") == "tail")
    big = max((r.get("proof_size") or 0 for r in D.last.values() if r["outcome"] == "checked"), default=0)
    return jobs, out, tail, big


def v_pool(D):
    if not D.X:
        return None, "no xcert.jsonl given"
    jobs, out, tail, big = pool_stats(D)
    t = (f"{n(len(D.last))} jobs ({n(jobs.get('pending', 0))} pending rows, {n(jobs.get('audit', 0))} audit rows and "
         f"{n(jobs.get('closure', 0))} earlier closures), with outcomes " +
         andlist([f"{k} {n(v)}" for k, v in sorted(out.items(), key=lambda kv: -kv[1])]) +
         f"; {n(tail)} jobs ran in the tail pass, the largest checked proof had {n(big)} bytes, and the pool used "
         f"{f1(D.p21['used']['pool'])} CPU-h")
    return t, ""


def v_p20_pool(D):
    if not D.X:
        return None, "no xcert.jsonl given"
    rs = [r for r in D.X if r.get("q") == "E21_P20" and r.get("mode") == "pending" and r["outcome"] == "checked"]
    if len({r["job"] for r in rs}) != 19:
        return None, f"{len({r['job'] for r in rs})} checked E21_P20 jobs found, 19 expected"
    cs = [r["cpu_s"] for r in rs]
    note = f"min {min(cs)} s, max {max(cs)} s (expected 3809.8 and 11924.0)"
    return f"{f1(round(sum(cs) / 3600, 2))} CPU-h in all", note


def v_audit(D):
    a = (D.p21.get("section7") or {}).get("audit")
    if not a or not (D.p21["section7"].get("ended")):
        return None, "Section 7 has not ended (section7.ended is false)"
    r = a["r"]
    t = (f"{n(a['selected'])} rows; {n(a['run'])} were re-solved, {n(a['checked'])} with a checked proof, "
         f"{n(a['discrepancies'])} with a discrepancy and {n(a['undecided'])} without a decision, and {n(a['not_run_cap'])} were "
         f"not run because of the cap")
    t += (f"; the ratio r had a median of {r['median']} and a maximum of {r['max']} over {n(r['n'])} rows" if r.get("n") else "")
    return t, ""


def v_closures(D):
    s7 = D.p21.get("section7") or {}
    if not s7.get("ended"):
        return None, "Section 7 has not ended (section7.ended is false)"
    parts = []
    for src, c in sorted(s7.get("closures", {}).items()):
        who = "Phase 17's" if "17" in os.path.basename(src.rstrip("/")) or "phase17" in src else "Phase 20's"
        parts.append(f"{who}, " + andlist([f"{k} {n(v)}" for k, v in sorted(c.items())]))
    pd = s7.get("pilot_digest") or []
    eq = sum(1 for x in pd if x.get("equal") is True)
    t = "these outcomes: " + ("; ".join(parts) if parts else "none") + f"; and the clause digests of {eq} of the {len(pd)} pilot closures equalled the pilot's"
    return t, ("" if not s7.get("pilot_digest_differs") else "pilot digests differ: read the report")


def v_cpu(D):
    u = D.p21["used"]
    return (f"{f1(u['total'])} CPU-h ({f1(u['shards'])} in the shards, {f1(u['pool'])} in the pool, {f1(u['rehearsal'])} for the "
            f"rehearsal and {f1(u['measurements'])} for the measurements)"), ""


def v_statements(D):
    parts = []
    for s in STRATA:
        x = D.stratum(s)
        if x["complete"] and x["statement"]:
            parts.append(f"The stratum {s} gives the statement \"{x['statement']}\".")
        elif x["complete"]:
            return None, f"stratum {s} is complete but its statement is withheld (veto or errors): read the report"
        else:
            k = sum(x["undec"].values()) + sum(x["notrun"].values())
            parts.append(f"The stratum {s} gives no statement, because {n(k)} of its representatives have no deciding row.")
    e = D.ledger("P21.strata") or {}
    cfg = e.get("config") or {}
    hand = next((cfg[k].get("statement") for k in ("combined_k6", "combined") if isinstance(cfg.get(k), dict) and cfg[k].get("statement")), None)
    note = []
    if D.combined():
        if hand:
            parts.append(f"The combined six-product statement for every stratum 27 to 42 is made in the final ledger entry: \"{hand}\".")
        else:
            parts.append("The combined six-product statement for every stratum 27 to 42 holds: no scheme of rank at most 23 and support "
                         "at most 137 over every field keeps exactly the supports of any 17 of the 23 products of R, under the conditions "
                         "of the strata's statements.")
            note.append("combined statement drafted here; the registration has it written by hand in the final ledger entry, whose text governs")
        if not D.p21.get("combined_k6"):
            note.append("summarize21's combined_k6 is false although every stratum is complete: it does not count stratum 38's E21_P20 "
                        "rows; the value uses the computed condition")
    else:
        parts.append("The combined six-product statement for every stratum 27 to 42 was not made.")
    return " ".join(parts), "; ".join(note)


def v_report(D):
    import hashlib
    h = hashlib.sha256(open(D.report_path, "rb").read()).hexdigest()
    return f"`results/{os.path.basename(D.report_path)}` (SHA-256 {h[:16]}...)", ""


def v_s38(D):
    e = D.ledger("P21.strata")
    st = ((e or {}).get("config") or {}).get("stratum38", {}).get("statement") or D.S["38"].get("statement")
    if st:
        return f"\"{st}\"", ""
    return None, ("no statement of stratum 38 in P21.strata or the report; a draft from the template of the spec is in the notes "
                  "and needs checking (field class, Section 7 outcome of Phase 20's 7 cegar-class closures)")


def v_k6_ranges(D):
    return ranges([s for s in range(FIRST, 43) if D.complete(s)]), ""


def v_k6_open(D):
    op = [s for s in range(FIRST, 43) if not D.complete(s)]
    return ("none" if not op else ("the strata " if len(op) > 1 else "the stratum ") + ranges(op)), ""


def open_count(D, s):
    x = D.stratum(s)
    return sum(x["undec"].values()) + sum(x["notrun"].values())


def v_k6_open_counts(D):
    op = [s for s in STRATA if not D.complete(s)]
    if not op:
        return None, "every stratum is complete: the 'complete' variant has no such placeholder"
    parts = []
    for i, s in enumerate(sorted(op)):
        k = open_count(D, s)
        parts.append(f"{n(k)} {'set' if k == 1 else 'sets'} of removed support {s}" if i == 0 else f"{n(k)} of removed support {s}")
    return andlist(parts), ""


def v_k6_p21_clause(D):
    comp = [s for s in (39, 40, 41, 42) if D.complete(s)]
    if not comp:
        return "completed none of the strata 39 to 42", ""
    return ("completed the stratum of removed support " if len(comp) == 1 else "completed the strata of removed support ") + ranges(comp), ""


def v_timeline(D):
    """One sentence per block pass after E21_H's first start (whose start Section 25.9 already gives), and one per driver
    restart, STOP, halt, alert, stall, tail pass, decision or Phase 20 end line, in log order; ends with the driver end."""
    ev = D.events()
    k = next((i for i, (t, x) in enumerate(ev) if x.startswith("start E21_H ")), None)
    if k is None:
        return None, "no start of E21_H in the log"
    gates, last_gate = {}, None
    for l in D.log:                                     # gate lines are JSON without a time stamp; each precedes its block start
        if l.startswith("{") and '"fits"' in l:
            last_gate = json.loads(l)
        m = re.match(r"^(\S+) start (E21_\w+) pass (\d+):", l)
        if m and last_gate:
            gates[(m.group(2), m.group(3))] = last_gate; last_gate = None
    out, open_, last_wait = [], {}, None
    for t, x in ev[k:]:
        m = re.match(r"start (E21_\w+) pass (\d+):.* pool=(\d+)", x)
        if m:
            b, p = m.group(1), m.group(2)
            if (b, p) == ("E21_H", "1"):
                open_[(b, p)] = None                    # Section 25.9 gives this start
                continue
            w = re.search(r" R 6 \d+ (\d+) ", x)
            s = f"{b} pass {p} started at {when(t)} with W = {w.group(1) if w else '?'} and a pool limit of {m.group(3)}"
            g = gates.get((b, p))
            if g:
                s += (f", after a gate that projected {f1(g['projection_h'])} CPU-h with {f1(g['used']['total'])} CPU-h used, "
                      f"{f1(g.get('admitted_h', 0))} admitted and a reserve of {f1(g['reserve_h'])} CPU-h")
            open_[(b, p)] = len(out); out.append(s)
            continue
        m = re.match(r"(E21_\w+) pass (\d+) rc=(\d+)", x)
        if m:
            b, p = m.group(1), m.group(2)
            e = f"ended at {when(t)} with return code {m.group(3)}"
            if open_.get((b, p)) is not None:
                out[open_[(b, p)]] += ", and " + e
            else:
                out.append(f"{b} pass {p} {e}")
            open_.pop((b, p), None)
            continue
        if x.startswith("driver start"):
            out.append(f"The driver was started again at {when(t)}"); last_wait = None
        elif x.startswith("driver end"):
            out.append(f"The driver ended at {when(t, True)}")
        elif x.startswith("waiting for the pool"):
            m = re.match(r"waiting for the pool: (\d+) rows of (.+?) without an ended job", x)
            what = m.group(2) if m else x
            hm = re.match(r"(E21_\w+) \(S(\d\d)\)$", what)
            bl = what.split()
            say = (f"{hm.group(1)} at $s$ = {hm.group(2)}" if hm else
                   ("the blocks " + andlist(bl) if len(bl) > 1 and all(b.startswith("E21_") for b in bl) else what))
            if what != last_wait:                      # the first of a run of hourly waiting lines for the same rows
                k = int(m.group(1)) if m else 0
                out.append(f"At {when(t)} the driver waited for the pool to end its jobs on {k} {'row' if k == 1 else 'rows'} of {say}"
                           if m else f"At {when(t)} the log reads '{x[:120]}'")
            last_wait = what
        elif x.startswith(("free memory", "report written", "phase cap", "pool started", "TC passed", "CTL passed")) or \
                re.match(r"(S\d\d: E21_H undecided|E21_\w+: our compute processes|E21_\w+: waiting \(our)", x):
            continue                                    # routine lines: hourly checks, reports, restart checks, h lines, slot counts
        elif re.search(r"STOP|HALT|ALERT|stall|tail pass|Phase 20 (?:ended|has ended)|decision|amendment|ERROR", x):
            out.append(f"At {when(t)} the log reads '{x[:120]}'")
    for (b, p), i in open_.items():
        if i is not None:
            out[i] += ", and had not ended when the log was read"
    t = " ".join(s[0].upper() + s[1:] + "." for s in out)
    return (t or None), "drafted from driver21.log; read and edit before use (restarts, stops and waits need their reasons)"


def v_failures(D):
    return None, "judgement"


def v_follows(D):
    return None, "judgement"


def facts_failures(D):
    _, out, tail, _ = pool_stats(D) if D.X else (None, collections.Counter(), 0, 0)
    lines = [f"{t} {x[:160]}" for t, x in D.events() if re.search(r"ALERT|HALT|STOP|error|ERROR", x) and not x.startswith("free memory")]
    over = [f"{t} {x[:160]}" for t, x in D.events()
            if (lambda m: m and int(m.group(1)) > int(m.group(2)))(re.search(r"pool jobs (\d+) of (\d+)", x))]
    am = [e.get("method_id") for e in D.L if re.search(r"amend|correct|decision", str(e.get("method_id")), re.I)]
    return dict(log_lines=lines[:40], pool_jobs_above_limit_at_block_start=over, pool_outcomes=dict(out), tail_jobs=tail, report_veto=D.p21.get("veto"),
                report_errors=D.p21.get("errors"), report_events=D.p21.get("events"), ledger_amendments=am)


def facts_follows(D):
    return dict(combined=D.combined(), complete=[s for s in range(FIRST, 43) if D.complete(s)],
                open={s: sum(D.stratum(s)["undec"].values()) + sum(D.stratum(s)["notrun"].values()) for s in STRATA if not D.complete(s)},
                hits=len(D.hits()), report_combined_k6=D.p21.get("combined_k6"))


S38_TEMPLATE = ("no scheme of rank at most 23 (freed products may vanish) and support at most 137 over every field keeps exactly the "
                "supports of the 17 products of R outside any freed sextuple whose supports in R sum to 38 (uncertified UNSAT answers of "
                "one solver with the second-solver checks of PREREG_phase16.md Section 3; 1852 of the representatives rest on Phase 13 "
                "Q3's rows and instrument, 4604 on Phase 20's rows and 19 on Phase 21's rows, the rows of Phase 20 obtained with the "
                "limits of PREREG_phase17.md Section 2 (code SHA-256 d173a4bfecc0c979...) and the 19 rows of Phase 21 with the same "
                "limits, ALL_REFUTED with checked proofs (code SHA-256 07bd5d96226e06c1...); closed: 7 sets closed in Phase 20 of the "
                "cegar class by recorded times, without an agreement check of that class in V20 {SECTION7})")

# id, description prefixes, kind, source, function
SPEC = [
    ("p21.driver_end", ["date and time at which the driver ended", "[p21.driver_end]"], "lookup",
     "driver21.log: time stamp of the last 'driver end' line", v_driver_end),
    ("p21.end_date", ["[p21.end_date]"], "lookup", "driver21.log: date of the last 'driver end' line", v_end_date),
    ("ledger.p21_strata", ["[ledger.p21_strata]"], "lookup", "ledger: the entry number of P21.strata ('entry' field or --entry)", v_entry),
    ("ledger.p21_strata_num", ["[ledger.p21_strata_num]"], "lookup", "as ledger.p21_strata, the number alone", v_entry_num),
    ("p21.timeline", ["start and end times of E21_H and of every later block", "[p21.timeline]"], "template",
     "driver21.log: one sentence per block pass after E21_H's first start ('start X pass N', 'X pass N rc='), with the gate line "
     "before each start (projection_h, used.total, admitted_h, reserve_h), and one per driver restart, STOP, halt, alert, stall, "
     "wait or decision line, ending with the driver end; drafted, then read and edited", v_timeline),
    ("p21.hard", ["for each stratum 39 to 42, the number of known-hard sets decided", "[p21.hard]"], "lookup",
     "report: phase21.hard[s] (sets, decided, undecided, h, c2_mismatch, final) and phase21.folders.E21_H.status.UNSAT", v_hard),
    ("p21.reach", ["which strata kept a reachable statement", "[p21.reach]"], "lookup",
     "report: phase21.hard[s].h; a stratum with h > 0 needs its decision file and ledger entry (judgement)", v_reach),
]
for s in STRATA:
    blk = {42: "E21_S42", 41: "E21_S41", 40: "E21_S40a to c", 39: "E21_S39a to f"}[s]
    SPEC += [
        (f"t3.{s}.run", [f"sets run in {blk}"], "lookup", f"report: strata[{s}].source.p21 plus undecided sets with a Phase 21 row", cell("run", s)),
        (f"t3.{s}.unsat", [f"UNSAT rows at $s$ = {s}"], "lookup", f"report: strata[{s}].status.UNSAT less Q3's {Q3[s][0]}", cell("U", s)),
        (f"t3.{s}.ar", [f"ALL_REFUTED rows with a checked proof at $s$ = {s}"], "lookup",
         f"report: strata[{s}].status.ALL_REFUTED less Q3's {Q3[s][1]} (checked against tiers.checked)", cell("A", s)),
        (f"t3.{s}.undec", [f"undecided sets at $s$ = {s} by reason"], "lookup",
         f"report: strata[{s}].undecided_by_reason, reasons other than 'no row' or 'not run'", cell("undec", s)),
        (f"t3.{s}.notrun", [f"sets of $s$ = {s} not run"], "lookup",
         f"report: strata[{s}].undecided_by_reason, reasons 'no row' or 'not run'", cell("notrun", s)),
        (f"t3.{s}.complete", [f"stratum {s} complete, yes or no"], "lookup", f"report: strata[{s}].complete", cell("complete", s)),
    ]
SPEC += [
    ("p21.table_sentence", ["one sentence on what the table shows", "[p21.table_sentence]"], "template",
     "report: strata[39..42].complete and the undecided counts; read the sentence", v_table_sentence),
    ("p21.tiers", ["for each stratum 39 to 42, the decided representatives in tiers", "[p21.tiers]"], "lookup",
     "report: strata[s].tiers (one_solver, two_solver, checked)", v_tiers),
    ("p21.hits", ["confirm that no SOLVED row of support at most 137 occurred", "[p21.hits]"], "lookup",
     "report: phase21.hit_files, solved_rows, invalid_solved and the top-level hit_files and solved_rows; a hit needs judgement", v_hits),
    ("p21.pool", ["number of jobs, outcomes (checked", "[p21.pool]"], "lookup",
     "xcert.jsonl: the last record of each job (mode, outcome, pass_, proof_size); report: phase21.used.pool", v_pool),
    ("p20.pool_cpu", ["[p20.pool_cpu]"], "lookup",
     "xcert.jsonl: sum of cpu_s of the checked records with q E21_P20 and mode pending, divided by 3600", v_p20_pool),
    ("p21.audit", ["N rows; M re-solved", "[p21.audit]"], "lookup", "report: phase21.section7.audit (after section7.ended)", v_audit),
    ("p21.closures", ["Phase 17's 120 and Phase 20's closures by outcome", "[p21.closures]"], "lookup",
     "report: phase21.section7.closures (by source) and pilot_digest (after section7.ended)", v_closures),
    ("p21.cpu", ["total CPU-h of Phase 21", "[p21.cpu]"], "lookup", "report: phase21.used", v_cpu),
    ("p21.statements", ["the statements issued for the strata 39 to 42", "[p21.statements]"], "template",
     "report: strata[s].statement for complete strata, undecided counts otherwise; the combined statement from the computed "
     "condition (every stratum 27 to 42 complete, stratum 38 through strata[38].phase21_p20, no hit, no veto, no error)", v_statements),
    ("s38.statement", ["[s38.statement]"], "lookup",
     "ledger: P21.strata config.stratum38.statement, else report strata[38].statement; if neither, the notes give a draft from "
     "S38_TEMPLATE (judgement)", v_s38),
    ("k6.complete_ranges", ["[k6.complete_ranges]"], "lookup",
     "report: strata 27 to 42 complete, stratum 38 through phase21_p20; written as ranges, for example '27 to 38, 41 and 42'", v_k6_ranges),
    ("k6.open", ["[k6.open]"], "lookup", "report: the strata 27 to 42 that are not complete, as 'the strata 39 and 40'", v_k6_open),
    ("k6.open_counts", ["[k6.open_counts]"], "lookup", "report: sets without a deciding row in each incomplete stratum 39 to 42, as "
     "'2,882 sets of removed support 39 and 502 of removed support 40'", v_k6_open_counts),
    ("k6.p21_clause", ["[k6.p21_clause]"], "lookup", "report: the strata 39 to 42 that are complete, as 'completed the strata of "
     "removed support 41 and 42'", v_k6_p21_clause),
    ("p21.report", ["[p21.report]"], "lookup", "the --report file: its name under results/ and the first 16 hex digits of its SHA-256", v_report),
    ("p21.failures", ["any failure, error, halt, alert, rejected proof", "[p21.failures]"], "judgement",
     "driver21.log (ALERT, HALT, STOP, stall lines), xcert.jsonl outcomes other than checked, report veto/errors/events, ledger "
     "amendments and corrections; the notes list them", v_failures),
    ("p21.follows", ["one paragraph on what the results of Phases 20 and 21 imply", "[p21.follows]"], "judgement",
     "the outcome as a whole and the recommendation registered in Phase 20; the notes give the facts", v_follows),
]


def find_spec(desc):
    hits = [e for e in SPEC if any(desc.startswith(p) for p in e[1])]
    return hits


def spec_markdown():
    out = ["# Spec of fill_r21.py: placeholder id, source and kind", "",
           "A placeholder @@R21: ...@@ is matched by the beginning of its text to one entry. Kinds: lookup (a value read or computed "
           "from the records), template (a sentence assembled from the records, to be read before use), judgement (never filled; "
           "the notes give the facts).", "", "| id | matched by | kind | source or computation |", "|---|---|---|---|"]
    for i, ps, k, src, _ in SPEC:
        out.append(f"| {i} | {' or '.join(repr(p) for p in ps)} | {k} | {src} |")
    out += ["", "Q3's credited rows per stratum, used to separate Phase 21's rows: " +
            "; ".join(f"{s}: {u} UNSAT and {a} ALL_REFUTED" for s, (u, a) in sorted(Q3.items())) +
            " (strata20_20261208T121628Z.json).", "",
            "Template for the statement of stratum 38 when neither P21.strata nor the report gives it (field class and the Section 7 "
            "clause to be checked): " + S38_TEMPLATE]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--report"); ap.add_argument("--log"); ap.add_argument("--xcert"); ap.add_argument("--ledger", action="append")
    ap.add_argument("--entry", action="append"); ap.add_argument("--out-dir", default="filled"); ap.add_argument("--notes", default="fill_r21_notes.md")
    ap.add_argument("--spec", action="store_true")
    a = ap.parse_args()
    if a.spec:
        sys.stdout.write(spec_markdown()); return 0
    D = Data(a)
    os.makedirs(a.out_dir, exist_ok=True)
    filled, left, unknown, cache = [], [], [], {}
    for f in a.files:
        t = open(f, encoding="utf-8").read()
        def one(m):
            desc = m.group(1); hs = find_spec(desc)
            if len(hs) != 1:
                unknown.append((f, desc[:90], len(hs))); return m.group(0)
            i, _, kind, src, fn = hs[0]
            if i not in cache:
                try:
                    cache[i] = fn(D)
                except Exception as e:                 # a missing field is reported, never guessed
                    cache[i] = (None, f"error: {type(e).__name__}: {e}")
            v, note = cache[i]
            if kind == "judgement" or v is None:
                left.append((os.path.basename(f), i, kind, note or "no value")); return m.group(0)
            filled.append((os.path.basename(f), i, kind, v, note))
            return v
        t2 = PH.sub(one, t)
        open(os.path.join(a.out_dir, os.path.basename(f)), "w", encoding="utf-8", newline="\n").write(t2)
    final = any(x.startswith("driver end") for _, x in D.events()) and bool((D.p21.get("section7") or {}).get("ended"))
    with open(a.notes, "w", encoding="utf-8", newline="\n") as o:
        o.write(f"# fill_r21 notes\n\nReport: {a.report}. {'Final records.' if final else 'Interim records: the driver has not ended or Section 7 has not ended, so the values are provisional.'}\n\n")
        o.write(f"Variant for the final-build edits: {'complete' if D.combined() else 'incomplete'} (combined condition {D.combined()}; "
                f"the report's combined_k6 is {D.p21.get('combined_k6')}).\n\n## Filled\n\n| file | id | kind | value | note |\n|---|---|---|---|---|\n")
        for fi, i, k, v, note in filled:
            o.write(f"| {fi} | {i} | {k} | {v[:160].replace('|', '/')}{'...' if len(v) > 160 else ''} | {note} |\n")
        o.write("\n## Left in place\n\n| file | id | kind | reason |\n|---|---|---|---|\n")
        for fi, i, k, note in left:
            o.write(f"| {fi} | {i} | {k} | {note} |\n")
        if unknown:
            o.write("\n## Placeholders without exactly one spec entry\n\n" + "\n".join(f"{fi}: {d!r} ({c} entries)" for fi, d, c in unknown) + "\n")
        o.write("\n## Facts for the judgement placeholders\n\nFailures: `" + json.dumps(facts_failures(D)) + "`\n\nWhat follows: `" +
                json.dumps(facts_follows(D)) + "`\n\nDraft of the stratum 38 statement if P21.strata gives none: " + S38_TEMPLATE + "\n")
    print(json.dumps(dict(filled=len(filled), left=len(left), unknown=len(unknown), final=final, variant="complete" if D.combined() else "incomplete")))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
