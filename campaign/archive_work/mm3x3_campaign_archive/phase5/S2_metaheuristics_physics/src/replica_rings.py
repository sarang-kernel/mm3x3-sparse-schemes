"""Method 109: replica exchange over 'primes' -- here realised EXACTLY over the rings Z[1/2], Z[1/3], Z[1/5] (DEN 8/27/25)
with the exact walker flipxd (a mod-p shadow walker cannot exchange states: a mod-5 scheme has no canonical lift to mod 3).
Each generation: every replica runs one short anneal (flipxd, SAVEFINAL) from its current state; then replicas i<j attempt an
exchange: the final state of i is accepted into ring j if it loads there (all denominators in ring j), and vice versa,
(swap unconditional: both replicas use the same support energy, so a Metropolis test would be the identity).  Best exact state over all replicas is tracked (verified by flipxd's own 729 check).
  python replica_rings.py start.txt outdir wall_seconds steps_per_gen"""
import sys, os, json, time, random, subprocess, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); XD = os.path.join(HERE, "..", "bin", "flipxd.exe")
START, OUT, WALL, STEPS = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
os.makedirs(OUT, exist_ok=True); T0 = time.time(); LOG = open(os.path.join(OUT, "log.jsonl"), "a"); rng = random.Random(1)
def log(d): d["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(d) + "\n"); LOG.flush()
RINGS = [(8, 64), (27, 216), (25, 200)]
rep = [START] * 3; sup = [None] * 3
def support(path): return sum(1 for l in open(path).read().splitlines()[1:] for x in l.split() if x.strip("-") not in ("0",))
def loads_in(path, den):
    from fractions import Fraction
    for l in open(path).read().splitlines()[1:]:
        for x in l.split():
            if '/' in x and (den * Fraction(x)).denominator != 1: return False
    return True
gen = 0; best = (support(START), START); seed = 100
while time.time() - T0 < WALL:
    gen += 1; finals = []
    for r, (den, cap) in enumerate(RINGS):
        d = os.path.join(OUT, f"g{gen}_r{r}"); os.makedirs(d, exist_ok=True); seed += 1
        env = dict(os.environ); env.update(DEN=str(den), CAPN=str(cap), EMODE="SUP", SAVEFINAL="1", WALL=str(int(WALL - (time.time() - T0))))
        subprocess.run([XD, rep[r], d, str(seed), str(seed), "23", "0", STEPS, "1.0", "0.3", "0", "0", "138"], capture_output=True, text=True, env=env)
        f = glob.glob(os.path.join(d, "final_*.txt")); hits = glob.glob(os.path.join(d, "xd_*.txt")) + glob.glob(os.path.join(d, "RANK*.txt"))
        for h in hits: log({"event": "HIT", "file": h})
        if f: rep[r] = f[0]; sup[r] = support(f[0]); finals.append(f[0])
        if sup[r] is not None and sup[r] < best[0]: best = (sup[r], rep[r])
    # exchange attempts
    for i in range(3):
        for j in range(i + 1, 3):
            if sup[i] is None or sup[j] is None: continue
            if loads_in(rep[i], RINGS[j][0]) and loads_in(rep[j], RINGS[i][0]):
                if True:   # swap always allowed when compatible (same energy function in every ring)
                    rep[i], rep[j] = rep[j], rep[i]; sup[i], sup[j] = sup[j], sup[i]; log({"event": "exchange", "gen": gen, "pair": [i, j]})
    log({"event": "generation", "gen": gen, "sups": sup, "best": best[0]})
log({"event": "end", "generations": gen, "best_sup": best[0], "best_file": best[1]})
