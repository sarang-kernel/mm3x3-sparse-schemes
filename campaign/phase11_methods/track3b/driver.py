"""driver.py -- runs the track-3b configurations of queue.jsonl one after another on ONE core.

queue.jsonl lines: {"id": "T12.c1", "cmd": ["script.py", "arg", ...], "wall": seconds}.  Each job is started with
the same python, OMP/MKL/OPENBLAS threads = 1, stdout to out/<id>.stdout.txt; it is killed (with its children) at
its wall limit or when out/STOP_<id> exists.  out/driver.jsonl gets a start and an end record per job (wall,
cpu_seconds of the job and its children, exit code, timed_out).  Jobs already ended are skipped, so a relaunch
resumes.  The driver exits when out/STOP_DRIVER exists or after IDLE seconds without a new job.
"""
import json
import os
import subprocess
import sys
import time

import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
Q = os.path.join(HERE, "queue.jsonl")
DL = os.path.join(OUT, "driver.jsonl")
IDLE = float(sys.argv[1]) if len(sys.argv) > 1 else 3600


def rec(**kw):
    kw["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(DL, "a") as f:
        f.write(json.dumps(kw) + "\n")


def done_ids():
    s = set()
    if os.path.exists(DL):
        for l in open(DL):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get("event") in ("end", "started"):
                s.add(d["id"])
    return s


def run(job):
    jid, wall = job["id"], float(job["wall"])
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONUNBUFFERED="1")
    logf = open(os.path.join(OUT, f"{jid}.stdout.txt"), "a")
    cmd = [sys.executable] + job["cmd"]
    rec(event="started", id=jid, cmd=job["cmd"], wall_limit=wall)
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=HERE, env=env, stdout=logf, stderr=subprocess.STDOUT)
    ps = psutil.Process(p.pid)
    cpu, timed_out, seen = 0.0, False, {}
    while p.poll() is None:
        try:
            tot = ps.cpu_times()
            for c in ps.children(recursive=True):
                try:
                    ct = c.cpu_times()
                    seen[c.pid] = ct.user + ct.system
                except Exception:
                    pass
            cpu = max(cpu, tot.user + tot.system + sum(seen.values()))
        except Exception:
            pass
        if time.time() - t0 > wall or os.path.exists(os.path.join(OUT, f"STOP_{jid}")):
            timed_out = True
            try:
                for c in ps.children(recursive=True):
                    try:
                        c.kill()
                    except Exception:
                        pass
                p.kill()
            except Exception:
                pass
            break
        time.sleep(1.0)
    p.wait()
    rec(event="end", id=jid, wall=round(time.time() - t0, 1), cpu_seconds=round(cpu, 1), exit=p.returncode,
        timed_out=timed_out)


def main():
    last = time.time()
    rec(event="driver_start", pid=os.getpid())
    while True:
        if os.path.exists(os.path.join(OUT, "STOP_DRIVER")):
            rec(event="driver_stop", reason="STOP_DRIVER")
            return
        jobs = []
        if os.path.exists(Q):
            for l in open(Q):
                l = l.strip()
                if l:
                    try:
                        jobs.append(json.loads(l))
                    except Exception:
                        pass
        dn = done_ids()
        todo = [j for j in jobs if j["id"] not in dn]
        if todo:
            run(todo[0])
            last = time.time()
            continue
        if time.time() - last > IDLE:
            rec(event="driver_stop", reason="idle")
            return
        time.sleep(15)


if __name__ == "__main__":
    main()
