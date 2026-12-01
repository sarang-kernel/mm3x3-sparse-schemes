"""tools/run_all.py

Runs every check of the Lean re-verification and compares each result with the value recorded by the original study.

Stage 1 (kernel).  `lake build` compiles the library.  Compilation of Certificates, Relations, Provenance and
Equivalence makes the Lean kernel evaluate every `decide +kernel` theorem; a build that succeeds is the verification.
Stage 2 (compiled programs).  The executable re-reads the source files, evaluates every scheme, and repeats the flip-graph
component computations (tools/run_bfs.py), the Jacobian ranks, the equivalence tests, and the PGL3(F3)^3 orbit scans.
Stage 3 (certificates).  The mod-3 rebuild instances are re-encoded with the original encoder, solved by CaDiCaL with
LRAT proofs, and the proofs are checked by the LRAT checker of the Lean standard library (tools/run_lrat.py).

Usage (from the project root):
  python tools/run_all.py               all stages except the full 8,855-instance LRAT sweep
  python tools/run_all.py --full-lrat   also the full sweep (about 50 CPU hours)
The long stages (flip-graph components, orbit scans, LRAT instances) keep one result file per computation and skip
computations whose result file exists, so a second run only repeats the fast checks; delete results/ to start afresh.
Set LEAN_BIN to the directory that contains lake, lean and cadical if they are not on PATH.
Writes results/summary.json.
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAN_BIN = os.environ.get("LEAN_BIN", "")
EXT = ".exe" if os.name == "nt" else ""
LAKE = os.path.join(LEAN_BIN, "lake" + EXT) if LEAN_BIN else "lake"
EXE = os.path.join(ROOT, ".lake", "build", "bin", "mm3x3verify" + EXT)
REF = json.load(open(os.path.join(ROOT, "tools", "reference_phase8.json")))


def env():
    e = dict(os.environ)
    if LEAN_BIN:
        e["PATH"] = LEAN_BIN + os.pathsep + e["PATH"]
    return e


def verify(*args):
    r = subprocess.run([EXE, *map(str, args)], cwd=ROOT, capture_output=True, text=True, env=env())
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]


def save(name, recs):
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", name + ".jsonl"), "w") as f:
        for x in recs:
            f.write(json.dumps(x) + "\n")


def main():
    full = "--full-lrat" in sys.argv
    S = {}
    t0 = time.time()
    b = subprocess.run([LAKE, "build"], cwd=ROOT, capture_output=True, text=True, env=env())
    S["build"] = dict(ok=b.returncode == 0, seconds=round(time.time() - t0))
    if b.returncode != 0:
        print(b.stdout[-3000:], b.stderr[-3000:])
        raise SystemExit("lake build failed: the kernel did not accept every theorem")

    tr = verify("transcription"); save("transcription", tr)
    S["transcription"] = tr[-1]
    sc = verify("schemes"); save("schemes", sc)
    S["schemes"] = dict(files=len(sc), valid=sum(x["well_formed"] and x["brent_identities_hold"] for x in sc))
    pv = verify("provenance"); save("provenance", pv)
    S["provenance"] = pv[-1]

    jac = {}
    for n, ref in REF["jacobian"].items():
        r = verify("jacobian", n)[-1]
        jac[n] = dict(lean=r, agree=all(r[k] == v for k, v in ref.items()))
    save("jacobian", [v["lean"] for v in jac.values()])
    S["jacobian"] = {n: v["agree"] for n, v in jac.items()}

    mono = {}
    for pair in ["R>A", "R>B", "A>B", "B>A", "R>R", "A>A", "R>G_maxsat_m4", "R>G_rc2_m4"]:
        a, c = pair.split(">")
        mono[pair] = verify("monomial", a, c)[-1]
    save("monomial", list(mono.values()))
    S["monomial"] = {k: v["solvable"] for k, v in mono.items()}

    gl = {}
    for pair, ref in REF["gl_conditions_rank1_only"].items():
        a, c = pair.split(">")
        r = verify("glcond", a, c)[-1]
        gl[pair] = dict(lean=r, rank1_agree=[r["rank1_only_dim_X"], r["rank1_only_dim_Y"], r["rank1_only_dim_Z"]] == ref)
    save("glcond", [v["lean"] for v in gl.values()])
    S["gl_conditions"] = {k: dict(full=[v["lean"]["dim_X"], v["lean"]["dim_Y"], v["lean"]["dim_Z"]],
                                  rank1_only_agrees_with_phase8=v["rank1_agree"]) for k, v in gl.items()}

    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "run_f3orbit.py"), str(os.cpu_count() or 4)],
                   cwd=ROOT, env=env())
    S["f3orbit"] = json.load(open(os.path.join(ROOT, "results", "f3orbit_compare.json")))["summary"]

    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "run_bfs.py"), str(max(1, (os.cpu_count() or 2) - 1))],
                   cwd=ROOT, env=env())
    S["bfs"] = json.load(open(os.path.join(ROOT, "results", "bfs_compare.json")))["summary"]

    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_cnf.py"), "12", "2026"], cwd=ROOT, env=env())
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "run_lrat.py"), "sample", "2"], cwd=ROOT, env=env())
    S["lrat_sample"] = json.load(open(os.path.join(ROOT, "results", "lrat_sample_summary.json")))
    S["lrat_negative_controls"] = json.load(open(os.path.join(ROOT, "results", "lrat_negative_controls.json")))
    full_summary = os.path.join(ROOT, "results", "lrat_all-R138_summary.json")
    if full:
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "run_lrat.py"), "all-R138",
                        str(max(1, (os.cpu_count() or 2) - 1))], cwd=ROOT, env=env())
    if os.path.exists(full_summary):
        S["lrat_all_R138"] = json.load(open(full_summary))
    S["wall_seconds"] = round(time.time() - t0)
    json.dump(S, open(os.path.join(ROOT, "results", "summary.json"), "w"), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
