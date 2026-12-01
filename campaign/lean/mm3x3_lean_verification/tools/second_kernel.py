"""tools/second_kernel.py

Checks the kernel-level results a second time, in two ways that differ in what they guard against.

(1) nanoda (nanoda_bin, distributed with Lean) is an independent implementation of the Lean type theory written in
Rust.  For each theorem, leanexport writes the theorem and every declaration it depends on to an export file, and nanoda
checks the whole file from scratch.  Only the axioms propext, Classical.choice and Quot.sound are permitted, so a proof
that relied on compiled code (the axiom Lean.ofReduceBool used by native_decide) or on sorry would be rejected.
(2) leanchecker replays all declarations of the given modules from the compiled .olean files through the same Lean
kernel that the build used.  It is not an independent checker; it detects a difference between the compiled files and
what the kernel accepts (for example a modified .olean file).  Only (1) is independent of the Lean kernel.

Usage (from the project root, after `lake build`):  python tools/second_kernel.py [nanoda|leanchecker|both]
Writes results/second_kernel.json.
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAN_BIN = os.environ.get("LEAN_BIN", "")
EXT = ".exe" if os.name == "nt" else ""
tool = lambda n: os.path.join(LEAN_BIN, n + EXT) if LEAN_BIN else n

THEOREMS = [
    "Mm3x3.correct",
    "Mm3x3.Equivalence.A_equiv_B",
    "Mm3x3.Equivalence.R_fixed_by_same_symmetry",
    "Mm3x3.Relations.smirnov_json_is_laneA",
    "Mm3x3.Provenance.benson_is_smirnov_txt",
    "Mm3x3.Relations.gate_maxsat_m4_is_gauge_of_R",
    "Mm3x3.Certificates.R_correct",
    "Mm3x3.Certificates.A_correct",
    "Mm3x3.Certificates.B_correct",
    "Mm3x3.Certificates.Smirnov_correct",
]
MODULES = ["Mm3x3Verify.Basic", "Mm3x3Verify.Certificates", "Mm3x3Verify.Relations", "Mm3x3Verify.Provenance",
           "Mm3x3Verify.Equivalence"]


def env():
    e = dict(os.environ)
    e["LEAN_PATH"] = os.path.join(ROOT, ".lake", "build", "lib", "lean")
    if LEAN_BIN:
        e["PATH"] = LEAN_BIN + os.pathsep + e["PATH"]
    return e


def nanoda(thm):
    work = os.path.join(ROOT, "results", "second_kernel")
    os.makedirs(work, exist_ok=True)
    exp = os.path.join(work, thm + ".ndjson")
    t0 = time.time()
    with open(exp, "w") as f:
        r = subprocess.run([tool("leanexport"), "Mm3x3Verify", "--", thm], cwd=ROOT, env=env(), stdout=f,
                           stderr=subprocess.PIPE, text=True)
    t_export = round(time.time() - t0, 1)
    if r.returncode != 0:
        return dict(theorem=thm, ok=False, stage="export", error=r.stderr[-1000:])
    cfg = os.path.join(work, thm + ".config.json")
    json.dump({"export_file_path": exp, "use_stdin": False,
               "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
               "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
               "print_success_message": True}, open(cfg, "w"), indent=1)
    t1 = time.time()
    r = subprocess.run([tool("nanoda_bin"), cfg], cwd=ROOT, capture_output=True, text=True)
    rec = dict(theorem=thm, checker="nanoda", ok=r.returncode == 0, export_s=t_export, check_s=round(time.time() - t1, 1),
               export_bytes=os.path.getsize(exp), output=(r.stdout + r.stderr)[-600:])
    os.remove(exp)
    return rec


def leanchecker():
    t0 = time.time()
    r = subprocess.run([tool("leanchecker"), *MODULES], cwd=ROOT, env=env(), capture_output=True, text=True)
    return dict(checker="leanchecker", modules=MODULES, ok=r.returncode == 0, seconds=round(time.time() - t0),
                output=(r.stdout + r.stderr)[-1500:])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"
    path = os.path.join(ROOT, "results", "second_kernel.json")
    out = json.load(open(path)) if os.path.exists(path) else {"nanoda": [], "leanchecker": None}
    if mode in ("nanoda", "both"):
        done = {r["theorem"] for r in out["nanoda"] if r.get("ok")}
        for thm in THEOREMS:
            if thm in done:
                continue
            rec = nanoda(thm)
            out["nanoda"] = [r for r in out["nanoda"] if r["theorem"] != thm] + [rec]
            json.dump(out, open(path, "w"), indent=1)
            print(thm, rec["ok"], rec.get("check_s"), flush=True)
    if mode in ("leanchecker", "both"):
        out["leanchecker"] = leanchecker()
        json.dump(out, open(path, "w"), indent=1)
        print("leanchecker", out["leanchecker"]["ok"], out["leanchecker"]["seconds"], flush=True)


if __name__ == "__main__":
    main()
