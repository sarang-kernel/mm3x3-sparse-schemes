"""summarize14.py -- reports of Phase 14 (PREREG_phase14.md Section 5).

  python summarize14.py lib PREFIX OUT.json        aggregate the library questions PREFIX<name> (L3_ or L4_) over
                                                   library/library.json: per pattern the final statuses (as
                                                   summarize13), complete or not, cores, residual patterns, patterns
                                                   seen, certificate errors and time-outs, second-solver answers, field
                                                   class and hits; in all: patterns complete, not started, open sets, hits.
  python summarize14.py merge P13QDIR CQDIR OUT.json   is the Phase 13 question P13QDIR complete together with its C run
                                                   CQDIR?  The representatives are recomputed from P13QDIR's header (SHA
                                                   checked); each needs a final UNSAT or ALL_REFUTED row in P13QDIR or,
                                                   failing that, in CQDIR (whose headers must agree in scheme, K and
                                                   budget and whose sets SHA must match its sets file); no SOLVED row;
                                                   every row closed with cores re-solved UNSAT; field class over both.
A pattern (or a merged question) is complete if every freed set of its header has a final row UNSAT or ALL_REFUTED
(summarize13's rule) and every ALL_REFUTED row closed with cores has the second-solver answer UNSAT.  Its field class is summarize13.field_class over all its final ALL_REFUTED rows: 'every field'
only if every refutation (cores included) is infeasible_all_fields."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase13_patterns"))
sys.path.insert(0, HERE)
import summarize13 as S13  # noqa: E402
from r14x import read_shards  # noqa: E402

DECIDED = ("UNSAT", "ALL_REFUTED")


CONFLICTS = {}   # question folder -> freed sets with conflicting duplicate final rows (filled by final_rows)


def final_rows(qdir):
    """The final row of each freed set, by summarize13's rule (a later final row does not replace an earlier one; an
    ERROR or INTERRUPTED row stands only if the set has no final row)."""
    hdrs, rows, bad = read_shards(qdir)
    by = {}
    CONFLICTS[qdir] = []
    for r in rows:
        k = tuple(r["freed"])
        if r.get("status") in ("ERROR", "INTERRUPTED"):
            if k not in by or by[k].get("status") in ("ERROR", "INTERRUPTED"):
                by[k] = r
            continue
        if k in by and by[k].get("status") not in ("ERROR", "INTERRUPTED"):
            a = by[k]                                      # summarize13's test of conflicting duplicate final rows
            if (a["status"], a.get("patterns"), a.get("verdicts")) != (r["status"], r.get("patterns"), r.get("verdicts")):
                CONFLICTS[qdir].append(list(k))
            continue
        by[k] = r
    return hdrs, by, bad


def pattern_report(qdir):
    S = S13.summarize(qdir)
    hdrs, by, _ = final_rows(qdir)
    rows = list(by.values())
    tot = lambda key: sum((r.get(key) or 0) for r in rows)
    xc = {}
    for r in rows:
        if r.get("xcheck_cores") is not None:
            xc[r["xcheck_cores"]] = xc.get(r["xcheck_cores"], 0) + 1
    no_x = sum(1 for r in rows if (r.get("cores") or 0) > 0 and r["status"] == "ALL_REFUTED" and r.get("xcheck_cores") != "UNSAT")
    return dict(qdir=os.path.basename(qdir), complete=S["complete"] and no_x == 0, statement=S["statement"] if no_x == 0 else
                {"field_class": "n/a (a row closed with cores lacks the second-solver answer UNSAT)", "covers_char": None},
                core_rows_without_second_solver_unsat=no_x, status=S["all"]["status"],
                processed=S["all"]["processed"], reps=(S["params"] or {}).get("reps"), cores=tot("cores"), residual=tot("residual"),
                patterns_seen=tot("patterns_seen"), cert_errors=tot("cert_errors"), cert_timeouts=tot("cert_timeouts"),
                xcheck_cores=xc, xchecks_unsat_sample=S.get("xchecks"), open=S["all"]["open"], hits=S["hits"], cpu_h=S["cpu_h_shards"])


def lib(prefix, outp):
    names = sorted(json.load(open(os.path.join(HERE, "library", "library.json"))))
    reps, missing = [], []
    for n in names:
        q = os.path.join(HERE, prefix + n)
        if not glob.glob(os.path.join(q, "shard_*.jsonl")):
            missing.append(n)
            continue
        reps.append(dict(name=n, **pattern_report(q)))
    comp = [r for r in reps if r["complete"]]
    classes = sorted({r["statement"]["field_class"] for r in comp})
    out = dict(prefix=prefix, library_patterns=len(names), started=len(reps), complete=len(comp), not_started=missing,
               incomplete=[r["name"] for r in reps if not r["complete"]], field_classes_of_complete=classes,
               freed_sets=sum(r["processed"] for r in reps), cores=sum(r["cores"] for r in reps), residual=sum(r["residual"] for r in reps),
               cert_errors=sum(r["cert_errors"] for r in reps), cert_timeouts=sum(r["cert_timeouts"] for r in reps),
               hits=[dict(name=r["name"], **h) for r in reps for h in r["hits"]],
               open=[dict(name=r["name"], **o) for r in reps for o in r["open"]], cpu_h=round(sum(r["cpu_h"] for r in reps), 3), patterns=reps)
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("prefix", "library_patterns", "started", "complete", "field_classes_of_complete", "freed_sets",
                                          "cores", "residual", "cert_errors", "cert_timeouts", "cpu_h")}), "hits", len(out["hits"]), "open", len(out["open"]))


def representatives(qdir, h):
    """The freed sets of a header, recomputed as r14x.run computes them and checked against the header's sets SHA-256."""
    import hashlib
    import r14c
    X = r14c.X
    s = X.load_txt(X.SCHEMES[h["scheme"]])
    if h.get("sets_file"):
        reps = [tuple(x) for x in json.load(open(os.path.join(qdir, "..", h["sets_file"])))]
    else:
        reps = [tuple(x) for x in X.SR.orbit_reps(h["K"], X.automorphisms_checked(s))]
    assert hashlib.sha256(json.dumps(reps).encode()).hexdigest() == h["sets_sha256"], "representatives differ from the header"
    return reps


