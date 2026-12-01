"""Method 13: cross-entropy / estimation-of-distribution over products (mod 3).
Phase 1 (elite collection): run flipx3 SA from the allowed start for a few minutes (save_thresh 160 so every seed's BEST
state is written as x3_*.txt); keep those best states with support <= ELITE_CAP as the elite set.  Phase 2: product-level distribution = frequency of normalised rank-one products
in the elites (+ smoothing); sample 23-m products without replacement, SAT-complete the remaining m products at budget
BUDGET (gf3lns_span, glucose4, conflict cap); CE update: products of any SAT completion get weight boosted.
  python eda_driver.py start.txt outdir wall_seconds seed
"""
import sys, os, json, time, random, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PY = sys.executable; X3 = os.path.join(HERE, "..", "bin", "flipx3.exe")
START, OUT, WALL, SEED = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
ELITE_CAP, BUDGET, M = 141, 138, 4
os.makedirs(OUT, exist_ok=True); rng = random.Random(SEED); T0 = time.time(); LOG = open(os.path.join(OUT, "log.jsonl"), "a")
def log(d): d["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(d) + "\n"); LOG.flush()
def load3(p): return [tuple(int(x) % 3 for x in l.split()) for l in open(p).read().splitlines()[1:] if l.strip()]
def norm(prod):
    u, v, w = prod[:9], prod[9:18], prod[18:]
    cu = next(x for x in u if x); cv = next(x for x in v if x)
    return tuple((x * cu) % 3 for x in u) + tuple((x * cv) % 3 for x in v) + tuple((x * cu * cv) % 3 for x in w)
# ---- phase 1: elites (≈ 25% of wall) ----
ed = os.path.join(OUT, "elite"); os.makedirs(ed, exist_ok=True)
env = dict(os.environ); env["MODE"] = "SA"; env["SAVEFINAL"] = "1"; env["WALL"] = str(int(WALL * 0.25))
subprocess.run([X3, START, ed, "1", "400", "23", "0", "200000", "1.0", "0.3", "0", "0", "160"], capture_output=True, text=True, env=env)
# flipx3 saves bests <= thresh as x3_*.txt (thresh 160 so every seed's best is kept)
elites = []
for f in os.listdir(ed):
    if f.startswith("x3_"):
        S = load3(os.path.join(ed, f)); sup = sum(1 for t in S for x in t if x)
        if sup <= ELITE_CAP: elites.append(S)
log({"event": "elites", "n": len(elites)})
if not elites: elites = [load3(START)]
freq = collections.Counter(norm(p) for S in elites for p in S)
prods = list(freq); w = [freq[p] + 0.5 for p in prods]
log({"event": "distribution", "distinct_products": len(prods), "top": sorted(freq.values(), reverse=True)[:10]})
# ---- phase 2: sample + SAT completion ----
import gf3lns_span as G
from pysat.solvers import Solver
n = 0; sat = 0; unsat = 0; lim = 0
while time.time() - T0 < WALL:
    idx = []; ww = list(w)
    while len(idx) < 23 - M:
        i = rng.choices(range(len(prods)), weights=ww)[0]; idx.append(i); ww[i] = 0
    fixed = [prods[i] for i in idx]
    fixed_sup = G.sup(fixed)
    if fixed_sup > BUDGET - 3 * M: n += 1; unsat += 1; continue   # cannot fit: each freed product needs >= 3 nonzeros
    n += 1
    cmd = [PY, os.path.join(HERE, "fixed_worker.py"), json.dumps(fixed), str(M), str(BUDGET)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]; rec = json.loads(line[-1]) if line else {"status": "ERR", "err": r.stderr[-200:]}
    except subprocess.TimeoutExpired: rec = {"status": "TIMEOUT"}
    st = rec.get("status")
    if st == "SAT":
        sat += 1; fn = os.path.join(OUT, f"eda_sat_s{rec['support']}_{n}.txt")
        open(fn, "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in rec["scheme"]))
        rec["file"] = fn
        for p in rec["scheme"]:
            q = norm(p)
            if q in freq: w[prods.index(q)] *= 2
    elif st == "UNSAT": unsat += 1
    else: lim += 1
    rec.update(event="sample", n=n, fixed_sup=fixed_sup); log(rec)
log({"event": "end", "samples": n, "sat": sat, "unsat": unsat, "limit_or_err": lim})
