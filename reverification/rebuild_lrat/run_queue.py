"""reverification/rebuild_lrat/run_queue.py

Runs the three certification sweeps one after another: m5mod3, m4mod5, m5mod5.  Before each sweep it runs the
positive controls of that mode (three random representatives at budget 138, which must be SAT with a valid scheme of
support at most 138).  Each sweep resumes from results/<mode>.jsonl, so the queue can be stopped and started again
without loss beyond the instances in flight.  Creating a file named STOP in this folder ends the queue after the
current sweep's in-flight instances; the status of the queue is written to results/queue_status.json.

Usage:  python run_queue.py WORKERS
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODES = ["m5mod3", "m4mod5", "m5mod5"]


def status(**kw):
    p = os.path.join(HERE, "results", "queue_status.json")
    st = json.load(open(p)) if os.path.exists(p) else {}
    st.update(kw, updated=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(st, open(p, "w"), indent=1)


def main():
    workers = sys.argv[1] if len(sys.argv) > 1 else "5"
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    status(started=time.strftime("%Y-%m-%d %H:%M:%S"), workers=int(workers), modes=MODES)
    for mode in MODES:
        if os.path.exists(os.path.join(HERE, "STOP")):
            status(stopped_before=mode)
            return
        status(current=mode, phase="controls")
        if not os.path.exists(os.path.join(HERE, "results", mode + "_controls.json")):
            subprocess.run([sys.executable, os.path.join(HERE, "rebuild_cert.py"), mode, "controls", "1"], cwd=HERE)
        ctrl = json.load(open(os.path.join(HERE, "results", mode + "_controls.json")))
        if not all(c.get("ok") for c in ctrl):
            status(current=mode, phase="controls failed; queue halted")
            return
        status(current=mode, phase="sweep")
        subprocess.run([sys.executable, os.path.join(HERE, "rebuild_cert.py"), mode, "all", workers], cwd=HERE)
        status(**{"finished_" + mode: time.strftime("%Y-%m-%d %H:%M:%S")})
    status(current=None, phase="complete")


if __name__ == "__main__":
    main()
