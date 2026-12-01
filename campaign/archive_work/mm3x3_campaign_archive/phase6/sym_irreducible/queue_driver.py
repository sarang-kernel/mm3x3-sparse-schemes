"""queue_driver.py -- run queued linworker jobs with at most MAXPAR concurrent processes and per-job wall limits.
Queue: runs/<name>/job.json files listed (in order) in queue.txt; a job is taken when its name is not yet in done/.
Writes runs/<name>/result.json (via linworker) and appends to driver_log.jsonl.  STOP file stops new launches."""
import os, sys, json, time, subprocess, psutil
BASE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(BASE, "runs")
QUEUE = os.path.join(BASE, "queue.txt"); LOG = os.path.join(BASE, "driver_log.jsonl"); STOP = os.path.join(BASE, "STOP")
MAXPAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2
live = {}

def log(d):
    d["ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a") as f: f.write(json.dumps(d) + "\n")

def kill(proc):
    try:
        p = psutil.Process(proc.pid)
        for ch in p.children(recursive=True): ch.kill()
        p.kill()
    except Exception: pass

def finished(name):
    p = os.path.join(RUNS, name, "result.json")
    if not os.path.exists(p): return None
    try: r = json.load(open(p))
    except Exception: return None
    return r if r.get("status") in ("SAT", "UNSAT", "TIMEOUT", "CRASH") else None

while True:
    # reap
    for name, j in list(live.items()):
        res = finished(name); running = j["proc"].poll() is None; el = time.time() - j["t0"]
        out = os.path.join(RUNS, name, "result.json")
        if res:
            res["wall_s"] = round(el, 1); json.dump(res, open(out, "w")); log(dict(name=name, status=res["status"], wall_s=res["wall_s"]))
            if running: kill(j["proc"])
            del live[name]
        elif not running:
            res = {}
            if os.path.exists(out):
                try: res = json.load(open(out))
                except Exception: pass
            err = open(os.path.join(RUNS, name, "stderr.txt")).read()[-600:]
            res.update(status="CRASH", wall_s=round(el, 1), stderr=err); json.dump(res, open(out, "w"))
            log(dict(name=name, status="CRASH", wall_s=res["wall_s"], stderr=err[-200:])); del live[name]
        elif el > j["wall"]:
            kill(j["proc"]); time.sleep(0.5)
            res = {}
            if os.path.exists(out):
                try: res = json.load(open(out))
                except Exception: pass
            res.update(status="TIMEOUT", wall_s=round(el, 1)); json.dump(res, open(out, "w"))
            log(dict(name=name, status="TIMEOUT", wall_s=res["wall_s"])); del live[name]
    # launch
    if not os.path.exists(STOP) and len(live) < MAXPAR and os.path.exists(QUEUE):
        names = [l.strip() for l in open(QUEUE) if l.strip()]
        for name in names:
            if name in live or finished(name) or os.path.exists(os.path.join(RUNS, name, "result.json")): continue
            d = os.path.join(RUNS, name); jp = os.path.join(d, "job.json")
            if not os.path.exists(jp): continue
            job = json.load(open(jp))
            so = open(os.path.join(d, "stdout.txt"), "w"); se = open(os.path.join(d, "stderr.txt"), "w")
            proc = subprocess.Popen([sys.executable, os.path.join(BASE, "linworker.py"), jp], stdout=so, stderr=se, cwd=d)
            live[name] = dict(proc=proc, wall=job.get("wall", 1200), t0=time.time())
            log(dict(name=name, status="LAUNCH", wall=job.get("wall", 1200)))
            if len(live) >= MAXPAR: break
    with open(os.path.join(BASE, "driver_heartbeat.txt"), "w") as f:
        f.write(json.dumps(dict(ts=time.time(), live={n: round(time.time() - j["t0"]) for n, j in live.items()})))
    time.sleep(5)
