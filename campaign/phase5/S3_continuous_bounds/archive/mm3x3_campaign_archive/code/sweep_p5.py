"""Detached driver for the pre-registered mod-5 four-product sweep (PREREG_m4_p5.md, same folder).
Run from this folder:  <python-with-pysat> sweep_p5.py <deadline_hours>
Resumable: sets already resolved in m4p5_log.jsonl are skipped.  Stops on: SAT <= 137, instrument-failure rate,
deadline, or a file named STOP in this folder.  The append-only log is the record; status is advisory."""
import json, os, sys, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

P, WORKERS, WALL = 5, 7, 900
DEADLINE = time.time() + float(sys.argv[1]) * 3600
LOG, STATUS, ALERT = "m4p5_log.jsonl", "m4p5_status.json", "m4p5_ALERT.txt"
PY = sys.executable
env = dict(os.environ); env["PYTHONPATH"] = os.getcwd()
lock = threading.Lock()
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "phase": None,
         "done_this_launch": 0, "counts": {}, "stopped_because": None}

def run(setlist, budget):
    a = [PY, "m4p5sbworker.py", str(P), ",".join(map(str, setlist)), str(budget)]
    t0 = time.time()
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=WALL, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        rec = {"p": P, "set": sorted(setlist), "budget": budget, "status": "TIMEOUT"}
    except Exception as e:
        rec = {"p": P, "set": sorted(setlist), "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time() - t0, 1)
    return rec

def save_status():
    for _ in range(50):          # Windows: os.replace fails while a reader holds the file; never crash on it
        try:
            with open(STATUS + ".tmp", "w") as f: json.dump(state, f)
            os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError:
            time.sleep(0.1)

def stop(reason):
    state["stopped_because"] = reason; save_status()

def main():
    sets = json.load(open("m4_sets.json"))
    done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            try: r = json.loads(l)
            except Exception: continue
            if r.get("budget") == 137 and r["status"] in ("UNSAT", "SAT"): done.add(tuple(r["set"]))
    state["phase"] = "calibration"; save_status()
    rng = random.Random(7)
    cal = [sorted(rng.sample(range(23), 4)) for _ in range(5)]
    with ThreadPoolExecutor(WORKERS) as ex:
        cres = list(ex.map(lambda s: run(s, 138), cal))
    state["calibration"] = [(c["set"], c["status"], c.get("support"), c.get("valid")) for c in cres]
    if not all(c["status"] == "SAT" and c.get("support") == 138 and c.get("valid") for c in cres):
        return stop("calibration gate failed")
    bad = 0
    for phase in ("phase1", "phase2"):
        state["phase"] = phase; save_status()
        todo = iter([s for s in sets[phase] if tuple(s) not in done])
        with ThreadPoolExecutor(WORKERS) as ex:
            futs = {}
            def submit_next():
                if os.path.exists("STOP") or time.time() > DEADLINE: return
                s = next(todo, None)
                if s is not None: futs[ex.submit(run, s, 137)] = s
            for _ in range(WORKERS * 2): submit_next()
            while futs:
                f = next(as_completed(list(futs))); futs.pop(f); rec = f.result()
                with lock:
                    with open(LOG, "a") as fh: fh.write(json.dumps(rec) + "\n")
                    state["done_this_launch"] += 1
                    state["counts"][rec["status"]] = state["counts"].get(rec["status"], 0) + 1
                    save_status()
                if rec["status"] == "SAT" and rec.get("support", 999) <= 137:
                    open(ALERT, "w").write(json.dumps(rec) + "\n"); open("STOP", "w").write("SAT at <=137\n")
                if rec["status"] in ("TIMEOUT", "ERR") and state["done_this_launch"] <= 100:
                    bad += 1
                    if bad > 2: open("STOP", "w").write("instrument failure rate\n")
                submit_next()
        if os.path.exists("STOP"): return stop(open("STOP").read().strip())
        if time.time() > DEADLINE: return stop("deadline")
    stop("completed")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        stop("driver crashed: " + repr(e)[:300])
