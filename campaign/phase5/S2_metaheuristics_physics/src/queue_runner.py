"""Two-slot queue runner (slice S2).  queue.json = list of {name, cmd, env, wall}; re-read each loop (append live).
Each job runs detached with stdout/stderr in runs/<name>/; killed at wall+180 s.  STOP file halts new launches.
status.json is the heartbeat.  python queue_runner.py queue.json runs_dir slots"""
import sys, os, json, time, subprocess
QF, RUNS, SLOTS = sys.argv[1], sys.argv[2], int(sys.argv[3])
MINGW = r"C:\Program Files\GNU Octave\Octave-10.3.0\mingw64\bin"
running = {}; done = set(); hist = []
def status():
    json.dump({"running": {k: v["name"] for k, v in running.items()}, "done": sorted(done), "hist": hist, "ts": time.time()}, open(os.path.join(RUNS, "status.json"), "w"))
while True:
    for pid, j in list(running.items()):
        rc = j["p"].poll(); over = time.time() - j["t0"] > j["wall"] + 180
        if rc is not None or over:
            if rc is None: j["p"].kill(); rc = "KILLED"
            hist.append({"name": j["name"], "rc": rc, "sec": round(time.time() - j["t0"])}); done.add(j["name"]); del running[pid]
    if not os.path.exists(os.path.join(RUNS, "STOP")):
        try: queue = json.load(open(QF))
        except Exception: queue = []
        for job in queue:
            if len(running) >= SLOTS: break
            if job["name"] in done or job["name"] in {v["name"] for v in running.values()}: continue
            d = os.path.join(RUNS, job["name"]); os.makedirs(d, exist_ok=True)
            env = dict(os.environ); env["PATH"] = MINGW + ";" + env["PATH"]; env.update({k: str(v) for k, v in (job.get("env") or {}).items()})
            p = subprocess.Popen(job["cmd"], stdout=open(os.path.join(d, "stdout.log"), "a"), stderr=open(os.path.join(d, "stderr.log"), "a"), env=env, cwd=d)
            running[p.pid] = {"p": p, "name": job["name"], "t0": time.time(), "wall": job["wall"]}
            json.dump({"pid": p.pid, "cmd": job["cmd"], "env": job.get("env"), "t0": time.time(), "wall": job["wall"]}, open(os.path.join(d, "proc.json"), "w"))
    status()
    if not running and os.path.exists(os.path.join(RUNS, "STOP")): break
    time.sleep(10)
