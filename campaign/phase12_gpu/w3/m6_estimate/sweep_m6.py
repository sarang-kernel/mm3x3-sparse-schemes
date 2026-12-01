"""sweep_m6.py -- Phase 12 W3: six-product rebuilds of the 138 mod 3 at budget 137, one stratum, resumable (14 Nov 2026).

Stratum: the orbit representatives of m6_reps_unsettled.json (16,359, not settled by Kruskal; construction checked against
the m5mod3 files, RESULT_m6_estimate.md) whose freed products have exactly NSLOTS span-restricted slots (spans_for, verbatim
from the original m5worker).  Order: a random permutation with seed 12, so that any prefix is a uniform sample of the
stratum.  Each instance runs m6worker.py (original encoder gf3lns_span, span mode) with SOLVER, killed at WALL seconds and
recorded as TIMEOUT (never as UNSAT).  Instances already in RESULTS are skipped, so jobs can resume.  A SAT answer writes
STOP_SAT and stops every launch (the worker writes the scheme to hits/).  A file STOP, or the unix time DEADLINE, stops new
launches; running instances are allowed to finish until their WALL.
Usage: python sweep_m6.py NSLOTS WORKERS WALL DEADLINE_UNIX SOLVER RESULTS.jsonl [reverse]
With "reverse" the order is taken from its end (used by the second machine; the union of both result files is merged by
set, so the two runs meet without overlap as long as each reads the other's finished sets before it reaches them).
"""
import json, os, random, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def stratum(nslots):
    pre = os.path.join(HERE, "m6_stratum%d_order.json" % nslots)   # written by this function's construction, seed 12
    if os.path.exists(pre):
        return json.load(open(pre))
    import gf3lns_span as G
    from m6common import SCHEME, spans_for
    S = G.load3(SCHEME)
    reps = json.load(open(os.path.join(HERE, "m6_reps_unsettled.json")))
    out = []
    for idx in reps:
        sp = spans_for([S[i] for i in idx])
        if sum(1 for s in range(3) if sp[s] is not None) == nslots:
            out.append(sorted(idx))
    random.Random(12).shuffle(out)
    return out


def main():
    nslots, workers, wall, deadline, solver, results = (int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]),
                                                        float(sys.argv[4]), sys.argv[5], sys.argv[6])
    todo = stratum(nslots)
    if len(sys.argv) > 7 and sys.argv[7] == "reverse":   # a second machine takes the order from the other end
        todo = todo[::-1]
    done = set()
    if os.path.exists(results):
        for l in open(results):
            try:
                r = json.loads(l)
                if r.get("status") in ("UNSAT", "SAT", "TIMEOUT"):   # errors are retried
                    done.add(tuple(r["set"]))
            except Exception:
                pass
    queue = [s for s in todo if tuple(s) not in done]
    print(json.dumps(dict(stratum=nslots, size=len(todo), done=len(done), queue=len(queue))), flush=True)
    if os.path.exists(results) and any('"status": "SAT"' in l for l in open(results)):   # a hit from an earlier job
        print("SAT already in results; not sweeping", flush=True)
        return
    run = {}
    out = open(results, "a")
    nerr = [0, 0]   # errors, answers
    stop = lambda: os.path.exists(os.path.join(HERE, "STOP")) or os.path.exists(os.path.join(HERE, "STOP_SAT")) \
        or time.time() > deadline or (nerr[0] >= 20 and nerr[0] > nerr[1])
    while queue or run:
        while queue and len(run) < workers and not stop():
            s = queue.pop(0)
            lf = open(os.path.join(HERE, "_w_%s.out" % "-".join(map(str, s))), "w")
            p = subprocess.Popen([sys.executable, os.path.join(HERE, "m6worker.py"), ",".join(map(str, s)), "137", solver],
                                 cwd=HERE, stdout=lf, stderr=subprocess.STDOUT)
            run[p] = (s, time.time(), lf)
        if not run:
            break
        time.sleep(2)
        for p in list(run):
            s, t0, lf = run[p]
            if p.poll() is None and time.time() - t0 < wall:
                continue
            if p.poll() is None:
                p.kill(); p.wait(); rec = dict(set=s, budget=137, status="TIMEOUT", solver=solver, wall_s=round(time.time() - t0, 1))
            else:
                lf.flush(); txt = open(lf.name).read().strip().splitlines()
                try:
                    rec = json.loads(txt[-1]); rec["wall_s"] = round(time.time() - t0, 1)
                except Exception:
                    killed = os.path.exists(os.path.join(HERE, "STOP_SAT")) and p.returncode is not None and p.returncode < 0
                    rec = dict(set=s, budget=137, status="KILLED_AFTER_SAT" if killed else "ERROR", solver=solver, rc=p.returncode,
                               tail=" | ".join(txt[-3:])[:400])
            lf.close(); del run[p]
            try:
                os.remove(lf.name)
            except OSError:   # Windows can keep a killed process's file locked for a moment; the file is harmless
                pass
            nerr[0 if rec.get("status") == "ERROR" else 1] += 1
            out.write(json.dumps(rec) + "\n"); out.flush()
            if rec.get("status") == "SAT":
                open(os.path.join(HERE, "STOP_SAT"), "w").write(json.dumps(rec))
                for q in list(run):
                    q.kill()
                print("SAT", json.dumps(rec), flush=True)
    print(json.dumps(dict(finished=time.time() > deadline and "deadline" or "queue/stop", remaining=len(queue))), flush=True)


if __name__ == "__main__":
    main()
