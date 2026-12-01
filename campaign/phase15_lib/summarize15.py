"""summarize15.py -- reports of Phase 15 (PREREG_phase15.md, Section 5).  Question folders are read from
../phase14_cores of this file's tree.

  python summarize15.py hits PREFIX OUT.json   for the budget-138 questions (PREFIX B3_ or B4_): every library pattern
                                               that has a question folder PREFIX<name>; per pattern the summarize13
                                               counts, every SOLVED pattern of a final row classified by its canonical
                                               pattern key (R's pattern, the support-139 pattern, or new) after an exact
                                               re-check of its scheme, and the B statement (below); in all: patterns
                                               B-complete, the new hits, the contradictions.  Exit 2 if there is a
                                               contradiction, 0 otherwise.
  python summarize15.py alert PREFIX           exit 3 if a HIT file exists in a folder PREFIX<name> (for L5_: a scheme
                                               of support at most 137), 0 if not; the hit files are printed.

A pattern is B-complete when summarize13 finds consistent headers, every shard, no conflicting duplicate final rows and
no missing representative; every final row is UNSAT, ALL_REFUTED or SOLVED; every SOLVED row is 'R only' (its enumeration
was exhausted, cap_reason None; each of its SOLVED patterns has a scheme that passes t2core.valid_exact, has support equal
to the budget and lies on R's pattern, that is, has R's canonical key under the pattern maps; and each other pattern of
the row has a refutation verdict); and every row with cores has the second-solver answer UNSAT.
Its field class is summarize13's rule applied to the ALL_REFUTED rows and to the refuted patterns of the SOLVED rows.
A contradiction is a SOLVED scheme that fails the exact re-check, has a support other than the budget (a support below 138
would contradict ledger entries 604 and 605, complete for all 142 patterns at k = 3 and 4), or lies on the support-139
pattern.  Each hit record carries products_nonzero (a scheme of rank below 23 cannot lie on R's pattern and is 'new').
  python summarize15.py check QDIR BUDGET      exit 3 if a HIT file of QDIR holds a scheme whose support is below BUDGET
                                               or which fails the exact re-check, else 4 if one lies on a pattern other
                                               than R's (each printed), 0 otherwise: the per-pattern check of the driver.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P14 = os.path.join(os.path.dirname(HERE), "phase14_cores")
sys.path.insert(0, P14)
import r14c  # noqa: E402  (puts ../phase13_patterns and the Phase 11 track-2 code on the path)

r14c.install()
X = r14c.X
import summarize13 as S13  # noqa: E402
import summarize14 as S14  # noqa: E402
from t2core import from_hill, valid_exact, support  # noqa: E402

REFUTED = ("infeasible_all_fields", "infeasible_char0_except", "infeasible_char0", "infeasible_R", "infeasible_Q")


def known_keys():
    return {name: X.SR.canon_key(X.pattern(X.load_txt(X.SCHEMES[name]))) for name in ("R", "S139")}


def pattern_b(qdir, K):
    S = S13.summarize(qdir)
    hdrs, by, _ = S14.final_rows(qdir)
    hp = S["params"] or {}
    rows = list(by.values())
    sets = {"R_only": 0, "new": 0, "open": 0, "capped": 0}
    hits, contra, synth = [], [], []
    for r in rows:
        if r["status"] != "SOLVED":
            continue
        solved = [p for p in r.get("detail", []) if p.get("verdict") == "SOLVED"]
        others = [p for p in r.get("detail", []) if p.get("verdict") != "SOLVED"]
        budget = r.get("budget", hp.get("budget"))
        kinds, bad = [], False
        for p in solved:
            x = from_hill(p["scheme"])
            ok, sup = valid_exact(x) is True, support(x)
            k = X.SR.canon_key(X.pattern(x))
            kind = "R" if k == K["R"] else ("S139" if k == K["S139"] else "new")
            kinds.append(kind)
            h = dict(freed=r["freed"], kind=kind, support=sup, valid=ok, products_nonzero=p.get("products_nonzero"),
                     key=None if kind != "new" else str(k))
            hits.append(h)
            if not ok or sup != budget or kind == "S139":
                contra.append(h); bad = True
        if r.get("cap_reason"):
            sets["capped"] += 1
        if "new" in kinds:
            sets["new"] += 1
        elif (kinds and all(k == "R" for k in kinds) and not bad and not r.get("cap_reason")
              and all(p.get("verdict") in REFUTED for p in others)):
            sets["R_only"] += 1
        else:
            sets["open"] += 1
        synth.append({"status": "ALL_REFUTED", "detail": others})
    good = sum(1 for r in rows if r["status"] in ("UNSAT", "ALL_REFUTED"))
    no_x = sum(1 for r in rows if (r.get("cores") or 0) > 0 and r.get("xcheck_cores") != "UNSAT")
    complete = (bool(hp) and S["headers_consistent"] and S["shards_with_header"] == list(range(hp["nshards"]))
                and not S["conflicting_duplicates"] and S["missing_count"] == 0 and good + sets["R_only"] == hp["reps"]
                and sets["new"] == 0 and sets["open"] == 0 and no_x == 0 and not contra)
    fc, covers = S13.field_class([r for r in rows if r["status"] == "ALL_REFUTED"] + synth)
    k_ = hp.get("K")
    statement = None
    if complete:
        scope = "over every field" if fc == "every field" else f"(field class: {fc})"
        statement = (f"every scheme of rank at most 23 (freed products may vanish) and support at most {hp.get('budget')} {scope} that keeps "
                     f"the supports of any {23 - k_} products of this pattern has R's support pattern (up to the pattern maps)"
                     if sets["R_only"] else
                     f"no scheme of rank at most 23 (freed products may vanish) and support at most {hp.get('budget')} {scope} keeps "
                     f"the supports of any {23 - k_} products of this pattern")
    return dict(qdir=os.path.basename(qdir), b_complete=complete, statement=statement, params={k: hp.get(k) for k in ("K", "budget", "nshards", "code_sha256")},
                field_class=fc if complete else "n/a (not B-complete)",
                covers_char=covers if complete else None, reps=hp.get("reps"), status=S["all"]["status"], solved_sets=sets,
                hits_by_kind={k: sum(1 for h in hits if h["kind"] == k) for k in ("R", "S139", "new")},
                new_hits=[h for h in hits if h["kind"] == "new"], contradictions=contra, rows_with_cores_without_xcheck_unsat=no_x,
                cores=sum((r.get("cores") or 0) for r in rows), open=S["all"]["open"] if not complete else [],
                cpu_h=S["cpu_h_shards"], hit_files=S["hit_files"])


def hits(prefix, outp):
    names = sorted(json.load(open(os.path.join(P14, "library", "library.json"))))
    K = known_keys()
    reps = [dict(name=n, **pattern_b(os.path.join(P14, prefix + n), K)) for n in names
            if glob.glob(os.path.join(P14, prefix + n, "shard_*.jsonl"))]
    started = {r["name"] for r in reps}
    out = dict(prefix=prefix, library_patterns=len(names), started=len(reps), not_started=[n for n in names if n not in started],
               b_complete=sum(1 for r in reps if r["b_complete"]), not_b_complete=[r["name"] for r in reps if not r["b_complete"]],
               field_classes=sorted({r["field_class"] for r in reps if r["b_complete"]}),
               patterns_with_R_hits=[r["name"] for r in reps if r["hits_by_kind"]["R"]],
               new_hits=[dict(name=r["name"], **h) for r in reps for h in r["new_hits"]],
               contradictions=[dict(name=r["name"], **h) for r in reps for h in r["contradictions"]],
               freed_sets=sum(sum(r["status"].values()) for r in reps), cpu_h=round(sum(r["cpu_h"] for r in reps), 3), patterns=reps)
    with open(outp, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: (out[k] if not isinstance(out[k], list) or len(out[k]) < 20 else len(out[k]))
                      for k in ("prefix", "library_patterns", "started", "b_complete", "field_classes", "patterns_with_R_hits",
                                "new_hits", "contradictions", "freed_sets", "cpu_h")}))
    return 2 if out["contradictions"] else 0


def check(qdir, budget, K=None):
    K = K or known_keys()
    bad, new = [], []
    for f in sorted(glob.glob(os.path.join(qdir, "HIT_*.json"))):
        for line in open(f):
            if not line.strip():
                continue
            h = json.loads(line)
            x = from_hill(h["scheme"])
            ok, sup = valid_exact(x) is True, support(x)
            if not ok or sup < budget:
                bad.append(("BAD", os.path.basename(f), sup, ok))
            elif X.SR.canon_key(X.pattern(x)) != K["R"]:
                new.append(("NEW", os.path.basename(f), sup, ok))
    for b in bad + new:
        print(*b)
    return 3 if bad else (4 if new else 0)


def alert(prefix):
    fs = sorted(glob.glob(os.path.join(P14, prefix + "*", "HIT_*.json")))
    for f in fs:
        print(os.path.relpath(f, P14))
    return 3 if fs else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "hits":
        sys.exit(hits(a[1], a[2]))
    if len(a) == 2 and a[0] == "alert":
        sys.exit(alert(a[1]))
    if len(a) == 3 and a[0] == "check":
        sys.exit(check(a[1], int(a[2])))
    print(__doc__)
    sys.exit(2)
