"""Variable-neighbourhood search over m-product SAT rebuilds (method 70) / population annealing with exact repair (method 108).
  python vns_driver.py MODE start.txt outdir wall_seconds [seed]
MODE=VNS : incumbent; neighbourhoods m=3,4,5,6,7 with per-instance walls 45/90/180/300/600 s; m grows after FAILS consecutive
           non-improving instances and resets to 3 on improvement; budget = support(incumbent)-1.
MODE=PA  : population of P states (start + flipx3 SA diversification endpoints are NOT used; population = start copies);
           each generation: perturb a member by randomising m=4 products (invalid), REPAIR = SAT rebuild of those 4 products at
           budget <= support+slack; resample population by exp(-support/T).  Repaired states are exact mod 3 by construction.
Every SAT result is independently re-validated mod 3 by the worker; the driver logs JSONL."""
import sys, os, json, time, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
MODE, START, OUT, WALL = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 1
os.makedirs(OUT, exist_ok=True); rng = random.Random(SEED); T0 = time.time(); LOG = open(os.path.join(OUT, "log.jsonl"), "a")
def log(d): d["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(d) + "\n"); LOG.flush()
def sup_of(path): return sum(1 for l in open(path).read().splitlines()[1:] for x in l.split() if x != "0")
def rebuild(path, idx, budget, wall, pref):
    cmd = [PY, os.path.join(HERE, "rebuild_worker.py"), path, ",".join(map(str, idx)), str(budget), "2000000000", pref]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=wall)
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]
        return json.loads(line[-1]) if line else {"status": "ERR", "err": r.stderr[-300:]}
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT", "wall": wall}
WALLS = {3: 45, 4: 90, 5: 180, 6: 300, 7: 600}
if MODE == "VNS":
    inc = START; sup = sup_of(inc); m = 3; fails = 0; FAILS = {3: 6, 4: 6, 5: 4, 6: 3, 7: 2}; n = 0
    log({"event": "start", "inc": inc, "sup": sup})
    while time.time() - T0 < WALL:
        idx = sorted(rng.sample(range(23), m)); n += 1
        rec = rebuild(inc, idx, sup - 1, WALLS[m], os.path.join(OUT, f"vns{n}"))
        rec.update(event="instance", m=m, idx=idx, inc_sup=sup); log(rec)
        if rec.get("status") == "SAT" and rec.get("valid_mod3") and rec["support"] < sup:
            inc = rec["file"]; sup = rec["support"]; m = 3; fails = 0; log({"event": "IMPROVED", "inc": inc, "sup": sup})
        else:
            fails += 1
            if fails >= FAILS[m] and m < 7: m += 1; fails = 0
    log({"event": "end", "inc": inc, "sup": sup, "instances": n})
else:  # PA: population annealing with exact repair
    P = 6; pop = [(START, sup_of(START))] * P; gen = 0; Tpa = 2.0; best = pop[0]
    log({"event": "start", "sup": best[1]})
    while time.time() - T0 < WALL:
        gen += 1; new = []
        for i, (path, s) in enumerate(pop):
            if time.time() - T0 > WALL: break
            idx = sorted(rng.sample(range(23), 4)); slack = rng.choice([-1, 0, 1, 2])
            rec = rebuild(path, idx, s + slack, 90, os.path.join(OUT, f"pa{gen}_{i}"))
            rec.update(event="repair", gen=gen, member=i, idx=idx, parent_sup=s, slack=slack); log(rec)
            if rec.get("status") == "SAT" and rec.get("valid_mod3"):
                new.append((rec["file"], rec["support"]))
                if rec["support"] < best[1]: best = (rec["file"], rec["support"]); log({"event": "NEWBEST", "sup": best[1], "file": best[0]})
            else: new.append((path, s))
        # resample by Boltzmann weight on support (annealing)
        w = [pow(2.718281828, -(s - min(x[1] for x in new)) / Tpa) for _, s in new]
        pop = [new[rng.choices(range(len(new)), weights=w)[0]] for _ in range(P)]; Tpa = max(0.5, Tpa * 0.9)
        log({"event": "generation", "gen": gen, "sups": sorted(s for _, s in pop), "T": round(Tpa, 2)})
    log({"event": "end", "best_sup": best[1], "best": best[0], "generations": gen})
