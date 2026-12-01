"""summarize13.py -- counts of one Phase 13 question from its shard files (PREREG_phase13.md, "Reporting").

Usage: python summarize13.py QDIR [OUTDIR]            writes OUTDIR/summary_<UTC time>.json (never overwrites)
       python summarize13.py QDIR --monitor CPU_H     writes QDIR/STOP once the summed CPU of the question reaches CPU_H
                                                      (reads only the shards' cpu_<i>.json files, which include work in
                                                      progress; any failure to read them also writes STOP)
Reports: header consistency; decided freed sets by status; verdicts of all admissible patterns; the field class of the
refutations (stated for the question only when it is complete) and whether it covers characteristics 3, 5 and 7; the
hits (every SOLVED pattern and every HIT file); CPU and wall time; processed (finished with any status, a set that failed
twice included) and decided (UNSAT, ALL_REFUTED or SOLVED) counts; complete = every freed set of the header UNSAT or
ALL_REFUTED, with consistent headers and no conflicting duplicates; the prefix m (the largest m such that every position
of the order below m is processed), with the counts split into the prefix and the rest; every open freed set; skipped
lines."""
import datetime
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

KEYS = ("scheme", "K", "budget", "nshards", "cap", "order_seed", "reps", "sets_file", "sets_sha256", "order_sha256", "code_sha256")
OPEN = ("UNDECIDED", "NOT_EXHAUSTED", "ERROR", "INTERRUPTED", "SOLVED")


def field_class(rows):
    classes, primes = set(), set()
    for r in rows:
        if r["status"] == "ALL_REFUTED":
            for p in r["detail"]:
                classes.add(p["verdict"])
                primes |= set(p.get("excepted_primes", []))
    if "infeasible_Q" in classes:
        text, covers = "rational schemes", {3: False, 5: False, 7: False}
    elif "infeasible_R" in classes:
        text, covers = "real schemes (hence rational schemes)", {3: False, 5: False, 7: False}
    elif "infeasible_char0" in classes:
        text, covers = "fields of characteristic 0", {3: False, 5: False, 7: False}
    elif "infeasible_char0_except" in classes:
        text, covers = "characteristic 0 and every characteristic p except %s" % sorted(primes), {p: p not in primes for p in (3, 5, 7)}
    else:
        text, covers = "every field", {3: True, 5: True, 7: True}
    return text, covers


def block(rows, errs=None):
    errs = errs or {}
    st, pv = {}, {}
    for r in rows:
        st[r["status"]] = st.get(r["status"], 0) + 1
        for p in r.get("detail", []):
            pv[p["verdict"]] = pv.get(p["verdict"], 0) + 1
    text, covers = field_class(rows)
    processed = sum(1 for r in rows if r["status"] not in ("ERROR", "INTERRUPTED") or
                    (r["status"] == "ERROR" and errs.get(tuple(r["freed"]), 0) >= 2))
    return {"processed": processed,
            "decided": sum(st.get(k, 0) for k in ("UNSAT", "ALL_REFUTED", "SOLVED")), "status": st, "pattern_verdicts": pv,
            "field_class_of_refuted_sets": text, "covers_char_of_refuted_sets": covers,
            "open": [{k: r.get(k) for k in ("freed", "status", "patterns", "verdicts", "reason", "error")}
                     for r in rows if r["status"] in OPEN]}


