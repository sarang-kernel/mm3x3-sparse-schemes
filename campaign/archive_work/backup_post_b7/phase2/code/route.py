"""Route search: python route.py START TARGET NAME HOURS WORKERS SEED [slacks=0,2,4,8,16] [tries_per_slack=72]
Greedy LNS toward TARGET: each step plants one missing target product and rebuilds 2-4 non-shared products of the current scheme
(exact SAT mod 3, span-restricted), accepting the lowest-support result with support <= current + slack.  Restarts on dead ends.
Log: NAME.jsonl (one line per step attempt batch summary + accepted step), NAME_status.json."""
import os, sys, json, time, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import gf3lns_span as G
START, TARGET, NAME = sys.argv[1], sys.argv[2], sys.argv[3]; HOURS, WORKERS, SEED = float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
SLACKS = [int(x) for x in (sys.argv[7] if len(sys.argv) > 7 else "0,2,4,8,16").split(",")]; TRIES = int(sys.argv[8]) if len(sys.argv) > 8 else 72
LIMIT = int(os.environ.get("ROUTE_LIMIT", 3_000_000)); WALL = int(os.environ.get("ROUTE_WALL", 600)); MS = [int(x) for x in os.environ.get("ROUTE_MS", "3,4,5").split(",")]; DEADLINE = time.time() + HOURS * 3600
env = dict(os.environ, PYTHONPATH=os.getcwd()); lock = threading.Lock(); rng = random.Random(SEED)
def code(t):
    t = list(t)
    for off in (0, 9):
        f = next((v for v in t[off:off + 9] if v), 1)
        if f == 2:
            for c in range(off, off + 9): t[c] = (2 * t[c]) % 3
            for c in range(18, 27): t[c] = (2 * t[c]) % 3
    return tuple(t)
tgt = G.load3(TARGET); tcodes = {code(t): i for i, t in enumerate(tgt)}; assert len(tcodes) == 23
def shared_idx(S):
    """indices of S's products that are target products, and the target indices still missing"""
    have = {}
    for i, t in enumerate(S):
        c = code(t)
        if c in tcodes and tcodes[c] not in have.values(): have[i] = tcodes[c]
    return have, [j for j in range(23) if j not in have.values()]
def run(curf, freed, pl, budget):
    try:
        r = subprocess.run([sys.executable, "route_worker.py", curf, TARGET, ",".join(map(str, freed)), str(pl), str(budget), str(LIMIT)], capture_output=True, text=True, timeout=WALL, env=env)
        return json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: return {"freed": freed, "planted": pl, "status": "TIMEOUT"}
    except Exception as e: return {"freed": freed, "planted": pl, "status": "ERR", "err": repr(e)[:200]}
def main():
    log = open(NAME + ".jsonl", "a"); status = {"name": NAME, "start": START, "target": TARGET, "seed": SEED, "restarts": 0, "best_shared": 0, "paths": [], "stopped_because": None}
    def save(): json.dump(status, open(NAME + "_status.json.tmp", "w"), indent=1); os.replace(NAME + "_status.json.tmp", NAME + "_status.json")
    while time.time() < DEADLINE:
        curf = START; S = G.load3(curf); have, missing = shared_idx(S); path = [{"step": 0, "file": curf, "support": G.sup(S), "shared": len(have)}]
        while missing and time.time() < DEADLINE:
            sup = G.sup(S); nonshared = [i for i in range(23) if i not in have]; accepted = None
            for slack in SLACKS:
                cands = []
                for _ in range(TRIES):
                    m = min(rng.choice(MS), len(nonshared))
                    cands.append((sorted(rng.sample(nonshared, m)), rng.choice(missing)))
                results = []
                with ThreadPoolExecutor(WORKERS) as ex:
                    futs = [ex.submit(run, curf, fr, pl, sup + slack) for fr, pl in cands]
                    for f in as_completed(futs):
                        r = f.result(); results.append(r)
                        if r.get("status") == "SAT" and r.get("valid") and r["support"] <= sup + slack:
                            if accepted is None or r["support"] < accepted["support"]: accepted = r
                            if r["support"] <= sup:        # cannot do better than non-increasing: stop the batch
                                for g in futs: g.cancel()
                                break
                        if os.path.exists("STOP") or time.time() > DEADLINE:
                            for g in futs: g.cancel()
                            break
                cnt = {}
                for r in results: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
                log.write(json.dumps({"kind": "batch", "restart": status["restarts"], "step": len(path), "from_support": sup, "shared": len(have), "slack": slack, "tried": len(results), "counts": cnt, "accepted": bool(accepted)}) + "\n"); log.flush()
                if accepted or os.path.exists("STOP"): break
            if os.path.exists("STOP"): status["stopped_because"] = "STOP file"; break
            if not accepted:
                log.write(json.dumps({"kind": "deadend", "restart": status["restarts"], "step": len(path), "support": sup, "shared": len(have)}) + "\n"); log.flush(); break
            curf = accepted["file"]; S = G.load3(curf); have, missing = shared_idx(S)
            step = {"step": len(path), "file": curf, "support": accepted["support"], "shared": len(have), "slack": slack, "freed": accepted["freed"], "planted": accepted["planted"], "sec": accepted.get("sec")}
            path.append(step); log.write(json.dumps(dict(kind="step", restart=status["restarts"], **step)) + "\n"); log.flush()
            status["best_shared"] = max(status["best_shared"], len(have)); save()
        status["paths"].append({"restart": status["restarts"], "complete": not missing, "steps": len(path) - 1, "max_support": max(p["support"] for p in path), "final_shared": path[-1]["shared"], "profile": [(p["support"], p["shared"]) for p in path]})
        save()
        if not missing: status["stopped_because"] = "complete path"; break
        if status["stopped_because"]: break
        status["restarts"] += 1
    if not status["stopped_because"]: status["stopped_because"] = "deadline"
    save()
if __name__ == "__main__": main()
