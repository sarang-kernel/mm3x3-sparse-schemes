"""python pdriver.py SPECS OUTDIR WORKERS WALL_PER_INSTANCE  -> OUTDIR/log.jsonl (one record per instance), OUTDIR/status.json"""
import sys, os, json, time, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
SPECS, OUT, WORKERS, WALL = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(OUT, "log.jsonl"); STATUS = os.path.join(OUT, "status.json")
os.makedirs(OUT, exist_ok=True); lock = threading.Lock()
specs = [json.loads(l) for l in open(SPECS)]
done = set()
if os.path.exists(LOG):
    for l in open(LOG):
        r = json.loads(l)
        if r.get("verdict") in ("SAT", "UNSAT"): done.add(r["id"])
state = {"pid": os.getpid(), "started": time.time(), "n": len(specs), "done": len(done), "counts": {}, "finished": False}
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def run(i):
    sp = specs[i]; t0 = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "pworker.py"), SPECS, str(i), OUT], capture_output=True, text=True, timeout=WALL, cwd=HERE)
        if r.returncode != 0: rec = {"id": sp["id"], "family": sp["family"], "verdict": "ERR", "err": r.stderr[-600:]}
        else: rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"id": sp["id"], "family": sp["family"], "verdict": "TIMEOUT", "wall_limit": WALL}
    except Exception as e: rec = {"id": sp["id"], "family": sp["family"], "verdict": "ERR", "err": repr(e)[:300]}
    rec["wall"] = round(time.time() - t0, 1); return rec
save()
todo = [i for i in range(len(specs)) if specs[i]["id"] not in done]
with ThreadPoolExecutor(WORKERS) as ex, open(LOG, "a") as log:
    for rec in ex.map(run, todo):
        with lock:
            log.write(json.dumps(rec) + "\n"); log.flush(); state["done"] += 1
            key = f"{rec.get('verdict')}/{rec.get('check', rec.get('sat_trace_check', '-'))}"; state["counts"][key] = state["counts"].get(key, 0) + 1; save()
state["finished"] = True; state["ended"] = time.time(); save()
