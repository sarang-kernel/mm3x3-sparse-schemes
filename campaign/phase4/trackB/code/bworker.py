"""Track B queue worker.  Usage: python bworker.py RUNDIR WORKER_ID
Queue: RUNDIR/queue/*.json  (one job per file: {name, p, startlist, S, plateau, exc, target, seed_lo, seed_hi, env})
A worker claims a job by renaming queue/<f> -> claimed/<f>, runs flipgfp2 on it (stdout/err to logs/),
appends the walker's JSONL to RUNDIR/logs/<name>.jsonl, writes done/<f> with the return code.
Return code 42 (rank <= target hit) => the worker writes RUNDIR/STOP and RUNDIR/HIT_<name> and exits.
RUNDIR/STOP stops all workers before the next job (the walker itself also checks ./STOP between starts).
Heartbeat: RUNDIR/status_<id>.json."""
import os, sys, json, time, subprocess, glob, random
RUN = sys.argv[1]; WID = sys.argv[2]
EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flipgfp2.exe")
Q = os.path.join(RUN, "queue"); C = os.path.join(RUN, "claimed"); D = os.path.join(RUN, "done"); L = os.path.join(RUN, "logs"); H = os.path.join(RUN, "hits")
for d in (Q, C, D, L, H): os.makedirs(d, exist_ok=True)
def status(**kw):
    kw.update(worker=WID, t=time.time(), ts=time.strftime("%Y-%m-%d %H:%M:%S"))
    tmp = os.path.join(RUN, f"status_{WID}.tmp")
    with open(tmp, "w") as f: json.dump(kw, f)
    for _ in range(50):
        try: os.replace(tmp, os.path.join(RUN, f"status_{WID}.json")); break
        except PermissionError: time.sleep(0.1)
while True:
    if os.path.exists(os.path.join(RUN, "STOP")): status(state="stopped"); break
    jobs = sorted(glob.glob(os.path.join(Q, "*.json")))
    if not jobs: status(state="idle_done"); break
    job = None
    for jf in jobs:
        lock = os.path.join(C, os.path.basename(jf) + ".lock")
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, WID.encode()); os.close(fd)
        except FileExistsError: continue
        try:
            dst = os.path.join(C, os.path.basename(jf)); os.rename(jf, dst); job = dst; break
        except (PermissionError, FileNotFoundError): continue
    if job is None: time.sleep(random.uniform(0.2, 1.0)); continue
    J = json.load(open(job)); name = J["name"]
    status(state="running", job=name, started=time.time())
    env = dict(os.environ); env.update(J.get("env", {}))
    out = open(os.path.join(L, name + ".out"), "a")
    t0 = time.time()
    rc = subprocess.call([EXE, str(J["p"]), J["startlist"], H, os.path.join(L, name + ".jsonl"), str(J["S"]), str(J["plateau"]),
                          str(J["exc"]), str(J["target"]), str(J["seed_lo"]), str(J["seed_hi"])], stdout=out, stderr=subprocess.STDOUT, cwd=RUN, env=env)
    out.close()
    with open(os.path.join(D, os.path.basename(job)), "w") as f: json.dump({"rc": rc, "wall": time.time() - t0, "worker": WID, "job": J}, f)
    if rc == 42:
        open(os.path.join(RUN, "HIT_" + name), "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
        open(os.path.join(RUN, "STOP"), "w").write("hit " + name); status(state="HIT", job=name); break
    if rc not in (0,):
        open(os.path.join(RUN, "ERROR_" + name), "w").write(f"rc {rc}")
status(state="exited")