def merge(p13q, cq, outp):
    """Completeness of Phase 13 question P13Q together with its C question CQ (PREREG_phase14.md Section 2)."""
    import hashlib
    h13, by13, _ = final_rows(p13q)
    p13 = {json.dumps({k: h.get(k) for k in S13.KEYS}, sort_keys=True) for h in h13}
    assert len(p13) == 1, "Phase 13 headers differ"
    hp = json.loads(next(iter(p13)))
    import r14c as _r
    assert hp.get("code_sha256") == _r.P13_GATE_CODE_SHA, "Phase 13 headers do not carry the gated Phase 13 code SHA-256"
    reps = representatives(p13q, h13[0])
    shards13 = sorted(h.get("shard") for h in h13)
    c_ok, c_note = True, []
    byc, hcp = {}, {}
    if os.path.isdir(cq) and glob.glob(os.path.join(cq, "shard_*.jsonl")):
        hc, byc, _ = final_rows(cq)
        pc = {json.dumps({k: h.get(k) for k in S13.KEYS}, sort_keys=True) for h in hc}
        if len(pc) != 1:
            c_ok, c_note = False, c_note + ["C headers differ"]
        hcp = json.loads(next(iter(pc)))
        for k in ("scheme", "K", "budget"):
            if hcp.get(k) != hp.get(k):
                c_ok, c_note = False, c_note + ["C header %s differs" % k]
        sets_file = os.path.join(cq, "..", hcp["sets_file"]) if hcp.get("sets_file") else None
        want = hashlib.sha256(json.dumps([tuple(x) for x in json.load(open(sets_file))]).encode()).hexdigest() if sets_file else None
        if hcp.get("sets_sha256") != want:
            c_ok, c_note = False, c_note + ["C sets SHA-256 differs from its sets file"]
        if sorted(h.get("shard") for h in hc) != list(range(hcp["nshards"])):
            c_ok, c_note = False, c_note + ["C shards without header"]
        if CONFLICTS.get(cq):
            c_ok, c_note = False, c_note + ["C run has conflicting duplicate final rows"]
    decided, from_c, undecided, hits = [], 0, [], []
    for fr in reps:
        r13, rc = by13.get(fr), byc.get(fr)
        if r13 is not None and r13["status"] == "SOLVED":
            hits.append(dict(freed=list(fr), run="phase13"))
        if rc is not None and rc["status"] == "SOLVED":
            hits.append(dict(freed=list(fr), run="C"))
        if r13 is not None and r13["status"] in DECIDED:
            decided.append(r13)
        elif rc is not None and rc["status"] in DECIDED and c_ok:
            decided.append(rc)
            from_c += 1
        else:
            undecided.append(dict(freed=list(fr), p13=r13["status"] if r13 else None, c=rc["status"] if rc else None))
    no_xcheck = sum(1 for r in decided if (r.get("cores") or 0) > 0 and r.get("xcheck_cores") != "UNSAT")
    complete = (not undecided and not hits and c_ok and no_xcheck == 0 and shards13 == list(range(hp["nshards"]))
                and not CONFLICTS.get(p13q))
    text, covers = S13.field_class([r for r in decided if r["status"] == "ALL_REFUTED"])
    out = dict(p13=os.path.basename(os.path.normpath(p13q)), c=os.path.basename(os.path.normpath(cq)), reps=len(reps),
               decided_in_p13=len(decided) - from_c, decided_in_c=from_c, undecided_count=len(undecided), undecided=undecided[:2000],
               hits=hits, c_run_consistent=c_ok, c_notes=c_note, core_rows_without_second_solver_unsat=no_xcheck,
               p13_code_sha256=hp.get("code_sha256"), c_code_sha256=(hcp.get("code_sha256") if byc else None),
               p13_conflicting_duplicates=CONFLICTS.get(p13q, []), complete=complete,
               field_class=text if complete else "n/a (not complete)", covers_char=covers if complete else None)
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("p13", "c", "reps", "decided_in_p13", "decided_in_c", "undecided_count", "complete", "field_class")}))


if __name__ == "__main__":
    import r14c as _r
    _r.install()
    if sys.argv[1] == "lib":
        lib(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
