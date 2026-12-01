"""run_limited.py -- run one method command with a wall-clock limit on ONE core and record its CPU time.

Usage: python run_limited.py TAG WALL_SECONDS -- python tXX_....py ARGS...
Appends one JSON line to out/runs.jsonl: tag, command, wall, cpu_seconds (child user+system, sampled until exit),
exit code, timed_out.  The child gets OMP/MKL/OPENBLAS thread counts of 1.  Stop early by creating out/STOP_<TAG>.
"""
import json
import os
import subprocess
import sys
import time

import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def main():
    tag, wall = sys.argv[1], float(sys.argv[2])
    cmd = sys.argv[sys.argv.index("--") + 1:]
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONUNBUFFERED="1")
    os.makedirs(OUT, exist_ok=True)
    logf = open(os.path.join(OUT, f"{tag}.stdout.txt"), "a")
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=HERE, env=env, stdout=logf, stderr=subprocess.STDOUT)
    ps = psutil.Process(p.pid)
    cpu, timed_out = 0.0, False
    while p.poll() is None:
        try:
            tot = ps.cpu_times()
            kids = sum(c.cpu_times().user + c.cpu_times().system for c in ps.children(recursive=True))
            cpu = max(cpu, tot.user + tot.system + kids)
        except Exception:
            pass
        if time.time() - t0 > wall or os.path.exists(os.path.join(OUT, f"STOP_{tag}")):
            timed_out = True
            for c in ps.children(recursive=True):
                try:
                    c.kill()
                except Exception:
                    pass
            p.kill()
            break
        time.sleep(1.0)
    p.wait()
    rec = dict(tag=tag, cmd=cmd, wall=round(time.time() - t0, 1), cpu_seconds=round(cpu, 1), exit=p.returncode,
               timed_out=timed_out, end=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(os.path.join(OUT, "runs.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
