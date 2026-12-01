"""#119 rank-24/25 low-support waypoints.  Stage 1: flipgf3 (mod 3) from schoolbook (27) / Laderman-plus to rank 24, anneal support at rank 24,
save sparsest rank-24 states.  Stage 2: from each sparsest rank-24 waypoint run flipgf3 to rank 23 (phase A reduce + phase B anneal, save<=138).
Budget: 20 min wall total (declared).  Allowed starts only (school, laderman, smirnov are all allowed).
Note (2 November 2026): the code below (version 2) does not start from the schoolbook scheme or from Laderman-plus.
Stage 1 splits one product of Smirnov's scheme, Laderman's scheme and the Lane A 139 (seeds 1 to 3) into two and
anneals support at rank 24; stage 2 descends to rank 23 from the sparsest waypoints.  No control runs are made."""
import os, sys, subprocess, time, json, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s5lib
OUT = os.path.join(s5lib.BASE, "runs_119"); os.makedirs(OUT, exist_ok=True)
EXE = os.path.join(s5lib.BIN, "flipgf3.exe")
WALL = 20 * 60
t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()

def run(args, wall):
    try:
        r = subprocess.run([EXE] + [str(a) for a in args], capture_output=True, text=True, timeout=wall)
        return r.stdout
    except subprocess.TimeoutExpired as e:
        return (e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")) + "\n[timeout]"

# Stage 1: rank-24 waypoints, 3 seeds x ~2.5 min each from school, 1 from laderman (rank 23 -> we force target 24 via plus: walker ends immediately,
# so instead use school only; laderman/smirnov are already rank 23 and go to stage 2 as controls).
# v2: rank-24 waypoints by splitting one product of an allowed rank-23 scheme (c -> c' + (c-c')), then annealing support at rank 24
import pywalk, random
stage1 = os.path.join(OUT, "stage1v2"); os.makedirs(stage1, exist_ok=True)
for seed, name in ((1, "smirnov"), (2, "laderman"), (3, "laneA139")):
    rng = random.Random(seed)
    prods = [list(x) for x in pywalk.load(s5lib.ALLOWED[name])]
    t = rng.randrange(len(prods)); c = prods[t][2]
    # random c' sharing some support with c
    while True:
        cp = pywalk.enc([rng.randrange(3) if rng.random() < 0.4 else 0 for _ in range(9)])
        rest = pywalk.add(c, pywalk.neg(cp))
        if pywalk.nz(cp) and pywalk.nz(rest) and cp != c: break
    prods[t][2] = cp; prods.append([prods[t][0], prods[t][1], rest])
    assert pywalk.violations(prods) == 0
    sf = os.path.join(stage1, "split_%s.txt" % name); pywalk.save(sf, prods)
    d = os.path.join(stage1, "s%d" % seed); os.makedirs(d, exist_ok=True)
    out = run([sf, d, seed, seed, 24, 0, 1500000, 1.5, 0.3, 0.0, 50, 170], 150)
    say("stage1 seed", seed, name, "split support", pywalk.support(prods), out.strip().splitlines()[-2:] if out.strip() else "")
ways = s5lib.scan_outputs(stage1)
ways = [w for w in ways if w[0] == 24]
say("rank-24 waypoints:", [(r, s, os.path.basename(f)) for r, s, f in ways])
# Stage 2: from sparsest waypoints (up to 3), descend to rank 23
stage2 = os.path.join(OUT, "stage2"); os.makedirs(stage2, exist_ok=True)
sel = ways[:3]
results = []
remaining = WALL - (time.time() - t0) - 20
per = max(60, remaining / max(1, len(sel)))
for i, (r, s, f) in enumerate(sel):
    d = os.path.join(stage2, "w%d" % i); os.makedirs(d, exist_ok=True)
    out = run([f, d, 11 + i, 11 + i, 23, 3000000, 20000000, 2.0, 0.3, 0.002, 50, 138], per)
    best = [l for l in out.splitlines() if "best support" in l or "RANK" in l]
    say("stage2 from", os.path.basename(f), "sup", s, "->", best[-2:])
    results.append({"waypoint": f, "waypoint_support": s, "tail": best[-3:]})
found = s5lib.scan_outputs(stage2)
say("stage2 files:", [(r, s, os.path.basename(f)) for r, s, f in found])
json.dump({"waypoints": [(r, s, f) for r, s, f in ways], "stage2": results, "stage2_files": found,
           "seconds": time.time() - t0}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
say("done")
