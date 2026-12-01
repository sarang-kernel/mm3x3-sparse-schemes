"""tools/run_f3orbit.py

Exhaustive scan of the orbit of a scheme modulo 3 under PGL3(F3)^3 (5,616^3 frames, each change of basis acting as in
Canon.gaugeProd), with the Lean executable, for the 138 and the four support-139 classes.  Each result is compared with
the Phase 8 value in tools/reference_phase8.json: the smallest support in the orbit, and the number of frames at every
support up to the threshold.  A scan whose result file exists is not repeated.

Usage (from the project root):  python tools/run_f3orbit.py [TASKS]
Writes results/f3orbit/<name>.json and results/f3orbit_compare.json.
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, ".lake", "build", "bin", "mm3x3verify" + (".exe" if os.name == "nt" else ""))


def main():
    tasks = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 4)
    ref = json.load(open(os.path.join(ROOT, "tools", "reference_phase8.json")))["f3orbit"]
    os.makedirs(os.path.join(ROOT, "results", "f3orbit"), exist_ok=True)
    out = {}
    for name, r in ref.items():
        path = os.path.join(ROOT, "results", "f3orbit", name + ".json")
        if not os.path.exists(path):
            t0 = time.time()
            p = subprocess.run([EXE, "f3orbit", name, str(r["thr"]), str(tasks)], cwd=ROOT, capture_output=True, text=True)
            lean = json.loads([l for l in p.stdout.splitlines() if l.startswith("{")][-1])
            rec = dict(name=name, reference=r, lean=lean, wall_s=round(time.time() - t0),
                       agree=(lean["orbit_min"] == r["orbit_min"] and lean["hist_le_thr"] == r["hist"]))
            json.dump(rec, open(path, "w"), indent=1)
        rec = json.load(open(path))
        out[name] = rec
        print(name, "agree" if rec["agree"] else "DIFFER", rec["wall_s"], "s", flush=True)
    summary = dict(scans=len(out), agree=sum(r["agree"] for r in out.values()))
    json.dump(dict(summary=summary, scans=out), open(os.path.join(ROOT, "results", "f3orbit_compare.json"), "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
