"""File-queue driver: runs job JSON files from <run>/queue in name order with at most W workers (W read from
<run>/workers.txt each loop, default 3), each a detached symworker.py process; kills a worker after job.wall + grace
seconds and records TIMEOUT.  Results are appended to <run>/log.jsonl (one record per job) and the job file is moved to
<run>/done.  A file <run>/STOP stops the driver (and kills running workers).  Status in <run>/status.json.
Usage: python driver.py <run_dir>"""
import sys, os, json, time, subprocess, shutil
RUNDIR = sys.argv[1]; CODE = os.path.dirname(os.path.abspath(__file__))
Q, D, L = [os.path.join(RUNDIR, x) for x in ("queue", "done", "logs")]
for d in (Q, D, L): os.makedirs(d, exist_ok=True)
OUT = os.path.join(RUNDIR, "out"); os.makedirs(OUT, exist_ok=True)
GRACE = 150
running = {}      # name -> (proc, job, t_start)
import ctypes
class Adopted:
    """handle for an already-running worker process (after a driver restart)"""
    def __init__(self, pid): self.pid = pid; self.h = ctypes.windll.kernel32.OpenProcess(0x100000 | 0x1000 | 0x0001, False, pid)
    def poll(self):
        code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(self.h, ctypes.byref(code))
        return None if code.value == 259 else code.value
    def kill(self): ctypes.windll.kernel32.TerminateProcess(self.h, 1)
    def wait(self): pass
ap = os.path.join(RUNDIR, "adopt.json")
if os.path.exists(ap):
    for name, a in json.load(open(ap)).items():
        running[name] = (Adopted(a["pid"]), a["job"], a["since"])
    os.remove(ap)
def workers():
    try: return int(open(os.path.join(RUNDIR, "workers.txt")).read().strip())
    except Exception: return 3
def log(rec):
    with open(os.path.join(RUNDIR, "log.jsonl"), "a") as f: f.write(json.dumps(rec) + "\n")
def finish(name, status_override=None):
    proc, job, ts = running.pop(name)
    rp = os.path.join(OUT, name + ".json")
    rec = json.load(open(rp)) if os.path.exists(rp) else {"name": name, "p": job["p"], "spec": job["spec"], "wall": job["wall"], "cube": job.get("cube"), "status": "ERROR", "error": "no result file"}
    if status_override: rec["status"] = status_override; rec["sec"] = round(time.time() - ts, 1); rec["killed"] = True
    rec["finished_at"] = time.time(); rec["started_at"] = ts
    log(rec)
    try: shutil.move(os.path.join(Q, name + ".json"), os.path.join(D, name + ".json"))
    except Exception: pass
while True:
    stop = os.path.exists(os.path.join(RUNDIR, "STOP"))
    for name in list(running):
        proc, job, ts = running[name]
        if proc.poll() is not None: finish(name)
        elif stop or time.time() - ts > job["wall"] + GRACE:
            proc.kill(); proc.wait(); finish(name, "TIMEOUT" if not stop else "STOPPED")
    if stop and not running: break
    if not stop:
        pending = sorted(f for f in os.listdir(Q) if f.endswith(".json") and f[:-5] not in running)
        while pending and len(running) < workers():
            f = pending.pop(0); name = f[:-5]; jp = os.path.join(Q, f)
            try: job = json.load(open(jp))
            except Exception: continue
            job["out_dir"] = OUT; jpr = os.path.join(OUT, name + ".job.json"); json.dump(job, open(jpr, "w"))
            so = open(os.path.join(L, name + ".out"), "w")
            proc = subprocess.Popen([sys.executable, os.path.join(CODE, "symworker.py"), jpr], stdout=so, stderr=subprocess.STDOUT,
                                    creationflags=0x208, cwd=CODE)
            running[name] = (proc, job, time.time())
    st = {"time": time.time(), "running": {n: {"since": running[n][2], "wall": running[n][1]["wall"]} for n in running},
          "queued": len([f for f in os.listdir(Q) if f.endswith(".json")]) - len(running), "workers": workers()}
    tmp = os.path.join(RUNDIR, "status.json.tmp"); json.dump(st, open(tmp, "w"))
    try: os.replace(tmp, os.path.join(RUNDIR, "status.json"))
    except PermissionError: pass
    time.sleep(5)
