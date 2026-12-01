"""reverification/rebuild_lrat/rebuild_cert.py

Certifies, with LRAT proofs checked by the Lean-compiled checker of the verification project, the two exhaustive
rebuild sweeps of the 138 that the Lean pass did not cover:

  m5mod3   all 3,066 mirror-orbit representatives of the five-product rebuilds that Kruskal's criterion does not
           settle, mod 3, total support budget 137, with the span restriction of the original run;
  m4mod5   all 4,465 scaled-mirror representatives of the four-product rebuilds, mod 5, budget 137;
  m5mod5   the 3,066 scaled-mirror representatives of the five-product rebuilds, mod 5, that Kruskal's criterion does
           not settle (phase 2, job 03), budget 137, with the span restriction of the original run.

The CNF of every instance is produced by the original encoder of the study (byte-identical copies under original/),
whose call to the SAT solver is replaced by a recorder that keeps the clauses.  The span bases of m5mod3 are computed by
the functions rank_basis and spans_for, whose source text is taken verbatim from original/m5_138/m5worker.py; those of
m5mod5 by spans_for of the original general-prime encoder, called as in original/m5_p5/m5pworker.py.  The instance list
of m5mod5 is the list of representatives in original/m5_p5/sets.json without those in kruskal_certified.json, in file
order, which is the set the original sweep sent to the solver.  CaDiCaL
(the build shipped with the Lean toolchain) writes a binary LRAT proof; `mm3x3verify lrat` checks it with
Std.Tactic.BVDecide.LRAT.check, whose soundness theorem is kernel-checked.  An instance counts as certified only when the
solver answers UNSAT and the checker accepts.  Positive controls (budget 138, where the 138 itself is a solution) are
solved by the original function with the real solver and validated independently.

Usage (from this folder):
  python rebuild_cert.py MODE SELECT WORKERS
    MODE    m5mod3 | m4mod5 | m5mod5
    SELECT  all | timing | controls | a comma-separated list of representative indices
Results are appended to results/<MODE>.jsonl; instances already certified there are skipped, so a run can resume.
A file named STOP in this folder makes the run skip every instance not yet started.
Environment: LEAN_BIN (folder with cadical.exe), MM3X3VERIFY (checker executable), WORK (scratch folder, optional).
"""
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "original")
sys.path.insert(0, os.path.join(ORIG, "m5_138"))
sys.path.insert(0, os.path.join(ORIG, "m4_p5"))
sys.path.insert(0, os.path.join(ORIG, "m5_p5"))
import gf3lns_span as G3   # noqa: E402  (original encoder, unmodified)
import gfplns_sb as G5     # noqa: E402  (original encoder, unmodified)
import gfplns_span as GS5  # noqa: E402  (original encoder, unmodified)
from pysat.solvers import Solver as RealSolver   # noqa: E402

_ws = open(os.path.join(ORIG, "m5_138", "m5worker.py"), encoding="utf-8").read()
SPAN_SRC = _ws[_ws.index("def rank_basis"):_ws.index("S = G.load3")]
_ns = {}
exec(SPAN_SRC, _ns)
spans_for = _ns["spans_for"]

LEAN_BIN = os.environ.get("LEAN_BIN", "")
CADICAL = os.path.join(LEAN_BIN, "cadical.exe") if LEAN_BIN else "cadical"
EXE = os.environ.get("MM3X3VERIFY", "mm3x3verify")
WORK = os.environ.get("WORK", os.path.join(HERE, "work"))
LOCK = threading.Lock()


class Captured(Exception):
    pass


class Recorder:
    """Stands in for pysat.solvers.Solver inside the encoders: keeps the clauses and stops."""

    def __init__(self, name=None, bootstrap_with=None):
        self.clauses = [list(c) for c in bootstrap_with]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def solve(self):
        raise Captured(self.clauses)


MODES = {
    "m5mod3": dict(p=3, m=5, budget=137, scheme=os.path.join(ORIG, "m5_138", "ours138_mod3.txt")),
    "m4mod5": dict(p=5, m=4, budget=137, scheme=os.path.join(ORIG, "m4_p5", "ours138_mod5.txt")),
    "m5mod5": dict(p=5, m=5, budget=137, scheme=os.path.join(ORIG, "m5_p5", "ours138_mod5.txt")),
}


def load(mode):
    cfg = MODES[mode]
    if mode == "m5mod3":
        S = G3.load3(cfg["scheme"])
        assert len(S) == 23 and G3.valid3(S) and G3.sup(S) == 138
        reps = json.load(open(os.path.join(ORIG, "m5_138", "sets.json")))
    elif mode == "m5mod5":
        S = GS5.loadp(cfg["scheme"], 5)
        assert len(S) == 23 and GS5.validp(S, 5) and GS5.sup(S) == 138
        kc = {tuple(sorted(x)) for x in json.load(open(os.path.join(ORIG, "m5_p5", "kruskal_certified.json")))}
        reps = [x for x in json.load(open(os.path.join(ORIG, "m5_p5", "sets.json"))) if tuple(sorted(x)) not in kc]
    else:
        S = G5.loadp(cfg["scheme"], 5)
        assert len(S) == 23 and G5.validp(S, 5) and G5.sup(S) == 138
        r = json.load(open(os.path.join(ORIG, "m4_p5", "m4_sets.json")))
        reps = r["phase1"] + r["phase2"]
    return S, [sorted(x) for x in reps]


