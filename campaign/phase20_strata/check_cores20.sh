#!/bin/bash
# check_cores20.sh [TARGET] -- exit 0 if TARGET (default ../phase20_cores) holds exactly the files that
# ../phase17_closure/pinned17.sha256 lists under ../phase17_cores/ (other than controls.json), with the pinned digests, and
# at its top level nothing else except library/ (exactly the 144 pinned files), results/ (k5_counts.json and the
# controls' ctl14_* folders), __pycache__/, controls.json, controls.json.r14x.json, controls.json.cores.json,
# controls.log and E20_* question folders (PREREG_phase20.md Section 2); "python r14c.py code_sha" in TARGET must print
# CODE20 (the Phase 17 copy's code SHA-256), and controls.json, if present, must be all_ok with that code SHA-256.
# Used by make_cores20.sh and by p20_driver.sh at every start.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
DST=$(cd "${1:-$HERE/../phase20_cores}" && pwd -P) || exit 1
PIN="$HERE/../phase17_closure/pinned17.sha256"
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
bad = [k for k, h in sorted(want.items()) if not os.path.isfile(os.path.join(dst, k)) or sha(os.path.join(dst, k)) != h]
top_files = {"r14c.py", "core_nogoods.py", "run_q14.sh", "summarize14.py", "c_sets.py", "p14_driver.sh",
             "controls.json", "controls.json.r14x.json", "controls.json.cores.json", "controls.log"}
for e in sorted(os.listdir(dst)):
    p = os.path.join(dst, e)
    if os.path.isdir(p):
        if e not in ("library", "results", "__pycache__") and not e.startswith("E20_"):
            bad.append("unexpected folder " + e)
    elif e not in top_files:
        bad.append("unexpected file " + e)
if set(os.listdir(os.path.join(dst, "library"))) != lib:
    bad.append("library folder differs from the pinned file list")
extra = [e for e in os.listdir(os.path.join(dst, "results")) if e != "k5_counts.json" and not
         (e.startswith("ctl14_") and os.path.isdir(os.path.join(dst, "results", e)))]
if extra:
    bad.append("results folder holds more than k5_counts.json and the controls' ctl14_* folders: " + ",".join(sorted(extra)))
print("check_cores20 files:", "OK" if not bad else bad)
sys.exit(0 if not bad else 1)
EOF
CODE20=d173a4bfecc0c979b0daa14d4ba88688a29287302f386388e70fc6c1c9106ea6
c=$(cd "$DST" && PYTHONPATH=/ephemeral/sarang/envs/satlib python r14c.py code_sha) || { echo "check_cores20: code_sha failed"; exit 1; }
[ "$c" = "$CODE20" ] || { echo "check_cores20: code SHA-256 $c, expected $CODE20"; exit 1; }
if [ -f "$DST/controls.json" ]; then
  python3 -c 'import json, sys; c = json.load(open(sys.argv[1])); sys.exit(0 if c.get("all_ok") is True and c.get("code_sha256") == sys.argv[2] else 1)' \
    "$DST/controls.json" "$CODE20" || { echo "check_cores20: controls.json not all_ok or of another code"; exit 1; }
fi
echo "check_cores20: OK ($c)"
