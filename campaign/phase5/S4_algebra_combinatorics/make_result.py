"""make_result.py -- build RESULT_phase5_S4.md from scoreboard_S4.jsonl and the slice CSV."""
import os, json, csv, sys, time
from collections import defaultdict
BASE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(BASE, "scoreboard_S4.jsonl")) if l.strip()]
slice_csv = [r for r in csv.DictReader(open(os.path.join(BASE, "S4_algebra_combinatorics.csv"), encoding="utf-8"))]
by_m = defaultdict(list)
for r in rows: by_m[int(r["method"])].append(r)
start = float(open(os.path.join(BASE, "START_TIME.txt")).read())
hours = (time.time() - start) / 3600
cpu_s = sum(r.get("seconds", 0) for r in rows)
total_points = sum(r.get("points", 0) for r in rows)

def summarize(m):
    rs = by_m.get(m, [])
    if not rs: return ("NOT-REACHED", "-", 0, 0)
    decs = {r["decision"] for r in rs}
    if any(d.startswith("RUN") for d in decs):
        runs = [r for r in rs if r["decision"].startswith("RUN")]
        c = defaultdict(int)
        for r in runs: c[r["best_result"].split(" ")[0]] += 1
        res = ", ".join(f"{k} x{v}" for k, v in sorted(c.items()))
        best = max(runs, key=lambda r: r.get("points", 0))
        return ("RUN", f"{len(runs)} run(s): {res}" + (f"; best: {best['best_result']}" if best.get("points", 0) else ""),
                sum(r.get("points", 0) for r in runs), sum(r.get("seconds", 0) for r in runs))
    r = rs[0]; return (r["decision"], r["notes"][:160] + ("..." if len(r["notes"]) > 160 else ""), r.get("points", 0), r.get("seconds", 0))

out = []
out.append("# RESULT phase 5 — slice S4: algebra, representation theory, number theory, combinatorial designs\n")
out.append(f"Generated {time.strftime('%Y-%m-%d %H:%M')} from `scoreboard_S4.jsonl` ({len(rows)} rows). Slice start {time.strftime('%Y-%m-%d %H:%M', time.localtime(start))}; "
           f"elapsed {hours:.1f} h wall; solver CPU logged {cpu_s/3600:.2f} CPU-h (single-threaded runs, wall ~= CPU).\n")
out.append(f"**Total points: {total_points}.**  Scoring per PREREG_phase5: only an independently verified exact rational scheme with rank <= 22, or rank 23 with support <= 138, reached from an allowed start, scores.\n")
out.append("## Per-method table\n")
out.append("| # | approach | promise | decision | result | points | solver s |")
out.append("|---|---|---|---|---|---|---|")
for r in sorted(slice_csv, key=lambda r: (-int(r["promise"]), int(r["#"]))):
    m = int(r["#"]); dec, res, pts, secs = summarize(m)
    out.append(f"| {m} | {r['approach'][:70]} | {r['promise']} | {dec} | {res} | {pts} | {secs:.0f} |")
out.append("\n## Per-run detail (methods that were run)\n")
out.append("| run | method | ring | rank | nvars | nclauses | status | wall s | notes |")
out.append("|---|---|---|---|---|---|---|---|---|")
for r in rows:
    if not r["decision"].startswith("RUN") or "run" not in r: continue
    out.append(f"| {r['run']} | {r['method']} | {r.get('ring','')} | {r.get('rank','')} | {r.get('nvars','')} | {r.get('nclauses','')} | {r['best_result']} | {r['seconds']:.0f} | {r['notes'][:140]} |")
out.append("\n## Decided-negative / not-runnable items\n")
for r in rows:
    if r["decision"].startswith("RUN"): continue
    out.append(f"- **{r['method']}** — {r['decision']}: {r['notes']}")
extra = os.path.join(BASE, "RESULT_reading.md")
if os.path.exists(extra): out.append("\n" + open(extra, encoding="utf-8").read())
open(os.path.join(BASE, "RESULT_phase5_S4.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("points", total_points, "rows", len(rows), "cpu-h", round(cpu_s / 3600, 2))
