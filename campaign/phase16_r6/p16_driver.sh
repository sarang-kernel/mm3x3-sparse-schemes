#!/bin/bash
# p16_driver.sh -- runs the Phase 16 questions in the registered order (PREREG_phase16.md, Section 4): G0 (agreement with
# Phase 13 Q3), TC (threshold control: R at budget 138), PC (one positive control per known transition, budget 138), T (every
# orbit representative of R's freed sextuples whose orbit extends a known transition), XT (closure of T: its undecided sets
# with pattern cap 5,000 and a CPU cap of 150 h), the strata of removed support 27 to 37 in ascending order, each only if
# its projection fits the remaining cap, and X (closure of XT and the strata, pattern cap 5,000).  All on R with k = 6 and budget 137 except TC and PC (budget 138).  Questions run with run_q14.sh of
# ../phase14_cores of this tree (the pinned Phase 14 instrument) with the set files of sets16/.
# Start: the driver waits (hourly log line) while Phase 15's driver runs, and starts only if driver15.log ends with
# 'driver end'.  At its first start (no file started16) it halts if any E16_ folder exists, waits until Phase 13 Q3 has a
# DONE file, takes the Q3 snapshot
# (snapshot16.py) and writes the set files (make_sets16.py, which checks R and its automorphisms exactly), and records their
# digests in started16; at a later start it checks those digests.  One driver at a time (lock driver16.lock).  Worker bound, yield to Phase 14 and the watcher as in Phase 15:
# a pass starts only when at most MAXW - P16W shard processes of this user run (command line with 'r14x.py run ' or
# 'r14c.py run ', parent not itself such a process) and no yield is due; while a pass runs, a watcher (every 5 s) writes
# STOP ("yield: ...") into the question, unless a STOP is there already, when a yield is due (Phase 13's Q4 has a DONE file
# and Phase 14's driver runs) or when more than MAXW shard processes run at three checks in a row.  After a yield the STOP
# file is renamed and the question resumes once the bound allows; one resume pass follows a pass that left ERROR or
# INTERRUPTED rows or unprocessed sets without a STOP.  The watcher (every minute) and the driver (after each question)
# write a new results/ALERT_E16_HITS_<stamp> each time the list of HIT files of the budget-137 folders (G0, T, XT, strata,
# X) changes (a scheme of support at most 137); a hit in T, XT, the strata or X lets the driver go on, a hit in G0, TC or PC halts it
# after the alert.  To stop the driver during a pass, write a STOP file into the running question.
# The driver halts (exit 5, reason in driver16.log) on: Phase 15 not ended with 'driver end'; E16_ folders before the first
# start; a missing or stale controls.json; a running controls process; a pinned file, a set file or the Q3 snapshot whose
# SHA-256 differs from pinned16.sha256, started16 or the manifest; a failed snapshot or set build; the run tree of Phase 13 or
# 14; a STOP that is neither the CPU cap nor a yield; a nonzero exit of run_q14.sh; a failed check for unfinished work; a
# failed summary; a second-solver disagreement; a failed or non-numeric CPU sum or set count; G0 disagreeing with Q3, unclean
# or with fewer than 95 per cent of its rows compared; a failed threshold or positive control; T's projection above its cap of
# 1,500 CPU-h or the phase cap, T ending at the CPU cap, T with missing sets or a mismatched header, T or XT unclean for a
# reason other than HIT files (XT may end at its own cap of 150 CPU-h; its unrun sets then go to X); r14x.py differing
# between the Phase 13 run tree and this tree; Q3's header code SHA-256 differing from r14x.code_sha() of the Phase 13 run
# tree; manifest figures other than the registered ones; an error of summarize16.py.  The checks of the pin, the controls
# and r14x.py are repeated after the wait for Q3's DONE; after 48 h of waiting an alert file is written.  A question with a
# DONE file is skipped.
# Each question's CPU cap (run_q14.sh's monitor, every 10 minutes, on the question's own cumulative CPU) is CAP_H minus the
# CPU of the other E16_ folders, so a question may overrun the cap by the sets in progress at the last check.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
cd "$P14D"
exec 8> "$HERE/driver16.lock"
flock -n 8 || { echo "another p16_driver.sh runs"; exit 4; }
set +u; source /ephemeral/sarang/env.sh; set -u
unset P16_CONTROLS                                               # the test-only override of summarize16.py
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
P14RUN=/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores
S13="$P14D/../phase13_patterns/summarize13.py"
LOG="$HERE/driver16.log"
RES="$HERE/results"
SETS="$HERE/sets16"
SNAP="$HERE/q3snap.json.gz"
MAN="$SETS/manifest16.json"
P16W=64
MAXW=96
CAP_H=3600
mkdir -p "$RES"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; exit 5; }
p14_driver_runs() { pgrep -u "$(id -u)" -a bash | grep -Eq '^[0-9]+ (/usr/bin/|/bin/)?bash ([^ ]*/)?p14_driver\.sh( |$)'; }   # bash running p14_driver.sh
yield_due() { [ -f "$P13RUN/Q4/DONE" ] && p14_driver_runs; }
workers() {  # shard processes of this user: command line with 'r14x.py run ' or 'r14c.py run ', parent not itself such a process
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk '/(r14x|r14c)\.py run / { s[$1] = $2 } END { n = 0; for (p in s) if (!(s[p] in s)) n++; print n }'
}
wait_slots() {  # waits until no yield is due and at most MAXW - P16W shard processes of this user run
  local name=$1 waited=0 w
  while true; do
    w=$(workers)
    if ! yield_due && [ "$w" -le $(( MAXW - P16W )) ]; then return 0; fi
    [ $(( waited % 3600 )) -eq 0 ] && say "$name: waiting (workers $w, yield due: $(yield_due && echo yes || echo no))"
    sleep 300; waited=$(( waited + 300 ))
  done
}
alert_e16() {  # writes results/ALERT_E16_HITS_<stamp> when the list of HIT files of the budget-137 folders differs from the last one
  local now last
  now=$(ls "$P14D"/E16_G0/HIT_*.json "$P14D"/E16_T/HIT_*.json "$P14D"/E16_XT/HIT_*.json "$P14D"/E16_S*/HIT_*.json "$P14D"/E16_X/HIT_*.json 2> /dev/null)
  [ -n "$now" ] || return 0                                   # ls fails when one of the patterns has no match
  last=$(ls "$RES"/ALERT_E16_HITS_* 2> /dev/null | tail -1)
  if [ -z "$last" ] || [ "$now" != "$(cat "$last")" ]; then
    echo "$now" > "$RES/ALERT_E16_HITS_$(stamp)"; say "ALERT: HIT files in budget-137 folders ($(echo "$now" | wc -l); results/ALERT_E16_HITS_*)"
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
    [ $(( i % 12 )) -eq 0 ] && alert_e16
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
say "driver start pid=$$ python=$(command -v python) P16W=$P16W MAXW=$MAXW CAP_H=$CAP_H"
waited=0
while pgrep -u "$(id -u)" -a bash | grep -Eq '^[0-9]+ (/usr/bin/|/bin/)?bash ([^ ]*/)?p15_driver\.sh( |$)'; do
  [ $(( waited % 3600 )) -eq 0 ] && say "waiting for Phase 15's driver ($(( waited / 3600 )) h)"
  sleep 300; waited=$(( waited + 300 ))
done
tail -1 "$HERE/../phase15_lib/driver15.log" | grep -q 'driver end$' || halt "Phase 15's driver did not end with 'driver end': $(tail -1 "$HERE/../phase15_lib/driver15.log" | head -c 300)"
say "Phase 15 ended; Phase 14 driver seen: $(p14_driver_runs && echo yes || echo no); shard processes: $(workers)"
[ "$(readlink -f "$P14D")" != "$(readlink -f "$P14RUN")" ] || halt "this tree is the Phase 14 run tree"
[ "$(readlink -f "$P14D/../phase13_patterns")" != "$(readlink -f "$P13RUN")" ] || halt "this tree is the Phase 13 run tree"
checks() {  # at start and again after the wait for Q3's DONE
  pgrep -u "$(id -u)" -f "r14c\.py control" > /dev/null && halt "a controls run is still running"
  CODESHA=$(python r14c.py code_sha) || halt "code_sha failed"
  python -c 'import json, sys; c = json.load(open("controls.json")); sys.exit(0 if c.get("all_ok") and c.get("code_sha256") == sys.argv[1] else 1)' "$CODESHA" || halt "controls.json missing, not all_ok or stale"
  ( cd "$HERE" && sha256sum -c --quiet pinned16.sha256 ) >> "$LOG" 2>&1 || halt "a pinned file differs from pinned16.sha256"
  [ "$(sha256sum < "$P13RUN/r14x.py")" = "$(sha256sum < "$P14D/../phase13_patterns/r14x.py")" ] || halt "r14x.py of the Phase 13 run tree differs from this tree's"
}
checks
if [ ! -f "$HERE/started16" ]; then
  ls -d "$P14D"/E16_* > /dev/null 2>&1 && halt "E16_ folders exist before the first start"
  waited=0
  while [ ! -f "$P13RUN/Q3/DONE" ]; do
    [ $(( waited % 3600 )) -eq 0 ] && say "waiting for Phase 13 Q3 to end (DONE) before the snapshot ($(( waited / 3600 )) h)"
    [ $waited -eq 172800 ] && { echo "Q3 has no DONE file after 48 h of waiting" > "$RES/ALERT_E16_Q3_WAIT_$(stamp)"; say "ALERT: still waiting for Q3's DONE after 48 h (results/ALERT_E16_Q3_WAIT_*)"; }
    sleep 300; waited=$(( waited + 300 ))
  done
  checks
  python "$HERE/snapshot16.py" "$P13RUN/Q3" "$SNAP" >> "$LOG" 2>&1 || halt "the Q3 snapshot failed or Q3 is not clean"
  python "$HERE/make_sets16.py" "$P14D/../phase10_search/rebuild/R.txt" "$P14D/library" "$SNAP" "$SETS" >> "$LOG" 2>&1 || halt "the set build failed"
  ( cd "$HERE" && sha256sum q3snap.json.gz sets16/*.json > started16.part && mv started16.part started16 ) || halt "cannot write started16"
  say "first start: Q3 snapshot and set files written (started16)"
else
  ( cd "$HERE" && sha256sum -c --quiet started16 ) >> "$LOG" 2>&1 || halt "the Q3 snapshot or a set file differs from started16"
fi
python - "$MAN" "$SETS" "$SNAP" <<'EOF' || halt "set files or the Q3 snapshot differ from the manifest"
import hashlib, json, os, sys
m = json.load(open(sys.argv[1]))
assert m["automorphisms_verified_on_R"] and m["R_exact"] and m["q3_done"]
assert m["representatives"] == 50601 and m["files"]["E16_T_all"]["sets"] == 11806
assert m["replaced_sets"] == [[1, 2], [1, 2, 4], [1, 2, 4, 6, 17], [1, 2, 6, 15], [1, 2, 11, 13], [1, 9, 11], [6, 15]]
assert sorted(m["positive_controls"]) == ["L000", "L003", "L012", "L014", "L015", "L034", "L035"]
assert sorted(n for n in m["files"] if n.startswith("E16_PC_")) == ["E16_PC_" + p for p in sorted(m["positive_controls"])]
assert hashlib.sha256(open(sys.argv[3], "rb").read()).hexdigest() == m["q3_snapshot_sha256"]
for name, f in m["files"].items():
    assert hashlib.sha256(open(os.path.join(sys.argv[2], name + ".json"), "rb").read()).hexdigest() == f["sha256"], name
EOF
Q3SHA=$(cd "$P13RUN" && python -c 'import r14x; print(r14x.code_sha())') || halt "code SHA-256 of the Phase 13 run tree failed"
python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))["q3_header"]["code_sha256"] == sys.argv[2] else 1)' "$MAN" "$Q3SHA" || halt "Q3's header code SHA-256 differs from the Phase 13 run tree's instrument"
say "code $CODESHA; set files and Q3 snapshot match the manifest"
num() { [[ "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]; }
nsets() { local n; n=$(python -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][sys.argv[2]]["sets"])' "$MAN" "$1") && num "$n" || return 1; echo "$n"; }
capfor() {  # CAP_H minus the CPU of the other E16_ folders (hours), or a smaller per-question cap; empty on an error
  local own all v
  all=$(python - "$P14D" <<'EOF'
import glob, json, os, sys
print(round(sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(sys.argv[1], "E16_*", "cpu_*.json"))) / 3600, 3))
EOF
) || return 1
  own=$(python - "$P14D/$1" <<'EOF'
import glob, json, os, sys
print(round(sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(sys.argv[1], "cpu_*.json"))) / 3600, 3))
EOF
) || return 1
  num "$all" && num "$own" || return 1
  v=$(python -c 'import sys; c = float(sys.argv[1]) - (float(sys.argv[2]) - float(sys.argv[3])); m = sys.argv[4]; print(round(min(c, float(m)) if m != "-" else c, 3))' "$CAP_H" "$all" "$own" "${2:--}") || return 1
  echo "$v"
}
runq() {  # runq NAME SCHEME BUDGET PATTERNCAP SEED [PERCAP]: one question on its set file, with the cap rule above
  local name=$1 scheme=$2 budget=$3 pcap=$4 seed=$5 c
  [ -f "$P14D/$name/DONE" ] && return 0
  c=$(capfor "$name" "${6:--}") || halt "$name: CPU sum failed"
  num "$c" || halt "$name: CPU cap not numeric: '$c'"
  python -c 'import sys; sys.exit(0 if float(sys.argv[1]) > 0.5 else 1)' "$c" || { say "$name: less than 0.5 h of the cap left; not started"; return 1; }
  q "$name" "$scheme" 6 "$budget" $P16W "$pcap" - "$seed" "$c" "$SETS/$name.json"
}
s16() { python "$HERE/summarize16.py" "$@"; }
report() {  # strata report after a question; SOLVED rows, HIT files or conflicting rows in budget-137 folders are alerted, an error halts
  local f rc
  f="$RES/strata16_$(stamp).json"
  s16 strata "$P14D" "$SNAP" "$MAN" "$f" >> "$LOG" 2>&1; rc=$?
  alert_e16
  if [ $rc -eq 2 ]; then cp "$f" "$RES/ALERT_E16_SOLVED_$(stamp).json"; say "ALERT: SOLVED rows, HIT files or conflicting rows in E16_T, E16_XT, E16_S* or E16_X (results/ALERT_E16_SOLVED_*)"; return 0; fi
  [ $rc -eq 0 ] || halt "strata report failed (exit $rc)"
}
capped() { [ -n "$(ls "$P14D/$1"/STOP* 2> /dev/null | xargs -r grep -l '^CPU cap' 2> /dev/null)" ]; }
# controls
runq E16_G0 R 137 1000 161 200 || halt "E16_G0 not started"
s16 agree "$P14D" "$SNAP" "$MAN" > "$RES/agree16_$(stamp).json" 2>> "$LOG"; arc=$?
alert_e16
[ $arc -eq 4 ] && halt "G0: a scheme of support at most 137 (a hit; results/agree16_*, ALERT_E16_HITS_*)"
[ $arc -eq 0 ] || halt "G0: disagreement with Q3, unclean folder or too few rows compared (exit $arc; results/agree16_*)"
say "G0 agrees with Q3"
ctl() {  # a control question at budget 138; exit 4 (a hit) and failures halt; a new support-138 pattern is alerted
  local name=$1 scheme=$2 seed=$3 f crc
  runq "$name" "$scheme" 138 1000 "$seed" 50 || halt "$name not started"
  f="$RES/${name}_$(stamp).json"
  s16 control "$P14D" "$name" "$MAN" > "$f" 2>> "$LOG"; crc=$?
  case $crc in 0|3|4) grep -q '"new_pattern_hits": \[\]' "$f" || { cp "$f" "$RES/ALERT_E16_PC_NEW_$(stamp).json"; say "ALERT: a support-138 scheme off R's pattern in $name"; } ;; esac
  [ $crc -eq 4 ] && { cp "$f" "$RES/ALERT_E16_HIT_${name}_$(stamp).json"; halt "$name: a scheme of support at most 137 (a hit; results/ALERT_E16_HIT_*)"; }
  [ $crc -eq 0 ] || halt "$name: control failed (exit $crc; $f)"
  say "$name passed"
}
ctl E16_TC R 164
seed=165
for p in L000 L003 L012 L014 L015 L034 L035; do                # the manifest's positive controls (asserted above)
  ctl "E16_PC_$p" "$p" $seed; seed=$(( seed + 1 ))
done
# T
T_CAP=1500
if [ ! -f "$P14D/E16_T/DONE" ]; then
  s16 project "$P14D" "$MAN" "$CAP_H" T $T_CAP >> "$LOG" 2>&1; prc=$?
  [ $prc -le 1 ] || halt "projection of E16_T failed (exit $prc)"
  [ $prc -eq 0 ] || halt "E16_T's projection does not fit its cap of $T_CAP h or the phase cap (projection in the log)"
fi
runq E16_T R 137 1000 163 $T_CAP || halt "E16_T not started"
report
capped E16_T && halt "E16_T ended at the CPU cap"
s16 cleanq "$P14D" E16_T "$MAN" >> "$LOG" 2>&1; trc=$?
[ $trc -eq 4 ] && halt "E16_T's header does not match the registration"
[ $trc -eq 3 ] && halt "E16_T has missing sets"
[ $trc -eq 6 ] && say "E16_T is clean except for HIT files (alerted); going on"
[ $trc -eq 0 ] || [ $trc -eq 6 ] || halt "E16_T is not clean (exit $trc: inconsistent headers, a missing shard, a conflicting duplicate or a refuted row with cores without the second solver's UNSAT)"
# XT: one closure pass over T's undecided sets with a pattern cap of 5,000 and a CPU cap of 150 h
XT_CAP=150
[ -f "$P14D/E16_XT/DONE" ] || s16 leftover "$P14D" "$MAN" "$SETS/E16_XT.json" E16_T >> "$LOG" 2>&1 || halt "leftover of E16_T failed"
nxt=$(python -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$SETS/E16_XT.json") && num "$nxt" || halt "E16_XT set count failed"
if [ "$nxt" -gt 0 ]; then
  if runq E16_XT R 137 5000 209 $XT_CAP; then
    report
    s16 cleanq "$P14D" E16_XT "$MAN" >> "$LOG" 2>&1; xrc=$?
    if [ $xrc -eq 3 ] && capped E16_XT; then say "E16_XT ended at its cap of $XT_CAP h; its unrun sets go to X"
    elif [ $xrc -eq 6 ]; then say "E16_XT is clean except for HIT files (alerted); going on"
    elif [ $xrc -ne 0 ]; then halt "E16_XT is not clean (exit $xrc)"; fi
  else say "E16_XT not started (cap)"; fi
else say "E16_XT: no undecided set of T"; fi
# strata, ascending, each only if its projection fits
for s in 27 28 29 30 31 32 33 34 35 36 37; do
  n=$(nsets E16_S$s) || halt "set count of E16_S$s failed"
  [ "$n" -gt 0 ] || { say "E16_S$s: no set to run"; continue; }
  [ -f "$P14D/E16_S$s/DONE" ] || { s16 project "$P14D" "$MAN" "$CAP_H" $s >> "$LOG" 2>&1; prc=$?
    [ $prc -le 1 ] || halt "projection of E16_S$s failed (exit $prc)"
    [ $prc -eq 0 ] || { say "E16_S$s does not fit the remaining cap (projection in the log); no further stratum"; break; }; }
  runq E16_S$s R 137 1000 $(( 170 + s )) || { say "cap reached before E16_S$s"; break; }
  report
done
# X: one closure pass with a pattern cap of 5,000 over the undecided sets of the strata and XT's unrun sets
if [ ! -f "$P14D/E16_X/DONE" ]; then
  ran=$(cd "$P14D" && ls -d E16_S[0-9]* 2> /dev/null | tr '\n' ' '); [ -d "$P14D/E16_XT" ] && ran="$ran E16_XT:unrun"
  s16 leftover "$P14D" "$MAN" "$SETS/E16_X.json" $ran >> "$LOG" 2>&1 || halt "leftover failed"
fi
nx=$(python -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$SETS/E16_X.json") && num "$nx" || halt "E16_X set count failed"
if [ "$nx" -gt 0 ]; then
  runq E16_X R 137 5000 208 && report || say "E16_X not started (cap)"
else
  say "E16_X: no undecided set in the strata"
fi
report
say "driver end"
