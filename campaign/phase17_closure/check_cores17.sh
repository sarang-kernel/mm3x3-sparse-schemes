#!/bin/bash
# check_cores17.sh -- exit 0 if ../phase17_cores holds exactly the Phase 14 instrument files that
# ../phase16_r6/pinned16.sha256 pins under ../phase14_cores/ (other than controls.json), with the pinned digests, and
# c_sets.py, p14_driver.sh and results/k5_counts.json equal to ../phase14_cores's, except r14c.py, which must differ from
# its pinned bytes in exactly four lines: XCORE_TIMEOUT 3600 -> 43200, CEGAR_TIME_LIMIT 6000 -> 42000, CERT_END
# 7000 -> 43000, CEGAR_TIMEOUT 7200 -> 43200 (the words before '#' compared exactly, the comments unchanged).  The folder
# may hold nothing else at its top level except library/ (exactly the 144 pinned files), results/ (k5_counts.json and
# the controls' ctl14_* folders),
# __pycache__/, controls.json, controls.json.r14x.json, controls.json.cores.json, controls.log and E17_* question folders.  Used by make_cores17.sh
# and by p17_driver.sh at every start (PREREG_phase17.md Section 3).
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
DST=$(cd "$HERE/../phase17_cores" && pwd -P) || exit 1
PIN="$HERE/../phase16_r6/pinned16.sha256"
python3 - "$PIN" "$DST" "$HERE/../phase14_cores" <<'EOF'
import hashlib, os, sys
pin, dst, src = sys.argv[1:4]
want = {}
for line in open(pin, encoding="utf-8"):
    h, p = line.rstrip("\n").split("  ", 1)
    if p.startswith("../phase14_cores/"):
        want[p[len("../phase14_cores/"):]] = h
need = {"r14c.py", "core_nogoods.py", "run_q14.sh", "summarize14.py"}
assert need <= set(want), "pin list lacks instrument files"
lib = {k[len("library/"):] for k in want if k.startswith("library/")}
assert len(lib) == 144, len(lib)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
bad = []
for k, h in want.items():
    if k in ("controls.json", "r14c.py"):
        continue
    if not os.path.isfile(os.path.join(dst, k)) or sha(os.path.join(dst, k)) != h:
        bad.append(k)
for k in ("c_sets.py", "p14_driver.sh", "results/k5_counts.json"):
    if not os.path.isfile(os.path.join(dst, k)) or sha(os.path.join(dst, k)) != sha(os.path.join(src, k)):
        bad.append(k)
top_files = {"r14c.py", "core_nogoods.py", "run_q14.sh", "summarize14.py", "c_sets.py", "p14_driver.sh",
             "controls.json", "controls.json.r14x.json", "controls.json.cores.json", "controls.log"}
for e in sorted(os.listdir(dst)):
    p = os.path.join(dst, e)
    if os.path.isdir(p):
        if e not in ("library", "results", "__pycache__") and not e.startswith("E17_"):
            bad.append("unexpected folder " + e)
    elif e not in top_files:
        bad.append("unexpected file " + e)
if set(os.listdir(os.path.join(dst, "library"))) != lib:
    bad.append("library folder differs from the pinned file list")
extra = [e for e in os.listdir(os.path.join(dst, "results")) if e != "k5_counts.json" and not
         (e.startswith("ctl14_") and os.path.isdir(os.path.join(dst, "results", e)))]
if extra:
    bad.append("results folder holds more than k5_counts.json and the controls' ctl14_* folders: " + ",".join(sorted(extra)))
assert sha(os.path.join(src, "r14c.py")) == want["r14c.py"], "Phase 14's r14c.py differs from the pin"
a = open(os.path.join(src, "r14c.py"), encoding="utf-8").read().split("\n")
b = open(os.path.join(dst, "r14c.py"), encoding="utf-8").read().split("\n")
reg = {"XCORE_TIMEOUT": ("3600", "43200"), "CEGAR_TIME_LIMIT": ("6000", "42000"), "CERT_END": ("7000", "43000"),
       "CEGAR_TIMEOUT": ("7200", "43200")}
diff = [(x, y) for x, y in zip(a, b) if x != y]
seen = set()
for x, y in diff:
    wx, wy = x.split("#", 1)[0].split(), y.split("#", 1)[0].split()
    ok = (len(wx) == 3 == len(wy) and wx[0] == wy[0] and wx[1] == wy[1] == "=" and wx[0] in reg
          and (wx[2], wy[2]) == reg[wx[0]] and x.split("#", 1)[1:] == y.split("#", 1)[1:] and "#" in x)
    if ok:
        seen.add(wx[0])
    else:
        bad.append("r14c.py line differs other than registered: " + y[:80])
if len(a) != len(b) or len(diff) != 4 or seen != set(reg):
    bad.append("r14c.py differs from the pinned one other than in the four registered lines")
print("check_cores17:", "OK" if not bad else bad)
sys.exit(0 if not bad else 1)
EOF
