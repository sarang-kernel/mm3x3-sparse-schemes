"""Symmetric-subspace exact descent.  python symdescent.py START F K_FREE HOURS WORKERS
From START (cyclic scheme in generator order), try every K_FREE-subset of the F+K generators at budget support-3 (mod 3).
On SAT (verified exact mod 3 and support < current), restart the enumeration from the new scheme.  Resumable via log.jsonl."""
import os, sys, json, time, itertools, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
START, F, KF, HOURS, WORKERS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
K = (23 - F) // 3; DEADLINE = time.time() + HOURS * 3600; LIMIT, WALL = int(os.environ.get("CYC_LIMIT", 300_000_000)), int(os.environ.get("CYC_WALL", 3600))
LOG, STATUS = "log.jsonl", "status.json"; lock = threading.Lock()
state = {"start": START, "F": F, "k_free": KF, "started": time.time(), "deadline": DEADLINE, "levels": [], "stopped_because": None}
def sup(fp): return sum(1 for l in open(fp).read().split("\n")[1:] if l.strip() for v in l.split() if int(v))
def save():
    for _ in range(50):
        try: json.dump(state, open(STATUS + ".tmp", "w")); os.replace(STATUS + ".tmp", STATUS); return
        except PermissionError: time.sleep(0.1)
def run(cur, budget, free):
    tag = f"{os.path.basename(cur)[:-4]}_b{budget}_{free.replace(',', '')}"; out = f"hits/{tag}.txt"; t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "cyc3sat.py", str(F), str(budget), str(LIMIT), out, cur, free], capture_output=True, text=True, timeout=WALL)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"free": free, "budget": budget, "status": "TIMEOUT"}
    except Exception as e: rec = {"free": free, "budget": budget, "status": "ERR", "err": repr(e)[:200]}
    rec.update(start=cur, wall=round(time.time() - t0, 1), out=out); return rec
def main():
    os.makedirs("hits", exist_ok=True); cur = START; done = set()
    if os.path.exists(LOG):
        for l in open(LOG):
            r = json.loads(l)
            if r["status"] in ("UNSAT", "SAT"): done.add((r["start"], r["budget"], r["free"]))
            if r["status"] == "SAT" and r.get("valid_mod3") and r.get("support", 999) < sup(r["start"]): cur = r["out"]
    gens = [f"F{i}" for i in range(F)] + [f"O{i}" for i in range(K)]
    with open(LOG, "a") as log:
        while True:
            s = sup(cur); budget = s - 3; subsets = [",".join(c) for c in itertools.combinations(gens, KF)]
            todo = [fr for fr in subsets if (cur, budget, fr) not in done]
            lvl = {"start": cur, "support": s, "budget": budget, "n": len(subsets), "counts": {}}; state["levels"].append(lvl); save()
            improved = None
            with ThreadPoolExecutor(WORKERS) as ex:
                futs = [ex.submit(run, cur, budget, fr) for fr in todo]
                for f in as_completed(futs):
                    r = f.result()
                    with lock:
                        log.write(json.dumps(r) + "\n"); log.flush(); lvl["counts"][r["status"]] = lvl["counts"].get(r["status"], 0) + 1
                        if r["status"] == "SAT" and r.get("valid_mod3") and r.get("support", 999) < s and not improved: improved = r["out"]
                        if os.path.exists("STOP"): state["stopped_because"] = "STOP file"
                        if time.time() > DEADLINE: state["stopped_because"] = "deadline"
                        save()
                        if improved or state["stopped_because"]:
                            for g in futs: g.cancel()
                            break
            if improved:
                cur = improved; lvl["improved_to"] = cur; save()
                if sup(cur) <= 138: state["stopped_because"] = f"support {sup(cur)} reached: {cur}"; save(); return
                continue
            if state["stopped_because"]: save(); return
            state["stopped_because"] = f"level complete without improvement at support {s}"; save(); return
if __name__ == "__main__": main()
