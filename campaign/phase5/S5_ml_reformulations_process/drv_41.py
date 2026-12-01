"""#41 v2 (sparse-biased sampling, conflict caps 20k/40k, cadical153) Generative model over the 17,376 HKS schemes; sample and repair by SAT.
Model (simplest faithful version, no torch available): product-token unigram + pairwise co-occurrence model fitted on the HKS
collection (products canonicalised by sign).  Sampling: autoregressive greedy-softmax over tokens scored by log co-occurrence with the
tokens already chosen; 23-m tokens are sampled, the remaining m products are rebuilt by the exact mod-3 SAT (gf3lns encoding) with total
support <= 137 (scored target); m in {4,5}.  Gate: drop 4 products of a random HKS scheme and repair at its own support -> must be SAT.
Budget: 20 min wall (declared).  HKS schemes are allowed starts.  Hits would be mod-3 schemes needing a lift (gfplift) before scoring."""
import os, sys, time, json, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, repair
OUT = os.path.join(s5lib.BASE, "runs_41v2"); os.makedirs(OUT, exist_ok=True)
WALL = 20 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
arr = np.load(os.path.join(s5lib.BASE, "hks", "hks_all.npy"))
N = arr.shape[0]
def canon_prod(r):
    r = r.copy()
    for s in (0, 9):
        nzi = np.flatnonzero(r[s:s + 9])
        if len(nzi) and r[s + nzi[0]] < 0:
            r[s:s + 9] *= -1; r[18:] *= -1
    return bytes(r.astype(np.int8))
vocab = {}; inv = []
schemes_tok = []
for n in range(N):
    toks = []
    for t in range(23):
        k = canon_prod(arr[n, t])
        if k not in vocab: vocab[k] = len(inv); inv.append(k)
        toks.append(vocab[k])
    schemes_tok.append(toks)
V = len(inv)
uni = np.zeros(V); co = {}
toksup = np.array([int((np.frombuffer(k, dtype=np.int8) != 0).sum()) for k in inv], dtype=float)
for toks in schemes_tok:
    for a in toks: uni[a] += 1
    for i in range(23):
        for j in range(i + 1, 23):
            a, b = toks[i], toks[j]
            if a > b: a, b = b, a
            co[(a, b)] = co.get((a, b), 0) + 1
nbrs = {}
for (a, b), c in co.items():
    nbrs.setdefault(a, {})[b] = c; nbrs.setdefault(b, {})[a] = c
say("vocab", V, "pairs", len(co), "fit seconds", round(time.time() - t0))
rng = random.Random(41)
def tok_vec(t):
    return tuple(int(x) % 3 for x in np.frombuffer(inv[t], dtype=np.int8))
def sample_partial(k, temp):
    spw = np.exp(-(toksup - 5.0) / 1.5)                      # v2: bias toward sparse products (HKS average is ~7 nonzeros/product)
    chosen = [rng.choices(range(V), weights=uni * spw)[0]]
    while len(chosen) < k:
        score = {}
        for c in chosen:
            for b, cnt in nbrs.get(c, {}).items():
                if b in chosen: continue
                score[b] = score.get(b, 0.0) + math.log1p(cnt)
        if not score: return None
        items = list(score.items()); m = max(v for _, v in items)
        w = [math.exp((v - m) / temp - (toksup[b] - 5.0) / 1.5) for b, v in items]
        chosen.append(rng.choices([b for b, _ in items], weights=w)[0])
    return chosen
# ---- gate
gi = rng.randrange(N); toks = schemes_tok[gi]; drop = rng.sample(range(23), 4)
fixed = [tok_vec(toks[i]) for i in range(23) if i not in drop]
sup_full = int((arr[gi] != 0).sum())
st, T = repair.repair(fixed, 4, sup_full, conflicts=200000)
gate = {"scheme": gi, "support": sup_full, "status": st, "sec": round(time.time() - t0)}
say("gate", gate)
# ---- scored sampling
stats = {"SAT": 0, "UNSAT": 0, "LIMIT": 0, "infeasible_budget": 0, "none": 0}
best = 999; hits = []
end = t0 + WALL - 10
n_try = 0
while time.time() < end:
    m = 4 if n_try % 3 else 5
    temp = [0.3, 0.6, 1.0][n_try % 3]
    part = sample_partial(23 - m, temp)
    n_try += 1
    if part is None: stats["none"] += 1; continue
    fixed = [tok_vec(t) for t in part]
    fsup = repair.sup3(fixed)
    if 137 - fsup < 3 * m: stats["infeasible_budget"] += 1; continue
    # distinct source schemes among chosen tokens (novelty indicator)
    tt = time.time()
    st, T = repair.repair(fixed, m, 137, conflicts=20000 if m == 4 else 40000)
    stats[st] += 1
    say("try", n_try, "m", m, "temp", temp, "fixed sup", fsup, st, "%.1fs" % (time.time() - tt))
    json.dump({"gate": gate, "tries": n_try, "stats": stats, "best_support_mod3": best, "hits": hits, "partial": True}, open(os.path.join(OUT, "summary.json"), "w"))
    if st == "SAT":
        s = repair.sup3(T); best = min(best, s)
        fn = os.path.join(OUT, "HIT_mod3_s%d_%d.txt" % (s, n_try)); repair.save3(fn, T); hits.append(fn); say("HIT", fn)
json.dump({"gate": gate, "tries": n_try, "stats": stats, "best_support_mod3": best, "hits": hits, "vocab": V,
           "seconds": time.time() - t0}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done", stats)
