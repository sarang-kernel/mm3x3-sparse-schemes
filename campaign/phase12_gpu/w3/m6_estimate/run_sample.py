"""Driver for the six-product timing sample (measured estimate only; never the full sweep).

Order: (1) positive control at budget 138 (must be SAT, valid mod 3, support <= 138, else stop);
(2) the sampled representatives at budget 137 in sample order, at most WORKERS solver processes at a time, each killed at
WALL seconds (recorded as TIMEOUT, never as UNSAT); (3) optional m=5 calibration instances (calib.json) if the start
deadline has not passed.  A SAT answer at budget 137 stops everything (STOP_SAT written, running workers killed).
A file named STOP in this folder stops new launches.  Results: m6_sample_log.jsonl (one line per instance),
m6_status.json.
Usage: python run_sample.py WORKERS WALL START_DEADLINE_H
"""
import json, os, subprocess, sys, time

WORKERS, WALL, DEADLINE_H = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
T0 = time.time()
LOG = "m6_sample_log.jsonl"
os.makedirs("wlogs", exist_ok=True)
samp = json.load(open("m6_sample.json"))
calib = json.load(open("calib.json")) if os.path.exists("calib.json") else []
status = dict(started=time.strftime("%Y-%m-%d %H:%M:%S"), workers=WORKERS, wall_s=WALL, start_deadline_h=DEADLINE_H,
              phase="control", done=0, running=[], stopped=None)


def save_status():
    status["elapsed_s"] = round(time.time() - T0, 1)
    json.dump(status, open("m6_status.json.tmp", "w"), indent=1); os.replace("m6_status.json.tmp", "m6_status.json")


def launch(job):
    name = f"{job['phase']}_{job['order']:02d}"
    out = open(os.path.join("wlogs", name + ".out"), "w")
    p = subprocess.Popen([sys.executable, "m6worker.py", ",".join(map(str, job["freed"])), str(job["budget"])],
                         stdout=out, stderr=subprocess.STDOUT, cwd=HERE)
    return dict(job=job, p=p, t=time.time(), out=out, name=name)


def finish(r, killed):
    r["out"].close()
    wall = round(time.time() - r["t"], 1)
    rec = dict(r["job"]); rec.update(wall_s=wall, rc=r["p"].returncode)
    if killed:
        rec["status"] = "TIMEOUT" if killed == "wall" else "KILLED_" + killed
    else:
        lines = [l for l in open(os.path.join("wlogs", r["name"] + ".out")).read().splitlines() if l.startswith("{")]
        if lines:
            w = json.loads(lines[-1]); rec.update({k: v for k, v in w.items() if k not in ("set", "budget")})
        else:
            rec["status"] = "ERR"
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    status["done"] += 1
    return rec


def run(jobs, stop_on_sat_budget=137):
    queue = list(jobs); running = []
    while queue or running:
        while queue and len(running) < WORKERS and not os.path.exists("STOP") and not os.path.exists("STOP_SAT") \
                and time.time() - T0 < DEADLINE_H * 3600:
            running.append(launch(queue.pop(0)))
        if not running:
            for j in queue:
                with open(LOG, "a") as f:
                    f.write(json.dumps(dict(j, status="NOT_STARTED")) + "\n")
            return
        time.sleep(2)
        still = []
        for r in running:
            if r["p"].poll() is not None:
                rec = finish(r, None)
                if rec.get("status") == "SAT" and rec["budget"] <= stop_on_sat_budget:
                    open("STOP_SAT", "w").write(json.dumps(rec))
                    for o in running:
                        if o is not r and o["p"].poll() is None:
                            o["p"].kill(); o["p"].wait(); finish(o, "sat_stop")
                    status["stopped"] = "SAT at budget %d" % rec["budget"]; save_status(); return
            elif time.time() - r["t"] > WALL:
                r["p"].kill(); r["p"].wait(); finish(r, "wall")
            else:
                still.append(r)
        running = still
        status["running"] = [r["name"] for r in running]; save_status()


if len(sys.argv) > 4 and sys.argv[4] == "nocontrol":
    # second launch (14 Nov 2026): the solver control of the first launch timed out at the wall limit; the
    # encoding was then checked by assignment (control_assume.py, control_assume.json) and the sample runs without it
    status["control"] = "skipped in this launch; see control_assume.json and the first launch's control record"
else:
    ctrl = dict(phase="control", order=0, freed=samp["control"]["freed"], budget=138)
    run([ctrl], stop_on_sat_budget=137)
    crec = [json.loads(l) for l in open(LOG) if json.loads(l)["phase"] == "control"][-1]
    status["control"] = dict(status=crec.get("status"), valid=crec.get("valid"), support=crec.get("support"),
                             wall_s=crec.get("wall_s"))
    if not (crec.get("status") == "SAT" and crec.get("valid") is True and crec.get("support", 999) <= 138):
        status["stopped"] = "control failed"; save_status(); sys.exit(1)
if calib:   # short m=5 instances (10-27 s in the original sweep): solver/load calibration against the m5 sweep
    status["phase"] = "calib_m5"; save_status()
    run([dict(phase="calib_m5", order=n, freed=c["set"], budget=137, m5_sweep_sec=c["sec"]) for n, c in enumerate(calib)])
if not os.path.exists("STOP_SAT"):
    status["phase"] = "sample"; save_status()
    run([dict(phase="sample", order=x["order"], rep_index=x["rep_index"], freed=x["freed"], budget=137)
         for x in samp["sample"]])
status["phase"] = "finished"; status["running"] = []; save_status()
