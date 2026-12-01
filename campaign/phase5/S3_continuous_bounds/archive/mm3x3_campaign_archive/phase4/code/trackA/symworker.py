"""Run one SAT instance described by a JSON job file; write a JSON result line and (on SAT) the scheme file.
Usage: python symworker.py job.json
job keys: name, p, spec (class spec for symsat.make_orbits), wall (s), conf (optional), full (bool), sb (bool),
          flip [[i,j,k],...], plant {file, gens: [[row index or null]...], free:[...]}, cube {gen: o, pattern: int},
          out_dir.  Result -> out_dir/<name>.json ; scheme -> out_dir/<name>_scheme.txt"""
import sys, os, json, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import symsat, verify_scheme

def main():
    job = json.load(open(sys.argv[1])); t0 = time.time()
    rec = {"name": job["name"], "p": job["p"], "spec": job["spec"], "wall": job["wall"], "cube": job.get("cube"),
           "flip": job.get("flip"), "planted": bool(job.get("plant")), "full": job.get("full", False), "sb": job.get("sb", True)}
    outp = os.path.join(job["out_dir"], job["name"] + ".json")
    try:
        orbits = symsat.make_orbits(job["spec"])
        inst = symsat.Instance(job["p"], orbits, full=job.get("full", False), sb=job.get("sb", True),
                               flip=[tuple(c) for c in job.get("flip", [])])
        rec.update(rank=inst.rank, n_generators=len(orbits), n_identities=len(inst.reps), nvars=inst.nvars, nclauses=len(inst.C),
                   encode_sec=round(time.time() - t0, 1), merged_cells=inst.merged, contradictory_cells=inst.contradictions)
        extra = []
        if job.get("plant"):
            pl = job["plant"]; tok = open(pl["file"]).read().split(); r = int(tok[0])
            rows = [[int(x) for x in tok[1 + 27 * i:28 + 27 * i]] for i in range(r)]
            gen_rows = [rows[ix] if ix is not None else None for ix in pl["gens"]]
            extra = inst.plant_units(gen_rows, free=set(pl.get("free", [])))
        assum = inst.cube_assumptions(job["cube"]["gen"], job["cube"]["pattern"]) if job.get("cube") else []
        status, mdl, sec = symsat.solve(inst, job["wall"], conf=job.get("conf"), assumptions=assum, extra=extra, solver=job.get("solver", "cadical153"))
        rec.update(status=status, solve_sec=round(sec, 1))
        if status == "SAT":
            rows, gens = inst.decode(mdl)
            sf = os.path.join(job["out_dir"], job["name"] + "_scheme.txt")
            open(sf, "w").write(f"{len(rows)}\n" + "".join(" ".join(map(str, r)) + "\n" for r in rows))
            frows = [[int(v) for v in r] for r in rows]
            rec.update(scheme=sf, brent_failures_indep=verify_scheme.brent_fail_count(frows, job["p"]),
                       random_failures_indep=verify_scheme.random_check(frows, job["p"]),
                       support=sum(1 for r in rows for v in r if v), gens=gens,
                       lam={f"{o},{hi}": [[a + 1 for a, l in enumerate(L) if l in set(mdl)] for L in LL] for (o, hi), LL in inst.lam.items()})
    except Exception as e:
        rec.update(status="ERROR", error=traceback.format_exc()[-1500:])
    rec["sec"] = round(time.time() - t0, 1)
    tmp = outp + ".tmp"; open(tmp, "w").write(json.dumps(rec)); os.replace(tmp, outp)
    print(json.dumps({k: rec[k] for k in rec if k not in ("gens", "lam", "spec")}), flush=True)

if __name__ == "__main__":
    main()
