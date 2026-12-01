"""tools/run_lrat.py

Certifies the answers of the mod-3 rebuild SAT instances with a proof checker that is itself proved correct in Lean.

For each instance the CNF is produced by the original encoder (tools/make_cnf.py, which calls tools/original/gf3lns_sb.py
unchanged).  The CaDiCaL solver distributed with Lean answers it.  An UNSAT answer must come with an LRAT proof, which the
command `mm3x3verify lrat` checks with Std.Tactic.BVDecide.LRAT.check; the theorem LRAT.check_sound states that acceptance
implies that the CNF is unsatisfiable, so the solver is not trusted.  A SAT answer is checked by evaluating every clause
under the model and by decoding the freed products and evaluating all 729 identities mod 3 with the decoded scheme.

Modes
  python tools/run_lrat.py sample W      the instances listed in cnf/instances.json, plus negative controls
  python tools/run_lrat.py all-R138 W    all C(23, 4) = 8,855 four-product rebuilds of the 138 at budget 137
W is the number of worker threads (each runs the solver and the checker as separate processes).  The environment
variable MM3X3VERIFY may name a copy of the executable, so that a long sweep does not lock the build output.  Results are appended to results/lrat_<mode>.jsonl; finished instances are skipped
when the command is run again, so an interrupted sweep can be resumed.  CNF and proof files of the full sweep are deleted
after checking (they total about 110 GB); their SHA-256 digests are recorded, and both are reproducible from the encoder
(the solver run is deterministic for a fixed binary).
"""
import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
LEAN_BIN = os.environ.get("LEAN_BIN", "")
CADICAL = os.path.join(LEAN_BIN, "cadical.exe" if os.name == "nt" else "cadical") if LEAN_BIN else "cadical"
WORK = os.path.join(ROOT, "cnf", "work")      # set per mode in main(), so that modes never share files
EXE = os.environ.get("MM3X3VERIFY") or os.path.join(ROOT, ".lake", "build", "bin", "mm3x3verify" + (".exe" if os.name == "nt" else ""))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_body(path):
    """SHA-256 of a DIMACS file without its comment lines (the header and the clauses only)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            if not line.startswith(b"c"):
                h.update(line)
    return h.hexdigest()


def read_cnf(path):
    cl = []
    for line in open(path):
        if line[0] in "cp":
            continue
        cl.append([int(x) for x in line.split()[:-1]])
    return cl


def solve_and_check(cnf, proof):
    """Run CaDiCaL; return (answer, model or None, solver seconds)."""
    t0 = time.time()
    r = subprocess.run([CADICAL, "--lrat=true", "--binary=true", "-q", cnf, proof], capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    if r.returncode == 20:
        return "UNSAT", None, dt
    if r.returncode == 10:
        model = [int(x) for line in r.stdout.splitlines() if line.startswith("v") for x in line[1:].split()]
        return "SAT", set(l for l in model if l > 0), dt
    return "UNKNOWN(%d)" % r.returncode, None, dt


def lean_check(cnf, proof):
    r = subprocess.run([EXE, "lrat", cnf, proof], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith("{")]
    if not lines:
        return dict(unsat_verified=False, error=(r.stderr or r.stdout)[-500:])
    return json.loads(lines[-1])


def check_sat(cnf, model, fixed, m, budget_total):
    import gf3lns_sb
    cl = read_cnf(cnf)
    clauses_ok = all(any((l > 0 and l in model) or (l < 0 and -l not in model) for l in c) for c in cl)
    # variable numbering of gf3lns_sb.solve: a(t, c) = 1 + 27 t + c, b(t, c) = 1 + 27 m + 27 t + c
    new = [tuple(1 if (1 + 27 * t + c) in model else (2 if (1 + 27 * m + 27 * t + c) in model else 0)
                 for c in range(27)) for t in range(m)]
    T = list(fixed) + new
    return dict(clauses_satisfied=clauses_ok, decoded_valid_mod3=gf3lns_sb.valid3(T), decoded_support=gf3lns_sb.sup(T),
                within_budget=gf3lns_sb.sup(T) <= budget_total)


import make_cnf      # noqa: E402  (installs the recorder in place of the solver)
import gf3lns_sb     # noqa: E402


def one(job):
    name, fname, idx, budget, expect, keep = job
    S = gf3lns_sb.load3(os.path.join(ROOT, "data_src", fname))
    fixed = [S[i] for i in range(23) if i not in idx]
    work = WORK
    os.makedirs(work, exist_ok=True)
    cnf = os.path.join(work, name + ".cnf"); proof = os.path.join(work, name + ".lrat")
    t0 = time.time()
    cl = make_cnf.clauses_for(fixed, 4, budget - gf3lns_sb.sup(fixed))
    make_cnf.write_dimacs(cl, cnf, f"{name}: freed {idx}, total budget {budget}")
    ans, model, solve_s = solve_and_check(cnf, proof)
    rec = dict(name=name, freed=idx, budget=budget, expected=expect, answer=ans, solve_s=solve_s,
               cnf_body_sha256=sha_body(cnf), clauses=len(cl))
    if ans == "UNSAT":
        lc = lean_check(cnf, proof)
        rec.update(proof_sha256=sha(proof), proof_bytes=os.path.getsize(proof), proof_steps=lc.get("proof_steps"),
                   lean_unsat_verified=lc.get("unsat_verified"), lean_ms=lc.get("ms"), lean_error=lc.get("error"))
    elif ans == "SAT":
        rec.update(check_sat(cnf, model, fixed, 4, budget))
    rec["certified"] = (ans == expect) and (rec.get("lean_unsat_verified") is True if ans == "UNSAT" else
                                           (rec.get("clauses_satisfied") and rec.get("decoded_valid_mod3")
                                            and rec.get("within_budget")))
    rec["wall_s"] = round(time.time() - t0, 1)
    if not keep:
        for f in (cnf, proof):
            if os.path.exists(f):
                os.remove(f)
    return rec


def negative_controls():
    """A correct proof must be rejected when checked against a different formula."""
    inst = json.load(open(os.path.join(ROOT, "cnf", "instances.json")))["instances"]
    unsat = [i for i in inst if i["expected"] == "UNSAT"][:2]
    work = WORK
    out = []
    a, b = unsat
    pa = os.path.join(work, a["name"] + ".lrat"); ca = os.path.join(work, a["name"] + ".cnf")
    cb = os.path.join(work, b["name"] + ".cnf")
    for i in (a, b):                                # regenerate the two instances if their files are missing
        if not (os.path.exists(os.path.join(work, i["name"] + ".cnf")) and os.path.exists(os.path.join(work, i["name"] + ".lrat"))):
            one((i["name"], i["file"], i["freed"], i["budget"], i["expected"], True))
    r = lean_check(cb, pa)
    out.append(dict(control="proof of %s checked against CNF of %s" % (a["name"], b["name"]),
                    accepted=r.get("unsat_verified"), expected_accepted=False))
    cl = read_cnf(ca)
    weak = os.path.join(work, "weakened.cnf")
    with open(weak, "w", newline="\n") as f:          # drop the last clause (the cardinality bound ends the list)
        f.write("p cnf %d %d\n" % (max(abs(l) for c in cl for l in c), len(cl) - 1))
        for c in cl[:-1]:
            f.write(" ".join(map(str, c)) + " 0\n")
    r = lean_check(weak, pa)
    out.append(dict(control="proof of %s checked against the same CNF without its last clause" % a["name"],
                    accepted=r.get("unsat_verified"), expected_accepted=False))
    trunc = os.path.join(work, "truncated.lrat")
    data = open(pa, "rb").read()
    open(trunc, "wb").write(data[: len(data) // 2])
    r = lean_check(ca, trunc)
    out.append(dict(control="first half of the proof of %s" % a["name"], accepted=r.get("unsat_verified"),
                    expected_accepted=False, note=r.get("error", "")[:200] if r.get("error") else ""))
    return out


def main():
    global WORK
    mode = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    WORK = os.path.join(ROOT, "cnf", "work" if mode == "sample" else "work_" + mode)
    res_path = os.path.join(ROOT, "results", "lrat_%s.jsonl" % mode)
    done = set()
    if os.path.exists(res_path):
        done = {json.loads(l)["name"] for l in open(res_path) if l.strip()}
    if mode == "sample":
        inst = json.load(open(os.path.join(ROOT, "cnf", "instances.json")))["instances"]
        files = {"R138": "Ours138_mod3.txt", "LaneA139": "LaneA139.txt", "C235e139": "C235e.txt", "ClassD139": "ClassD.txt"}
        jobs = [(i["name"], files[i["scheme"]], i["freed"], i["budget"], i["expected"], True) for i in inst]
    elif mode == "all-R138":
        jobs = [("R138_m4_b137_" + "-".join(map(str, idx)), "Ours138_mod3.txt", list(idx), 137, "UNSAT", False)
                for idx in itertools.combinations(range(23), 4)]
    else:
        raise SystemExit("unknown mode " + mode)
    jobs = [j for j in jobs if j[0] not in done]
    print("instances to run:", len(jobs), "already done:", len(done), flush=True)
    with ThreadPoolExecutor(workers) as pool, open(res_path, "a") as out:
        futs = [pool.submit(one, j) for j in jobs]
        for k, fut in enumerate(as_completed(futs), 1):
            rec = fut.result()
            out.write(json.dumps(rec) + "\n"); out.flush()
            if k % 25 == 0 or not rec["certified"]:
                print(k, rec["name"], rec["answer"], rec["certified"], rec["wall_s"], flush=True)
    if mode == "sample":
        json.dump(negative_controls(), open(os.path.join(ROOT, "results", "lrat_negative_controls.json"), "w"), indent=1)
    recs = [json.loads(l) for l in open(res_path) if l.strip()]
    summ = dict(mode=mode, instances=len(recs), certified=sum(bool(r["certified"]) for r in recs),
                not_certified=[r["name"] for r in recs if not r["certified"]],
                answers={a: sum(r["answer"] == a for r in recs) for a in sorted({r["answer"] for r in recs})},
                solver_cpu_s=round(sum(r["solve_s"] for r in recs), 1),
                lean_check_cpu_s=round(sum((r.get("lean_ms") or 0) for r in recs) / 1000, 1))
    json.dump(summ, open(os.path.join(ROOT, "results", "lrat_%s_summary.json" % mode), "w"), indent=1)
    print(json.dumps(summ), flush=True)


if __name__ == "__main__":
    main()
