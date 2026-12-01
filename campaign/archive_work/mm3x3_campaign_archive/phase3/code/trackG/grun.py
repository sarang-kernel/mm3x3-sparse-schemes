"""Queue runner: python grun.py <run_dir> <max_workers>
Jobs are files <run_dir>/queue/*.job.json : {"spec": {...}, "timeout": seconds}.  Picked in sorted filename order.
A running job's file is renamed to .running; finished to .done.  Results appended to <run_dir>/log.jsonl
(status SAT/UNSAT/TIMEOUT/CANCELLED/ERROR, wall).  Control: <run_dir>/STOP stops the runner (kills workers);
<run_dir>/cancel/<jobname> kills that running job (logged as CANCELLED).  Heartbeat in <run_dir>/status.json."""
import sys, os, json, time, subprocess, glob

def main():
    run_dir = os.path.abspath(sys.argv[1]); maxw = int(sys.argv[2]); pyexe = sys.argv[3] if len(sys.argv) > 3 else sys.executable
    qdir = os.path.join(run_dir, "queue"); os.makedirs(qdir, exist_ok=True)
    cdir = os.path.join(run_dir, "cancel"); os.makedirs(cdir, exist_ok=True)
    odir = os.path.join(run_dir, "out"); os.makedirs(odir, exist_ok=True)
    log = os.path.join(run_dir, "log.jsonl")
    worker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gworker.py")
    running = {}

    def emit(d):
        with open(log, "a") as f: f.write(json.dumps(d) + "\n")

    def done(jf):
        try: os.replace(jf, jf.replace(".running", ".done"))
        except OSError: pass

    def step():
        if os.path.exists(os.path.join(run_dir, "STOP")):
            for n, r in running.items():
                r["proc"].kill(); emit({"name": n, "status": "CANCELLED", "wall": round(time.time() - r["start"], 1), "spec": r["spec"]})
            return False
        for n in list(running):
            r = running[n]; rc = r["proc"].poll(); el = time.time() - r["start"]
            canc = os.path.exists(os.path.join(cdir, n))
            if rc is None and (el > r["timeout"] or canc):
                r["proc"].kill(); r["proc"].wait()
                emit({"name": n, "status": "CANCELLED" if canc else "TIMEOUT", "wall": round(el, 1), "spec": r["spec"], "timeout": r["timeout"]})
                done(r["jobfile"]); del running[n]
            elif rc is not None:
                try: txt = open(r["outfile"]).read().strip().split("\n")
                except OSError: txt = []
                res = None
                for line in reversed(txt):
                    try: res = json.loads(line); break
                    except Exception: pass
                if res is None: res = {"name": n, "status": "ERROR", "spec": r["spec"], "tail": txt[-5:]}
                res["wall"] = round(el, 1); res["timeout"] = r["timeout"]; emit(res)
                done(r["jobfile"]); del running[n]
        if len(running) < maxw:
            for jf in sorted(glob.glob(os.path.join(qdir, "*.job.json"))):
                if len(running) >= maxw: break
                try: job = json.load(open(jf))
                except Exception: continue
                spec = job["spec"]; n = spec["name"]
                if n in running: continue
                spec.setdefault("out_dir", os.path.join(run_dir, "schemes"))
                rf = jf.replace(".job.json", ".running")
                try: os.replace(jf, rf)
                except OSError: continue
                of = os.path.join(odir, n + ".out")
                proc = subprocess.Popen([pyexe, worker, json.dumps(spec)], stdout=open(of, "w"), stderr=subprocess.STDOUT,
                                        creationflags=0x08000000)
                running[n] = {"proc": proc, "start": time.time(), "timeout": job.get("timeout", 7200), "outfile": of, "jobfile": rf, "spec": spec}
                emit({"name": n, "status": "STARTED", "spec": spec, "timeout": job.get("timeout", 7200)})
        json.dump({"t": time.time(), "running": {n: round(time.time() - r["start"]) for n, r in running.items()},
                   "queued": len(glob.glob(os.path.join(qdir, "*.job.json")))}, open(os.path.join(run_dir, "status.json"), "w"))
        return True

    while True:
        try:
            if not step(): break
        except Exception as e:
            with open(os.path.join(run_dir, "runner_errors.txt"), "a") as f: f.write(repr(e) + "\n")
        time.sleep(5)

if __name__ == "__main__":
    main()
