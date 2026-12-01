"""s4lib.py -- launch detached linworker jobs, poll them with wall enforcement, log scoreboard lines."""
import os, sys, json, time, subprocess, psutil
BASE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(BASE, "runs"); os.makedirs(RUNS, exist_ok=True)
SCORE = os.path.join(BASE, "scoreboard_S4.jsonl")
LIVE = {}      # name -> dict(proc, wall, t0, out)

def launch(name, spec, wall, conf=2_000_000_000, plant=None, solver="cadical153"):
    d = os.path.join(RUNS, name); os.makedirs(d, exist_ok=True)
    job = dict(spec=spec, out=os.path.join(d, "result.json"), conf=conf, plant=plant, solver=solver, wall=wall)
    jp = os.path.join(d, "job.json"); json.dump(job, open(jp, "w"))
    for f in ("result.json",):
        p = os.path.join(d, f)
        if os.path.exists(p): os.remove(p)
    so = open(os.path.join(d, "stdout.txt"), "w"); se = open(os.path.join(d, "stderr.txt"), "w")
    proc = subprocess.Popen([sys.executable, os.path.join(BASE, "linworker.py"), jp], stdout=so, stderr=se,
                            creationflags=0x208, cwd=d)
    LIVE[name] = dict(proc=proc, wall=wall, t0=time.time(), out=job["out"], dir=d)
    return name

def _kill(proc):
    try:
        p = psutil.Process(proc.pid)
        for ch in p.children(recursive=True): ch.kill()
        p.kill()
    except Exception: pass

def poll():
    """returns dict name -> result for finished jobs (removing them from LIVE); kills jobs past wall"""
    done = {}
    for name, j in list(LIVE.items()):
        res = None
        if os.path.exists(j["out"]):
            try: res = json.load(open(j["out"]))
            except Exception: res = None
        running = j["proc"].poll() is None
        el = time.time() - j["t0"]
        if res and res["status"] in ("SAT", "UNSAT"):
            res["wall_s"] = round(el, 1); done[name] = res; del LIVE[name]
            if running: _kill(j["proc"])
        elif not running:
            res = res or dict(status="CRASH"); res["wall_s"] = round(el, 1)
            if res["status"] in ("BUILDING", "SOLVING"): res["status"] = "CRASH"
            res["stderr"] = open(os.path.join(j["dir"], "stderr.txt")).read()[-800:]
            done[name] = res; del LIVE[name]
        elif el > j["wall"]:
            _kill(j["proc"]); time.sleep(0.5)
            res = res or {}; res.update(status="TIMEOUT", wall_s=round(el, 1)); done[name] = res; del LIVE[name]
            json.dump(res, open(j["out"], "w"))
    return done

def status():
    return {n: dict(elapsed=round(time.time() - j["t0"]), wall=j["wall"],
                    stage=(json.load(open(j["out"]))["status"] if os.path.exists(j["out"]) else "starting"))
            for n, j in LIVE.items()}

def wait_all(names=None, poll_s=20, max_s=None):
    t0 = time.time(); results = {}
    while True:
        results.update(poll())
        pending = [n for n in LIVE if names is None or n in names]
        if not pending: return results
        if max_s and time.time() - t0 > max_s: return results
        time.sleep(poll_s)

def log(method, decision, gate, budget, best_result, points, seconds, notes, **extra):
    row = dict(method=method, decision=decision, gate=gate, budget=budget, best_result=best_result, points=points,
               seconds=round(seconds, 1), notes=notes, ts=time.strftime("%Y-%m-%d %H:%M:%S"), **extra)
    with open(SCORE, "a") as f: f.write(json.dumps(row) + "\n")
    return row

def cpu_free():
    return psutil.cpu_percent(interval=1.0)
