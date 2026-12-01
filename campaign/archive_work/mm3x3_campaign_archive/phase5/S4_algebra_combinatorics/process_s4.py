"""process_s4.py -- turn finished linworker results into scoreboard rows: ring check, Hensel lift (prime fields) via
the phase-4 hensel.py, independent rational verification (verify_s4), points per PREREG_phase5."""
import os, sys, json, time
from fractions import Fraction
BASE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(BASE, "runs")
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "archive", "mm3x3_campaign_archive", "phase4", "code", "trackA"))
import linsat, verify_s4 as V, s4lib
import hensel as H
PROCESSED = os.path.join(BASE, "processed.json")
GATE = "engine gates (all passed, in-kernel): planted cyclic-BILR rank-23 SAT + flipped-cell UNSAT (F3, pivot cells); planted Laderman SAT over F3/F4/F9 and flip UNSAT; non-monomial machinery: GL3-conjugated schoolbook planted SAT under a non-monomial Z3 (free orbits) and Z2 (27 fixed products with scalars) + flip UNSAT; collision engine: split-Laderman planted SAT + flip UNSAT; support/weight budgets: planted Smirnov SAT at <=139, UNSAT at <=137"

def points_for(rows_Q, rank, support):
    if rank <= 22: return 100
    if rank == 23 and support <= 137: return 10
    if rank == 23 and support == 138: return 1      # orbit equivalence vs the 138 to be checked by hand -> provisional
    return 0

def try_lift(rows, p, name):
    """rows over F_p (symmetric residues) -> rational scheme via phase-4 Hensel + pow2 rational reconstruction"""
    rep = dict(p=p)
    L = H.lift(rows, p, 40)
    if L is None: rep["lift"] = "FAILED"; return rep, None
    modn = p ** 40
    Q = [[H.ratrec_pow2(v, modn) for v in r] for r in L]
    if any(v is None for r in Q for v in r): rep["lift"] = "ok mod p^40, ratrec FAILED"; return rep, None
    ver = V.verify(Q)
    rep.update(lift="ok", verify=ver)
    if ver["ok"]:
        path = os.path.join(RUNS, name, "scheme_Q.txt")
        with open(path, "w") as f:
            f.write(f"{len(Q)} rank-{len(Q)} support-{ver['support']} lifted from F{p} run {name}\n")
            for r in Q: f.write(" ".join(str(v) for v in r) + "\n")
        rep["scheme_Q"] = path
    return rep, (Q if ver["ok"] else None)

def process_all():
    done = json.load(open(PROCESSED)) if os.path.exists(PROCESSED) else {}
    names = [l.strip() for l in open(os.path.join(BASE, "queue.txt")) if l.strip()]
    new = []
    for name in names:
        if name in done: continue
        rp = os.path.join(RUNS, name, "result.json")
        if not os.path.exists(rp): continue
        res = json.load(open(rp))
        if res.get("status") not in ("SAT", "UNSAT", "TIMEOUT", "CRASH"): continue
        job = json.load(open(os.path.join(RUNS, name, "job.json"))); meta = job["meta"]; spec = job["spec"]
        row = dict(method=meta["method"], run=name, decision="RUN", gate=GATE,
                   budget=f"{job['wall']}s wall, conf<=2e9", best_result=res["status"], points=0, seconds=res.get("wall_s", 0),
                   notes=meta["notes"], nvars=res.get("nvars"), nclauses=res.get("nclauses"), ring=spec["ring"], rank=len(spec["products"]))
        if res["status"] == "SAT":
            rows = res["rows"]; row["ring_violations"] = res.get("violations"); row["ring_support"] = res.get("support")
            with open(os.path.join(RUNS, name, "scheme_ring.txt"), "w") as f:
                f.write(f"{len(rows)} ring={spec['ring']}\n")
                for r in rows: f.write(" ".join(str(v) for v in r) + "\n")
            if spec["ring"] in ("F3", "F5", "F7") and not spec.get("target") and not spec.get("flip"):
                rep, Q = try_lift(rows, int(spec["ring"][1:]), name); row["hensel"] = rep
                if Q is not None:
                    row["points"] = points_for(Q, len(Q), rep["verify"]["support"]); row["best_result"] = f"SAT -> Q rank {len(Q)} support {rep['verify']['support']}"
                else: row["best_result"] = f"SAT over {spec['ring']} (rank {len(rows)}, ring support {res.get('support')}), no rational lift"
            else:
                row["best_result"] = f"SAT over {spec['ring']} (rank {len(rows)}, ring support {res.get('support')}); not a rational scheme (0 points)"
        if res["status"] == "CRASH": row["notes"] += " | CRASH: " + res.get("stderr", "")[-300:]
        s4lib.log(**row); done[name] = row["best_result"]; new.append((name, row["best_result"], row["points"], row["seconds"]))
    json.dump(done, open(PROCESSED, "w"), indent=1)
    return new
