"""Resumable m=5 rebuild sweep of the 138 mod P at budget 137 (PREREG_phase2 job 03).  python sweep5p.py P HOURS WORKERS"""
import json, os, sys, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
P = int(sys.argv[1]); HOURS, WORKERS = float(sys.argv[2]), int(sys.argv[3]); SCHEME, SUP = f"ours138_mod{P}.txt", 138
WALL, CONFLICTS = int(os.environ.get("M5_WALL", 3600)), int(os.environ.get("M5_CONFLICTS", 60_000_000)); DEADLINE = time.time() + HOURS * 3600
LOG, STATUS = "log.jsonl", "status.json"; env = dict(os.environ, PYTHONPATH=os.getcwd()); lock = threading.Lock()
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "phase": None, "done": 0, "counts": {}, "stopped_because": None}
def run(s, budget, scheme=None):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "m5pworker.py", str(P), scheme or SCHEME, ",".join(map(str, s)), str(budget), str(CONFLICTS)], capture_output=True, text=True, timeout=WALL, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"set": sorted(s), "budget": budget, "status": "TIMEOUT"}
    except Exception as e: rec = {"set": sorted(s), "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time() - t0, 1); return rec
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def main():
    sets = json.load(open("sets.json")); cert = json.load(open("kruskal_certified.json")); done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            r = json.loads(l)
            if r.get("budget") == SUP - 1 and r["status"] in ("UNSAT", "SAT"): done.add(tuple(r["set"]))
    state["phase"] = "calibration"; save(); rng = random.Random(7)
    calA = rng.sample(sets, 5)                     # gate A: budget 138 must be SAT at 138 (span encoding finds the 138 itself)
    calB = rng.sample(cert, 6)     # gate B: Kruskal-certified subsets must be UNSAT at 137 (audit of the filter)
    with ThreadPoolExecutor(WORKERS) as ex:
        ra = list(ex.map(lambda s: run(s, SUP), calA)); rb = list(ex.map(lambda s: run(s, SUP - 1), calB))
    ctl = json.load(open("ctrl_flip_mod5.json")); others = [i for i in range(23) if i not in ctl["changed"]]
    calC = [sorted(ctl["changed"] + rng.sample(others, 3)) for _ in range(3)]      # gate C: flip-worsened 138 must be repaired to <= support-1 with its 2 changed products freed
    with ThreadPoolExecutor(WORKERS) as ex: rc = list(ex.map(lambda s: run(s, ctl["support"] - 1, "ctrl_flip_mod5.txt"), calC))
    state["calibration"] = {"A": [(c["set"], c["status"], c.get("support")) for c in ra], "B": [(c["set"], c["status"]) for c in rb], "C": [(c["set"], c["status"], c.get("support")) for c in rc]}
    if not (all(c["status"] == "SAT" and c.get("support") == SUP and c.get("valid") for c in ra) and all(c["status"] == "UNSAT" for c in rb) and all(c["status"] == "SAT" and c.get("valid") for c in rc)):
        state["stopped_because"] = "calibration gate failed"; save(); return
    certset = set(map(tuple, cert)); todo = [s for s in sets if tuple(s) not in done and tuple(s) not in certset]; state["phase"] = "sweep"; state["todo"] = len(todo); save()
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
