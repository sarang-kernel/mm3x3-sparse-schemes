"""queue.py -- sequential runner (one process at a time = one core) for track3c configurations.
usage: python queue.py QUEUEFILE.json   (list of [config_path, phase]); skips items whose results file exists; a file named
STOP in track3c/ stops the queue before the next item.  Log: track3c/logs/queue.jsonl (append-only)."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def log(**kw):
    kw["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(HERE, "logs", "queue.jsonl"), "a") as f:
        f.write(json.dumps(kw) + "\n")


def main():
    os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
    items = json.load(open(sys.argv[1]))
    log(event="queue_start", file=sys.argv[1], n=len(items), pid=os.getpid())
    for cfgp, phase in items:
        if os.path.exists(os.path.join(HERE, "STOP")):
            log(event="stopped")
            return
        if phase == "script":
            done = os.path.join(HERE, cfgp + ".done")
            if os.path.exists(done):
                continue
            t0 = time.time()
            log(event="start_script", script=cfgp)
            with open(os.path.join(HERE, "logs", cfgp + ".log"), "w") as lf:
                r = subprocess.run([sys.executable, os.path.join(HERE, cfgp)], cwd=HERE, stdout=lf, stderr=subprocess.STDOUT,
                                   timeout=3600)
            open(done, "w").write(str(r.returncode))
            log(event="end_script", script=cfgp, rc=r.returncode, wall_s=round(time.time() - t0, 1))
            continue
        cfg = json.load(open(os.path.join(HERE, cfgp)))
        res = os.path.join(HERE, "results", "%s_%s.json" % (cfg["id"], phase))
        if os.path.exists(res):
            continue
        t0 = time.time()
        log(event="start", id=cfg["id"], phase=phase)
        with open(os.path.join(HERE, "logs", "%s_%s.log" % (cfg["id"], phase)), "w") as lf:
            r = subprocess.run([sys.executable, os.path.join(HERE, "run_config.py"), os.path.join(HERE, cfgp), phase],
                               cwd=HERE, stdout=lf, stderr=subprocess.STDOUT, timeout=3600)
        log(event="end", id=cfg["id"], phase=phase, rc=r.returncode, wall_s=round(time.time() - t0, 1),
            result=os.path.exists(res))
    log(event="queue_done", file=sys.argv[1])


if __name__ == "__main__":
    main()
