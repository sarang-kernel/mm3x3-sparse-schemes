#!/bin/bash
# check_cores21.sh [TARGET [nocode]] -- exit 0 if TARGET (default ../phase21_cores) holds exactly the files that
# ../phase17_closure/pinned17.sha256 lists under ../phase17_cores/ (other than controls.json), each with its pinned digest
# except r14c.py, which must be byte-equal to patch21.py applied to the pinned r14c.py; at its top level nothing else except
# library/ (exactly the 144 pinned files), results/ (k5_counts.json and the controls' ctl14_* folders), __pycache__/,
# controls.json, controls.json.r14x.json, controls.json.cores.json, controls.log and E21_* question folders
# (PREREG_phase21.md Section 2); "python r14c.py code_sha" in TARGET must print CODE21 (recorded at the pin), and
# controls.json, if present, must be all_ok with that code SHA-256.  "nocode" (make_cores21.sh only, before CODE21 is
# known) skips the two code SHA-256 checks.  Used by make_cores21.sh and by p21_driver.sh before every block.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
DST=$(cd "${1:-$HERE/../phase21_cores}" && pwd -P) || exit 1
MODE=${2:-}
PIN="$HERE/../phase17_closure/pinned17.sha256"
python3 "$HERE/patch21.py" check "$HERE/../phase17_cores/r14c.py" "$DST/r14c.py" || { echo "check_cores21: r14c.py is not the registered patch"; exit 1; }
python3 - "$PIN" "$DST" <<'EOF' || exit 1
import hashlib, os, sys
pin, dst = sys.argv[1:3]
want = {}
for line in open(pin, encoding="utf-8"):
    h, p = line.rstrip("\n").split("  ", 1)
    if p.startswith("../phase17_cores/") and p != "../phase17_cores/controls.json":
        want[p[len("../phase17_cores/"):]] = h
need = {"r14c.py", "core_nogoods.py", "run_q14.sh", "summarize14.py", "c_sets.py", "p14_driver.sh", "results/k5_counts.json"}
assert need <= set(want), "pin list lacks instrument files"
lib = {k[len("library/"):] for k in want if k.startswith("library/")}
assert len(lib) == 144, len(lib)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
bad = [k for k, h in sorted(want.items()) if k != "r14c.py" and (not os.path.isfile(os.path.join(dst, k)) or sha(os.path.join(dst, k)) != h)]
top_files = {"r14c.py", "core_nogoods.py", "run_q14.sh", "summarize14.py", "c_sets.py", "p14_driver.sh",
             "controls.json", "controls.json.r14x.json", "controls.json.cores.json", "controls.log"}
for e in sorted(os.listdir(dst)):
    p = os.path.join(dst, e)
    if os.path.isdir(p):
        if e not in ("library", "results", "__pycache__") and not e.startswith("E21_"):
            bad.append("unexpected folder " + e)
    elif e not in top_files:
        bad.append("unexpected file " + e)
if set(os.listdir(os.path.join(dst, "library"))) != lib:
    bad.append("library folder differs from the pinned file list")
extra = [e for e in os.listdir(os.path.join(dst, "results")) if e != "k5_counts.json" and not
         (e.startswith("ctl14_") and os.path.isdir(os.path.join(dst, "results", e)))]
if extra:
    bad.append("results folder holds more than k5_counts.json and the controls' ctl14_* folders: " + ",".join(sorted(extra)))
print("check_cores21 files:", "OK" if not bad else bad)
sys.exit(0 if not bad else 1)
EOF
[ "$MODE" = "nocode" ] && { echo "check_cores21: files OK (code SHA-256 not checked)"; exit 0; }
CODE21=07bd5d96226e06c11fd7f9221ce09045c632076e356ada525b791dbea11e729b
c=$(cd "$DST" && PYTHONPATH=/ephemeral/sarang/envs/satlib python r14c.py code_sha) || { echo "check_cores21: code_sha failed"; exit 1; }
[ "$c" = "$CODE21" ] || { echo "check_cores21: code SHA-256 $c, expected $CODE21"; exit 1; }
if [ -f "$DST/controls.json" ]; then
  python3 -c 'import json, sys; c = json.load(open(sys.argv[1])); sys.exit(0 if c.get("all_ok") is True and c.get("code_sha256") == sys.argv[2] else 1)' \
    "$DST/controls.json" "$CODE21" || { echo "check_cores21: controls.json not all_ok or of another code"; exit 1; }
fi
echo "check_cores21: OK ($c)"
