#!/bin/bash
# p14_driver.sh -- runs the Phase 14 questions in the registered order (PREREG_phase14.md, Section 4).
# One driver at a time (lock driver.lock).  Runs beside the Phase 13 driver, which runs Q3 and then Q4 with 32 workers:
# Phase 14 questions use at most P14W = 64 workers, so that at most 96 worker processes of the two phases run at a time.
# Requires the DONE files of Phase 13's Q1, Q2k3, Q2k4, Q2k5 and Q3a and a tree other than Phase 13's; then C1 and C2 for Q2k3,
# Q2k4, Q2k5 and Q3a (the open freed sets of those Phase 13 questions, from c_sets.py), L3 (every library pattern, k = 3)
# and L4 (every library pattern, k = 4, in library order, until the summed CPU of L4 reaches its cap); then it waits until
# Phase 13 Q3 and Q4 are DONE and no Phase 13 process runs (halting if the Phase 13 driver ends before), and runs C2 for
# Q3 and Q4 on their open rows only (c_sets.py --open-rows-only); after each C question a merge
# report (summarize14.py merge).  It never starts the Phase 13 driver.  Each question runs once; a
# resume pass follows when the first pass left ERROR or INTERRUPTED rows or unprocessed sets and its CPU cap was not
# reached; then summarize13.py.  The driver halts (exit 5, reason in driver.log) on a STOP not from the cap, on a nonzero
# exit of run_q14.sh, on a failed summary, on a second-solver disagreement and on any error of the CPU sum.  A question
# with a DONE file, and a C question with a merge report, is skipped.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
exec 8> "$HERE/driver.lock"
flock -n 8 || { echo "another p14_driver.sh runs"; exit 4; }
set +u; source /ephemeral/sarang/env.sh; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
S13="$HERE/../phase13_patterns/summarize13.py"
LOG="$HERE/driver.log"
L4_CAP_H=600
P14W=64
mkdir -p "$HERE/results"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
p13_driver_runs() {  # exit 0 if a Phase 13 driver of this user runs (a bash process running p13_driver.sh)
  pgrep -u "$(id -u)" -f "^bash (.*/)?p13_driver\.sh" > /dev/null
}
p13_busy() {  # exit 0 if a Phase 13 driver or a Phase 13 shard of this user runs
  p13_driver_runs || pgrep -u "$(id -u)" -f "$P13RUN/r14x.py run" > /dev/null
}
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; exit 5; }
stopcheck() {  # returns 0 if no STOP, 1 if the cap was reached; halts on any other STOP
  local name=$1
  [ -f "$name/STOP" ] || return 0
  if grep -q "^CPU cap" "$name/STOP"; then say "$name: CPU cap reached"; return 1; fi
  halt "$name: STOP not from the cap: $(head -c 300 "$name/STOP")"
}
unfinished() {  # exit 0 if the question has ERROR or INTERRUPTED final rows or unprocessed sets, 1 if not, 2 on an error
  python - "$HERE/$1" <<'EOF'
import sys
try:
    sys.path.insert(0, sys.argv[1] + "/..")
    import summarize13 as S
    s = S.summarize(sys.argv[1])
    st = s["all"]["status"]
    left = bool(st.get("ERROR", 0) or st.get("INTERRUPTED", 0) or (s["missing_count"] or 0) > 0)
except Exception as e:
    print("unfinished check failed: %r" % (e,), file=sys.stderr)
    sys.exit(2)
sys.exit(0 if left else 1)
EOF
}
q() {
  local name=$1; shift
  if [ -f "$name/DONE" ]; then return 0; fi
  if [ -e "$name/.lock" ]; then flock "$name/.lock" true; fi
  say "start $name: $*"
  bash run_q14.sh "$name" "$@"; rc=$?; say "$name pass 1 rc=$rc"
  [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in pass 1"
  if stopcheck "$name"; then
    PYTHONPATH="$HERE/../phase13_patterns:$PYTHONPATH" unfinished "$name" 2>> "$LOG"; urc=$?
    [ $urc -le 1 ] || halt "$name: the check for unfinished work failed"
    if [ $urc -eq 0 ]; then
      bash run_q14.sh "$name" "$@"; rc=$?; say "$name resume pass rc=$rc"
      [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in the resume pass"
      stopcheck "$name"
    else
      say "$name: nothing left for a resume pass"
    fi
  else
    say "$name: no resume pass (cap)"
  fi
  python "$S13" "$name" >> "$LOG" 2>&1 || halt "$name: summary failed"
  say "$name summary written"
  if grep -hs '"second solver disagrees' "$name"/shard_*.jsonl > /dev/null; then halt "$name: a second solver disagreed"; fi
  date -u +%FT%TZ > "$name/DONE"
}
cpu_h_of() {  # summed CPU hours of the cpu files of the question folders matching a prefix; any error halts
  python - "$1" <<'EOF' || halt "CPU sum failed for $1"
import glob, json, sys
print(round(sum(json.load(open(f))["cpu_s"] for f in glob.glob(sys.argv[1] + "*/cpu_*.json")) / 3600, 3))
EOF
}
cq() {  # C question for Phase 13 question P13Q (scheme, K): its open sets, if any; then the merge report
  local cname=$1 p13q=$2 scheme=$3 k=$4 cap=$5 flag=${6:-}
  ls results/merge_${p13q}_*.json > /dev/null 2>&1 && return 0
  if [ ! -f "${cname}_sets.json" ]; then
    python c_sets.py "$P13RUN/$p13q" "${cname}_sets.json" $flag >> "$LOG" 2>&1 || halt "c_sets.py failed for $p13q"
  fi
  local n
  n=$(python -c "import json; print(len(json.load(open('${cname}_sets.json'))))") || halt "cannot read ${cname}_sets.json"
  say "$cname: $n open freed sets of Phase 13 $p13q"
  if [ "$n" -gt 0 ]; then
    local w=$(( n < P14W ? n : P14W ))
    q "$cname" "$scheme" "$k" 137 "$w" 1000 - none "$cap" "${cname}_sets.json"
  fi
  python summarize14.py merge "$P13RUN/$p13q" "$cname" "results/merge_${p13q}_$(stamp).json" >> "$LOG" 2>&1 || halt "merge report failed for $p13q"
}
say "driver start pid=$$ python=$(command -v python) P14W=$P14W"
for x in Q1 Q2k3 Q2k4 Q2k5 Q3a; do [ -f "$P13RUN/$x/DONE" ] || halt "Phase 13 $x is not DONE"; done
[ "$(readlink -f "$HERE/../phase13_patterns")" != "$(readlink -f "$P13RUN")" ] || halt "this tree is the Phase 13 run tree"
cq C1 Q1 R 5 50
cq C2_Q2k3 Q2k3 S139 3 50
cq C2_Q2k4 Q2k4 S139 4 50
cq C2_Q2k5 Q2k5 S139 5 50
cq C2_Q3a Q3a R 6 50
NAMES=$(python -c 'import json; print(" ".join(sorted(json.load(open("library/library.json")))))') || halt "cannot read the library"
for n in $NAMES; do q L3_$n $n 3 137 $P14W 1000 - 71 20; done
python summarize14.py lib L3_ "results/summary_L3_$(stamp).json" >> "$LOG" 2>&1 || halt "L3 report failed"
for n in $NAMES; do
  [ -f "L4_$n/DONE" ] && continue
  used=$(cpu_h_of "$HERE/L4_")
  [ -n "$used" ] || halt "empty CPU sum"
  if python -c "import sys; sys.exit(0 if float(sys.argv[1]) >= $L4_CAP_H else 1)" "$used"; then
    say "L4: summed CPU $used h reached the cap of $L4_CAP_H h before $n; no further L4 pattern"; break
  fi
  q L4_$n $n 4 137 $P14W 1000 - 73 40
done
python summarize14.py lib L4_ "results/summary_L4_$(stamp).json" >> "$LOG" 2>&1 || halt "L4 report failed"
say "waiting until Phase 13 Q3 and Q4 are DONE and no Phase 13 process runs"
waited=0
while [ ! -f "$P13RUN/Q3/DONE" ] || [ ! -f "$P13RUN/Q4/DONE" ] || p13_busy; do
  if ! p13_driver_runs && { [ ! -f "$P13RUN/Q3/DONE" ] || [ ! -f "$P13RUN/Q4/DONE" ]; }; then
    halt "the Phase 13 driver ended before Q3 and Q4 were DONE"
  fi
  sleep 300; waited=$(( waited + 300 ))
  [ $(( waited % 3600 )) -eq 0 ] && say "still waiting for Phase 13 Q3 and Q4 ($(( waited / 3600 )) h)"
done
say "Phase 13 Q3 and Q4 are DONE"
cq C2_Q3 Q3 R 6 200 --open-rows-only
cq C2_Q4 Q4 S139 6 200 --open-rows-only
say "driver end"
