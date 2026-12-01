"""#42 Latent interpolation between known schemes -- simplest faithful version without a learned latent (no VAE library here):
interpolate in PRODUCT-SET space between two allowed 139s (Smirnov, Lane A; they share 17/23 products after alignment, see
RESULT_components.md) and between Smirnov and HKS starts: fixed set = lam*(23-m) products from scheme A + (1-lam)*(23-m) from B, the m
missing products rebuilt by exact mod-3 SAT at budget 138 (scored target).  lam in {0.25,0.5,0.75}, m in {4,5}.  Scored: any SAT is a
138 (mod 3) that would then be lifted.  Budget: 15 min wall (declared).  The 138 / its component is never read."""
import os, sys, time, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, repair
OUT = os.path.join(s5lib.BASE, "runs_42"); os.makedirs(OUT, exist_ok=True)
WALL = 15 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
A = repair.load3(s5lib.ALLOWED["smirnov"]); B = repair.load3(s5lib.ALLOWED["laneA139"])
arr = np.load(os.path.join(s5lib.BASE, "hks", "hks_all.npy")); ids = json.load(open(os.path.join(s5lib.BASE, "hks", "hks_ids.json")))
def hks3(n): return [tuple(int(x) % 3 for x in r) for r in arr[n]]
pairs = [("smirnov", A, "laneA139", B)]
rng = random.Random(42)
for n in rng.sample(range(arr.shape[0]), 3):
    pairs.append(("smirnov", A, ids[n], hks3(n)))
stats = {"SAT": 0, "UNSAT": 0, "LIMIT": 0, "skip": 0}; hits = []; n_try = 0
end = t0 + WALL - 10
while time.time() < end:
    na, SA, nb, SB = pairs[n_try % len(pairs)]
    lam = [0.25, 0.5, 0.75][(n_try // len(pairs)) % 3]; m = 4 if n_try % 2 else 5
    k = 23 - m; ka = int(round(lam * k)); kb = k - ka
    fixed = [SA[i] for i in rng.sample(range(23), ka)] + [SB[i] for i in rng.sample(range(23), kb)]
    fixed = list(dict.fromkeys(fixed))
    mm = 23 - len(fixed)
    n_try += 1
    if mm > 6 or 138 - repair.sup3(fixed) < 3 * mm: stats["skip"] += 1; continue
    st, T = repair.repair(fixed, mm, 138, conflicts=100000 if mm <= 4 else 250000)
    stats[st] += 1
    say(n_try, na, nb, "lam", lam, "m", mm, st)
    if st == "SAT":
        fn = os.path.join(OUT, "HIT_mod3_s%d_%d.txt" % (repair.sup3(T), n_try)); repair.save3(fn, T); hits.append(fn); say("HIT", fn)
json.dump({"tries": n_try, "stats": stats, "hits": hits, "pairs": [(p[0], p[2]) for p in pairs], "seconds": time.time() - t0},
          open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done", stats)
