#!/bin/bash
# p13_driver.sh -- runs the Phase 13 questions in the registered order (PREREG_phase13.md, Section 4).
# Each question runs once, then once more with the same arguments (the resume pass) unless its STOP file says that the
# CPU cap was reached, and is then summarized.  A STOP for any other reason halts the driver; the cause is recorded in
# the ledger before the question is resumed by hand.  A question with a DONE file is skipped, so a restarted driver
# continues where it stopped.
# Usage: bash p13_driver.sh [UNTIL]   runs the questions in order up to and including UNTIL (default: all), so that the
# questions of another phase can run between two questions without more than W = 32 worker processes in all.  Before a
# question starts, the driver waits until no run_q.sh holds that question's lock (a question left running by an earlier
# driver is finished first; its pass then resumes nothing).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
set +u; source /ephemeral/sarang/env.sh; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib
# one thread per process: without these the R17 children ran OpenBLAS with up to 64 threads each (20 November)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
LOG="$HERE/driver.log"
UNTIL=${1:-}
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
stopcheck() {  # returns 0 if no STOP, 1 if the cap was reached; halts on any other STOP
  local name=$1
  [ -f "$name/STOP" ] || return 0
  if grep -q "^CPU cap" "$name/STOP"; then say "$name: CPU cap reached"; return 1; fi
  say "$name: STOP not from the cap: $(head -c 300 "$name/STOP"); driver halts"
  exit 5
}
q() {
  local name=$1; shift
  if [ -f "$name/DONE" ]; then say "skip $name (DONE)"; [ "$name" = "$UNTIL" ] && { say "stopped after $name (UNTIL)"; exit 0; }; return 0; fi
  if [ -e "$name/.lock" ]; then flock "$name/.lock" true; fi
  say "start $name: $*"
  bash run_q.sh "$name" "$@"; say "$name pass 1 rc=$?"
  if stopcheck "$name"; then
    bash run_q.sh "$name" "$@"; say "$name resume pass rc=$?"
    stopcheck "$name"
  else
    say "$name: no resume pass"
  fi
  python summarize13.py "$name" >> "$LOG" 2>&1; say "$name summary rc=$?"
  date -u +%FT%TZ > "$name/DONE"
  if [ "$name" = "$UNTIL" ]; then say "stopped after $name (UNTIL)"; exit 0; fi
}
say "driver start pid=$$ until=${UNTIL:-all} python=$(command -v python) OPENBLAS_NUM_THREADS=$OPENBLAS_NUM_THREADS OMP_NUM_THREADS=$OMP_NUM_THREADS"
q Q0 R 4 137 1 100000 - none - Q0_sets.json
q Q1 R 5 137 32 1000 - 11 300
q Q2k3 S139 3 137 32 1000 - 12 50
q Q2k4 S139 4 137 32 1000 - 12 50
q Q2k5 S139 5 137 32 1000 - 12 450
q Q3a R 6 137 5 100000 - none - Q3a_sets.json
q Q3 R 6 137 32 1000 - 13 2500
q Q4 S139 6 137 32 1000 - 17 1500
say "all questions done"
