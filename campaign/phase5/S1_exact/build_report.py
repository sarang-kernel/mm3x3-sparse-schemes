import json, os, csv, time
ROOT = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S1_exact"
rows = [json.loads(l) for l in open(os.path.join(ROOT, "scoreboard_S1.jsonl"))]
# keep the last record per method number
by = {}; extras = []
for r in rows:
    if r["decision"] == "RUN-EXTRA": extras.append(r)
    else: by[r["method"].split()[0]] = r
order = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "55", "56", "57", "58", "59", "60", "61", "62", "63", "64", "65", "66", "67"]
total = sum(by[k]["points"] for k in order if k in by) + sum(r["points"] for r in extras)
secs = sum(by[k]["seconds"] for k in order if k in by) + sum(r["seconds"] for r in extras)
L = []
L.append("# RESULT phase 5 - slice S1 (exact search & logic: SAT / SMT / CP / PB / algebraic)\n")
L.append(f"Generated {time.strftime('%Y-%m-%d %H:%M')}.  Scoring protocol: PREREG_phase5.md (point only for an independently verified exact rational scheme with rank 23 and support <= 138, or rank <= 22, reached from an allowed start).\n")
L.append(f"**Total points: {total}.  Methods: {len(by)}/22 covered.  Solver wall-time logged: {secs/3600:.1f} h (<= 2 processes at a time, i.e. <= {2*secs/3600:.1f} core-h upper bound; the desktop was shared with four other slices at ~100% CPU, so wall times are inflated).**\n")
L.append("| # | method | decision | gate | budget | best result | pts | s |")
L.append("|---|---|---|---|---|---|---|---|")
for k in order:
    if k not in by: L.append(f"| {k} | (not logged) | - | - | - | - | 0 | 0 |"); continue
    r = by[k]; name = " ".join(r["method"].split()[1:])
    cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
    L.append(f"| {k} | {cell(name)} | {cell(r['decision'])} | {cell(r['gate'])} | {cell(r['budget'])} | {cell(r['best_result'])} | {r['points']} | {r['seconds']} |")
if extras:
    L.append("\n## Extra scored runs (additional allowed starts / descent mode; all 0 points)\n")
    L.append("| method | start / budget | best result | pts | s |")
    L.append("|---|---|---|---|---|")
    for r in extras:
        L.append(f"| {r['method']} | {r['budget']} | {r['best_result']} | {r['points']} | {r['seconds']} |")
L.append("\n## Notes per method\n")
for k in order:
    if k in by: L.append(f"- **{k}** {by[k]['notes']}")
L.append(open(os.path.join(ROOT, "READING.md")).read() if os.path.exists(os.path.join(ROOT, "READING.md")) else "")
open(os.path.join(ROOT, "RESULT_phase5_S1.md"), "w", encoding="utf-8").write("\n".join(L))
print(total, len(by), secs)
