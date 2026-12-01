"""Detached driver for the pre-registered 4-product sweep (see PREREG_m4_sweep.md).
Resumable: sets already in m4_log.jsonl are skipped.  Stops on: SAT <= 137, instrument-failure rate,
deadline, or the presence of a file named STOP.  Writes m4_status.json after every instance."""
import json, os, sys, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

WORKERS, WALL, CONFLICTS = 7, 300, 10_000_000
DEADLINE = time.time() + float(sys.argv[1]) * 3600 if len(sys.argv) > 1 else time.time() + 4.5 * 3600
LOG, STATUS, ALERT = "m4_log.jsonl", "m4_status.json", "m4_ALERT.txt"
env = dict(os.environ); env["PYTHONPATH"] = os.getcwd()
lock = threading.Lock()
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "phase": None,
         "done": 0, "counts": {}, "stopped_because": None}

def run(setlist, budget, limit=CONFLICTS):
    a = [sys.executable, "m4worker.py", ",".join(map(str, setlist)), str(budget), str(limit)]
    t0 = time.time()
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=WALL, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        rec = {"set": sorted(setlist), "budget": budget, "status": "TIMEOUT"}
    except Exception as e:
        rec = {"set": sorted(setlist), "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time() - t0, 1)
    return rec

def save_status():
    # Windows: os.replace fails with PermissionError if a reader has STATUS open at that instant.
    # Retry briefly; a missed status update must never kill the sweep (the log is the record).
    for _ in range(50):
        try:
            with open(STATUS + ".tmp", "w") as f: json.dump(state, f)
            os.replace(STATUS + ".tmp", STATUS)
            return
        except PermissionError:
            time.sleep(0.1)

def stop(reason):
    state["stopped_because"] = reason; save_status()

def main():
    sets = json.load(open("m4_sets.json"))
    done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            r = json.loads(l)
            if r.get("budget") == 137 and r["status"] in ("UNSAT", "SAT"): done.add(tuple(r["set"]))
    # stop rule 1: calibration gate
    state["phase"] = "calibration"; save_status()
    rng = random.Random(7)
    cal = [sorted(rng.sample(range(23), 4)) for _ in range(5)]
    with ThreadPoolExecutor(WORKERS) as ex:
        cres = list(ex.map(lambda s: run(s, 138), cal))
    state["calibration"] = [(c["set"], c["status"], c.get("support")) for c in cres]
    if not all(c["status"] == "SAT" and c.get("support") == 138 for c in cres):
        return stop("calibration gate failed")
    for phase in ("phase1", "phase2"):
        state["phase"] = phase; save_status()
        todo = [s for s in sets[phase] if tuple(s) not in done]
        bad_first100 = 0; n_this = 0
        with ThreadPoolExecutor(WORKERS) as ex:
            futs = {}
            it = iter(todo)
            def submit_next():
                if os.path.exists("STOP") or time.time() > DEADLINE: return False
                s = next(it, None)
                if s is None: return False
                futs[ex.submit(run, s, 137)] = s; return True
            for _ in range(WORKERS * 2): submit_next()
            while futs:
                f = next(as_completed(list(futs)))
                futs.pop(f); rec = f.result()
                with lock:
                    with open(LOG, "a") as fh: fh.write(json.dumps(rec) + "\n")
                    state["done"] += 1; n_this += 1
                    state["counts"][rec["status"]] = state["counts"].get(rec["status"], 0) + 1
                    save_status()
                if rec["status"] == "SAT" and rec.get("support", 999) <= 137:
                    open(ALERT, "w").write(json.dumps(rec) + "\n")
                    open("STOP", "w").write("SAT at <=137\n")            # stop rule 2
                if rec["status"] in ("TIMEOUT", "LIMIT", "ERR") and state["done"] <= 100:
                    bad_first100 += 1
                    if bad_first100 > 2:
                        open("STOP", "w").write("instrument failure rate\n")  # stop rule 3
                submit_next()
        if os.path.exists("STOP"): return stop(open("STOP").read().strip())
        if time.time() > DEADLINE: return stop("deadline")                  # stop rule 4
    stop("completed")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        stop("driver crashed: " + repr(e)[:300])
