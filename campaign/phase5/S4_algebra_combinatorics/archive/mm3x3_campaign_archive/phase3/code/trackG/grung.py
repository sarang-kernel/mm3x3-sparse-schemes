"""Rung driver (cube-and-conquer manager) for one (p, B) rung of the reduced global instance (gred).
python grung.py <run_dir> <p> <B> [refine_timeout_s=300] [leaf_timeout_s=7200] [cap_h=12] [prio=5]
Cube = (nbig, top) where top = exact supports of the largest m big products (descending).  Roots: nbig = 1..23.
A cube that TIMEs OUT at the refine timeout is split on the next support value; a cube with all nbig supports fixed
is a leaf and gets the leaf timeout; a leaf timeout leaves the rung OPEN.  Arithmetic pruning (recorded as
UNSAT-arith, never solver-certified): with tri(s) = max targets coverable by a product of support s,
wt >= 27 - sum_t tri(s_t), need nbig + wt <= 23 and sum_t s_t + 3*wt <= B.
Writes <run_dir>/rungs/rung_p{p}_B{B}.json (live) and stops when all cubes are UNSAT, any cube is SAT, or the cap is hit."""
import sys, os, json, time, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FT = np.load(os.path.join(HERE, "ftable.npy"))
TRI = {s: max(int(FT[a, b, c]) for a in range(1, 10) for b in range(1, 10) for c in range(1, 10) if a + b + c == s) for s in range(3, 28)}

def best_cov(nfree, smax, budget):
    """max sum of tri over nfree products each with 4 <= s <= smax and total support <= budget (DP)."""
    if nfree == 0: return 0
    best = {0: 0}
    for _ in range(nfree):
        nb = {}
        for S, cv in best.items():
            for s in range(4, min(smax, 27) + 1):
                if S + s > budget: break
                nb[S + s] = max(nb.get(S + s, -1), cv + TRI[s])
        best = nb
        if not best: return None
    return max(best.values())

def arith_ok(nbig, top, B):
    """True if the cube passes the arithmetic (counting) feasibility test."""
    m = len(top); S = sum(top); nfree = nbig - m
    smax = top[-1] if top else B
    rem = B - S - 3 * 0
    if nfree * 4 > rem: return False
    cov_free = best_cov(nfree, min(smax, rem - 4 * (nfree - 1)) if nfree else 0, rem) if nfree else 0
    if cov_free is None: return False
    cov = sum(TRI[s] for s in top) + cov_free
    wt = max(0, 27 - cov)
    if nbig + wt > 23: return False
    # minimal total support with that coverage: at least S + 4*nfree + 3*wt
    if S + 4 * nfree + 3 * wt > B: return False
    return True

def main():
    run_dir = os.path.abspath(sys.argv[1]); p = int(sys.argv[2]); B = int(sys.argv[3])
    rt = int(sys.argv[4]) if len(sys.argv) > 4 else 300; lt = int(sys.argv[5]) if len(sys.argv) > 5 else 7200
    cap = float(sys.argv[6]) * 3600 if len(sys.argv) > 6 else 12 * 3600; prio = sys.argv[7] if len(sys.argv) > 7 else "5"
    qdir = os.path.join(run_dir, "queue"); cdir = os.path.join(run_dir, "cancel"); rdir = os.path.join(run_dir, "rungs"); os.makedirs(rdir, exist_ok=True)
    state_path = os.path.join(rdir, f"rung_p{p}_B{B}.json")
    log = os.path.join(run_dir, "log.jsonl")
    cubes = {}   # name -> dict(nbig, top, status, wall, depth)
    t_start = time.time()
    def cname(nbig, top): return f"r_p{p}_B{B}_n{nbig}_t{'-'.join(map(str, top))}" if top else f"r_p{p}_B{B}_n{nbig}_root"
    def enqueue(nbig, top, timeout):
        n = cname(nbig, top)
        if not arith_ok(nbig, top, B):
            cubes[n] = {"nbig": nbig, "top": top, "status": "UNSAT-arith", "wall": 0.0}; return
        spec = {"name": n, "worker": "gred", "p": p, "B": B, "nbig": nbig, "counting": True, "cube": {"supports_top": top} if top else None, "family": "reduced-global"}
        json.dump({"spec": spec, "timeout": timeout}, open(os.path.join(qdir, f"{prio}{B:03d}_{p}_{len(top):02d}_{n}.job.json"), "w"))
        cubes[n] = {"nbig": nbig, "top": top, "status": "QUEUED", "wall": None, "timeout": timeout}
    def children(nbig, top):
        m = len(top); S = sum(top); smax = top[-1] if top else B
        nfree = nbig - m
        for v in range(4, min(smax, 27) + 1):
            if S + v + 4 * (nfree - 1) > B: break
            yield top + [v]
    for nbig in range(1, 24): enqueue(nbig, [], rt if nbig > 1 else lt)
    def save(final=None):
        st = {"p": p, "B": B, "started": t_start, "elapsed_s": round(time.time() - t_start), "n_cubes": len(cubes),
              "counts": {}, "final": final, "cubes": cubes}
        for c in cubes.values(): st["counts"][c["status"]] = st["counts"].get(c["status"], 0) + 1
        json.dump(st, open(state_path, "w"), indent=1)
    seen = 0; save()
    while True:
        time.sleep(10)
        try: lines = [l for l in open(log).read().split("\n") if l.strip()]
        except OSError: lines = []
        new = lines[seen:]; seen = len(lines)
        for l in new:
            if not l.strip(): continue
            try: d = json.loads(l)
            except Exception: continue
            n = d.get("name")
            if n not in cubes or d.get("status") == "STARTED": continue
            c = cubes[n]; c["status"] = d["status"]; c["wall"] = d.get("wall"); c["solve_s"] = d.get("solve_s")
            if d["status"] == "SAT":
                c["scheme_file"] = d.get("scheme_file"); c["verified"] = d.get("verified"); c["support"] = d.get("support"); c["rank"] = d.get("rank")
                open(os.path.join(run_dir, f"ALERT_SAT_p{p}_B{B}.txt"), "a").write(json.dumps(d) + "\n")
            elif d["status"] == "TIMEOUT":
                if len(c["top"]) < c["nbig"]:
                    c["status"] = "SPLIT"
                    for ch in children(c["nbig"], c["top"]):
                        full = len(ch) == c["nbig"]
                        enqueue(c["nbig"], ch, lt if full else rt)
                else:
                    c["status"] = "OPEN"
        save()
        active = [n for n, c in cubes.items() if c["status"] in ("QUEUED", "RUNNING")]
        sat = any(c["status"] == "SAT" for c in cubes.values())
        if sat or not active or time.time() - t_start > cap:
            if active:   # cap hit or SAT: cancel the rest
                for f in glob.glob(os.path.join(qdir, f"*_r_p{p}_B{B}_*.job.json")):
                    try: os.remove(f)
                    except OSError: pass
                for n in active:
                    open(os.path.join(cdir, n), "w").close(); cubes[n]["status"] = "OPEN" if not sat else "CANCELLED"
            allun = all(c["status"] in ("UNSAT", "UNSAT-arith", "SPLIT") for c in cubes.values())
            final = "SAT" if sat else ("UNSAT" if allun else "OPEN")
            save(final); break

if __name__ == "__main__":
    main()
