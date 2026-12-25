#!/bin/bash
# run22.sh -- launch Phase 22's pinned audit pool (PREREG_phase22.md Section 4).  Refuses to start after a halt (cert/POOL_HALT)
# or when a test variable is set (audit22.py refuses those too); writes cert/pool_limit (40) and cert/END, runs the tool
# self-test into cert/selftest.json once, and starts the pool detached (setsid nohup) at nice 19 with its output in
# cert/pool.out.  Usage (from campaign/phase22_audit): bash run22.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
CERT="$HERE/cert"
[ -e "$CERT/POOL_HALT" ] && { echo "POOL_HALT exists: $(cat "$CERT/POOL_HALT")"; exit 5; }
[ -e "$CERT/POOL_DONE" ] && { echo "POOL_DONE exists"; exit 0; }
for v in P21_LIMITS P22_CAP_H P22_CONTROLS P22_CONTROLS_FILE P22_SAMPLE P22_PROOFS P22_CERT_DIR P21_TOOLS P21_CORES P21_OURS P21_POLL P21_CODE21; do
  [ -n "${!v:-}" ] && { echo "test variable $v is set"; exit 4; }
done
set +u; source /ephemeral/sarang/env.sh >/dev/null 2>&1; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p "$CERT"
cd "$HERE"
if [ ! -e "$CERT/selftest.json" ]; then python audit22.py selftest > "$CERT/selftest.out" 2>&1 || { echo "self-test failed"; exit 1; }; fi
echo 40 > "$CERT/pool_limit"
touch "$CERT/END"
echo "$(date -u +%FT%TZ) start" >> "$CERT/starts.log"
setsid nohup nice -n 19 python audit22.py pool >> "$CERT/pool.out" 2>&1 < /dev/null &
echo $! > "$CERT/pool.pid"
echo "started pid $(cat "$CERT/pool.pid")"
