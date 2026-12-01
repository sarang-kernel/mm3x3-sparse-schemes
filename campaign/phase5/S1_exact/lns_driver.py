"""Generic exact large-neighbourhood search driver.
  python lns_driver.py METHOD START m BUDGET SECONDS SEED OUTDIR [SOLVER_TIMEOUT] [--gate]
METHOD: module name in methods/ exposing solve(fixed_rows, m, budget_freed, timeout_s, rng) -> (status, rows|None)
START: scheme path (txt/json) or 'gate138' (planted 138, GATE ONLY).
Keeps 23-m products fixed, frees m, asks the method for an exact completion with freed support <= BUDGET - fixed
support.  Any hit is re-verified by verify.py (independent) before acceptance.  Plateau moves accepted.
Writes OUTDIR/log.jsonl, OUTDIR/best.txt/.json, OUTDIR/status.json."""
import sys, os, time, json, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "methods"))
import common, verify

def main():
    a = sys.argv[1:]
    gate = "--gate" in a
    if gate: a.remove("--gate")
    method, start, m, budget, seconds, seed, outdir = a[0], a[1], int(a[2]), int(a[3]), float(a[4]), int(a[5]), a[6]
    solver_to = float(a[7]) if len(a) > 7 else 120.0
    budget0 = budget
    os.makedirs(outdir, exist_ok=True)
    rng = random.Random(seed)
    mod = importlib.import_module(method)
    if start == "gate138":
        assert gate, "the 138 may only be used with --gate"
        S = common.the138()
    else:
        S = common.load(start)
    assert common.brent_ok(S), "start scheme invalid"
    log = os.path.join(outdir, "log.jsonl")
    t0 = time.time(); it = 0; best = common.support(S); nsat = nunsat = nunk = 0
    common.log_jsonl(log, {"event": "start", "method": method, "start": start, "m": m, "budget": budget,
                           "support0": best, "seed": seed, "solver_timeout": solver_to})
    while time.time() - t0 < seconds:
        it += 1
        idx = sorted(rng.sample(range(len(S)), m))
        fixed = [S[t] for t in range(len(S)) if t not in idx]
        if budget0 == 0: budget = common.support(S) - 1      # descent mode: strict improvement each step
        bf = budget - common.support(fixed)
        if bf < m * 3:  # each freed product needs >= 3 nonzeros
            common.log_jsonl(log, {"it": it, "idx": idx, "status": "TRIVIAL_UNSAT", "bf": bf}); continue
        ts = time.time()
        try:
            status, rows = mod.solve(fixed, m, bf, min(solver_to, max(1.0, seconds - (time.time() - t0))), rng)
        except Exception as e:
            status, rows = "ERROR", None
            common.log_jsonl(log, {"it": it, "error": repr(e)[:300]})
        dt = time.time() - ts
        rec = {"it": it, "idx": idx, "bf": bf, "status": status, "dt": round(dt, 2), "best": best}
        if status in ("SAT", "SAT_FULL"):
            nsat += 1
            new = (fixed + [list(map(common.Fraction, r)) for r in rows]) if status == "SAT" else [list(map(common.Fraction, r)) for r in rows]
            status = "SAT"; rec["status"] = "SAT"
            p = os.path.join(outdir, f"cand_{it}.txt"); common.save_txt(new, p)
            rep = verify.verify(p, maxrank=23)
            rec["verify"] = {k: rep[k] for k in ("rank", "support", "brent_failures", "random_matrix_failures", "valid")}
            if rep["valid"] and rep["support"] <= budget:
                S = new; best = min(best, rep["support"])
                common.save_txt(S, os.path.join(outdir, f"best_s{rep['support']}.txt"))
                common.save_json(S, os.path.join(outdir, f"best_s{rep['support']}.json"))
                if rep["support"] <= 138:
                    common.save_txt(S, os.path.join(outdir, f"HIT_s{rep['support']}_{it}.txt"))
            else:
                rec["status"] = "SAT_BUT_INVALID"
            os.remove(p)
        elif status == "UNSAT": nunsat += 1
        else: nunk += 1
        common.log_jsonl(log, rec)
        json.dump({"it": it, "best": best, "sat": nsat, "unsat": nunsat, "unknown": nunk,
                   "elapsed": round(time.time() - t0, 1)}, open(os.path.join(outdir, "status.json"), "w"))
    common.log_jsonl(log, {"event": "end", "it": it, "best": best, "sat": nsat, "unsat": nunsat, "unknown": nunk,
                           "elapsed": round(time.time() - t0, 1)})

if __name__ == "__main__":
    main()