def summarize(qdir):
    from r14x import read_shards
    hdrs, rows, bad = read_shards(qdir)
    params = {json.dumps({k: h.get(k) for k in KEYS}, sort_keys=True) for h in hdrs}
    hp = json.loads(next(iter(params))) if len(params) == 1 else None
    shards = sorted(h.get("shard") for h in hdrs)
    by, conflicts, errs = {}, [], {}
    for r in rows:
        k = tuple(r["freed"])
        if r.get("status") == "ERROR":
            errs[k] = errs.get(k, 0) + 1
        if r.get("status") in ("ERROR", "INTERRUPTED"):
            if k not in by or by[k].get("status") in ("ERROR", "INTERRUPTED"):
                by[k] = r                                  # the latest open row of a set that has no final row
            continue
        if k in by and by[k].get("status") not in ("ERROR", "INTERRUPTED"):
            a, b = by[k], r
            if (a["status"], a.get("patterns"), a.get("verdicts")) != (b["status"], b.get("patterns"), b.get("verdicts")):
                conflicts.append(list(k))
            continue
        by[k] = r
    final = list(by.values())

    def processed(r):
        return r.get("status") not in ("ERROR", "INTERRUPTED") or (r.get("status") == "ERROR" and errs.get(tuple(r["freed"]), 0) >= 2)
    done_pos = {r.get("order_pos") for r in final if processed(r)}
    m = 0
    while m in done_pos:
        m += 1
    reps = hp["reps"] if hp else None
    done_idx = {r.get("rep_index") for r in final if processed(r)}
    missing = sorted(set(range(reps)) - done_idx) if reps is not None else None
    good = sum(1 for r in final if r["status"] in ("UNSAT", "ALL_REFUTED"))
    complete = bool(hp) and shards == list(range(hp["nshards"])) and not conflicts and reps == good and not missing
    hits = [{"freed": r["freed"], "support": p.get("scheme_support"), "valid": p.get("valid"), "products_nonzero": p.get("products_nonzero")}
            for r in final for p in r.get("detail", []) if p.get("verdict") == "SOLVED"]
    hit_files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(qdir, "HIT_*.json")))
    cpu_files = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(qdir, "cpu_*.json")))
    allb = block(final, errs)
    statement = {"field_class": allb["field_class_of_refuted_sets"], "covers_char": allb["covers_char_of_refuted_sets"]} if complete \
        else {"field_class": "n/a (question not complete)", "covers_char": None}
    return {"qdir": os.path.basename(os.path.normpath(qdir)), "params": hp, "headers_consistent": len(params) == 1,
            "statement": statement,
            "shards_with_header": shards, "skipped_lines": bad, "all": allb,
            "prefix_is_seeded_sample": bool(hp) and hp.get("order_seed") is not None,
            "prefix": block([r for r in final if r.get("order_pos") is not None and r["order_pos"] < m], errs),
            "beyond_prefix": block([r for r in final if r.get("order_pos") is not None and r["order_pos"] >= m], errs),
            "sample_prefix_m": m, "complete": complete, "missing_count": len(missing) if missing is not None else None,
            "missing_rep_index": missing[:5000] if missing is not None else None, "conflicting_duplicates": conflicts,
            "hits": hits, "hit_files": hit_files,
            "cpu_h_rows": round(sum(r.get("cpu_s", 0) for r in rows) / 3600, 3), "cpu_h_shards": round(cpu_files / 3600, 3),
            "wall_h_summed": round(sum(r.get("wall_s", 0) for r in final) / 3600, 3),
            "xchecks": {x: sum(1 for r in final if r.get("xcheck_glucose4_noredundant") == x)
                        for x in sorted({r.get("xcheck_glucose4_noredundant") for r in final if r.get("xcheck_glucose4_noredundant")})}}


def monitor(q, cap_h):
    """Fail-safe CPU cap: sums the shards' cpu files; a missing or unreadable file, or any error, also writes STOP."""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        files = glob.glob(os.path.join(q, "cpu_*.json"))
        total = sum(json.load(open(f))["cpu_s"] for f in files) / 3600
        if total >= cap_h:
            open(os.path.join(q, "STOP"), "w").write("CPU cap %s h reached at %s\n" % (cap_h, now))
        print(json.dumps({"cpu_h": round(total, 3), "files": len(files), "at": now}))
    except Exception as e:
        open(os.path.join(q, "STOP"), "w").write("monitor could not read the CPU files at %s: %r\n" % (now, e))
        print(json.dumps({"error": repr(e)[:200], "at": now}))


if __name__ == "__main__":
    q = sys.argv[1]
    if len(sys.argv) > 3 and sys.argv[2] == "--monitor":
        monitor(q, float(sys.argv[3]))
    else:
        S = summarize(q)
        outdir = sys.argv[2] if len(sys.argv) > 2 else q
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = os.path.join(outdir, "summary_%s.json" % stamp)
        if os.path.exists(path):
            raise SystemExit("summary exists: " + path)
        with open(path, "w") as f:
            f.write(json.dumps(S, indent=1) + "\n")
        print(json.dumps({"processed": S["all"]["processed"], "decided": S["all"]["decided"], "status": S["all"]["status"],
                          "complete": S["complete"], "m": S["sample_prefix_m"], "hits": S["hits"], "hit_files": S["hit_files"],
                          "cpu_h": S["cpu_h_shards"], "statement": S["statement"], "path": path}))
