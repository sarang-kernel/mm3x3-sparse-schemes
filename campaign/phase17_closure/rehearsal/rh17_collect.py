"""rh17_collect.py -- collects the Phase 17 rehearsals R1 to R4 into rehearsal/rehearsal17.json (PREREG_phase17.md
Section 5; not credited).  Run from campaign/phase17_closure/rehearsal after rh17.sh has ended.
R2: the memory rule (64 x 1.5 x peak <= a quarter of the node's memory).  R3: run-to-run equality of RH_R3a and RH_R3b
(status, patterns, cores), and each run's status against Phase 16's row, reported separately.  R4: the limits read from
the two scaled copies, and a flag per row (UNDECIDED, a reason string carrying the constant in force, returned by
reason_of)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(C, "phase13_patterns")); sys.path.insert(0, os.path.join(C, "phase14_cores"))
sys.path.insert(0, os.path.join(HERE, ".."))
import summarize14 as S14
import summarize17 as S17


def rows(qdir):
    return S14.final_rows(qdir)[1] if os.path.isdir(qdir) else {}


def brief(r):
    return dict(status=r["status"], reason=r.get("reason"), patterns=r.get("patterns"), cores=r.get("cores"),
                xcheck_cores=r.get("xcheck_cores"), cegar_s=r.get("cegar_s"), wall_s=r.get("wall_s"),
                time_after_cegar_s=S17.time_after_cegar(r), cpu_h=round((r.get("cpu_s") or 0) / 3600, 3),
                reason_of=S17.reason_of(r), label17=None if S17.decided(r) else S17.label17(r))


ctl = json.load(open(os.path.join(C, "phase17_cores", "controls.json")))
out = {"R1": dict(all_ok=ctl.get("all_ok"), code_sha256=ctl.get("code_sha256"),
                  failed=[k for k, v in (ctl.get("ok") or {}).items() if not v])}
reh = os.path.join(C, "phase17_rehearsal")
r2 = rows(os.path.join(reh, "RH_R2"))
mp = os.path.join(reh, "RH_R2", "mem_peak.json")
mem = json.load(open(mp)) if os.path.exists(mp) else None
node_gib = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal:")).split()[1]) / 1048576
rule = None if mem is None else dict(node_memory_gib=round(node_gib, 1), workers=64, factor=1.5,
                                     need_gib=round(64 * 1.5 * mem["peak_rss_gib"], 1), limit_gib=round(node_gib / 4, 1),
                                     ok=64 * 1.5 * mem["peak_rss_gib"] <= node_gib / 4)
out["R2"] = dict(rows={",".join(map(str, F)): brief(r) for F, r in r2.items()}, memory=mem, memory_rule=rule)
p16 = {}
for name in ("E16_T", "E16_XT", "E16_S35"):
    p16.update({F: (name, r) for F, r in rows(os.path.join(C, "phase14_cores", name)).items()})
r3 = {}
for q in ("RH_R3a", "RH_R3b"):
    for F, r in rows(os.path.join(reh, q)).items():
        r3.setdefault(",".join(map(str, F)), {})[q] = brief(r)
for k in r3:
    F = tuple(map(int, k.split(",")))
    if F in p16:
        r3[k]["phase16"] = dict(folder=p16[F][0], **brief(p16[F][1]))
    runs = [r3[k][q] for q in ("RH_R3a", "RH_R3b") if q in r3[k]]
    r3[k]["run_to_run_equal"] = len(runs) == 2 and len({(v["status"], v["patterns"], v["cores"]) for v in runs}) == 1
    r3[k]["status_equal_phase16"] = ("phase16" in r3[k]) and all(v["status"] == r3[k]["phase16"]["status"] for v in runs)
out["R3"] = r3
r4 = {}
want = {"a": dict(S17.LIMITS, XCORE_TIMEOUT=60), "b": dict(S17.LIMITS, CEGAR_TIME_LIMIT=50, CERT_END=55, CEGAR_TIMEOUT=60)}
okreason = {"a": ("second_solver_timeout",), "b": ("cegar_time_limit_50_s", "cegar_timeout_60_s")}
for x in ("a", "b"):
    d = os.path.join(C, "phase17_rehearsal_r4" + x)
    lim = S17.r14c_limits(d)
    for F, r in rows(os.path.join(d, "RH_R4" + x)).items():
        r4["R4" + x] = dict(freed=list(F), limits=lim, limits_as_scaled=lim == want[x], **brief(r))
        r4["R4" + x]["ok"] = (lim == want[x] and r["status"] == "UNDECIDED" and r.get("reason") in okreason[x]
                              and S17.reason_of(r) == r.get("reason"))
out["R4"] = r4
json.dump(out, open(os.path.join(HERE, "rehearsal17.json"), "w"), indent=1)
print(json.dumps({"R1": out["R1"]["all_ok"], "R2": {k: (v["status"], v["cpu_h"]) for k, v in out["R2"]["rows"].items()},
                  "R2_mem": out["R2"]["memory"], "R2_rule": out["R2"]["memory_rule"],
                  "R3": {k: (v["run_to_run_equal"], v["status_equal_phase16"]) for k, v in r3.items()},
                  "R4": {k: (v["status"], v["reason"], v["ok"]) for k, v in r4.items()}}))
