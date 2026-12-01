"""#39 v2 (label relative to pre-move support; low-T data) Learned flip-move selection: logistic-regression policy over per-move features, trained on random SA walks
(label = the accepted move was followed within K steps by a new support minimum), then used to bias move selection.
Stages (20 min declared wall): (1) 4 min data from random walks (Smirnov, Laderman, laneA139 starts), (2) train, (3) 1 min gate:
from the 138's one-flip 139 (GATE ONLY) count 138 hits in 1500 steps, policy vs random, (4) scored guided walks from allowed starts
for the remaining time.  Hits (support<=138 at rank 23, or rank<=22) are saved immediately as mod-3 schemes (would still need lifting)."""
import os, sys, time, json, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, pywalk
OUT = os.path.join(s5lib.BASE, "runs_39v2"); os.makedirs(OUT, exist_ok=True)
WALL = 20 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
K = 40
starts = {k: pywalk.load(v) for k, v in s5lib.ALLOWED.items() if k != "school"}

# ---- stage 1: data
X = []; Y = []
deadline = t0 + 240
seed = 0
while time.time() < deadline:
    name = list(starts)[seed % len(starts)]
    w = pywalk.Walker(starts[name], seed)
    traj = []  # (feats, sup_after)
    T0, T1 = 1.0, 0.3; steps = 3000; prev = w.sup
    for i in range(steps):
        T = T0 * (T1 / T0) ** (i / steps)
        cands = w.candidates()
        if not cands: break
        c = w.rng.choice(cands); d = c[8]
        if d <= 0 or w.rng.random() < math.exp(-d / T):
            f = w.features(c); sp = w.sup; w.apply(c); traj.append((f, w.sup, sp))
        if time.time() > deadline: break
    sups = [s for _, s, _ in traj]
    for i, (f, s, sp) in enumerate(traj):
        fut = min(sups[i:i + 1 + K])
        X.append(f); Y.append(1.0 if fut < sp else 0.0)   # v2 label: a new low relative to the PRE-move support within K steps
    seed += 1
X = np.array(X); Y = np.array(Y)
say("data", X.shape, "pos rate", Y.mean(), "walks", seed)
# ---- stage 2: train logistic regression (L2, gradient descent on standardized features)
mu = X.mean(0); sd = X.std(0) + 1e-9; mu[0] = 0; sd[0] = 1
Z = (X - mu) / sd
wgt = np.zeros(Z.shape[1]); lr = 0.1; lam = 1e-3
for it in range(3000):
    p = 1 / (1 + np.exp(-Z @ wgt))
    g = Z.T @ (p - Y) / len(Y) + lam * wgt
    wgt -= lr * g
p = 1 / (1 + np.exp(-Z @ wgt))
auc = None
try:
    order = np.argsort(p); ranks = np.empty(len(p)); ranks[order] = np.arange(1, len(p) + 1)
    npos = Y.sum(); nneg = len(Y) - npos
    auc = float((ranks[Y == 1].sum() - npos * (npos + 1) / 2) / (npos * nneg))
except Exception:
    pass
say("trained; train AUC", auc, "weights", np.round(wgt, 3).tolist())
json.dump({"mu": mu.tolist(), "sd": sd.tolist(), "w": wgt.tolist(), "auc": auc, "n": int(len(Y)), "pos_rate": float(Y.mean())},
          open(os.path.join(OUT, "policy.json"), "w"))
def policy(f):
    z = (np.array(f) - mu) / sd
    return float(z @ wgt)

# ---- stage 3: gate (planted 138; GATE ONLY - this state is never used below)
gate_file = os.path.join(s5lib.SCHEMES, "new139_flip_of_138.txt")
gate = {}
if os.path.exists(gate_file):
    g = pywalk.load(gate_file)
    for mode in ("random", "policy"):
        hits = 0
        for s in range(3):
            w = pywalk.Walker(g, 100 + s)
            for i in range(500):
                w.step(None if mode == "random" else policy, 0.6, 1.0)
                if w.best <= 138: hits += 1; break
        gate[mode] = hits
say("gate (3 seeds x 500 steps from 138's flip-139): hits", gate)

if gate and gate.get("policy", 0) < gate.get("random", 0):
    say("GATE FAILED: policy worse than random on planted 138; scored stage limited to 5 min")
    WALL = min(WALL, int(time.time() - t0) + 300)
# ---- stage 4: scored guided walks from allowed starts
hits = []
def hit_cb(w):
    fn = os.path.join(OUT, "HIT_r%d_s%d_%d.txt" % (len(w.p), w.sup, int(time.time())))
    if not os.path.exists(fn):
        pywalk.save(fn, w.p); hits.append(fn); say("HIT", fn)
best = {}
seed = 1000
end = t0 + WALL - 15
while time.time() < end:
    name = list(starts)[seed % len(starts)]
    w = pywalk.anneal(starts[name], 20000, 1.5, 0.25, seed, policy=policy, ptemp=1.0, hit_cb=hit_cb, deadline=end)
    best[name] = min(best.get(name, 999), w.best)
    say("walk", seed, name, "steps", w.steps, "best", w.best, "rank", len(w.p))
    seed += 1
json.dump({"gate": gate, "best_by_start": best, "hits": hits, "walks": seed - 1000, "seconds": time.time() - t0,
           "auc": auc, "n_train": int(len(Y))}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done")
