"""Build RESULT_phase5_S2.md from scoreboard_S2.jsonl (last DONE / NOT-RUNNABLE / run-by-lead record per method wins)."""
import json, os, sys, csv, time
ROOT = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S2_metaheuristics_physics"
SB = os.path.join(ROOT, "scoreboard_S2.jsonl"); CSVF = sys.argv[1]
rows = [json.loads(l) for l in open(SB) if l.strip()]
final = {}
for r in rows:
    m = r["method"]
    if r.get("decision") in ("NOT-RUNNABLE", "run by lead") or r.get("status") == "DONE": final[m] = r
    elif m not in final: final[m] = r
slice_rows = list(csv.DictReader(open(CSVF, encoding="utf-8")))
hdr = "| # | approach | promise | decision | gate | budget | best result | points | CPU-h |\n|---|---|---|---|---|---|---|---|---|\n"
lines = []; total = 0; cpuh = 0.0; n_run = n_nr = n_lead = 0
def esc(x): return str(x).replace("|", "/").replace("\n", " ") if x is not None else "-"
for sr in slice_rows:
    m = int(sr["#"]); r = final.get(m, {"decision": "NOT REACHED", "status": None})
    pts = int(r.get("points") or 0); total += pts; sec = float(r.get("seconds") or 0); cpuh += sec / 3600
    d = r.get("decision"); n_run += d == "RUN"; n_nr += d == "NOT-RUNNABLE"; n_lead += d == "run by lead"
    st = d if r.get("status") in (None, "DONE") else f"{d} ({r.get('status')})"
    lines.append(f"| {m} | {esc(sr['approach'])} | {sr['promise']} | {esc(st)} | {esc(r.get('gate'))} | {esc(r.get('budget'))} | {esc(r.get('best_result'))} | {pts} | {sec/3600:.2f} |")
notes = "\n".join(f"- **{m} {esc(final[m].get('name'))}** — {esc(final[m].get('notes'))}" for m in sorted(final) if final[m].get("notes"))
doc = f"""# RESULT_phase5_S2 — metaheuristics & physics-inspired slice (phase 5)

Generated {time.strftime('%Y-%m-%d %H:%M')} from `scoreboard_S2.jsonl` (one JSONL line per method event; the last DONE / NOT-RUNNABLE / run-by-lead
record per method is reported).  Scoring follows PREREG_phase5.md: a point requires an exact rational rank-23 scheme of support <= 138
(or any rank <= 22) that passes the independent verifier `src/verify.py` (729 Brent identities recomputed from the matrix-product
definition + 200 random integer matrix products) and was reached without seeding from the 138's flip component.

**Total points: {total}.  Methods in slice: {len(slice_rows)}; run here: {n_run}; not runnable: {n_nr}; already run by lead: {n_lead}.  CPU-hours (scored + gate runs logged in the scoreboard): {cpuh:.1f}.**

{hdr}{chr(10).join(lines)}

## Notes per method
{notes}
"""
open(os.path.join(ROOT, "RESULT_phase5_S2.md"), "w", encoding="utf-8").write(doc)
print(total, n_run, n_nr, n_lead, round(cpuh, 2))
