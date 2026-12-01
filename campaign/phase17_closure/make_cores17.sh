#!/bin/bash
# make_cores17.sh -- writes campaign/phase17_cores, the Phase 17 instrument (PREREG_phase17.md Section 3): the instrument
# files of ../phase14_cores as pinned in ../phase16_r6/pinned16.sha256, byte for byte, except four time limits of r14c.py
# (XCORE_TIMEOUT 3600 -> 43200, CEGAR_TIME_LIMIT 6000 -> 42000, CERT_END 7000 -> 43000, CEGAR_TIMEOUT 7200 -> 43200).
# Refuses to overwrite an existing folder.  Run from campaign/phase17_closure; then, in ../phase17_cores,
# "python r14c.py control controls.json" (the controls of the copy) before the pin.  check_cores17.sh verifies the result.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd -P)
SRC=$(cd "$HERE/../phase14_cores" && pwd -P)
DST="$HERE/../phase17_cores"
[ ! -e "$DST" ] || { echo "phase17_cores exists"; exit 1; }
( cd "$HERE/../phase16_r6" && sha256sum -c --quiet pinned16.sha256 ) || { echo "Phase 16 pin does not verify"; exit 1; }
mkdir -p "$DST/library" "$DST/results"
for f in r14c.py core_nogoods.py run_q14.sh summarize14.py c_sets.py p14_driver.sh results/k5_counts.json; do cp -p "$SRC/$f" "$DST/$f"; done
cp -p "$SRC"/library/* "$DST/library/"
python3 - "$DST/r14c.py" <<'EOF'
import sys
p = sys.argv[1]; t = open(p, encoding="utf-8").read()
rep = [("XCORE_TIMEOUT = 3600          #", "XCORE_TIMEOUT = 43200         #"),
       ("CEGAR_TIME_LIMIT = 6000       #", "CEGAR_TIME_LIMIT = 42000      #"),
       ("CERT_END = 7000               #", "CERT_END = 43000              #"),
       ("CEGAR_TIMEOUT = 7200          #", "CEGAR_TIMEOUT = 43200         #")]
for a, b in rep:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(t)
EOF
bash "$HERE/check_cores17.sh" && echo "CORES17_OK"
