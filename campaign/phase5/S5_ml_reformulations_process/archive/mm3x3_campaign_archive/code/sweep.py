"""Resumable exhaustive m=4 sweep of SCHEME at budget support-1 (see PREREG.md).
  python sweep.py SCHEME SUPPORT HOURS WORKERS"""
import json, os, sys, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
SCHEME, SUP, HOURS, WORKERS = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
WALL, CONFLICTS = 300, 10_000_000; DEADLINE = time.time() + HOURS*3600
LOG, STATUS = "log.jsonl", "status.json"
env = dict(os.environ, PYTHONPATH=os.getcwd(), SCHEME=SCHEME); lock = threading.Lock()
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "phase": None, "done": 0, "counts": {}, "stopped_because": None}
def run(s, budget):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "mworker.py", ",".join(map(str, s)), str(budget), str(CONFLICTS)], capture_output=True, text=True, timeout=WALL, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"set": sorted(s), "budget": budget, "status": "TIMEOUT"}
    except Exception as e: rec = {"set": sorted(s), "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time()-t0, 1); return rec
def save():
    for _ in range(50):
        try:
            json.dump(state, open(STATUS+".tmp", "w")); os.replace(STATUS+".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def main():
    sets = json.load(open("sets.json")); done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            r = json.loads(l)
            if r.get("budget") == SUP-1 and r["status"] in ("UNSAT", "SAT"): done.add(tuple(r["set"]))
    state["phase"] = "calibration"; save()
    rng = random.Random(7); cal = [sorted(rng.sample(range(23), 4)) for _ in range(5)]
    with ThreadPoolExecutor(WORKERS) as ex: cres = list(ex.map(lambda s: run(s, SUP), cal))
    state["calibration"] = [(c["set"], c["status"], c.get("support")) for c in cres]
    if not all(c["status"] == "SAT" and c.get("support") == SUP for c in cres):
        state["stopped_because"] = "calibration gate failed"; save(); return
    todo = [s for s in sets if tuple(s) not in done]; state["phase"] = "sweep"; state["todo"] = len(todo); save()
    with ThreadPoolExecutor(WORKERS) as ex, open(LOG, "a") as log:
        futs = [ex.submit(run, s, SUP-1) for s in todo]
        for f in as_completed(futs):
            r = f.result()
            with lock:
                log.write(json.dumps(r)+"\n"); log.flush(); state["done"] += 1
                state["counts"][r["status"]] = state["counts"].get(r["status"], 0) + 1
                if r["status"] == "SAT": state["stopped_because"] = f"SAT support {r.get('support')} set {r['set']}"
                if os.path.exists("STOP"): state["stopped_because"] = "STOP file"
                if time.time() > DEADLINE: state["stopped_because"] = "deadline"
                save()
                if state["stopped_because"]:
                    for g in futs: g.cancel()
                    break
    if not state["stopped_because"]: state["stopped_because"] = "complete"
    save()
if __name__ == "__main__": main()
