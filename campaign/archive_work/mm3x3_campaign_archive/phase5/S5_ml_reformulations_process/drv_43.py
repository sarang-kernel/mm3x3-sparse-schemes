"""#43 Bayesian optimisation of solver streamliners: tune flipgf3 (mod-3 SA flip walker) parameters T0, T1, pplus, L.
Objective: mean best support after a fixed 150k-step phase-B budget from the HKS courtois-bard-hulme scheme (support 162, allowed start;
Smirnov gives no signal because every setting reaches 139 at once).  GP (RBF, numpy) + expected improvement over a random candidate pool,
4 random initial points then 14 BO iterations (~12 min).  Scored run: best configuration, 7 min from Smirnov + the HKS start, save <= 138.
Budget: 20 min wall (declared)."""
import os, sys, time, json, random, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, hksparse
OUT = os.path.join(s5lib.BASE, "runs_43"); os.makedirs(OUT, exist_ok=True)
EXE = os.path.join(s5lib.BIN, "flipgf3.exe")
WALL = 20 * 60; t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
# start scheme: HKS courtois-bard-hulme
start = os.path.join(OUT, "start_cbh.txt")
if not os.path.exists(start):
    for hid, rows in hksparse.iter_hks(os.path.join(s5lib.BASE, "hks", "hks_exp.jsonl")):
        if hid == "classic/courtois-bard-hulme":
            hksparse.write_scheme(start, rows); break
def run(startf, outdir, seed, T0, T1, pplus, L, steps, wall, thresh=138):
    os.makedirs(outdir, exist_ok=True)
    try:
        r = subprocess.run([EXE, startf, outdir, str(seed), str(seed), "23", "0", str(steps), "%.3f" % T0, "%.3f" % T1, "%.4f" % pplus, str(int(L)), str(thresh)],
                           capture_output=True, text=True, timeout=wall)
        out = r.stdout
    except subprocess.TimeoutExpired as e:
        out = (e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or ""))
    best = None
    for l in out.splitlines():
        if "best support" in l:
            try: best = int(l.split("best support")[1].split()[0])
            except Exception: pass
    return best, out
lo = np.array([0.5, 0.1, 0.0, 10]); hi = np.array([4.0, 1.0, 0.02, 200])
def obj(x, tag):
    vals = []
    for seed in (1, 2):
        b, _ = run(start, os.path.join(OUT, "evals", tag), seed, x[0], x[1], x[2], x[3], 150000, 90)
        vals.append(b if b is not None else 200)
    return float(np.mean(vals))
rng = np.random.default_rng(43)
X = []; Y = []
for i in range(4):
    x = lo + rng.random(4) * (hi - lo); y = obj(x, "init%d" % i); X.append(x); Y.append(y); say("init", np.round(x, 4).tolist(), y)
def gp_fit(Xn, Y):
    K = np.exp(-0.5 * ((Xn[:, None, :] - Xn[None, :, :]) ** 2).sum(-1) / 0.15 ** 2) + 1e-3 * np.eye(len(Xn))
    return np.linalg.solve(K, Y - Y.mean()), K
bo_end = t0 + 12 * 60
it = 0
while time.time() < bo_end and it < 14:
    Xn = (np.array(X) - lo) / (hi - lo); Ya = np.array(Y)
    alpha, K = gp_fit(Xn, Ya); Kinv = np.linalg.inv(K)
    cand = rng.random((3000, 4))
    kc = np.exp(-0.5 * ((cand[:, None, :] - Xn[None, :, :]) ** 2).sum(-1) / 0.15 ** 2)
    mu = Ya.mean() + kc @ alpha
    var = np.maximum(1e-9, 1 - np.einsum("ij,jk,ik->i", kc, Kinv, kc)) * Ya.var()
    sd = np.sqrt(var); best = Ya.min()
    z = (best - mu) / sd
    from math import erf
    Phi = 0.5 * (1 + np.vectorize(erf)(z / math.sqrt(2))); phi = np.exp(-0.5 * z ** 2) / math.sqrt(2 * math.pi)
    ei = (best - mu) * Phi + sd * phi
    x = lo + cand[int(np.argmax(ei))] * (hi - lo)
    y = obj(x, "bo%d" % it); X.append(x); Y.append(y); it += 1
    say("bo", it, np.round(x, 4).tolist(), y, "ei", float(ei.max()))
ib = int(np.argmin(Y)); xb = X[ib]
say("best config", np.round(xb, 4).tolist(), "objective", Y[ib], "default (2,0.3,0.002,50) ->", obj(np.array([2.0, 0.3, 0.002, 50]), "default"))
# scored run with best config
rem = t0 + WALL - time.time() - 10
res = {}
for name, sf in (("smirnov", s5lib.ALLOWED["smirnov"]), ("cbh", start)):
    b, out = run(sf, os.path.join(OUT, "scored_" + name), 7, xb[0], xb[1], xb[2], xb[3], 30000000, max(30, rem / 2))
    res[name] = b; say("scored", name, "best", b)
files = s5lib.scan_outputs(os.path.join(OUT, "scored_smirnov")) + s5lib.scan_outputs(os.path.join(OUT, "scored_cbh"))
json.dump({"X": [list(map(float, x)) for x in X], "Y": Y, "best_config": list(map(float, xb)), "best_obj": Y[ib], "scored": res,
           "files": files, "seconds": time.time() - t0}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done")