def call_encoder(mode, S, idx, budget_total, solver_cls):
    """Runs the original encoder on the instance (freed products idx, total support budget) with the given solver."""
    fixed = [S[i] for i in range(23) if i not in idx]
    freed = [S[i] for i in idx]
    if mode == "m5mod3":
        G3.Solver = solver_cls
        return fixed, G3.solve(fixed, len(idx), budget_total - G3.sup(fixed), spans=spans_for(freed))
    if mode == "m5mod5":
        GS5.Solver = solver_cls
        sp = GS5.spans_for([(1, f) for f in freed], len(idx), 5)
        return fixed, GS5.solve(5, fixed, len(idx), budget_total - GS5.sup(fixed), spans=sp)
    G5.Solver = solver_cls
    return fixed, G5.solve(5, fixed, len(idx), budget_total - G5.sup(fixed))


def capture(mode, S, idx, budget_total):
    try:
        call_encoder(mode, S, idx, budget_total, Recorder)
    except Captured as c:
        return c.args[0]
    raise RuntimeError("encoder did not reach the solver")


def write_dimacs(clauses, path, comment):
    nv = max(abs(l) for c in clauses for l in c)
    with open(path, "w", newline="\n") as f:
        f.write(f"c {comment}\np cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def sha(path, skip_comments=False):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            if not (skip_comments and line.startswith(b"c")):
                h.update(line)
    return h.hexdigest()


def lean_check(cnf, proof):
    r = subprocess.run([EXE, "lrat", cnf, proof], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith("{")]
    if not lines:
        return dict(unsat_verified=False, error=(r.stderr or r.stdout)[-500:])
    return json.loads(lines[-1])


def certify(mode, S, k, idx, keep=False):
    if os.path.exists(os.path.join(HERE, "STOP")):
        return None
    cfg = MODES[mode]
    name = f"{mode}_{k:04d}_{'-'.join(map(str, idx))}"
    os.makedirs(WORK, exist_ok=True)
    cnf, proof = os.path.join(WORK, name + ".cnf"), os.path.join(WORK, name + ".lrat")
    t0 = time.time()
    with LOCK:      # the encoders are module-level functions; the recorder swap and capture are serialised
        cl = capture(mode, S, idx, cfg["budget"])
    write_dimacs(cl, cnf, f"{name}: freed {idx}, total budget {cfg['budget']}, p = {cfg['p']}")
    t1 = time.time()
    r = subprocess.run([CADICAL, "--lrat=true", "--binary=true", "-q", cnf, proof], capture_output=True, text=True)
    t2 = time.time()
    rec = dict(mode=mode, rep=k, freed=idx, budget=cfg["budget"], clauses=len(cl), cnf_body_sha256=sha(cnf, True),
               encode_s=round(t1 - t0, 2), solve_s=round(t2 - t1, 2), solver_rc=r.returncode)
    if r.returncode == 20:
        lc = lean_check(cnf, proof)
        rec.update(proof_bytes=os.path.getsize(proof), proof_sha256=sha(proof), proof_steps=lc.get("proof_steps"),
                   lean_unsat_verified=lc.get("unsat_verified"), check_s=round(time.time() - t2, 2),
                   lean_error=lc.get("error"))
    rec["certified"] = r.returncode == 20 and rec.get("lean_unsat_verified") is True
    rec["wall_s"] = round(time.time() - t0, 1)
    if not keep:
        for f in (cnf, proof):
            if os.path.exists(f):
                os.remove(f)
    return rec


def positive_control(mode, S, idx):
    """Budget 138: the original function with the real solver must find a valid scheme of support at most 138."""
    with LOCK:
        fixed, new = call_encoder(mode, S, idx, 138, RealSolver)
    if new is None:
        return dict(mode=mode, control="positive", freed=idx, found=False, ok=False)
    T = list(fixed) + list(new)
    if mode == "m5mod3":
        valid, sup_ = G3.valid3(T), G3.sup(T)
    elif mode == "m5mod5":
        valid, sup_ = GS5.validp(T, 5), GS5.sup(T)
    else:
        valid, sup_ = G5.validp(T, 5), G5.sup(T)
    return dict(mode=mode, control="positive", freed=idx, found=True, valid=valid, support=sup_,
                ok=bool(valid and sup_ <= 138))


def main():
    mode, select, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
    S, reps = load(mode)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = os.path.join(HERE, "results", mode + ".jsonl")
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            if r.get("certified"):
                done.add(r["rep"])
    if select == "controls":
        import random
        rng = random.Random(2026)
        recs = [positive_control(mode, S, reps[rng.randrange(len(reps))]) for _ in range(3)]
        json.dump(recs, open(os.path.join(HERE, "results", mode + "_controls.json"), "w"), indent=1)
        print(json.dumps(recs))
        return
    if select == "all":
        ks = list(range(len(reps)))
    elif select == "timing":
        ks = json.load(open(os.path.join(HERE, "timing_reps.json")))[mode]
    else:
        ks = [int(x) for x in select.split(",")]
    todo = [k for k in ks if k not in done]
    print(f"{mode}: {len(todo)} to run, {len(done)} already certified", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex, open(out, "a") as fo:
        futs = {ex.submit(certify, mode, S, k, reps[k]): k for k in todo}
        for n, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            if rec is None:
                continue
            fo.write(json.dumps(rec) + "\n")
            fo.flush()
            if n % 25 == 0 or n == len(todo) or not rec["certified"]:
                print(f"{n}/{len(todo)} {time.time() - t0:.0f}s last={rec['rep']} certified={rec['certified']}",
                      flush=True)


if __name__ == "__main__":
    main()
