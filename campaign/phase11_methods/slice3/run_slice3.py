"""run_slice3.py -- detached sequential driver: for each method, positive control then scored run, one process at a time
(one core).  Append-only status log: logs/driver.jsonl.  An empty file named STOP in slice3/ stops after the current run;
relaunching skips runs whose results/<MID>_<phase>.json already exists.
usage: python run_slice3.py CONTROL_WALL SCORED_WALL [MID ...]
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = [("T31", "t31_nmcs.py"), ("T32", "t32_vds.py"), ("T33", "t33_grasp.py"), ("T34", "t34_aco.py"),
           ("T35", "t35_wanglandau.py"), ("T36", "t36_eo.py"), ("T37", "t37_demon.py"), ("T38", "t38_stun.py"),
           ("T39", "t39_gls.py"), ("T40", "t40_gww.py")]


def log(**kw):
    kw["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(HERE, "logs", "driver.jsonl"), "a") as f:
        f.write(json.dumps(kw) + "\n")


def main():
    cw, sw = float(sys.argv[1]), float(sys.argv[2])
    only = set(sys.argv[3:])
    env = dict(os.environ)
    env["PYTHONPATH"] = HERE
    env.pop("PYTHONSAFEPATH", None)
    env.pop("SLICE3_SCHEMES", None)
    log(event="driver_start", control_wall=cw, scored_wall=sw, pid=os.getpid())
    for q, (mid, script) in enumerate(METHODS):
        if only and mid not in only:
            continue
        for phase, wall, seed in (("control", cw, 300 + q), ("scored", sw, 500 + q)):
            if os.path.exists(os.path.join(HERE, "STOP")):
                log(event="stopped_by_STOP")
                return
            res = os.path.join(HERE, "results", "%s_%s.json" % (mid, phase))
            if os.path.exists(res):
                continue
            t0 = time.time()
            log(event="start", method=mid, phase=phase, wall=wall, seed=seed)
            with open(os.path.join(HERE, "logs", "%s_%s.log" % (mid, phase)), "w") as lf:
                r = subprocess.run([sys.executable, os.path.join(HERE, script), phase, str(wall), str(seed)], cwd=HERE,
                                   stdout=lf, stderr=subprocess.STDOUT, env=env, timeout=wall + 1800)
            log(event="end", method=mid, phase=phase, rc=r.returncode, wall_s=round(time.time() - t0, 1),
                result_exists=os.path.exists(res))
    log(event="driver_done")


if __name__ == "__main__":
    main()
