"""python ccdriver.py CASES.json ORDER.json OUTDIR WORKERS CUBE_WALL_SEC HOURS
Runs the cases named in ORDER.json sequentially; each case is split into the 511 cubes given by the nonzero pattern of
the first freed product's U factor (cubes ordered by number of nonzeros, then mask).  WORKERS cubes run at a time,
each in its own process with a hard wall of CUBE_WALL_SEC (kill -> TIMEOUT).  Log: OUTDIR/cubes.jsonl (resumable).
A case stops early on a verified SAT cube; the whole run stops at HOURS or on a STOP file."""
import sys, os, json, time, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
CASES, ORDER, OUT, WORKERS, CWALL, HOURS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(OUT, "cubes.jsonl"); STATUS = os.path.join(OUT, "status.json")
os.makedirs(OUT, exist_ok=True); lock = threading.Lock(); DEADLINE = time.time() + HOURS * 3600
cases = json.load(open(CASES)); order = json.load(open(ORDER))
def patterns():
    ms = sorted(range(1, 512), key=lambda m: (bin(m).count("1"), m))
    return ["".join("1" if (m >> c) & 1 else "0" for c in range(9)) for m in ms]
done = {}
if os.path.exists(LOG):
    for l in open(LOG):
        r = json.loads(l)
        if r["status"] in ("SAT", "UNSAT"): done[(r["case"], r["pattern"])] = r
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "cube_wall": CWALL, "cases": {}, "stopped_because": None}
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def run(cid, pat):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "ccworker.py"), CASES, cid, pat, OUT], capture_output=True, text=True, timeout=CWALL, cwd=HERE)
        if r.returncode != 0: rec = {"case": cid, "pattern": pat, "status": "ERR", "err": r.stderr[-500:]}
        else: rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"case": cid, "pattern": pat, "status": "TIMEOUT"}
    except Exception as e: rec = {"case": cid, "pattern": pat, "status": "ERR", "err": repr(e)[:300]}
    rec["wall"] = round(time.time() - t0, 1); return rec
with open(LOG, "a") as log:
    for cid in order:
        if state["stopped_because"]: break
        pats = patterns(); cs = {"n_cubes": len(pats), "counts": {}, "started": time.time(), "sat": None}; state["cases"][cid] = cs; save()
        todo = []
        for pat in pats:
            if (cid, pat) in done: cs["counts"][done[(cid, pat)]["status"]] = cs["counts"].get(done[(cid, pat)]["status"], 0) + 1
            else: todo.append(pat)
        if any(r["status"] == "SAT" for (c, _), r in done.items() if c == cid): cs["sat"] = "from log"; continue
        with ThreadPoolExecutor(WORKERS) as ex:
            futs = [ex.submit(run, cid, pat) for pat in todo]
            for f in as_completed(futs):
                rec = f.result()
                with lock:
                    log.write(json.dumps(rec) + "\n"); log.flush(); cs["counts"][rec["status"]] = cs["counts"].get(rec["status"], 0) + 1
                    if rec["status"] == "SAT" and rec.get("model_valid_modp_independent"): cs["sat"] = rec
                    if os.path.exists(os.path.join(OUT, "STOP")): state["stopped_because"] = "STOP file"
                    if time.time() > DEADLINE: state["stopped_because"] = "deadline"
                    save()
                    if cs["sat"] or state["stopped_because"]:
                        for g in futs: g.cancel()
                        break
        cs["ended"] = time.time(); save()
if not state["stopped_because"]: state["stopped_because"] = "complete"
state["ended"] = time.time(); save()
