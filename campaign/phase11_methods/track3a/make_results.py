"""make_results.py -- result lines for the fragment file from out/<id>.summary.json and the verify.py checks in
out/runq_status.jsonl.  Usage: python make_results.py OUT.jsonl ID [ID ...]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
P11 = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\phase11_methods"
RANK22 = {"T07", "T08", "T09", "T10"}
ver = {}
for l in open(os.path.join(WR, "out", "runq_status.jsonl")):
    d = json.loads(l); ver[d["method_id"]] = d
out = []
for mid in sys.argv[2:]:
    sm = json.load(open(os.path.join(WR, "out", mid + ".summary.json")))
    st = ver.get(mid, {})
    parent = mid.split(".")[0]
    vs = st.get("verified", [])
    valid = [v for v in vs if v.get("valid")]
    r22 = [v for v in valid if v["rank"] <= 22]
    s137 = [v for v in valid if v["rank"] == 23 and v["support"] <= 137]
    s138 = [v for v in valid if v["rank"] == 23 and v["support"] == 138]
    res = sm.get("result", {})
    complete = bool(res.get("complete"))
    err = res.get("error")
    bs = sm.get("best_support")
    if bs is None and parent == "T03":
        bs = sm.get("stats", {}).get("lowest_flip_state")
    if r22:
        outcome = "hit_rank22"
    elif s137:
        outcome = "hit137"
    elif s138:
        outcome = "support138_for_lead_classification"
    elif err:
        outcome = "not_runnable"
    elif parent in RANK22 or (parent in ("T01", "T04") and bs is None):
        outcome = "infeasible" if complete else "timeout"
    elif bs is not None:
        outcome = f"best_support_{bs}"
    else:
        outcome = "timeout" if not complete else "infeasible"
    if not sm["positive_control"].get("passed"):
        outcome = "control_failed" if outcome in ("infeasible", "timeout") or outcome.startswith("best_support") else outcome
    names = [os.path.basename(v["file"]) for v in vs]
    line = dict(track="submethod", method_id=mid, parent=parent, outcome=outcome, best_support=bs, best_rank=sm.get("best_rank"),
                positive_control=dict(passed=bool(sm["positive_control"].get("passed")), what=sm["positive_control"]["what"]),
                cpu_seconds=sm["cpu_seconds"], wall_seconds=sm["wall"], schemes=[os.path.join(P11, "schemes", n) for n in names],
                verified=(all(v.get("valid") for v in vs) if vs else None), points=(100 if r22 else 10 if s137 else 0),
                files=[os.path.join(P11, "track3a", "results_track3a.json")], coverage_complete=complete, stats=sm.get("stats", {}),
                notes="")
    chk = json.load(open(os.path.join(WR, "out", "scheme_check.json"))) if os.path.exists(os.path.join(WR, "out", "scheme_check.json")) else {}
    triv = [n for n in names if chk.get(n, {}).get("equals_start")]
    line["schemes"] = [os.path.join(P11, "schemes", n) for n in names if n not in triv]
    sc = [chk[n] for n in names if n in chk and n not in triv]
    notes = [f"wall {sm['wall']} s, cpu {sm['cpu_seconds']} s (cpu includes child solver/BFS wall time); the machine was fully loaded "
             "(about 8.4 busy cores), so this one-core process received only part of a core and covered less per wall minute than planned",
             "coverage " + ("complete" if complete else "partial (wall cap reached; see stats for the count processed)")]
    if sc:
        notes.append(f"{len(sc)} non-trivial kept schemes, supports {sorted(x['support'] for x in sc)}, all on the support pattern of the "
                     f"four 139 classes: {all(x['pattern_of_139_classes'] for x in sc)}")
    if triv:
        notes.append(f"{len(triv)} kept file(s) equal to an allowed start up to product order and rescaling (not reported as finds): {triv}")
    if err:
        notes.append("run error: " + err)
    line["notes"] = "; ".join(notes)
    out.append(line)
with open(sys.argv[1], "w") as f:
    for l in out:
        f.write(json.dumps(l) + "\n")
print(len(out))
