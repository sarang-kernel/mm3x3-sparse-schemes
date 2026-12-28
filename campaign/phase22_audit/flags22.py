"""flags22.py (28 Dec 2026): machine-readable register of the 18 validation flags of the six-product search.
Usage: python flags22.py CAMPAIGN OUT.json
A flag is a closed row with cores whose recorded times fall outside the validation rule of its stratum:
  Phase 17 (E17_T, E17_S35, E17_S36): every cored row must be in the second-solver class (time after core generation
    > 3600 s, so a second solver re-derived it) ; rows in neither class, and the row also in the cegar class, are flagged.
  Phase 20 (E20_*) and Phase 21 completions of stratum 38 (E21_P20): a cored row whose core-generation (cegar) time
    exceeds the old CEGAR_TIME_LIMIT of 6000 s is flagged.
For each flag: freed set, block, rule, logged times, final-formula certificate (Phase 21 xcert records, any mode), and
the step the certificate does not cover (core generation is never re-checked by an LRAT check of the core-closed CNF)."""
import json, os, sys
C, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(C, "phase21_cert")); sys.path.insert(0, os.path.join(C, "phase20_strata"))
import summarize21 as S21
S20 = S21.S20
recs = S21.records(os.path.join(C, "phase21_cert", "cert"))
bykey = {}
for job, att in recs.items():
    bykey.setdefault(job.split(":")[2], []).append((job, att[-1]))


def cert_of(k):
    out = []
    for job, last in bykey.get(k, []):
        out.append(dict(job=job, outcome=last.get("outcome"), attempt=last.get("attempt")))
    return out


flags = []
for q in ("E17_T", "E17_S35", "E17_S36"):
    for F, r in S20.rows20(os.path.join(C, "phase17_cores"), q).items():
        if r.get("status") not in ("UNSAT", "ALL_REFUTED") or not r.get("cores"):
            continue
        cls = S20.classes_of(r)
        if cls == [S20.SECOND]:
            continue
        flags.append(dict(phase=17, block=q, F=F, r=r, cls=cls or ["neither"],
                          rule="cored row must be in the second-solver class (time after core generation > 3600 s)",
                          unresolved="core generation not independently re-derived (no second solver)" if not cls
                          else "core generation exceeded the 6000 s cegar limit; second solver re-derived the refutation"))
for base, qs in (("phase20_cores", ("E20_CAL", "E20_S37", "E20_S38")), ("phase21_cores", ("E21_P20",))):
    for q in qs:
        for F, r in S20.rows20(os.path.join(C, base), q).items():
            st = r.get("status_if_certified") if r.get("reason") == "certificate_pending" else r.get("status")
            if st not in ("UNSAT", "ALL_REFUTED") or not r.get("cores"):
                continue
            cls = S20.classes_of(r)
            if S20.CEGAR not in cls:
                continue
            flags.append(dict(phase=20 if base == "phase20_cores" else 21, block=q, F=F, r=r, cls=cls,
                              rule="cegar (core-generation) time must not exceed 6000 s",
                              unresolved="cores generated past the registered time limit; cores not independently verified"))
rows = []
for f in flags:
    r, k = f["r"], ",".join(map(str, f["F"]))
    rows.append(dict(key=k, phase=f["phase"], block=f["block"], status=r.get("status_if_certified") or r.get("status"),
                     cores=r.get("cores"), cegar_s=r.get("cegar_s"), wall_s=r.get("wall_s"),
                     time_after_cegar_s=S20.time_after_cegar(r), classes=f["cls"], rule=f["rule"],
                     final_formula_certificate=cert_of(k), unresolved_step=f["unresolved"]))
rows.sort(key=lambda x: (x["phase"], x["block"], x["key"]))
summ = {}
for x in rows:
    summ["%s:%s" % (x["phase"], "+".join(x["classes"]))] = summ.get("%s:%s" % (x["phase"], "+".join(x["classes"])), 0) + 1
json.dump(dict(n=len(rows), by_phase_class=summ, thresholds=dict(second_solver_s=S20.OLD_XCORE, cegar_s=S20.OLD_CEGAR),
               flags=rows), open(OUT, "w"), indent=1)
print(json.dumps(dict(n=len(rows), by_phase_class=summ)))
for x in rows:
    print(x["phase"], x["block"], x["key"], x["status"], x["cegar_s"], x["time_after_cegar_s"], [c["outcome"] for c in x["final_formula_certificate"]])
