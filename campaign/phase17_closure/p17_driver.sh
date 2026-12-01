#!/bin/bash
# p17_driver.sh -- runs Phase 17 (PREREG_phase17.md, Section 4): the closure of Phase 16's time-outs with raised limits.
# Start: the driver waits (hourly log line) while Phase 16's driver (p16_driver.sh) or Phase 14's driver (p14_driver.sh)
# runs, and starts only if driver16.log ends with 'driver end'.
# At every start it checks: no controls process runs; ../phase17_cores equals the pinned Phase 14 instrument except the
# four registered lines of r14c.py and holds nothing else (check_cores17.sh); pinned16.sha256, Phase 16's started16 and
# pinned17.sha256 verify; the copy's controls.json is all_ok with its code SHA-256; r14x.py of the Phase 13 run tree equals
# this tree's; this tree is not the Phase 13 or 14 run tree; a cap amendment (cap17_amendment), if present, is exactly one
# line '<cap> ledger=<entry>' with CAP_H <= cap <= CAP_MAX (its content and SHA-256 are logged).  At the first start (no
# started17) it halts if any E17_ question folder exists, writes the set files (make_sets17.py), runs the regression check
# (summarize17.py regress: its strata reading of the final Phase 16 folders must equal summarize16's) and records the
# set-file digests in started17; at a later start it checks them.  At every start the manifest is checked against the set
# files, Phase 16's manifest, the Q3 snapshot and the SHA-256 of every Phase 16 shard file.  One driver at a time
# (lock driver17.lock).
# Order: E17_V2 (the 10 near-limit decided sets; gate summarize17.py v2: a disagreement, a hit, an unclean folder, a
# missing set or fewer than 8 decided halts); then E17_V1 (G0's 11 sets) in the background, with its own CPU cap V1_CAP,
# while the C17 blocks E17_T, E17_S27 ... E17_S37 run in this order with W = min(P17W, sets), less V1's W while V1 runs.
# V1's pid and start time are kept in v1.pid; a start that finds that run alive adopts it (no second V1 run) and waits for
# it at the end.  A halt or exit 6 leaves V1 running under its own cap (stale current17 and v1.pid files are harmless:
# stop_block needs a block without DONE and STOP, v1_alive checks the start time).  The background run evaluates V1 when it
# ends (summarize17.py v1, exit in E17_V1/V1RC).  A validation failure of V1 (a disagreement with Q3, a recorded
# second-solver disagreement, a hit, an unclean folder; also among V1's rows so far, summarize17.py v1 --partial, before
# each block and about hourly during a pass) writes E17_V1/FAILED and a STOP beginning 'V1' into the running C17 block
# (current17); the driver then writes a report (it uses no Phase 17 row) and halts.  An operational error of the
# background run (a nonzero exit of run_q14.sh, a failed summary or check, an evaluation exit other than 0, 2, 3, 4) writes
# E17_V1/RUN_ERROR only: the blocks go on, and V1 is resumed in the foreground after the blocks (where such an error is an
# ordinary halt) or in the background at the next start (RUN_ERROR is then kept as RUN_ERROR.<stamp>).  A second-solver
# disagreement in a C17 block halts after a report that uses no Phase 17 row.  A block already started keeps the W of its
# shard headers.  A block is skipped (its sets listed) if it has no set, or if it is not committed and its stratum (or T)
# cannot complete after it (manifest17 'completable'); a committed block runs in that case.
# Gate before each block (summarize17.py project, cap = phase cap - V1_CAP): if it does not fit, a committed block (E17_T,
# E17_S30 ... E17_S36) halts the driver with exit 6 and an alert (a cap amendment, registered in the ledger with the
# owner's approval, is written to cap17_amendment and the driver restarted); E17_S27 ... E17_S29 and E17_S37 are skipped.
# A block cut by the CPU cap is final in this phase.
# After E17_T the pilot sets' rows are compared with the pilot rows (a status disagreement halts) before its report.
# After each block the report (summarize17.py strata) is written; SOLVED rows, HIT files or conflicting rows are alerted
# (results/ALERT_E17_*) and the driver goes on; a hit in E17_V2 or E17_V1 halts it after the alert.  After the blocks the
# driver waits for E17_V1 (resuming it in the foreground if no background run finished it) and reads its evaluation (a
# disagreement, a hit or an unclean folder halts after a report; a shortfall of decided sets is reported in the
# statements), then writes the final report.
# Workers: a pass starts only when at most MAXW - (the question's W) shard processes of this user run.  There is no
# automatic yield during a pass (a STOP would discard every set in progress); no other shard run of ours is started while
# Phase 17 runs.  One resume pass follows a pass that left ERROR or INTERRUPTED rows or unprocessed sets without a STOP;
# the CPU of INTERRUPTED and ERROR rows is logged.  Each question's CPU cap (run_q14.sh's monitor, every 10 minutes, on the
# question's own cumulative CPU) is V1_CAP for E17_V1 and the phase cap - V1_CAP minus the CPU of the other E17_ folders
# except E17_V1 for the others.
# A pass (run_q14.sh) does not hold the driver lock; a TERM reaches the driver when the running pass returns (bash runs
# the trap then), and a restarted driver waits for a running pass of a question by its lock.
# The driver halts (exit 5, reason in driver17.log) on any failed check above, a STOP that is not the CPU cap, a nonzero
# exit of run_q14.sh, a failed summary, a second-solver disagreement, a failed or non-numeric CPU sum or set count, a
# failed gate, a C17 folder that is unclean for a reason other than HIT files, an error of summarize17.py.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
P16DIR=$(cd "$HERE/../phase16_r6" && pwd -P)
P17D=$(cd "$HERE/../phase17_cores" && pwd -P) || { echo "no ../phase17_cores"; exit 5; }
cd "$P17D"
exec 8> "$HERE/driver17.lock"
flock -n 8 || { echo "another p17_driver.sh runs"; exit 4; }
set +u; source /ephemeral/sarang/env.sh; set -u
unset P16_CONTROLS P17_CONTROLS                                  # the test-only overrides of the report scripts
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
P14RUN=/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores
S13="$P17D/../phase13_patterns/summarize13.py"
LOG="$HERE/driver17.log"
RES="$HERE/results"
SETS="$HERE/sets17"
MAN="$SETS/manifest17.json"
PILOT="$HERE/pilot/E17_P_rows.jsonl"
P17W=64
MAXW=96
CAP_H=2500
CAP_MAX=4000
V1_CAP=400
COMMITTED=" E17_T E17_S30 E17_S31 E17_S32 E17_S33 E17_S34 E17_S35 E17_S36 "
POLL=300
WSLEEP=$(( POLL < 60 ? POLL : 60 ))
V1F="$P17D/E17_V1"
IN_V1=""
nv1=0
mkdir -p "$RES"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; rm -f "$HERE/current17"; exit 5; }
num() { [[ "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]; }
runs() { pgrep -u "$(id -u)" -a bash | grep -Eq "^[0-9]+ (/usr/bin/|/bin/)?bash ([^ ]*/)?$1( |\$)"; }
workers() {  # shard processes of this user: command line with 'r14x.py run ' or 'r14c.py run ', parent not itself such a process
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk '/(r14x|r14c)\.py run / { s[$1] = $2 } END { n = 0; for (p in s) if (!(s[p] in s)) n++; print n }'
}
wait_slots() {  # wait_slots NAME W: waits until at most MAXW - W shard processes of this user run
  local name=$1 w0=$2 waited=0 w
  while true; do
    w=$(workers)
    [ "$w" -le $(( MAXW - w0 )) ] && return 0
    [ $(( waited % 3600 )) -eq 0 ] && say "$name: waiting (workers $w)"
    sleep "$POLL"; waited=$(( waited + POLL ))
  done
}
alert_e17() {  # writes results/ALERT_E17_HITS_<stamp> when the list of HIT files of the E17_ folders differs from the last one
  local now last
  now=$(ls "$P17D"/E17_*/HIT_*.json 2> /dev/null)
  [ -n "$now" ] || return 0
  last=$(ls "$RES"/ALERT_E17_HITS_* 2> /dev/null | tail -1)
  if [ -z "$last" ] || [ "$now" != "$(cat "$last")" ]; then
    echo "$now" > "$RES/ALERT_E17_HITS_$(stamp)"; say "ALERT: HIT files in E17_ folders ($(echo "$now" | wc -l); results/ALERT_E17_HITS_*)"
  fi
}
watch_alerts() {  # background, during a pass of the foreground driver: HIT alerts every minute; about hourly the V1
                  # check (a failure writes a STOP beginning 'V1' into the running C17 block); no other STOP
  local i=0 why
  while true; do
    sleep "$WSLEEP"; alert_e17; i=$(( i + 1 ))
    if [ $(( i * WSLEEP )) -ge $(( POLL * 12 )) ]; then
      i=0; why=$(v1_poll) || { say "V1 check during a pass: $why"; stop_block "$why"; }
    fi
  done
}
v1_alive() {  # the background V1 run recorded in v1.pid (pid and start time) is alive
  local p t
  read -r p t < "$HERE/v1.pid" 2> /dev/null || return 1
  [[ "$p" =~ ^[0-9]+$ ]] && kill -0 "$p" 2> /dev/null && [ "$(awk '{print $22}' "/proc/$p/stat" 2> /dev/null)" = "$t" ]
}
v1_mark_failed() {  # appends to E17_V1/FAILED; if E17_V1 has neither DONE nor STOP, a STOP ends its run
  local why="${*##*V1 failed: }"                                  # the reason without the prefixes added on the way
  mkdir -p "$V1F"; grep -qsF -- "$why" "$V1F/FAILED" || echo "$(date -u +%FT%TZ) $*" >> "$V1F/FAILED"   # each reason once
  [ -f "$V1F/DONE" ] || [ -f "$V1F/STOP" ] || echo "V1 failed: $*" > "$V1F/STOP"
}
stop_block() {  # writes the reason (beginning 'V1') as STOP into the C17 block named in current17 (made if its pass has
                # not yet made it), if it has neither DONE nor STOP
  local b
  b=$(cat "$HERE/current17" 2> /dev/null) || return 0
  { [ -n "$b" ] && [ ! -f "$P17D/$b/DONE" ] && [ ! -f "$P17D/$b/STOP" ]; } || return 0
  mkdir -p "$P17D/$b"; echo "$*" > "$P17D/$b/STOP"; say "STOP written to $b: $*"   # a pass not yet started stops at once
}
v1_poll() {  # exit 0 if V1 is fine so far; else 1, the reason (beginning 'V1') on stdout, E17_V1/FAILED written
  local vrc vf f prc
  [ "$nv1" -gt 0 ] && { [ -f "$HERE/v1.pid" ] || [ -d "$V1F" ]; } || return 0
  if [ -f "$V1F/FAILED" ]; then echo "V1 failed: $(tail -1 "$V1F/FAILED" | head -c 300)"; return 1; fi
  if [ -f "$V1F/V1RC" ]; then
    read -r vrc vf < "$V1F/V1RC"
    [ "$vrc" = 0 ] && return 0
    v1_mark_failed "evaluation exit $vrc ($vf)"; echo "V1 failed: evaluation exit $vrc ($vf)"; return 1
  fi
  f="$RES/v1p_17_$(stamp)_$$.json"
  s17 v1 "$P17D" "$P16DIR" "$MAN" --partial > "$f" 2>> "$LOG"; prc=$?
  case $prc in
    0) rm -f "$f"; return 0 ;;
    3) v1_mark_failed "a disagreement among the rows so far ($f)"; echo "V1 failed: a disagreement among the rows so far ($f)"; return 1 ;;
    4) cp "$f" "$RES/ALERT_E17_HIT_V1_$(stamp).json"; v1_mark_failed "a scheme of support at most 137 among the rows so far (a hit; $f)"
       echo "V1 failed: a scheme of support at most 137 among the rows so far (a hit; $f)"; return 1 ;;
    *) say "V1 check of the rows so far: exit $prc (not used; the evaluation at V1's end decides)"; rm -f "$f"; return 0 ;;
  esac
}
halt_report() {  # a report (after a V1 failure or a second-solver disagreement it uses no Phase 17 row), then the halt
  local f="$RES/strata17_$(stamp).json"
  s17 strata "$P14D" "$P17D" "$P16DIR" "$MAN" "$f" >> "$LOG" 2>&1; say "report before the halt (exit $?): $f"
  halt "$*"
}
halt_v1() {  # a validation failure of V1: E17_V1/FAILED, a report (it then uses no Phase 17 row), the halt
  v1_mark_failed "$*"
  halt_report "$*"
}
v1_bg() {  # the background V1 run.  A validation failure (a second-solver disagreement, a STOP beginning 'V1', an
           # evaluation exit 2, 3 or 4) writes E17_V1/FAILED and a STOP into the running C17 block; an operational error
           # (any other halt, an evaluation exit other than 0, 2, 3, 4) writes E17_V1/RUN_ERROR only, and V1 is resumed
           # after the blocks or at the next start.  At its end it evaluates V1 (exit and file in E17_V1/V1RC).
  local f rc
  IN_V1=1
  halt() { say "V1 run error (operational; V1 resumes after the blocks or at the next start): $*"; mkdir -p "$V1F"
           echo "$(date -u +%FT%TZ) $*" >> "$V1F/RUN_ERROR"; exit 5; }
  halt_v1() { say "V1 HALT: $*"; v1_mark_failed "$*"; stop_block "V1 failed: $*"; exit 5; }
  halt_report() { halt "$@"; }
  runq E17_V1 "$nv1" 5000 173 || halt "E17_V1 not started"
  alert_e17
  f="$RES/v1_17_$(stamp).json"
  s17 v1 "$P17D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; rc=$?
  case $rc in 0|2|3|4) ;; *) halt "V1 evaluation failed (exit $rc; $f)" ;; esac
  echo "$rc $f" > "$V1F/V1RC.part" && mv "$V1F/V1RC.part" "$V1F/V1RC"
  say "E17_V1 evaluated in the background: exit $rc ($f)"
  if [ $rc -ne 0 ]; then
    [ $rc -eq 4 ] && cp "$f" "$RES/ALERT_E17_HIT_V1_$(stamp).json"
    v1_mark_failed "evaluation exit $rc ($f)"; stop_block "V1 failed: evaluation exit $rc ($f)"
  fi
  exit 0
}
unfinished() {  # exit 0 if the question has ERROR or INTERRUPTED final rows or unprocessed sets, 1 if not, 2 on an error
  python - "$P17D/$1" <<'EOF'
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
s17() { python "$HERE/summarize17.py" "$@"; }
q() {  # q NAME W PATTERNCAP SEED CPUCAP SETFILE
  local name=$1 w=$2
  local pass=1 resumed=0 rc urc wpid=""
  while true; do
    if [ -e "$name/.lock" ]; then flock "$name/.lock" true; fi   # a pass of an earlier start ends first
    if [ -f "$name/DONE" ]; then return 0; fi
    wait_slots "$name" "$w"
    say "start $name pass $pass: R 6 137 $w $3 - $4 $5 $6"
    if [ -z "$IN_V1" ]; then                                      # the watcher runs only in the foreground driver
      watch_alerts 8>&- & wpid=$!                                 # the watcher (and its sleep) do not hold the driver lock
      trap 'kill "$wpid" 2> /dev/null' EXIT
      trap 'kill "$wpid" 2> /dev/null; rm -f "$HERE/current17"; exit 143' TERM INT HUP
    fi
    bash run_q14.sh "$name" R 6 137 "$w" "$3" - "$4" "$5" "$6" 8>&-; rc=$?   # the pass does not hold the driver lock
    if [ -n "$wpid" ]; then kill "$wpid" 2> /dev/null; wait "$wpid" 2> /dev/null; trap - EXIT TERM INT HUP; wpid=""; fi
    say "$name pass $pass rc=$rc; INTERRUPTED and ERROR rows so far: $(s17 interrupted "$P17D" "$name" 2>> "$LOG")"
    if [ -f "$name/STOP" ] && grep -q '^V1' "$name/STOP"; then halt_v1 "$name: stopped: $(head -c 300 "$name/STOP")"; fi
    [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in pass $pass"
    pass=$(( pass + 1 ))
    if [ -f "$name/STOP" ]; then
      if grep -q "^CPU cap" "$name/STOP"; then say "$name: CPU cap reached"; break; fi
      halt "$name: STOP not from the cap: $(head -c 300 "$name/STOP")"
    fi
    PYTHONPATH="$P17D/../phase13_patterns:$PYTHONPATH" unfinished "$name" 2>> "$LOG"; urc=$?
    [ $urc -le 1 ] || halt "$name: the check for unfinished work failed"
    if [ $urc -eq 0 ] && [ $resumed -eq 0 ]; then resumed=1; say "$name: resume pass"; continue; fi
    [ $urc -eq 0 ] && say "$name: work left after the resume pass"
    break
  done
  python "$S13" "$name" >> "$LOG" 2>&1 || halt "$name: summary failed"
  say "$name summary written"
  if grep -hs '"second solver disagrees' "$name"/shard_*.jsonl > /dev/null; then
    [ "$name" = E17_V1 ] && halt_v1 "$name: a second solver disagreed"
    halt_report "$name: a second solver disagreed (no Phase 17 row is used)"
  fi
  date -u +%FT%TZ > "$name/DONE"
}
cpu_sum() {  # summed CPU hours of the cpu files of the question folders given as arguments (globs expanded by python)
  python - "$@" <<'EOF'
import glob, json, sys
print(round(sum(json.load(open(f))["cpu_s"] for g in sys.argv[1:] for f in glob.glob(g + "/cpu_*.json")) / 3600, 3))
EOF
}
cap_now() {  # the phase cap: CAP_H, or the registered amendment in cap17_amendment: exactly one line '<cap> ledger=<entry>'
             # with CAP_H <= cap <= CAP_MAX (exit 1 if malformed; summarize17.py's cap_record reads it the same way)
  local c=$CAP_H
  if [ -f "$HERE/cap17_amendment" ]; then
    c=$(python - "$HERE/cap17_amendment" "$CAP_H" "$CAP_MAX" <<'EOF'
import re, sys
t = open(sys.argv[1], "rb").read().decode("utf-8", "replace")
m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?) (ledger=[A-Za-z0-9._-]+)\n?", t)
if not m or not float(sys.argv[2]) <= float(m.group(1)) <= float(sys.argv[3]):
    sys.exit(1)
print(m.group(1))
EOF
) || return 1
  fi
  echo "$c"
}
capfor() {  # capfor NAME: V1_CAP for E17_V1; else the phase cap - V1_CAP - the CPU of the other E17_ folders except E17_V1
  local all own c
  [ "$1" = E17_V1 ] && { echo "$V1_CAP"; return 0; }
  c=$(cap_now) || return 1
  all=$(python - "$P17D" <<'EOF'
import glob, json, os, sys
print(round(sum(json.load(open(f))["cpu_s"] for d in glob.glob(os.path.join(sys.argv[1], "E17_*")) if os.path.basename(d) != "E17_V1"
                for f in glob.glob(os.path.join(d, "cpu_*.json"))) / 3600, 3))
EOF
) && own=$(cpu_sum "$P17D/$1") || return 1
  num "$all" && num "$own" || return 1
  python -c 'import sys; print(round(float(sys.argv[1]) - float(sys.argv[2]) - (float(sys.argv[3]) - float(sys.argv[4])), 3))' "$c" "$V1_CAP" "$all" "$own"
}
w_header() {  # the W of a question already started: nshards of the parsable header lines of its shard files (empty if
              # there is none); exit 1 if the headers disagree
  python - "$P17D/$1" <<'EOF'
import glob, json, os, sys
ws = set()
for f in glob.glob(os.path.join(sys.argv[1], "shard_*.jsonl")):
    for l in open(f, errors="replace"):
        try:
            h = json.loads(l)
        except ValueError:
            continue
        if isinstance(h, dict) and h.get("header") is True and isinstance(h.get("nshards"), int) and h["nshards"] > 0:
            ws.add(h["nshards"])
assert len(ws) <= 1, sorted(ws)
if ws:
    print(ws.pop())
EOF
}
nsets() { local n; n=$(python -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$SETS/$1.json") && num "$n" || return 1; echo "$n"; }
runq() {  # runq NAME W PATTERNCAP SEED: one question on its set file, with the cap rule above
  local name=$1 w=$2 c
  [ -f "$P17D/$name/DONE" ] && return 0
  c=$(capfor "$name") || halt "$name: CPU sum or cap amendment failed"
  num "$c" || halt "$name: CPU cap not numeric: '$c'"
  python -c 'import sys; sys.exit(0 if float(sys.argv[1]) > 0.5 else 1)' "$c" || { say "$name: less than 0.5 h of the cap left; not started"; return 1; }
  q "$name" "$w" "$3" "$4" "$c" "$SETS/$name.json"
}
report() {
  local f rc
  f="$RES/strata17_$(stamp).json"
  s17 strata "$P14D" "$P17D" "$P16DIR" "$MAN" "$f" >> "$LOG" 2>&1; rc=$?
  alert_e17
  if [ $rc -eq 2 ]; then cp "$f" "$RES/ALERT_E17_SOLVED_$(stamp).json"; say "ALERT: SOLVED rows, HIT files or conflicting rows (results/ALERT_E17_SOLVED_*)"; return 0; fi
  [ $rc -eq 5 ] && halt "strata report: a Phase 16 shard file or the instrument's limits differ from the registration ($f)"
  [ $rc -eq 0 ] || halt "strata report failed (exit $rc)"
}
checks() {
  pgrep -u "$(id -u)" -f "r14c\.py control" > /dev/null && halt "a controls run is still running"
  bash "$HERE/check_cores17.sh" >> "$LOG" 2>&1 || halt "../phase17_cores differs from the pinned instrument other than in the four registered lines"
  ( cd "$P16DIR" && sha256sum -c --quiet pinned16.sha256 && sha256sum -c --quiet started16 ) >> "$LOG" 2>&1 || halt "a file differs from Phase 16's pinned16.sha256 or started16"
  ( cd "$HERE" && sha256sum -c --quiet pinned17.sha256 ) >> "$LOG" 2>&1 || halt "a file differs from pinned17.sha256"
  CODESHA=$(python r14c.py code_sha) || halt "code_sha failed"
  python -c 'import json, sys; c = json.load(open("controls.json")); sys.exit(0 if c.get("all_ok") and c.get("code_sha256") == sys.argv[1] else 1)' "$CODESHA" || halt "controls.json of phase17_cores missing, not all_ok or stale"
  [ "$(sha256sum < "$P13RUN/r14x.py")" = "$(sha256sum < "$P17D/../phase13_patterns/r14x.py")" ] || halt "r14x.py of the Phase 13 run tree differs from this tree's"
  [ "$(readlink -f "$P17D/../phase13_patterns")" != "$(readlink -f "$P13RUN")" ] || halt "this tree is the Phase 13 run tree"
  [ "$(readlink -f "$P14D")" != "$(readlink -f "$P14RUN")" ] || halt "this tree is the Phase 14 run tree"
}
say "driver start pid=$$ python=$(command -v python) P17W=$P17W MAXW=$MAXW CAP_H=$CAP_H CAP_MAX=$CAP_MAX V1_CAP=$V1_CAP"
waited=0
while runs p16_driver.sh || runs p14_driver.sh; do
  [ $(( waited % 3600 )) -eq 0 ] && say "waiting for Phase 16's and Phase 14's drivers to end ($(( waited / 3600 )) h; p16: $(runs p16_driver.sh && echo runs || echo ended), p14: $(runs p14_driver.sh && echo runs || echo ended))"
  sleep "$POLL"; waited=$(( waited + POLL ))
done
tail -1 "$P16DIR/driver16.log" | grep -q 'driver end$' || halt "Phase 16's driver did not end with 'driver end': $(tail -1 "$P16DIR/driver16.log" | head -c 300)"
say "Phase 16's and Phase 14's drivers have ended; shard processes: $(workers)"
checks
if [ -f "$HERE/cap17_amendment" ]; then
  c=$(cap_now) || halt "cap17_amendment is not one line '<cap> ledger=<entry>' with $CAP_H <= cap <= $CAP_MAX: '$(head -c 200 "$HERE/cap17_amendment" | tr '\n' ' ')'"
  say "cap amendment in force: $c CPU-h ('$(head -c 200 "$HERE/cap17_amendment" | tr '\n' ' ')', sha256 $(sha256sum < "$HERE/cap17_amendment" | cut -c1-64))"
fi
say "phase cap in force: $(cap_now) CPU-h"
if [ ! -f "$HERE/started17" ]; then
  ls -d "$P17D"/E17_* > /dev/null 2>&1 && halt "E17_ folders exist before the first start"
  python "$HERE/make_sets17.py" "$P14D" "$P16DIR" "$SETS" >> "$LOG" 2>&1 || halt "the set build failed"
  s17 regress "$P14D" "$P16DIR" "$RES/regress16_$(stamp).json" "$RES/regress17_$(stamp).json" >> "$LOG" 2>&1 || halt "regression check: summarize17 does not read Phase 16's folders as summarize16 does"
  ( cd "$HERE" && sha256sum sets17/*.json > started17.part && mv started17.part started17 ) || halt "cannot write started17"
  say "first start: set files written, regression check equal (started17)"
else
  ( cd "$HERE" && sha256sum -c --quiet started17 ) >> "$LOG" 2>&1 || halt "a set file differs from started17"
fi
python - "$MAN" "$SETS" "$P16DIR" "$P14D" <<'EOF' || halt "set files differ from the manifest, or the manifest from Phase 16's files"
import hashlib, json, os, sys
m = json.load(open(sys.argv[1]))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
assert m["reasons"] == ["second_solver_timeout", "cegar_time_limit_6000_s", "cegar_timeout_7200_s"]
assert m["phase16_manifest_sha256"] == sha(os.path.join(sys.argv[3], "sets16", "manifest16.json"))
assert m["q3_snapshot_sha256"] == sha(os.path.join(sys.argv[3], "q3snap.json.gz"))
for name, f in m["files"].items():
    assert sha(os.path.join(sys.argv[2], name + ".json")) == f["sha256"], name
assert m["files"]["E17_V1"]["sets"] == len(m["v1_rows"]) and m["files"]["E17_V2"]["sets"] == len(m["v2_rows"]) <= 10
assert sum(m["blocks"][b]["sets"] for b in m["blocks"]) == m["c17_sets"] == len(m["c17_reason"])
for rel, h in m["phase16_shards"].items():
    assert sha(os.path.join(sys.argv[4], *rel.split("/"))) == h, rel
import glob
now = {os.path.relpath(f, sys.argv[4]).replace(os.sep, "/") for f in glob.glob(os.path.join(sys.argv[4], "E16_*", "shard_*.jsonl"))}
assert now == set(m["phase16_shards"]), sorted(now ^ set(m["phase16_shards"]))[:5]
EOF
say "code $CODESHA; set files match the manifest; Phase 16's shard files match"
blockinfo() { python -c 'import json, sys; b = json.load(open(sys.argv[1]))["blocks"][sys.argv[2]]; print(b["sets"], int(b["completable"]), b["undecided_outside_c17"])' "$MAN" "$1"; }
# V2: gate before any C17 set
n=$(nsets E17_V2) || halt "set count of E17_V2 failed"
[ "$n" -gt 0 ] || halt "E17_V2 has no set"
runq E17_V2 "$n" 5000 172 || halt "E17_V2 not started"
alert_e17
f="$RES/v2_17_$(stamp).json"
s17 v2 "$P17D" "$P14D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; vrc=$?
[ $vrc -eq 4 ] && { cp "$f" "$RES/ALERT_E17_HIT_V2_$(stamp).json"; halt "V2: a scheme of support at most 137 (a hit; $f)"; }
[ $vrc -eq 3 ] && halt "V2: a status disagreement with Phase 16 ($f)"
[ $vrc -eq 2 ] && halt "V2: unclean folder, missing sets or too few decided sets ($f)"
[ $vrc -eq 0 ] || halt "V2: the gate failed (summarize17.py v2 exit $vrc; $f)"
say "V2 passed ($f)"
# V1 in the background, with its own cap (adopted if the run of an earlier start is alive)
nv1=$(nsets E17_V1) || halt "set count of E17_V1 failed"
v1pid=""
if [ -f "$V1F/RUN_ERROR" ] && ! v1_alive; then
  say "E17_V1: operational error of an earlier background run: $(tail -1 "$V1F/RUN_ERROR" | head -c 300); kept as RUN_ERROR.$(stamp)"
  mv "$V1F/RUN_ERROR" "$V1F/RUN_ERROR.$(stamp)"
fi
if [ "$nv1" -gt 0 ] && [ ! -f "$V1F/V1RC" ] && [ ! -f "$V1F/FAILED" ]; then
  if v1_alive; then
    say "E17_V1: the background run of an earlier start (pid $(cut -d' ' -f1 "$HERE/v1.pid")) is alive; adopted, not started again"
  elif [ ! -f "$V1F/DONE" ]; then
    ( v1_bg ) 8>&- & v1pid=$!
    echo "$v1pid $(awk '{print $22}' "/proc/$v1pid/stat")" > "$HERE/v1.pid"
    say "E17_V1 started in the background ($nv1 sets, cap $V1_CAP CPU-h, pid $v1pid)"
  fi
fi
# C17 blocks
seed=174
for name in E17_T E17_S27 E17_S28 E17_S29 E17_S30 E17_S31 E17_S32 E17_S33 E17_S34 E17_S35 E17_S36 E17_S37; do
  why=$(v1_poll) || halt_v1 "$why"
  [ -f "$V1F/RUN_ERROR" ] && say "$name: E17_V1's background run stopped with an operational error ($(tail -1 "$V1F/RUN_ERROR" | head -c 200)); V1 is resumed after the blocks"
  bi=$(blockinfo "$name") || halt "block information of $name failed"
  set -- $bi; n=$1; compl=$2; outside=$3
  if [ "$n" -eq 0 ]; then say "$name: no set"; seed=$(( seed + 1 )); continue; fi
  if [ "$compl" -eq 0 ]; then
    if [[ "$COMMITTED" == *" $name "* ]]; then
      say "$name: its stratum cannot complete ($outside undecided representatives outside C17); a committed block, run"
    else
      say "$name: its stratum cannot complete ($outside undecided representatives outside C17); skipped, its $n sets listed"; seed=$(( seed + 1 )); continue
    fi
  fi
  if v1_alive; then WC=$(( P17W - nv1 )); else WC=$P17W; fi
  w=$(( n < WC ? n : WC ))
  wh=$(w_header "$name" 2>> "$LOG") || halt "$name: its shard headers disagree on W or cannot be read (see the log)"
  if [ -n "$wh" ]; then [ "$wh" != "$w" ] && say "$name: started with W $wh; kept (shard headers fix W)"; w=$wh; fi
  if [ ! -f "$P17D/$name/DONE" ]; then
    c=$(cap_now) || halt "cap amendment unreadable"
    s17 project "$P17D" "$P16DIR" "$MAN" "$(python -c 'import sys; print(float(sys.argv[1]) - float(sys.argv[2]))' "$c" "$V1_CAP")" "$w" "$name" >> "$LOG" 2>&1; prc=$?
    [ $prc -le 1 ] || halt "projection of $name failed (exit $prc)"
    if [ $prc -eq 1 ]; then
      if [[ "$COMMITTED" == *" $name "* ]]; then
        echo "$name does not fit the cap of $c CPU-h (projection in driver17.log); a cap amendment is needed. Its stratum can complete after it: $([ "$compl" -eq 1 ] && echo yes || echo "no ($outside undecided representatives outside C17)")" > "$RES/ALERT_E17_CAP_$(stamp)"
        say "ALERT: $name does not fit the cap; halting for a cap amendment (results/ALERT_E17_CAP_*)"; exit 6
      fi
      say "$name does not fit the remaining cap (projection in the log); skipped"; seed=$(( seed + 1 )); continue
    fi
  fi
  echo "$name" > "$HERE/current17"
  runq "$name" "$w" 5000 "$seed" || { rm -f "$HERE/current17"; say "$name not started (cap)"; seed=$(( seed + 1 )); continue; }
  rm -f "$HERE/current17"
  seed=$(( seed + 1 ))
  s17 cleanq "$P17D" "$name" "$MAN" >> "$LOG" 2>&1; crc=$?
  [ $crc -eq 4 ] && halt "$name's header does not match the registration"
  [ $crc -eq 6 ] && say "$name is clean except for HIT files (alerted); going on"
  if [ $crc -eq 3 ]; then
    [ -n "$(ls "$P17D/$name"/STOP* 2> /dev/null | xargs -r grep -l '^CPU cap' 2> /dev/null)" ] && say "$name ended at the CPU cap; its unrun sets are listed" || halt "$name has missing sets"
  fi
  [ $crc -eq 0 ] || [ $crc -eq 6 ] || [ $crc -eq 3 ] || halt "$name is not clean (exit $crc)"
  if [ $name = E17_T ]; then
    f="$RES/pilot17_$(stamp).json"
    s17 pilot "$P17D" "$MAN" "$PILOT" > "$f" 2>> "$LOG"; prc=$?
    [ $prc -eq 3 ] && halt "a pilot set's row disagrees with its pilot row ($f)"
    [ $prc -le 1 ] || halt "pilot comparison failed (exit $prc)"
    [ $prc -eq 1 ] && say "pilot comparison: not every pilot set has an E17_T row (E17_T cut by its cap?); compared the rows present ($f)"
    say "pilot comparison written ($f; exit $prc)"
  fi
  report
done
# V1: wait for its background run (this start's or an adopted one), then its evaluation
if [ "$nv1" -gt 0 ]; then
  if [ -n "$v1pid" ]; then wait "$v1pid"; say "E17_V1's background run ended (exit $?)"; fi
  waited=0
  while v1_alive; do
    [ $(( waited % 3600 )) -eq 0 ] && say "waiting for the adopted background run of E17_V1"
    sleep "$POLL"; waited=$(( waited + POLL ))
  done
  why=$(v1_poll) || halt_v1 "$why"
  if [ ! -f "$V1F/V1RC" ]; then                                 # no background run finished V1: resumed here
    [ -f "$V1F/DONE" ] || { say "E17_V1: no evaluation from a background run; run in the foreground"; runq E17_V1 "$nv1" 5000 173 || halt "E17_V1 not finished"; }
    alert_e17
    f="$RES/v1_17_$(stamp).json"
    s17 v1 "$P17D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; vrc=$?
    case $vrc in 0|2|3|4) ;; *) halt "V1 evaluation failed (exit $vrc; $f)" ;; esac
    echo "$vrc $f" > "$V1F/V1RC.part" && mv "$V1F/V1RC.part" "$V1F/V1RC"
    [ $vrc -eq 4 ] && cp "$f" "$RES/ALERT_E17_HIT_V1_$(stamp).json"
  fi
  read -r vrc f < "$V1F/V1RC"
  [ "$vrc" = 4 ] && halt_v1 "V1: a scheme of support at most 137 (a hit; $f)"
  [ "$vrc" = 3 ] && halt_v1 "V1: a disagreement with Q3; Phase 17's rows are not used ($f)"
  [ "$vrc" = 0 ] || halt_v1 "V1: unclean folder (exit $vrc; $f)"
  say "V1 passed ($f; class checks in the file)"
fi
report
say "driver end"
