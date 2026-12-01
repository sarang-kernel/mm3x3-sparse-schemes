"""Phase-2 job 06: the 10 structured 6-7-product neighbourhoods of the 138 at budget 137, 24 h wall each.  python sweep_nbhd_24h.py HOURS WORKERS"""
import json, os, sys, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
HOURS, WORKERS = float(sys.argv[1]), int(sys.argv[2]); SCHEME, SUP = "ours138_mod3.txt", 138
WALL, CONFLICTS = int(os.environ.get("NB_WALL", 86400)), int(os.environ.get("NB_CONFLICTS", 2_000_000_000)); DEADLINE = time.time() + HOURS * 3600
LOG, STATUS = "log_24h.jsonl", "status_24h.json"; env = dict(os.environ, PYTHONPATH=os.getcwd()); lock = threading.Lock()
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "phase": None, "done": 0, "counts": {}, "stopped_because": None}
def run(s, budget, scheme=None):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "m5worker.py", scheme or SCHEME, ",".join(map(str, s)), str(budget), "span", str(CONFLICTS)], capture_output=True, text=True, timeout=WALL, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"set": sorted(s), "budget": budget, "status": "TIMEOUT"}
    except Exception as e: rec = {"set": sorted(s), "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time() - t0, 1); return rec
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def main():
    sets = json.load(open("sets_6to7.json")); cert = json.load(open("kruskal_certified.json")); done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            r = json.loads(l)
            if r.get("budget") == SUP - 1 and r["status"] in ("UNSAT", "SAT"): done.add(tuple(r["set"]))
    state["phase"] = "calibration"; save(); rng = random.Random(7)
    calA = []                     # gate A: budget 138 must be SAT at 138 (span encoding finds the 138 itself)
    calB = []     # gate B: Kruskal-certified subsets must be UNSAT at 137 (audit of the filter)
    with ThreadPoolExecutor(WORKERS) as ex:
        ra = list(ex.map(lambda s: run(s, SUP), calA)); rb = list(ex.map(lambda s: run(s, SUP - 1), calB))
        rc = run([5, 6, 7, 15, 17, 18, 22], 141, "control_flip.txt")
    state["calibration"] = {"A": [(c["set"], c["status"], c.get("support")) for c in ra], "B": [(c["set"], c["status"]) for c in rb], "C": (rc["status"], rc.get("support"), rc.get("valid"))}
    if not (all(c["status"] == "SAT" and c.get("support") == SUP and c.get("valid") for c in ra) and all(c["status"] == "UNSAT" for c in rb) and rc["status"] == "SAT" and rc.get("valid") and rc.get("support", 999) <= 141):
        state["stopped_because"] = "calibration gate failed"; save(); return
    todo = [s for s in sets if tuple(s) not in done]; state["phase"] = "sweep"; state["todo"] = len(todo); save()
    with ThreadPoolExecutor(WORKERS) as ex, open(LOG, "a") as log:
        futs = [ex.submit(run, s, SUP - 1) for s in todo]
        for f in as_completed(futs):
            r = f.result()
            with lock:
                log.write(json.dumps(r) + "\n"); log.flush(); state["done"] += 1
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
