"""v2 (150k-conflict cap per cube; alternating predicted-fastest vs random cubes as a control) #40 / #115 Surrogate models over cube (freed-product subset) features.
#40 (SAT/UNSAT classifier): NOT trainable - every logged cube at budget <= 138 around Smirnov (9,375) and <= 137 around the 138 (thousands)
    is UNSAT; there is no positive class.  The driver only records the class counts.
#115 (active learning over cube ordering, predict UNSAT-fast cubes): ridge regression (numpy) on subset features -> log(solve seconds), trained
    on m45_smirnov_log.jsonl (9,376 cubes of Smirnov's 139 at budget 138).  Scored run: Smirnov m=6 cubes at budget 138 (the open frontier;
    any SAT would be a 138 from an allowed start), candidate pool of 3,000 random 6-subsets ranked by predicted time, solved fastest-first
    with a conflict cap; the model is refit on the observed times every 5 cubes (active learning).  Budget: 20 min wall (declared)."""
import os, sys, time, json, random, math, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, repair, pywalk
OUT = os.path.join(s5lib.BASE, "runs_40_115v2"); os.makedirs(OUT, exist_ok=True)
WALL = 20 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
S = repair.load3(s5lib.ALLOWED["smirnov"]); assert repair.valid3(S) and len(S) == 23
enc = [tuple(pywalk.enc(t[9 * k:9 * k + 9]) for k in range(3)) for t in S]
def rank3(vectors):
    rows = [list(v) for v in vectors]; r = 0; ncol = 9
    for c in range(ncol):
        piv = next((i for i in range(r, len(rows)) if rows[i][c] % 3), None)
        if piv is None: continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = rows[r][c] % 3  # self-inverse
        rows[r] = [(x * inv) % 3 for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] % 3:
                f = rows[i][c]; rows[i] = [(x - f * y) % 3 for x, y in zip(rows[i], rows[r])]
        r += 1
    return r
def feats(subset, restricted=0):
    m = len(subset); f = [1.0, m, restricted]
    freed = [S[i] for i in subset]
    f.append(sum(1 for t in freed for v in t if v))                     # freed support
    for k in range(3):
        f.append(sum(1 for t in freed for v in t[9 * k:9 * k + 9] if v))  # per-slot freed support
        f.append(rank3([t[9 * k:9 * k + 9] for t in freed]))               # GF(3) rank of freed slot vectors
        f.append(len(set(pywalk.canon(enc[i][k])[0] for i in subset)))     # distinct canonical vectors
    # shared proportional factors between freed and fixed products (flip adjacency)
    sh = 0
    for i in subset:
        for j in range(23):
            if j in subset: continue
            for k in range(3):
                if pywalk.canon(enc[i][k])[0] == pywalk.canon(enc[j][k])[0]: sh += 1
    f.append(sh)
    return f
# ---- #40 counts
cnt = {"smirnov_b138": {}, "ours138_b137": {}}
for fn, key in (("m45_smirnov_log.jsonl", "smirnov_b138"), ("m4_log.jsonl", "ours138_b137"), ("m5_138_log.jsonl", "ours138_b137")):
    for l in open(os.path.join(s5lib.ARCH, "logs", fn)):
        d = json.loads(l); cnt[key][d["status"]] = cnt[key].get(d["status"], 0) + 1
say("#40 label counts", cnt)
# ---- #115 train
rows = [json.loads(l) for l in open(os.path.join(s5lib.ARCH, "logs", "m45_smirnov_log.jsonl"))]
rows = [d for d in rows if d["status"] == "UNSAT" and "sec" in d]
X = np.array([feats(d["set"], len(d.get("restricted_slots", []))) for d in rows]); y = np.log(np.array([d["sec"] for d in rows]) + 0.5)
def ridge(X, y, lam=1.0):
    mu = X.mean(0); sd = X.std(0) + 1e-9; mu[0] = 0; sd[0] = 1
    Z = (X - mu) / sd
    w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ y)
    return lambda A: ((A - mu) / sd) @ w, w
perm = np.random.default_rng(115).permutation(len(y)); ntr = int(0.8 * len(y))
pred, w = ridge(X[perm[:ntr]], y[perm[:ntr]])
yh = pred(X[perm[ntr:]]); yt = y[perm[ntr:]]
r2 = 1 - ((yh - yt) ** 2).sum() / ((yt - yt.mean()) ** 2).sum()
rho = np.corrcoef(np.argsort(np.argsort(yh)), np.argsort(np.argsort(yt)))[0, 1]
say("#115 ridge on log(sec): holdout R2 %.3f spearman %.3f n=%d" % (r2, rho, len(y)))
pred, w = ridge(X, y)
# ---- #115 scored: Smirnov m=6 at budget 138, fastest-predicted first, refit every 5
rng = random.Random(6)
pool = [tuple(sorted(rng.sample(range(23), 6))) for _ in range(3000)]
pool = list(dict.fromkeys(pool))
PX = np.array([feats(s) for s in pool])
done = []; obs_X = []; obs_y = []
stats = {"UNSAT": 0, "LIMIT": 0, "SAT": 0}
end = t0 + WALL - 15
order = list(np.argsort(pred(PX)))
i = 0; arm_stats = {"pred": {"UNSAT": 0, "LIMIT": 0, "SAT": 0, "secs": []}, "rand": {"UNSAT": 0, "LIMIT": 0, "SAT": 0, "secs": []}}
k_cube = 0
while time.time() < end and i < len(order):
    arm = "pred" if k_cube % 2 == 0 else "rand"; k_cube += 1
    if arm == "pred":
        idx = order[i]; i += 1
    else:
        idx = rng.randrange(len(pool))
    sub = pool[idx]
    if sub in done: continue
    fixed = [S[j] for j in range(23) if j not in sub]
    tt = time.time()
    st, T = repair.repair(fixed, 6, 138, conflicts=150000)
    dt = time.time() - tt
    stats[st] += 1; done.append(sub); obs_X.append(PX[idx]); obs_y.append(math.log(dt + 0.5))
    arm_stats[arm][st] += 1; arm_stats[arm]["secs"].append(round(dt, 1))
    say("cube", arm, sub, st, "%.1fs" % dt, "pred %.2f" % float(pred(PX[idx:idx + 1])[0]))
    json.dump({"partial": True, "arm_stats": arm_stats, "m6_stats": stats}, open(os.path.join(OUT, "summary.json"), "w"))
    if st == "SAT":
        fn = os.path.join(OUT, "HIT_mod3_s%d.txt" % repair.sup3(T)); repair.save3(fn, T); say("HIT", fn)
    if len(obs_y) % 5 == 0:
        # active refit: historical + observed (observed weighted x20 by replication)
        Xa = np.vstack([X] + [np.array(obs_X)] * 20); ya = np.concatenate([y] + [np.array(obs_y)] * 20)
        pred, w = ridge(Xa, ya)
        rest = [k for k in order[i:]]
        order = order[:i] + [rest[j] for j in np.argsort(pred(PX[rest]))]
json.dump({"label_counts_40": cnt, "r2_holdout": float(r2), "spearman_holdout": float(rho), "n_train": int(len(y)), "weights": w.tolist(),
           "m6_cubes_run": len(done), "m6_stats": stats, "arm_stats": arm_stats, "m6_times": [float(math.exp(v) - 0.5) for v in obs_y], "seconds": time.time() - t0},
          open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done", stats)
