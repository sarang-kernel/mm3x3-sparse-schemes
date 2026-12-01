"""tools/run_bfs.py

Runs every flip-graph component computation listed in tools/reference_bfs_phase8.json with the Lean executable and
compares each result field by field (closed, size, edges, over-cap moves, rank drops, minimum support) with the value
recorded by the original C program bfsp.c in the phase 8 logs.  Results go to results/bfs/<run>.json and
results/bfs_compare.json.  A run whose result file already exists is not repeated.

Usage (from the project root, after `lake build`):  python tools/run_bfs.py [WORKERS]
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, ".lake", "build", "bin", "mm3x3verify" + (".exe" if os.name == "nt" else ""))
FIELDS = ["closed", "size", "edges", "over_cap", "rank_drops", "min_support"]


def run(job):
    out = os.path.join(ROOT, "results", "bfs", job["run"] + ".json")
    if os.path.exists(out):
        return json.load(open(out))
    t0 = time.time()
    r = subprocess.run([EXE, "bfs", job["start"], str(job["p"]), str(job["cap"])], cwd=ROOT,
                       capture_output=True, text=True)
    lines = [line for line in r.stdout.splitlines() if line.startswith("{")]
    if not lines:
        rec = dict(job, lean=None, error=r.stderr[-2000:], all_agree=False, wall_s=round(time.time() - t0, 1))
    else:
        lean = json.loads(lines[-1])
        rec = dict(job, lean=lean, wall_s=round(time.time() - t0, 1),
                   agree={f: lean[f] == job["ref"][f] for f in FIELDS})
        rec["all_agree"] = all(rec["agree"].values())
    json.dump(rec, open(out, "w"), indent=1)
    print(job["run"], "agree" if rec["all_agree"] else "DIFFER", rec["wall_s"], "s", flush=True)
    return rec


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    jobs = json.load(open(os.path.join(ROOT, "tools", "reference_bfs_phase8.json")))
    jobs.sort(key=lambda j: j["ref"]["size"] * (j["p"] ** 0.5))     # small components first
    os.makedirs(os.path.join(ROOT, "results", "bfs"), exist_ok=True)
    with ThreadPoolExecutor(workers) as ex:
        recs = list(ex.map(run, jobs))
    summary = dict(runs=len(recs), all_agree=sum(bool(r["all_agree"]) for r in recs),
                   differ=[r["run"] for r in recs if not r["all_agree"]],
                   lean_wall_s=round(sum(r["wall_s"] for r in recs), 1))
    json.dump(dict(summary=summary, runs=recs), open(os.path.join(ROOT, "results", "bfs_compare.json"), "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
