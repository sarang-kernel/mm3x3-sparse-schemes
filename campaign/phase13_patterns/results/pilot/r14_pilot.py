
import sys, os, json, time, random, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
T2 = os.path.join(HERE, "campaign", "phase11_methods", "track2")
sys.path.insert(0, T2)
os.chdir(T2)
from sat_rebuild import *

def one(args):
    k, fr = args
    t1 = time.time()
    r = decide(load_R(), list(fr), 137)
    return {"k": k, "freed": list(fr), "sat": r["sat"], "s": round(time.time() - t1, 2)}

if __name__ == "__main__":
    R = load_R(); aut = automorphisms(R)
    t0 = time.time()
    reps = {k: orbit_reps(k, aut) for k in (5, 6)}
    out = open(os.path.join(HERE, "r14_pilot.jsonl"), "w")
    out.write(json.dumps({"reps5": len(reps[5]), "reps6": len(reps[6]), "naut": len(aut), "enum_s": round(time.time() - t0, 1)}) + "\n"); out.flush()
    rng = random.Random(13)
    jobs = [(5, fr) for fr in rng.sample(reps[5], 48)] + [(6, fr) for fr in rng.sample(reps[6], 24)]
    with mp.Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as pool:
        for res in pool.imap_unordered(one, jobs):
            out.write(json.dumps(res) + "\n"); out.flush()
