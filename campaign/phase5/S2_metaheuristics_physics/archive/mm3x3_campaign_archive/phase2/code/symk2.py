"""Phase-2 job 04/05: the 42 open k=2 p=5 scaled-mirror cases at budget 137 (no shape cap), then the same with FREEW=1 (gauge-free W).
python symk2.py HOURS WORKERS ; log symk2.jsonl ; gates first."""
import os, sys, json, time, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
HOURS, WORKERS = float(sys.argv[1]), int(sys.argv[2]); WALL = int(os.environ.get("SYM_WALL", 7200)); DEADLINE = time.time() + HOURS * 3600
specs = json.load(open("specs.json")); unsat_known = json.load(open("unsat_known.json")); lock = threading.Lock(); LOG = open("symk2.jsonl", "a")
def run(spec, budget, freew):
    env = dict(os.environ, FREEW="1" if freew else "0"); t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "gfpbbsym.py", "5", "ours138_mod5.txt", str(budget), spec, "mirror_lambda_p5.txt"], capture_output=True, text=True, timeout=WALL, env=env)
        line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "ERR " + r.stderr[-200:]
        status = line.split()[0]
    except subprocess.TimeoutExpired: line, status = "TIMEOUT", "TIMEOUT"
    rec = {"spec": spec, "budget": budget, "freew": freew, "status": status, "line": line[:200], "sec": round(time.time() - t0, 1)}
    with lock: LOG.write(json.dumps(rec) + "\n"); LOG.flush()
    return rec
gates = [(specs[0], 138, False), (specs[0], 138, True), (unsat_known[0], 137, False)]
with ThreadPoolExecutor(WORKERS) as ex: gr = list(ex.map(lambda a: run(*a), gates))
ok = gr[0]["status"] == "SAT" and gr[1]["status"] == "SAT" and gr[2]["status"] == "UNSAT"
json.dump({"gates": gr, "ok": ok}, open("gates.json", "w"), indent=1)
if not ok: sys.exit("gate failed")
for freew in (False, True):
    done = set()
    if os.path.exists("symk2.jsonl"):
        for l in open("symk2.jsonl"):
            r = json.loads(l)
            if r["budget"] == 137 and r["freew"] == freew and r["status"] in ("UNSAT", "SAT"): done.add(r["spec"])
    todo = [sp for sp in specs if sp not in done]
    with ThreadPoolExecutor(WORKERS) as ex:
        futs = [ex.submit(run, sp, 137, freew) for sp in todo]
        for f in as_completed(futs):
            r = f.result()
            if r["status"] == "SAT" or os.path.exists("STOP") or time.time() > DEADLINE:
                for g in futs: g.cancel()
                break
    if os.path.exists("STOP") or time.time() > DEADLINE: break
open("SYMK2_DONE", "w").write(time.strftime("%Y-%m-%d %H:%M"))
