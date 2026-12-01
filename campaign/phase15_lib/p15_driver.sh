#!/bin/bash
# p15_driver.sh -- runs the Phase 15 questions in the registered order (PREREG_phase15.md, Section 4): B3 (every library
# pattern, k = 3, budget 138), L5 (the library patterns of support 139 to 141, k = 5, budget 137, in library order, until
# the summed CPU of L5 reaches its cap), B4 (every library pattern, k = 4, budget 138, in library order, until its cap).
# Questions run with run_q14.sh of ../phase14_cores of this tree (the pinned Phase 14 instrument), in that folder.
# One driver at a time (lock driver15.lock).  Worker bound: a pass of a question starts only when at most MAXW - P15W
# shard processes of this user run (command line with 'r14x.py run ' or 'r14c.py run ', parent not itself such a process)
# and no yield is due; while a pass runs, a watcher (every 5 s) writes STOP ("yield: ...") into the question, unless a
# STOP is there already, when a yield is due or when more than MAXW shard processes run at three checks in a row.  A
# yield is due when Phase 13's Q4 has a DONE file and Phase 14's driver runs (a bash process of this user whose command
# line is bash followed by a path ending in p14_driver.sh); Phase 14 then runs C2_Q3 and C2_Q4 with up to 64 workers.
# After a yield the STOP file is renamed and the question resumes once the bound allows.  One resume pass follows a pass
# that left ERROR or INTERRUPTED rows or unprocessed sets without a STOP.  The watcher (every minute) and the driver
# (after each L5 pattern) write a new results/ALERT_L5_<stamp> each time the list of HIT files under L5_ (schemes of
# support at most 137) grows; the driver goes on.  After each B pattern, summarize15.py check halts the driver
# (ALERT_B_<stamp>) if a HIT scheme of that pattern has a support below 138 or fails the exact re-check, and writes
# results/ALERT_B_NEW_<stamp> and goes on if a valid support-138 HIT scheme lies off R's pattern.  To stop the driver
# during a pass, write a STOP file into the running question (the signal traps act only after the running pass).  The
# driver halts (exit 5, reason in driver15.log) on: a missing
# or stale controls.json, a running controls process, a library other than 142 patterns or 27 of support 139 to 141, the
# run tree of Phase 13 or 14, a STOP that is neither the CPU cap nor a yield, a nonzero exit of run_q14.sh, a failed check
# for unfinished work, a failed summary, report or alert check, a second-solver disagreement, an error of the CPU sum, a
# per-pattern B check with exit 3 or an error, and a contradiction in a budget-138 report.  A question with a DONE file is skipped.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
cd "$P14D"
exec 8> "$HERE/driver15.lock"
flock -n 8 || { echo "another p15_driver.sh runs"; exit 4; }
set +u; source /ephemeral/sarang/env.sh; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
P14RUN=/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores
S13="$P14D/../phase13_patterns/summarize13.py"
LOG="$HERE/driver15.log"
RES="$HERE/results"
P15W=64
MAXW=96
L5_CAP_H=3000
B4_CAP_H=900
mkdir -p "$RES"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; exit 5; }
p14_driver_runs() { pgrep -u "$(id -u)" -a bash | grep -Eq '^[0-9]+ (/usr/bin/|/bin/)?bash ([^ ]*/)?p14_driver\.sh( |$)'; }   # bash running p14_driver.sh
yield_due() { [ -f "$P13RUN/Q4/DONE" ] && p14_driver_runs; }
workers() {  # shard processes of this user: command line with 'r14x.py run ' or 'r14c.py run ', parent not itself such a process
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk '/(r14x|r14c)\.py run / { s[$1] = $2 } END { n = 0; for (p in s) if (!(s[p] in s)) n++; print n }'
}
wait_slots() {  # waits until no yield is due and at most MAXW - P15W shard processes of this user run
  local name=$1 waited=0 w
  while true; do
    w=$(workers)
    if ! yield_due && [ "$w" -le $(( MAXW - P15W )) ]; then return 0; fi
    [ $(( waited % 3600 )) -eq 0 ] && say "$name: waiting (workers $w, yield due: $(yield_due && echo yes || echo no))"
    sleep 300; waited=$(( waited + 300 ))
  done
}
alert_l5() {  # writes results/ALERT_L5_<stamp> when the list of HIT files under L5_ differs from the last alert's list
  local now last
  now=$(ls "$P14D"/L5_*/HIT_*.json 2> /dev/null) || return 0
  last=$(ls "$RES"/ALERT_L5_* 2> /dev/null | tail -1)
  if [ -z "$last" ] || [ "$now" != "$(cat "$last")" ]; then
    echo "$now" > "$RES/ALERT_L5_$(stamp)"; say "ALERT: HIT files under L5_ ($(echo "$now" | wc -l); results/ALERT_L5_*)"
  fi
}
watch_yield() {  # background: writes STOP into the running question when a yield is due or the bound is exceeded
  local name=$1 i=0 w over=0
  while true; do
    sleep 5; i=$(( i + 1 ))
    if [ ! -e "$name/STOP" ]; then
      w=$(workers)
      if [ "$w" -gt $MAXW ]; then over=$(( over + 1 )); else over=0; fi
      if yield_due; then echo "yield: Phase 13 Q4 is DONE and the Phase 14 driver runs" > "$name/STOP"
      elif [ $over -ge 3 ]; then echo "yield: $w shard processes of this user run at three checks in a row (bound $MAXW)" > "$name/STOP"; fi
    fi
    [ $(( i % 12 )) -eq 0 ] && alert_l5
  done
}
unfinished() {  # exit 0 if the question has ERROR or INTERRUPTED final rows or unprocessed sets, 1 if not, 2 on an error
  python - "$P14D/$1" <<'EOF'
import sys
try:
    sys.path.insert(0, sys.argv[1] + "/../../phase13_patterns")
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
  local pass=1 resumed=0 rc urc wpid
  while true; do
    wait_slots "$name"
    say "start $name pass $pass: $*"
    watch_yield "$name" & wpid=$!
    trap 'kill "$wpid" 2> /dev/null' EXIT
    trap 'kill "$wpid" 2> /dev/null; exit 143' TERM INT HUP
    bash run_q14.sh "$name" "$@"; rc=$?
    kill "$wpid" 2> /dev/null; wait "$wpid" 2> /dev/null; trap - EXIT TERM INT HUP
    say "$name pass $pass rc=$rc"
    [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in pass $pass"
    pass=$(( pass + 1 ))
    if [ -f "$name/STOP" ]; then
      if grep -q "^CPU cap" "$name/STOP"; then say "$name: CPU cap reached"; break; fi
      if grep -q "^yield:" "$name/STOP"; then mv "$name/STOP" "$name/STOP.yield.$(stamp)"; say "$name: yielded"; continue; fi
      halt "$name: STOP not from the cap or a yield: $(head -c 300 "$name/STOP")"
    fi
    PYTHONPATH="$P14D/../phase13_patterns:$PYTHONPATH" unfinished "$name" 2>> "$LOG"; urc=$?
    [ $urc -le 1 ] || halt "$name: the check for unfinished work failed"
    if [ $urc -eq 0 ] && [ $resumed -eq 0 ]; then resumed=1; say "$name: resume pass"; continue; fi
    [ $urc -eq 0 ] && say "$name: work left after the resume pass"
    break
  done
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
below_cap() {  # exit 0 if the summed CPU of PREFIX is below CAP; halts on an error
  local used
  used=$(cpu_h_of "$P14D/$1")
  [ -n "$used" ] || halt "empty CPU sum for $1"
  python -c "import sys; sys.exit(0 if float(sys.argv[1]) < float(sys.argv[2]) else 1)" "$used" "$2" && return 0
  say "$1: summed CPU $used h reached the cap of $2 h; no further pattern"; return 1
}
say "driver start pid=$$ python=$(command -v python) P15W=$P15W MAXW=$MAXW; Phase 14 driver seen: $(p14_driver_runs && echo yes || echo no); shard processes: $(workers)"
[ "$(readlink -f "$P14D")" != "$(readlink -f "$P14RUN")" ] || halt "this tree is the Phase 14 run tree"
[ "$(readlink -f "$P14D/../phase13_patterns")" != "$(readlink -f "$P13RUN")" ] || halt "this tree is the Phase 13 run tree"
pgrep -u "$(id -u)" -f "r14c\.py control" > /dev/null && halt "a controls run is still running"
CODESHA=$(python r14c.py code_sha) || halt "code_sha failed"
python -c 'import json, sys; c = json.load(open("controls.json")); sys.exit(0 if c.get("all_ok") and c.get("code_sha256") == sys.argv[1] else 1)' "$CODESHA" || halt "controls.json missing, not all_ok or stale"
NAMES=$(python -c 'import json; print(" ".join(sorted(json.load(open("library/library.json")))))') || halt "cannot read the library"
LOW=$(python -c 'import json; print(" ".join(p["name"] for p in sorted(json.load(open("library/library_index.json"))["patterns"], key=lambda p: p["name"]) if p["support"] <= 141))') || halt "cannot read the library index"
[ "$(echo $NAMES | wc -w)" -eq 142 ] && [ "$(echo $LOW | wc -w)" -eq 27 ] || halt "library: $(echo $NAMES | wc -w) patterns, $(echo $LOW | wc -w) of support 139 to 141"
say "library: 142 patterns; support 139 to 141: 27; code $CODESHA"
bcheck() {  # per-pattern check of the B hit schemes: support below the budget or failing the re-check halts; a new pattern is alerted
  python "$HERE/summarize15.py" check "$1" 138 >> "$LOG" 2>&1; local crc=$?
  if [ $crc -eq 3 ]; then python "$HERE/summarize15.py" check "$1" 138 > "$RES/ALERT_B_$(stamp)" 2>&1; halt "$1: a HIT scheme of support below 138 or failing the re-check (results/ALERT_B_*)"; fi
  if [ $crc -eq 4 ]; then python "$HERE/summarize15.py" check "$1" 138 > "$RES/ALERT_B_NEW_$(stamp)" 2>&1; say "ALERT: $1 has a support-138 HIT scheme off R's pattern (results/ALERT_B_NEW_*)"; return 0; fi
  [ $crc -eq 0 ] || halt "$1: the B check failed"
}
for n in $NAMES; do q B3_$n $n 3 138 $P15W 1000 - 81 20; bcheck B3_$n; done
python "$HERE/summarize15.py" hits B3_ "$RES/hits_B3_$(stamp).json" >> "$LOG" 2>&1 || halt "B3 hit report failed or found a contradiction"
python summarize14.py lib B3_ "$RES/summary_B3_$(stamp).json" >> "$LOG" 2>&1 || halt "B3 report failed"
for n in $LOW; do
  [ -f "L5_$n/DONE" ] && continue
  below_cap L5_ $L5_CAP_H || break
  q L5_$n $n 5 137 $P15W 1000 - 85 150
  python "$HERE/summarize15.py" alert L5_ >> "$LOG" 2>&1; arc=$?
  [ $arc -eq 0 ] || [ $arc -eq 3 ] || halt "L5 alert check failed"
  alert_l5
done
python summarize14.py lib L5_ "$RES/summary_L5_$(stamp).json" >> "$LOG" 2>&1 || halt "L5 report failed"
for n in $NAMES; do
  [ -f "B4_$n/DONE" ] && continue
  below_cap B4_ $B4_CAP_H || break
  q B4_$n $n 4 138 $P15W 1000 - 83 40; bcheck B4_$n
done
python "$HERE/summarize15.py" hits B4_ "$RES/hits_B4_$(stamp).json" >> "$LOG" 2>&1 || halt "B4 hit report failed or found a contradiction"
python summarize14.py lib B4_ "$RES/summary_B4_$(stamp).json" >> "$LOG" 2>&1 || halt "B4 report failed"
say "driver end"
