"""runq.py -- sequential one-core queue for track3d (T41.c* .. T50.c*).  Each job runs as its own subprocess
(OMP/BLAS threads 1) with a hard timeout of wall + 180 s; status lines go to out/queue_status.jsonl.
Usage: python runq.py JOBS.json"""
import json, os, subprocess, sys, time
T3 = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(T3, "out")
jobs = json.load(open(sys.argv[1]))
env = dict(os.environ); env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
st = os.path.join(OUT, "queue_status.jsonl")
def log(d):
    d["ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(st, "a", newline="\n") as f:
        f.write(json.dumps(d) + "\n")
for j in jobs:
    if os.path.exists(os.path.join(T3, "STOP")):
        log(dict(event="stopped")); break
    out = os.path.join(OUT, "%s_%s.json" % (j["cid"], j["mode"]))
    if os.path.exists(out) and j.get("skip_done", True):
        log(dict(event="skip_done", **j)); continue
    log(dict(event="start", **j))
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join(T3, j["script"]), j["cid"], j["mode"], out, str(j["wall"]),
                            str(j["seed"])], capture_output=True, text=True, timeout=j["wall"] + 180, env=env)
        rc, so, se = r.returncode, r.stdout[-1500:], r.stderr[-3000:]
    except subprocess.TimeoutExpired as e:
        rc, so, se = "timeout", "", "hard timeout"
    with open(os.path.join(OUT, "%s_%s.log" % (j["cid"], j["mode"])), "w", newline="\n") as f:
        f.write("rc=%s\nSTDOUT\n%s\nSTDERR\n%s\n" % (rc, so, se))
    log(dict(event="end", rc=rc, wall_s=round(time.time() - t0, 1), stdout=so[-400:], stderr=se[-400:], **j))
log(dict(event="queue_done"))
