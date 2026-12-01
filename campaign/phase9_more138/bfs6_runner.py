"""bfs6_runner.py -- flip components of the family members over Z[1/6] (3 November 2026).

Runs the Phase 8 program phase8/code/bfsdy.exe (exact-ring breadth-first search of a flip component, moves with
multipliers 1, -1, p, -p, 1/p, -1/p for p in {2, 3} and 4, -4, 1/4, -1/4) on the grid DEN = 24, |numerator| <= 192
(coefficients of absolute value at most 8, the same bound as the Phase 8 runs over Z[1/8] with |n| <= 64), at
support caps 139 to 143, from R and from every family member whose coefficients lie in Z[1/6].  Every state of support
<= 138 is dumped (DUMP=138).  Results are appended to bfs6/results.jsonl.

Usage: python bfs6_runner.py WORKERS [MAXCAP] [START ...]   (pairs already in results.jsonl are skipped)
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
B6 = os.path.join(HERE, "bfs6")
EXE = os.path.abspath(os.path.join(HERE, "..", "phase8", "code", "bfsdy.exe"))
DEN, CAPN, MAXS = 24, 192, 400000
CAPS = [139, 140, 141, 142, 143]
STOP_ABOVE = 150000


def run_one(job):
    name, caps = job
    out = []
    for cap in caps:
        od = os.path.join(B6, f"{name}_cap{cap}")
        os.makedirs(od, exist_ok=True)
        env = dict(os.environ, DEN=str(DEN), CAPN=str(CAPN), DUMP="138")
        r = subprocess.run([EXE, os.path.join(B6, name + ".txt"), od, str(cap), str(MAXS)], capture_output=True, text=True, env=env)
        line = [l for l in r.stdout.splitlines() if l.startswith("DEN ")]
        hist = [l for l in r.stdout.splitlines() if l.startswith("support histogram")]
        rec = dict(start=name, den=DEN, capn=CAPN, cap=cap, returncode=r.returncode, summary=line[-1] if line else r.stdout[-300:] + r.stderr[-300:],
                   histogram=hist[-1] if hist else "", rank_lines=[l for l in r.stdout.splitlines() if "RANK" in l])
        dump = os.path.join(od, "dump.txt")
        rec["dump_bytes"] = os.path.getsize(dump) if os.path.exists(dump) else -1
        m = re.search(r"size (\d+)", rec["summary"])
        rec["states"] = int(m.group(1)) if m else -1
        with open(os.path.join(B6, "results.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        out.append(rec)
        if rec["states"] < 0 or rec["states"] > STOP_ABOVE or "TRUNCATED" in rec["summary"]:
            break
    return out


def main():
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    maxcap = int(sys.argv[2]) if len(sys.argv) > 2 else CAPS[-1]
    names = sys.argv[3:] or sorted(f[:-4] for f in os.listdir(B6) if f.endswith(".txt"))
    done = set()
    if os.path.exists(os.path.join(B6, "results.jsonl")):
        done = {(d["start"], d["cap"]) for d in map(json.loads, open(os.path.join(B6, "results.jsonl")))}
    jobs = [(n, [c for c in CAPS if c <= maxcap and (n, c) not in done]) for n in names]
    with ThreadPoolExecutor(w) as ex:
        list(ex.map(run_one, [j for j in jobs if j[1]]))
    print("done", flush=True)


if __name__ == "__main__":
    main()
