
"""Build the P21.strata ledger fragment from Phase 21's final report.
Usage: python frag_p21_strata.py REPORT.json REPORT_REL_PATH XCERT_SUMMARY.json DRIVER_TIMES.json S38_STATEMENT.txt OUT.jsonl"""
import json, sys, hashlib
rep, rel, xs, dt, s38f, out = sys.argv[1:7]
R = json.load(open(rep, encoding="utf-8")); P = R["phase21"]
X = json.load(open(xs, encoding="utf-8")); T = json.load(open(dt, encoding="utf-8"))
s38 = open(s38f, encoding="utf-8").read().strip()
sha = hashlib.sha256(open(rep, "rb").read()).hexdigest()
def ent(s):
    e = R["strata"][str(s)]
    und = {k: dict(sets=v["sets"], list=v["list"]) for k, v in (e.get("undecided_by_reason") or {}).items()}
    return dict(representatives=e["representatives"], status=e["status"], source=e.get("source"), tiers=e.get("tiers"),
                complete=e["complete"], field_class=e.get("field_class"), statement=e.get("statement"), undecided=und)
strata = {str(s): ent(s) for s in (42, 41, 40, 39)}
p20 = R["strata"]["38"].get("phase21_p20", {})
folders = {b: dict(rows=v.get("rows"), status=v.get("status"), cpu_h_shards=v.get("cpu_h_shards"), clean=v.get("clean"),
                   stopped_at_cap=v.get("stopped_at_cap"), hit_files=v.get("hit_files"))
           for b, v in P["folders"].items()}
complete = sorted(int(s) for s, v in R["strata"].items() if v.get("complete"))
s38_closed = bool(p20.get("all_phase20_undecided_now_decided"))
combined = all(R["strata"][str(s)].get("complete") for s in range(27, 43) if s != 38) and s38_closed
hits = bool(P["hit_files"] or P["solved_rows"])
E = dict(track="history", method_id="P21.strata",
  algorithm="Phase 21 result: the certified exhaustion of strata 39 to 42 (E21_H, E21_S42, E21_S41, E21_S40a to c, E21_S39a to f), the certification of Phase 20's 19 undecided sets of stratum 38 (E21_P20), the 2 % audit of UNSAT rows and the pool checks of the earlier closures (Section 7); final report of summarize21.py written when the driver ended",
  principle="PREREG_phase21.md Sections 4, 6 and 7: a stratum is complete when every representative has a deciding row (UNSAT, or ALL_REFUTED with checked proofs) and no control fails; E21_P20's decided sets are reported with Phase 20's rows of stratum 38, whose statement then follows Phase 20 Section 7's conditions with Phase 21's rows added; a sat outcome in the audit or the closures, or a pilot digest difference, withholds every statement",
  start="R", independent=False,
  outcome=("hit" if hits else ("all_strata_27_42_decided_no_hit" if combined else "no_hit_strata_open")), verified=not hits and not P["veto"] and not P["errors"],
  config=dict(report=rel, report_sha256=sha, code_sha256=P["code_sha256"], manifest21_sha256=P["manifest21_sha256"],
    driver=T, used_cpu_h=P["used"], cap_h=8000, blocks=folders, pool=X,
    hard={s: dict(sets=v["sets"], decided=v["decided"], h=v["h"]) for s, v in P["hard"].items()},
    strata=strata,
    stratum38=dict(phase20_undecided=p20.get("phase20_undecided"), decided_in_phase21=len(p20.get("decided", [])),
                   undecided_after_phase21=p20.get("undecided"), tiers=p20.get("tiers"), all_now_decided=s38_closed,
                   statement=s38),
    section7=P["section7"], veto=P["veto"], errors=P["errors"], hits=P["hit_files"], solved_rows=P["solved_rows"],
    conflicts=P["conflicts"], invalid_solved=P["invalid_solved"], events=P["events"], pool_halt=P["pool_halt"],
    complete_strata=complete, report_combined_k6=P["combined_k6"], combined_k6_with_stratum38_closed=combined),
  notes=("No hit: no scheme of support at most 137 was found. " if not hits else "A HIT IS RECORDED; see hits. ") +
        ("Every stratum from 27 to 42 is decided, so no scheme of rank at most 23 and support at most 137 keeps exactly the supports of 17 of R's products (the combined statement for six freed products). " if combined else
         "Strata not complete: " + ", ".join(str(s) for s in range(27, 43) if str(s) in R["strata"] and not R["strata"][str(s)].get("complete") and not (s == 38 and s38_closed)) + ". ") +
        "The report's combined_k6 flag reads stratum 38 through Phase 20's entry, which stays incomplete; combined_k6_with_stratum38_closed adds E21_P20's rows as PREREG_phase21.md Section 7 provides.")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(E, ensure_ascii=False) + "\n")
print(E["outcome"], complete, combined)
