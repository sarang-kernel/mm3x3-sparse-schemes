"""audit22.py -- Phase 22's audit runner (PREREG_phase22.md Section 4).

For every row of a sample file (collect22.py) not yet ended in results22.jsonl: build the pattern formula with Phase 21's
pinned builder (cert21.py xcore_build in mode audit: r14x.cnf_x(masks(R), F, 137, lex=True, redundant=False), clause digest
and DIMACS read-back checked), solve it with CaDiCaL 3.1.0 with LRAT output, check the proof with lrat-check, record the
proof's SHA-256 and size, and delete the proof (a rejected proof, or the formula of a satisfiable answer, is kept).

Usage:  python audit22.py SAMPLE.json W [LIMIT]      W parallel jobs (each one process at a time), LIMIT rows (rehearsal)
Outcomes: checked (UNSAT, proof verified), rejected (UNSAT, proof rejected), sat (a discrepancy), construction (the builder
failed its checks), limit (solve/check limit or proof-size limit), crash.
"""
import hashlib, json, os, resource, signal, subprocess, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
C21 = os.path.join(os.path.dirname(HERE), "phase21_cert")
sys.path.insert(0, C21)
import cert21 as C  # noqa: E402  (verified, rejected, sha, TOOLS)
WORK = os.environ.get("P22_WORK", os.path.join(HERE, "work"))
PROOFS = os.environ.get("P22_PROOFS", "/ephemeral/sarang/p22proofs")
OUT = os.environ.get("P22_OUT", os.path.join(HERE, "results22.jsonl"))
H, GB = 3600, 1 << 30
LIM = dict(build=2 * H, solve=12 * H, check=3 * H, proof=100 * GB, mem=16 * GB)


def key(F):
    return ",".join(map(str, F))


def run(argv, log, cpu, cwd=None):
    def pre():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 60))
        resource.setrlimit(resource.RLIMIT_AS, (LIM["mem"], LIM["mem"]))
    t0 = time.time()
    with open(log, "w") as f:
        p = subprocess.Popen(argv, stdout=f, stderr=subprocess.STDOUT, preexec_fn=pre, cwd=cwd)
        _, st, ru = os.wait4(p.pid, 0)
    rc = os.waitstatus_to_exitcode(st)
    return dict(rc=rc if rc >= 0 else None, signal=-rc if rc < 0 else None, cpu_s=round(ru.ru_utime + ru.ru_stime, 1),
                wall_s=round(time.time() - t0, 1), rss_kb=ru.ru_maxrss)


def one(row):
    F = row["freed"]
    k = key(F)
    d = os.path.join(WORK, k.replace(",", "_"))
    os.makedirs(d, exist_ok=True)
    os.makedirs(PROOFS, exist_ok=True)
    jobf = os.path.join(d, "job.json")
    json.dump(dict(scheme="R", freed=F, budget=137, mode="audit", row={}), open(jobf, "w"))
    rec = dict(key=k, freed=F, s=row["s"], src=row["src"], steps={}, at=None)
    st = run([sys.executable, os.path.join(C21, "cert21.py"), "xcore_build", jobf], os.path.join(d, "build.log"), LIM["build"])
    rec["steps"]["build"] = st
    b = json.load(open(os.path.join(d, "build.json"))) if os.path.exists(os.path.join(d, "build.json")) else None
    rec["build"] = {x: b.get(x) for x in ("ok", "vars", "clauses", "captured_digest", "readback_digest", "dimacs_sha256")} if b else None
    if st["rc"] != 0 or not b or not b.get("ok"):
        return dict(rec, outcome="construction" if st["rc"] == 3 or (b and not b.get("ok")) else "crash")
    cnf, proof = os.path.join(d, "formula.cnf"), os.path.join(PROOFS, k.replace(",", "_") + ".lrat")
    st = run([C.CADICAL, "--lrat=true", "--binary=false", "-q", cnf, proof], os.path.join(d, "solve.log"), LIM["solve"])
    rec["steps"]["solve"] = st
    size = os.path.getsize(proof) if os.path.exists(proof) else None
    rec["proof_size"] = size
    if st["rc"] == 10:
        return dict(rec, outcome="sat", answer="SAT")
    if st["rc"] != 20:
        if os.path.exists(proof):
            os.remove(proof)
        return dict(rec, outcome="limit" if st["signal"] in (signal.SIGXCPU, signal.SIGKILL) else "crash", answer=None)
    if size is not None and size > LIM["proof"]:
        os.remove(proof)
        return dict(rec, outcome="limit", answer="UNSAT", note="proof larger than the limit")
    st = run([C.LRATCHECK, cnf, proof], os.path.join(d, "check.log"), LIM["check"])
    rec["steps"]["check"] = st
    text = open(os.path.join(d, "check.log")).read()
    rec["check_tail"] = text[-300:]
    if C.verified(text) and st["rc"] == 0:
        rec["proof_sha256"] = C.sha(proof)
        os.remove(proof)
        os.remove(cnf)
        return dict(rec, outcome="checked", answer="UNSAT", check="verified")
    if C.rejected(text) and st["signal"] is None:
        rec["proof_sha256"] = C.sha(proof)
        return dict(rec, outcome="rejected", answer="UNSAT", check="rejected", proof_kept=proof)
    os.remove(proof)
    return dict(rec, outcome="limit" if st["signal"] in (signal.SIGXCPU, signal.SIGKILL) else "crash", answer="UNSAT",
                check="time-out or failure")


def main(samplef, w, limit=None):
    rows = json.load(open(samplef))["sample_rows"]
    rows.sort(key=lambda r: hashlib.sha256(("phase22:" + key(r["freed"])).encode()).hexdigest())
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            if line.strip():
                done.add(json.loads(line)["key"])
    todo = [r for r in rows if key(r["freed"]) not in done][:limit]
    tools = {os.path.basename(t): C.sha(t) for t in (C.CADICAL, C.LRATCHECK)}
    print("rows", len(rows), "done", len(done), "to do", len(todo), "tools", tools, flush=True)
    with Pool(w) as pool, open(OUT, "a") as out:
        for rec in pool.imap_unordered(one, todo):
            rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            rec["tools"] = tools
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(rec["at"], rec["key"], rec["outcome"], rec.get("steps", {}).get("solve", {}).get("cpu_s"), flush=True)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]) if len(a) > 3 else None)
