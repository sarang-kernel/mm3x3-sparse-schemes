
import sys, os, json, time, random, multiprocessing as mp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "campaign", "phase13_patterns"))
import r14x as X
OUTP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pilot2.jsonl")

def first(args):
    scheme, k, budget, mode, fr = args
    s = X.load_txt(X.SCHEMES[scheme]); t = time.time()
    cl, y, _ = X.cnf_x(s, list(fr), budget, mode)
    sat = False if cl is None else (X.solve_bits(cl, y) is not None)
    return {"what": "first", "scheme": scheme, "k": k, "budget": budget, "mode": mode, "freed": list(fr), "sat": sat, "s": round(time.time() - t, 2)}

def count(args):
    scheme, budget, mode, fr, cap = args
    s = X.load_txt(X.SCHEMES[scheme]); t = time.time(); ng = []
    while len(ng) < cap:
        cl, y, _ = X.cnf_x(s, list(fr), budget, mode, ng)
        if cl is None: break
        b = X.solve_bits(cl, y)
        if b is None: break
        ng.append(b)
    return {"what": "count", "scheme": scheme, "budget": budget, "mode": mode, "freed": list(fr), "patterns": len(ng), "capped": len(ng) >= cap, "s": round(time.time() - t, 2)}

if __name__ == "__main__":
    rng = random.Random(29)
    jobs = []
    R = X.load_R(); permsR = X.SR.automorphisms(R)
    S = X.load_txt(X.SCHEMES["S139"]); permsS = X.SR.automorphisms(S)
    meta = {"autR": len(permsR), "autS139": len(permsS)}
    for k in (3, 4, 5):
        reps = X.SR.orbit_reps(k, permsR); meta[f"repsR{k}"] = len(reps)
        jobs += [("R", k, 0, "rank", fr) for fr in rng.sample(reps, 16)]
    for k in (3, 4, 5, 6):
        reps = X.SR.orbit_reps(k, permsS); meta[f"repsS{k}"] = len(reps)
        jobs += [("S139", k, 137, "support", fr) for fr in rng.sample(reps, 12 if k < 6 else 8)]
    open(OUTP, "w").write(json.dumps(meta) + "\n")
    cjobs = [("R", 137, "support", [3, 5, 6, 7, 12, 21], 3000), ("R", 137, "support", [3, 8, 11, 16], 3000),
             ("R", 137, "support", [3, 8, 16, 20], 3000), ("R", 137, "support", [3, 8, 16, 22], 3000), ("R", 137, "support", [8, 16, 20, 22], 3000)]
    with mp.Pool(10) as pool:
        for res in pool.imap_unordered(count, cjobs):
            open(OUTP, "a").write(json.dumps(res) + "\n")
        for res in pool.imap_unordered(first, jobs):
            open(OUTP, "a").write(json.dumps(res) + "\n")
