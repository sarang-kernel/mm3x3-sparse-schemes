"""Exact version of the route step-1 question: for every missing 138-product t* and every subset of <=K of the 19 non-shared
Smirnov products (in the aligned frame), is there ANY valid mod-3 completion (no support bound) that keeps the other Smirnov
products fixed and contains t*?  python route_exact.py K WORKERS -> route_exact.jsonl"""
import os, sys, json, time, itertools, subprocess, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import gf3lns_span as G
K, WORKERS = int(sys.argv[1]), int(sys.argv[2]); env = dict(os.environ, PYTHONPATH=os.getcwd()); lock = threading.Lock()
def code(t):
    t = list(t)
    for off in (0, 9):
        f = next((v for v in t[off:off + 9] if v), 1)
        if f == 2:
            for c in range(off, off + 9): t[c] = (2 * t[c]) % 3
            for c in range(18, 27): t[c] = (2 * t[c]) % 3
    return tuple(t)
S = G.load3("smirnov_aligned.txt"); T = G.load3("ours138_mod3.txt"); tc = {code(t): i for i, t in enumerate(T)}
shared_S = [i for i, t in enumerate(S) if code(t) in tc]; shared_T = [tc[code(S[i])] for i in shared_S]
nonshared = [i for i in range(23) if i not in shared_S]; missing = [j for j in range(23) if j not in shared_T]
done = set()
if os.path.exists("route_exact.jsonl"):
    for l in open("route_exact.jsonl"):
        r = json.loads(l); done.add((tuple(r["freed"]), r["planted"]))
tasks = [(list(sub) + [], pl) for m in range(1, K + 1) for sub in itertools.combinations(nonshared, m) for pl in missing]
# worker frees the subset plus plants t*: route_worker frees len(freed) products and rebuilds len(freed)-1; to rebuild exactly m products we free m+1?  No:
# route_worker: fixed = cur minus freed + [t*]; rebuilds len(freed)-1.  To keep 23-m Smirnov products and add t*, free m products and rebuild m-1.  Here m = len(sub).
tasks = [(sub, pl) for sub, pl in tasks if (tuple(sub), pl) not in done and len(sub) >= 2]
LOG = open("route_exact.jsonl", "a")
def run(sub, pl):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "route_worker.py", "smirnov_aligned.txt", "ours138_mod3.txt", ",".join(map(str, sub)), str(pl), "999", "50000000"], capture_output=True, text=True, timeout=1800, env=env)
        rec = json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec = {"freed": sub, "planted": pl, "status": "TIMEOUT"}
    except Exception as e: rec = {"freed": sub, "planted": pl, "status": "ERR", "err": repr(e)[:200]}
    rec["wall"] = round(time.time() - t0, 1)
    with lock: LOG.write(json.dumps(rec) + "\n"); LOG.flush()
    return rec
json.dump({"shared_S": shared_S, "shared_T": shared_T, "nonshared": nonshared, "missing": missing, "tasks": len(tasks)}, open("route_exact_meta.json", "w"))
with ThreadPoolExecutor(WORKERS) as ex:
    futs = [ex.submit(run, sub, pl) for sub, pl in tasks]
    for f in as_completed(futs):
        r = f.result()
        if r["status"] == "SAT" and r.get("valid"): open("ROUTE_EXACT_SAT", "a").write(json.dumps(r) + "\n")
        if os.path.exists("STOP"):
            for g in futs: g.cancel()
            break
open("ROUTE_EXACT_DONE", "w").write(time.strftime("%Y-%m-%d %H:%M"))
