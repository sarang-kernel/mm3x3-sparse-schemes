#!/bin/bash
# rh17.sh -- Phase 17 rehearsals R2 to R4 (PREREG_phase17.md Section 5; not credited).  Run from
# campaign/phase17_closure/rehearsal after R1 (the controls of ../../phase17_cores) is all_ok.  Writes
# campaign/phase17_rehearsal (a copy of phase17_cores with its controls.json) and, for R4, phase17_rehearsal_r4a and
# phase17_rehearsal_r4b (copies with scaled-down limits, run with r14c.py run directly, since their code SHA-256 differs
# from the controls).  At most six worker processes at once: R2 (1), R3 (two questions of 2), then R4a and R4b one after
# the other (1).  All at nice 19.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd -P)
C=$(cd "$HERE/../.." && pwd -P)
SRC="$C/phase17_cores"
python3 -c 'import json, sys; c = json.load(open(sys.argv[1])); sys.exit(0 if c.get("all_ok") else 1)' "$SRC/controls.json" || { echo "R1 not all_ok"; exit 1; }
for d in phase17_rehearsal phase17_rehearsal_r4a phase17_rehearsal_r4b; do [ ! -e "$C/$d" ] || { echo "$d exists"; exit 1; }; done
mkdir "$C/phase17_rehearsal"
( cd "$SRC" && cp -a r14c.py core_nogoods.py run_q14.sh summarize14.py c_sets.py p14_driver.sh controls.json library results "$C/phase17_rehearsal/" )
mkdir -p "$C/phase17_rehearsal/sets"
echo '[[3, 11, 13, 18, 20, 22]]' > "$C/phase17_rehearsal/sets/RH_R2.json"
echo '[[0, 1, 8, 9, 11, 16], [1, 3, 9, 11, 14, 21]]' > "$C/phase17_rehearsal/sets/RH_R3.json"
for x in a b; do
  cp -a "$C/phase17_rehearsal" "$C/phase17_rehearsal_r4$x"; rm -rf "$C/phase17_rehearsal_r4$x/sets"; mkdir "$C/phase17_rehearsal_r4$x/sets"
done
echo '[[0, 1, 8, 9, 11, 16]]' > "$C/phase17_rehearsal_r4a/sets/RH_R4a.json"
echo '[[8, 9, 14, 16, 20, 22]]' > "$C/phase17_rehearsal_r4b/sets/RH_R4b.json"
sed -i -e 's/^XCORE_TIMEOUT = 43200         #/XCORE_TIMEOUT = 60            #/' "$C/phase17_rehearsal_r4a/r14c.py"
sed -i -e 's/^CEGAR_TIME_LIMIT = 42000      #/CEGAR_TIME_LIMIT = 50         #/' -e 's/^CERT_END = 43000              #/CERT_END = 55                 #/' \
       -e 's/^CEGAR_TIMEOUT = 43200         #/CEGAR_TIMEOUT = 60            #/' "$C/phase17_rehearsal_r4b/r14c.py"
grep -n '^XCORE_TIMEOUT\|^CEGAR_TIME_LIMIT\|^CERT_END\|^CEGAR_TIMEOUT' "$C"/phase17_rehearsal*/r14c.py
set +u; source /ephemeral/sarang/env.sh; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$C/phase17_rehearsal"
echo "$(date -u +%FT%TZ) start R2 R3" >> "$HERE/rh17.log"
( bash run_q14.sh RH_R2 R 6 137 1 5000 - none 24 sets/RH_R2.json; echo "$(date -u +%FT%TZ) R2 rc=$?" >> "$HERE/rh17.log" ) &
( nice -n 19 python3 "$HERE/rh17_mem.py" RH_R2 "$C/phase17_rehearsal/RH_R2/mem_peak.json" >> "$HERE/rh17.log" 2>&1 ) &
( bash run_q14.sh RH_R3a R 6 137 2 5000 - none 12 sets/RH_R3.json; echo "$(date -u +%FT%TZ) R3a rc=$?" >> "$HERE/rh17.log" ) &
( bash run_q14.sh RH_R3b R 6 137 2 5000 - none 12 sets/RH_R3.json; echo "$(date -u +%FT%TZ) R3b rc=$?" >> "$HERE/rh17.log" ) &
( cd "$C/phase17_rehearsal_r4a" && nice -n 19 python r14c.py run "$C/phase17_rehearsal_r4a/RH_R4a" R 6 137 0 1 5000 - none sets/RH_R4a.json > RH_R4a.log 2>&1; echo "$(date -u +%FT%TZ) R4a rc=$?" >> "$HERE/rh17.log"
  cd "$C/phase17_rehearsal_r4b" && nice -n 19 python r14c.py run "$C/phase17_rehearsal_r4b/RH_R4b" R 6 137 0 1 5000 - none sets/RH_R4b.json > RH_R4b.log 2>&1; echo "$(date -u +%FT%TZ) R4b rc=$?" >> "$HERE/rh17.log" ) &
wait
echo "$(date -u +%FT%TZ) all done" >> "$HERE/rh17.log"
