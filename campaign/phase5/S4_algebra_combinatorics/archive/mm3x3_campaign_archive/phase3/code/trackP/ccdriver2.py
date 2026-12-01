"""python ccdriver2.py CASES.json ORDER.json OUTDIR WORKERS CUBE_WALL_SEC HOURS
Same cubes as ccdriver.py (511 U-patterns of the first freed product, ordered by number of nonzeros then mask) but
the cases in ORDER.json are processed ROUND-ROBIN: cube i of every case before cube i+1 of any case, so every case
receives the same coverage when the HOURS budget runs out.  Log OUTDIR/cubes.jsonl (shared with ccdriver.py, resumable);
status OUTDIR/status2.json.  A case whose cube is verified SAT gets no further cubes; STOP file / HOURS end the run."""
import sys, os, json, time, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
CASES, ORDER, OUT, WORKERS, CWALL, HOURS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(OUT, "cubes.jsonl"); STATUS = os.path.join(OUT, "status2.json")
os.makedirs(OUT, exist_ok=True); lock = threading.Lock(); DEADLINE = time.time() + HOURS * 3600
cases = json.load(open(CASES)); order = json.load(open(ORDER))
ms = sorted(range(1, 512), key=lambda m: (bin(m).count("1"), m))
pats = ["".join("1" if (m >> c) & 1 else "0" for c in range(9)) for m in ms]
done = {}; satcase = set()
if os.path.exists(LOG):
    for l in open(LOG):
        r = json.loads(l)
        if r["status"] in ("SAT", "UNSAT"): done[(r["case"], r["pattern"])] = r
        if r["status"] == "SAT" and r.get("model_valid_modp_independent"): satcase.add(r["case"])
state = {"pid": os.getpid(), "started": time.time(), "deadline": DEADLINE, "cube_wall": CWALL, "mode": "round-robin", "order": order,
         "cases": {c: {"n_cubes": len(pats), "counts": {}, "sat": None} for c in order}, "stopped_because": None}
for (c, pat), r in done.items():
    if c in state["cases"]: state["cases"][c]["counts"][r["status"]] = state["cases"][c]["counts"].get(r["status"], 0) + 1
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def run(job):
    cid, pat = job
    if cid in satcase or state["stopped_because"]: return None
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "ccworker.py"), CASES, cid, pat, OUT], capture_output=True, text=True, timeout=CWALL, cwd=HERE)
        if r.returncode != 0: rec = {"case": cid, "pattern": pat, "status": "ERR", "err": r.stderr[-500:]}
        else: rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"case": cid, "pattern": pat, "status": "TIMEOUT"}
    except Exception as e: rec = {"case": cid, "pattern": pat, "status": "ERR", "err": repr(e)[:300]}
    rec["wall"] = round(time.time() - t0, 1)
    with lock:
        log.write(json.dumps(rec) + "\n"); log.flush(); cs = state["cases"][cid]
        cs["counts"][rec["status"]] = cs["counts"].get(rec["status"], 0) + 1
        if rec["status"] == "SAT" and rec.get("model_valid_modp_independent"): cs["sat"] = rec; satcase.add(cid)
        if os.path.exists(os.path.join(OUT, "STOP")): state["stopped_because"] = "STOP file"
        if time.time() > DEADLINE: state["stopped_because"] = "deadline"
        save()
    return rec
jobs = [(cid, pat) for pat in pats for cid in order if (cid, pat) not in done and cid not in satcase]
state["n_jobs"] = len(jobs); save()
with open(LOG, "a") as log, ThreadPoolExecutor(WORKERS) as ex:
    list(ex.map(run, jobs))
if not state["stopped_because"]: state["stopped_because"] = "complete"
state["ended"] = time.time(); save()
