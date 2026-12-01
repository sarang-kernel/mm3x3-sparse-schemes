"""linworker.py job.json -- build the linsat instance described in job['spec'], solve with CaDiCaL (pysat), write
job['out'] JSON.  Wall limits are enforced by the parent killing this process; conf_budget is a secondary limit."""
import sys, json, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linsat
from pysat.solvers import Solver

def main(path):
    job = json.load(open(path)); out = job["out"]; t0 = time.time()
    def dump(d):
        d.update(job=path, elapsed=round(time.time() - t0, 1)); json.dump(d, open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    dump(dict(status="BUILDING"))
    enc = linsat.Encoder(job["spec"]); tb = time.time() - t0
    assumptions = []
    if job.get("plant"):
        for u in enc.plant_units(job["plant"]["rows"], job["plant"].get("free", ())):
            if not u: enc.unsat = True; enc.C.append([]); break
            assumptions.append(u[0])
    info = dict(nvars=enc.nvars, nclauses=len(enc.C), build_s=round(tb, 1), trivially_unsat=enc.unsat)
    dump(dict(status="SOLVING", **info))
    if enc.unsat:
        dump(dict(status="UNSAT", solve_s=0.0, **info)); return
    ts = time.time()
    with Solver(name=job.get("solver", "cadical153"), bootstrap_with=enc.C) as s:
        if job.get("conf"): s.conf_budget(int(min(job["conf"], 2_000_000_000)))
        r = s.solve_limited(assumptions=assumptions)
        mdl = s.get_model() if r else None
    st = "SAT" if r else "UNSAT" if r is False else "TIMEOUT"
    res = dict(status=st, solve_s=round(time.time() - ts, 1), **info)
    if r:
        rows = enc.decode(mdl)
        spec = job["spec"]
        target = None
        if spec.get("target"): target = {tuple(int(x) for x in k.split(",")): v for k, v in spec["target"].items()}
        bad = linsat.check_rows(rows, spec["ring"], target, spec.get("flip", []))
        res.update(rows=linsat.symmetric_repr(rows, spec["ring"]), violations=bad,
                   support=sum(1 for row in rows for v in row if v != 0))
    dump(res)

if __name__ == "__main__":
    main(sys.argv[1])
