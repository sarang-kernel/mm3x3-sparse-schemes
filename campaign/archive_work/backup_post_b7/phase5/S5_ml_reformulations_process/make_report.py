"""make_report.py -- build RESULT_phase5_S5.md from scoreboard_S5.jsonl (+ CPU-h estimate from logged seconds)."""
import os, sys, json, time, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s5lib
rows = [json.loads(l) for l in open(s5lib.SCOREBOARD) if l.strip()]
total_pts = sum(r["points"] for r in rows); cpu_h = sum(r["seconds"] for r in rows) / 3600
slice_csv = [r for r in csv.DictReader(open(os.path.join(s5lib.BASE, "S5_slice.csv"), encoding="utf-8"))] if os.path.exists(os.path.join(s5lib.BASE, "S5_slice.csv")) else []
start = float(open(os.path.join(s5lib.BASE, "START_TIME.txt")).read())
out = []
out.append("# RESULT phase 5 -- slice S5 (machine learning, reformulations, process)\n")
out.append("Run folder: `Documents\\mm3x3-sweeps\\phase5\\S5_ml_reformulations_process\\`.  Scoring protocol: PREREG_phase5.md (a point requires an exact rational rank-23 scheme with support <= 138, or rank <= 22, passing the independent verifier `verify_s5.py`, reached from allowed starts).\n")
out.append("Wall time of the slice: %.1f h (start to report).  Logged method compute: %.2f CPU-h (single core at a time, as instructed).\n" % ((time.time() - start) / 3600, cpu_h))
out.append("## Scoreboard (%d rows, %d points total)\n" % (len(rows), total_pts))
out.append("| method | decision | gate | budget | best result | points | seconds |\n|---|---|---|---|---|---|---|")
for r in rows:
    out.append("| %s | %s | %s | %s | %s | %d | %.0f |" % (r["method"].replace("|", "/"), r["decision"], str(r["gate"]).replace("|", "/"), r["budget"], str(r["best_result"]).replace("|", "/"), r["points"], r["seconds"]))
out.append("\n## Notes per method\n")
for r in rows:
    out.append("- **%s** -- %s" % (r["method"], r["notes"]))
open(os.path.join(s5lib.BASE, "RESULT_phase5_S5.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("rows", len(rows), "points", total_pts, "cpu_h %.2f" % cpu_h)
