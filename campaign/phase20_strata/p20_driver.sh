#!/bin/bash
# p20_driver.sh -- runs Phase 20 (PREREG_phase20.md Sections 3 to 5): E20_TC, E20_CAL, E20_S37, E20_S38 in this order with
# the raised-limit instrument copy ../phase20_cores.  One driver at a time (lock driver20.lock); log driver20.log.
# At every start: no controls process runs; check_cores20.sh passes; pinned17.sha256 and pinned20.sha256 verify; r14x.py of
# the Phase 13 run tree equals this tree's; this tree is not the Phase 13 or 14 run tree; a cap amendment (cap20_amendment),
# if present, is exactly one line '<cap> ledger=<entry>' with CAP_MIN <= cap <= CAP_MAX.  At the first start (no started20)
# it halts if any E20_ folder exists, writes the set files (make_sets20.py), runs the regression (summarize20.py regress) and
# records the set-file digests in started20; later starts check them.
# Gates: after E20_TC, summarize20.py tc (a hit or an off-pattern scheme is alerted; any failure halts).  After E20_CAL,
# summarize20.py g20 (a disagreement or an invalid SOLVED row halts after a report; a hit is alerted and the phase goes on;
# a hit together with a disagreement is alerted and halts).  Before E20_S37: the undecided count of
# H37 is logged; above S37_MAX the driver halts unless s37_decision holds exactly one line 'run ledger=<entry>' or 'skip
# ledger=<entry>'.  Before E20_S38: the same with the undecided count of E20_S37, H37 and H38, S38_MAX and s38_decision.
# Before E20_S37 and E20_S38: summarize20.py project (used + 1.2 x projection + 768 <= cap); a block that does not fit halts
# with exit 6 and an alert for a cap amendment; at CAP_MAX it is skipped and listed "not run (cap)".
# Workers: a pass starts only when our compute processes (process list: command lines naming our run trees or environments
# and one of the registered programs) number at most MAXW - W.  No automatic yield.  A STOP beginning 'CPU cap' (written by
# run_q14.sh's monitor) is final for the block; any other STOP halts the driver (rename it to STOP.<stamp> to resume).  One
# resume pass follows a pass that left ERROR or INTERRUPTED rows or unprocessed sets without a STOP.  Free memory is logged
# hourly by a watcher, with an alert below MEM_ALERT_GB.  After each block a report (summarize20.py strata) is written; SOLVED
# rows of support <= 137, HIT files of budget-137 folders and conflicts are alerted (results/ALERT_E20_*).
# The driver halts (exit 5, reason in driver20.log) on any failed check, a nonzero exit of run_q14.sh, a failed summary, a
# second-solver disagreement, an unclean folder (other than HIT files), a failed CPU sum, an error of summarize20.py.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
P16DIR=$(cd "$HERE/../phase16_r6" && pwd -P)
P17DIR=$(cd "$HERE/../phase17_closure" && pwd -P)
P17D=$(cd "$HERE/../phase17_cores" && pwd -P)
P20D=$(cd "$HERE/../phase20_cores" && pwd -P) || { echo "no ../phase20_cores"; exit 5; }
cd "$P20D"
exec 8> "$HERE/driver20.lock"
flock -n 8 || { echo "another p20_driver.sh runs"; exit 4; }
set +u; source "${P20_ENV:-/ephemeral/sarang/env.sh}"; set -u
unset P16_CONTROLS P17_CONTROLS P20_CONTROLS                    # the test-only overrides of the report scripts
export PYTHONPATH=${P20_PYTHONPATH:-/ephemeral/sarang/envs/satlib}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=${P20_P13RUN:-/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns}
P14RUN=${P20_P14RUN:-/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores}
C2DIR=${P20_C2DIR:-$P14RUN/C2_Q3}
S13="$P20D/../phase13_patterns/summarize13.py"
LOG="$HERE/driver20.log"
RES="$HERE/results"
SETS="$HERE/sets20"
MAN="$SETS/manifest20.json"
P20W=$(cat "$HERE/rh/w20" 2> /dev/null || echo 64)            # the rehearsal's W (Section 9), else 64
MAXW=96
CAP_H=8000
CAP_MIN=6000
CAP_MAX=9000
S37_MAX=5
S38_MAX=25
MEM_ALERT_GB=200
POLL=${P20_POLL:-300}
WSLEEP=$(( POLL < 60 ? POLL : 60 ))
MEMEVERY=3600
OURS=${P20_OURS:-'(/data/ruchita-v2/runs/|/ephemeral/sarang/)'}
# Registered programs.  The pilot's steps count (cert20.py cegar and build with their children, cadical, lrat-check), its
# scheduler (cert20.py run) does not; q18.py's Python master is left out (its fbp workers count), as in Phase 19.
PROGS='(r14x\.py run |r14c\.py (run|cegar|xcore)|cert20\.py (cegar|build)|/fbp[0-9]|bfsdy|exc19|z19\.py|t19\.py|cadical|kissat|drat-trim|lrat-check|xcore)'
mkdir -p "$RES"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; exit 5; }
num() { [[ "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]; }
procs() {  # our compute processes: user's processes whose command line names our trees or environments and a registered
           # program, counted once per process tree root among them (a child of a counted process is not counted again)
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk -v ours="$OURS" -v progs="$PROGS" '
    $0 ~ progs && $0 ~ ours && $0 !~ /awk / { s[$1] = $2 } END { n = 0; for (p in s) if (!(s[p] in s)) n++; print n }'
}
procs_detail() {  # the counted roots by program
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk -v ours="$OURS" -v progs="$PROGS" '
    $0 ~ progs && $0 ~ ours && $0 !~ /awk / { s[$1] = $2; match($0, progs); a[$1] = substr($0, RSTART, RLENGTH) }
    END { for (p in s) if (!(s[p] in s)) n[a[p]]++; for (k in n) printf "%d %s;", n[k], k }'
}
wait_slots() {  # wait_slots NAME W: waits until at most MAXW - W of our compute processes run
  local name=$1 w0=$2 waited=0 w
  while true; do
    w=$(procs)
    if [ "$w" -le $(( MAXW - w0 )) ]; then say "$name: our compute processes $w ($(procs_detail)); starting with W $w0"; return 0; fi
    [ $(( waited % 3600 )) -eq 0 ] && say "$name: waiting (our compute processes $w: $(procs_detail))"
    sleep "$POLL"; waited=$(( waited + POLL ))
  done
}
free_gb() { awk '/MemAvailable/ { printf "%d", $2 / 1048576 }' /proc/meminfo; }
alert_hits() {  # writes results/ALERT_E20_HITS_<stamp> when the list of HIT files of the budget-137 E20_ folders changes
  local now last
  now=$(ls "$P20D"/E20_CAL/HIT_*.json "$P20D"/E20_S3[78]/HIT_*.json 2> /dev/null)
  [ -n "$now" ] || return 0
  last=$(ls "$RES"/ALERT_E20_HITS_* 2> /dev/null | tail -1)
  if [ -z "$last" ] || [ "$now" != "$(cat "$last")" ]; then
    echo "$now" > "$RES/ALERT_E20_HITS_$(stamp)"; say "ALERT: HIT files in E20_ folders ($(echo "$now" | wc -l); results/ALERT_E20_HITS_*)"
  fi
}
watcher() {  # watcher NAME, background during a pass: HIT alerts; a second-solver disagreement in NAME writes NAME/STOP (the
           # pass ends, q() reports and halts); free memory hourly (alert below MEM_ALERT_GB)
  local i=0 f
  while true; do
    sleep "$WSLEEP"; alert_hits; i=$(( i + 1 ))
    if [ ! -f "$1/STOP" ] && grep -qs '"second solver disagrees' "$1"/shard_*.jsonl; then
      echo "second solver disagreement (driver)" > "$1/STOP"; say "$1: a second solver disagreed; STOP written"
    fi
    if [ $(( i * WSLEEP )) -ge "$MEMEVERY" ]; then
      i=0; f=$(free_gb); say "free memory ${f} GiB; our compute processes $(procs)"
      [ "$f" -lt "$MEM_ALERT_GB" ] && echo "free memory ${f} GiB at $(date -u +%FT%TZ)" > "$RES/ALERT_E20_MEMORY_$(stamp)"
    fi
  done
}
unfinished() {  # exit 0 if the question has ERROR or INTERRUPTED final rows or unprocessed sets, 1 if not, 2 on an error
  python - "$P20D/$1" <<'EOF'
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
s20() { python "$HERE/summarize20.py" "$@"; }
budget_of() { python -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][sys.argv[2]]["budget"])' "$MAN" "$1"; }
seed_of() { python -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][sys.argv[2]]["seed"])' "$MAN" "$1"; }
q() {  # q NAME W BUDGET SEED CPUCAP SETFILE
  local name=$1 w=$2 pass=1 resumed=0 rc urc wpid=""
  while true; do
    if [ -e "$name/.lock" ]; then flock "$name/.lock" true; fi
    if [ -f "$name/DONE" ]; then return 0; fi
    if grep -qs '"second solver disagrees' "$name"/shard_*.jsonl; then     # recorded earlier: no further pass (Section 5)
      report_then_halt "$name: a second solver disagreed (no Phase 20 row is used; review entry)"
    fi
    if [ -f "$name/STOP" ]; then
      if head -c 7 "$name/STOP" | grep -q '^CPU cap'; then say "$name: stopped at the CPU cap earlier; final"; break; fi
      halt "$name: a STOP not from the cap is in place: $(head -c 300 "$name/STOP") (rename it to STOP.<stamp> to resume)"
    fi
    wait_slots "$name" "$w"
    say "start $name pass $pass: R 6 $3 $w 5000 - $4 $5 $6"
    watcher "$name" 8>&- & wpid=$!
    trap 'kill "$wpid" 2> /dev/null' EXIT
    trap 'kill "$wpid" 2> /dev/null; exit 143' TERM INT HUP
    bash run_q14.sh "$name" R 6 "$3" "$w" 5000 - "$4" "$5" "$6" 8>&-; rc=$?
    kill "$wpid" 2> /dev/null; wait "$wpid" 2> /dev/null; trap - EXIT TERM INT HUP; wpid=""
    say "$name pass $pass rc=$rc; INTERRUPTED and ERROR rows so far: $(s20 interrupted "$P20D" "$name" 2>> "$LOG")"
    [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in pass $pass"
    pass=$(( pass + 1 ))
    if grep -qs '"second solver disagrees' "$name"/shard_*.jsonl; then
      report_then_halt "$name: a second solver disagreed (no Phase 20 row is used; review entry)"
    fi
    if [ -f "$name/STOP" ]; then
      if head -c 7 "$name/STOP" | grep -q '^CPU cap'; then say "$name: CPU cap reached; final"; break; fi
      halt "$name: STOP not from the cap: $(head -c 300 "$name/STOP") (rename it to STOP.<stamp> to resume)"
    fi
    PYTHONPATH="$P20D/../phase13_patterns:$PYTHONPATH" unfinished "$name" 2>> "$LOG"; urc=$?
    [ $urc -le 1 ] || halt "$name: the check for unfinished work failed"
    if [ $urc -eq 0 ] && [ $resumed -eq 0 ]; then resumed=1; say "$name: resume pass"; continue; fi
    [ $urc -eq 0 ] && say "$name: work left after the resume pass"
    break
  done
  python "$S13" "$name" >> "$LOG" 2>&1 || halt "$name: summary failed"
  if grep -hs '"second solver disagrees' "$name"/shard_*.jsonl > /dev/null; then
    report_then_halt "$name: a second solver disagreed (no Phase 20 row is used; review entry)"
  fi
  date -u +%FT%TZ > "$name/DONE"
}
cpu_sum() {  # CPU hours of the cpu files of the folders given (globs expanded by python)
  python - "$@" <<'EOF'
import glob, json, sys
print(round(sum(json.load(open(f))["cpu_s"] for g in sys.argv[1:] for f in glob.glob(g + "/cpu_*.json")) / 3600, 3))
EOF
}
cap_now() {  # the phase cap: CAP_H, or the registered amendment in cap20_amendment
  local c=$CAP_H
  if [ -f "$HERE/cap20_amendment" ]; then
    c=$(python - "$HERE/cap20_amendment" "$CAP_MIN" "$CAP_MAX" <<'EOF'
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
capfor() {  # capfor NAME: the phase cap less the CPU of the other E20_ folders, the rehearsal and the pilot (with its reserve)
  local c used own
  c=$(cap_now) || return 1
  used=$(python -c 'import json, sys; sys.path.insert(0, sys.argv[1]); import summarize20 as S; print(S.used_h(sys.argv[2])["total"])' "$HERE" "$P20D") || return 1
  own=$(cpu_sum "$P20D/$1") || return 1
  num "$used" && num "$own" || return 1
  python -c 'import sys; print(round(float(sys.argv[1]) - (float(sys.argv[2]) - float(sys.argv[3])), 3))' "$c" "$used" "$own"
}
w_header() {  # the W of a question already started (nshards of its shard headers), empty if none; exit 1 if they disagree
  python - "$P20D/$1" <<'EOF'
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
runq() {  # runq NAME: one question on its set file with its budget, seed and W (kept from the headers once started)
  local name=$1 c n w wh
  [ -f "$P20D/$name/DONE" ] && return 0
  checks; started_check
  n=$(nsets "$name") || halt "set count of $name failed"
  w=$(( n < P20W ? n : P20W ))
  wh=$(w_header "$name" 2>> "$LOG") || halt "$name: its shard headers disagree on W"
  if [ -n "$wh" ]; then [ "$wh" != "$w" ] && say "$name: started with W $wh; kept"; w=$wh; fi
  c=$(capfor "$name") || halt "$name: CPU sum or cap amendment failed"
  num "$c" || halt "$name: CPU cap not numeric: '$c'"
  python -c 'import sys; sys.exit(0 if float(sys.argv[1]) > 0.5 else 1)' "$c" || {
    say "$name: less than 0.5 h of the cap left; not started"; echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$name"; return 1; }
  q "$name" "$w" "$(budget_of "$name")" "$(seed_of "$name")" "$c" "$SETS/$name.json"
}
report() {
  local f rc
  f="$RES/strata20_$(stamp).json"
  s20 strata "$P14D" "$P17D" "$P20D" "$P16DIR" "$P17DIR" "$MAN" "$f" >> "$LOG" 2>&1; rc=$?
  alert_hits
  if [ $rc -eq 2 ]; then cp "$f" "$RES/ALERT_E20_SOLVED_$(stamp).json"; say "ALERT: SOLVED rows of support <= 137, HIT files or conflicting rows (results/ALERT_E20_SOLVED_*)"; return 0; fi
  if [ $rc -eq 3 ]; then cp "$f" "$RES/ALERT_E20_HALT_$(stamp).json"; halt "strata report: a SOLVED row of support <= 137 failing the exact re-check, or a second-solver disagreement ($f)"; fi
  [ $rc -eq 5 ] && halt "strata report: an input differs from manifest20 or the copy's limits differ ($f)"
  [ $rc -eq 0 ] || halt "strata report failed (exit $rc)"
  say "report written: $f"
}
report_then_halt() { local f="$RES/strata20_$(stamp).json"; s20 strata "$P14D" "$P17D" "$P20D" "$P16DIR" "$P17DIR" "$MAN" "$f" >> "$LOG" 2>&1; say "report before the halt: $f"; halt "$*"; }
clean_or_halt() {
  local crc
  s20 cleanq "$P20D" "$1" "$MAN" >> "$LOG" 2>&1; crc=$?
  [ $crc -eq 4 ] && halt "$1's header does not match the registration"
  [ $crc -eq 6 ] && say "$1 is clean except for HIT files (alerted); going on"
  if [ $crc -eq 3 ]; then
    head -c 7 "$P20D/$1/STOP" 2> /dev/null | grep -q '^CPU cap' && say "$1 ended at the CPU cap; its unrun sets are listed 'not run (cap)'" || halt "$1 has missing sets"
  fi
  [ $crc -eq 0 ] || [ $crc -eq 6 ] || [ $crc -eq 3 ] || report_then_halt "$1 is not clean (exit $crc); review entry"
}
decision() {  # decision FILE: prints run or skip if FILE is exactly one line 'run ledger=<entry>' or 'skip ledger=<entry>'
  python - "$HERE/$1" <<'EOF'
import os, re, sys
if not os.path.isfile(sys.argv[1]):
    sys.exit(1)
m = re.fullmatch(r"(run|skip) (ledger=[A-Za-z0-9._-]+)\n?", open(sys.argv[1], "rb").read().decode("utf-8", "replace"))
if not m:
    sys.exit(2)
print(m.group(1))
EOF
}
started_check() { ( cd "$HERE" && sha256sum -c --quiet started20 ) >> "$LOG" 2>&1 || halt "a set file differs from started20"; }
checks() {
  [[ "$P20W" =~ ^[0-9]+$ ]] && [ "$P20W" -ge 1 ] && [ "$P20W" -le 64 ] || halt "rh/w20 is not a W from 1 to 64: '$P20W'"
  pgrep -u "$(id -u)" -f "r14c\.py control" > /dev/null && halt "a controls run is still running"
  bash "$HERE/check_cores20.sh" "$P20D" >> "$LOG" 2>&1 || halt "../phase20_cores differs from the Phase 17 instrument or holds other files"
  [ -f "$P20D/controls.json" ] || halt "controls.json of phase20_cores missing"
  ( cd "$P17DIR" && sha256sum -c --quiet pinned17.sha256 ) >> "$LOG" 2>&1 || halt "a file differs from pinned17.sha256"
  ( cd "$HERE" && sha256sum -c --quiet pinned20.sha256 ) >> "$LOG" 2>&1 || halt "a file differs from pinned20.sha256"
  [ "$(sha256sum < "$P13RUN/r14x.py")" = "$(sha256sum < "$P20D/../phase13_patterns/r14x.py")" ] || halt "r14x.py of the Phase 13 run tree differs from this tree's"
  [ "$(readlink -f "$P20D/../phase13_patterns")" != "$(readlink -f "$P13RUN")" ] || halt "this tree is the Phase 13 run tree"
  [ "$(readlink -f "$P14D")" != "$(readlink -f "$P14RUN")" ] || halt "this tree is the Phase 14 run tree"
}
gate() {  # gate NAME: the projection gate; returns 0 to run, 1 to skip ('not run (cap)' at CAP_MAX); exits 6 for an amendment
  local name=$1 c prc w n
  [ -f "$P20D/$name/DONE" ] && return 0
  c=$(cap_now) || halt "cap amendment unreadable"
  n=$(nsets "$name") || halt "set count of $name failed"; w=$(( n < P20W ? n : P20W ))
  s20 project "$P20D" "$P14D" "$P16DIR" "$MAN" "$c" "$w" "$name" >> "$LOG" 2>&1; prc=$?
  [ $prc -le 1 ] || halt "projection of $name failed (exit $prc)"
  [ $prc -eq 0 ] && return 0
  if python -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= float(sys.argv[2]) else 1)' "$c" "$CAP_MAX"; then
    say "$name does not fit the cap of $c CPU-h (the registered maximum); not run (cap)"; echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$name"; return 1
  fi
  echo "$name does not fit the cap of $c CPU-h (projection in driver20.log); an amendment up to $CAP_MAX CPU-h is registered for this case" > "$RES/ALERT_E20_CAP_$(stamp)"
  say "ALERT: $name does not fit the cap; halting for a cap amendment (results/ALERT_E20_CAP_*)"; exit 6
}
decide_gate() {  # decide_gate NAME WHAT MAX FILE: 0 to run, 1 to skip ('not run (decision)'); halts for a recorded decision
  local name=$1 what=$2 max=$3 file=$4 n d
  [ -f "$P20D/$name/DONE" ] && return 0
  n=$(s20 undecided "$P20D" "$MAN" "$what" 2>> "$LOG") && num "$n" || halt "undecided count ($what) failed"
  say "$name: undecided sets so far ($what): $n"
  [ "$what" = h37 ] && [ "$n" -gt 0 ] && say "$name: H37 holds $n undecided sets; S37's statement is out of reach"
  [ "$n" -le "$max" ] && return 0
  d=$(decision "$file"); case $? in
    0) ;; 1) echo "$name: $n undecided sets ($what) > $max; write $file ('run ledger=<entry>' or 'skip ledger=<entry>')" > "$RES/ALERT_E20_DECISION_$(stamp)"
             say "ALERT: $name needs a recorded decision ($n undecided > $max)"; exit 6 ;;
    *) halt "$file is not one line 'run ledger=<entry>' or 'skip ledger=<entry>'" ;; esac
  say "$name: decision in $file: $d ($(sha256sum < "$HERE/$file" | cut -c1-64))"
  [ "$d" = run ] && return 0
  echo "$(date -u +%FT%TZ) not run (decision)" > "$RES/NOT_RUN_DECISION_$name"; return 1
}

say "driver start pid=$$ python=$(command -v python) P20W=$P20W MAXW=$MAXW CAP_H=$CAP_H CAP_MIN=$CAP_MIN CAP_MAX=$CAP_MAX free=$(free_gb)GiB"
checks
if [ -f "$HERE/cap20_amendment" ]; then
  c=$(cap_now) || halt "cap20_amendment is not one line '<cap> ledger=<entry>' with $CAP_MIN <= cap <= $CAP_MAX"
  say "cap amendment in force: $c CPU-h (sha256 $(sha256sum < "$HERE/cap20_amendment" | cut -c1-64))"
fi
say "phase cap in force: $(cap_now) CPU-h"
if [ ! -f "$HERE/started20" ]; then
  ls -d "$P20D"/E20_* > /dev/null 2>&1 && halt "E20_ folders exist before the first start"
  python "$HERE/make_sets20.py" "$P14D" "$P17D" "$P16DIR" "$P17DIR" "$C2DIR" "$SETS" >> "$LOG" 2>&1 || halt "the set build failed"
  s20 regress "$P14D" "$P17D" "$P20D" "$P16DIR" "$P17DIR" "$MAN" "$RES/regress20_$(stamp).json" >> "$LOG" 2>&1 || halt "regression check failed"
  if [ -f "$HERE/rh/sets.sha256" ]; then
    ( cd "$SETS" && sha256sum -c --quiet "$HERE/rh/sets.sha256" && [ "$(ls *.json | wc -l)" = "$(wc -l < "$HERE/rh/sets.sha256")" ] ) >> "$LOG" 2>&1 \
      || halt "the set files differ from the rehearsal's (rh/sets.sha256)"
  fi
  ( cd "$HERE" && sha256sum sets20/*.json > started20.part && mv started20.part started20 ) || halt "cannot write started20"
  say "first start: set files written, regression equal (started20)"
else
  started_check
fi
# TC
runq E20_TC || halt "E20_TC not started"
clean_or_halt E20_TC
f="$RES/tc20_$(stamp).json"; s20 tc "$P20D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; trc=$?
[ $trc -eq 4 ] && { cp "$f" "$RES/ALERT_E20_HIT_TC_$(stamp).json"; halt "TC: a scheme of support at most 137 (a hit; $f)"; }
[ $trc -eq 5 ] && { cp "$f" "$RES/ALERT_E20_NEW138_TC_$(stamp).json"; halt "TC: a support-138 scheme off R's pattern (alerted; TC fails; $f)"; }
[ $trc -eq 0 ] || halt "TC failed (exit $trc; $f)"
say "TC passed ($f)"
# CAL: G20, the known-hard sets of 37 and 38
runq E20_CAL || halt "E20_CAL not started"
clean_or_halt E20_CAL
f="$RES/g20_$(stamp).json"; s20 g20 "$P20D" "$P17D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; grc=$?
[ $grc -eq 4 ] || [ $grc -eq 7 ] && { cp "$f" "$RES/ALERT_E20_HIT_CAL_$(stamp).json"; say "ALERT: a hit in E20_CAL ($f)"; }
[ $grc -eq 3 ] || [ $grc -eq 7 ] && report_then_halt "G20 or a C2_Q3 check disagrees, or an invalid SOLVED row ($f); no Phase 20 row is used; review entry"
[ $grc -eq 2 ] && halt "E20_CAL is unclean ($f)"
[ $grc -eq 0 ] || [ $grc -eq 4 ] || halt "G20 evaluation failed (exit $grc)"
say "G20 evaluated ($f)"
report
# S37, S38
for name in E20_S37 E20_S38; do
  if [ $name = E20_S37 ]; then decide_gate $name h37 "$S37_MAX" s37_decision || { report; continue; }
  else decide_gate $name s38 "$S38_MAX" s38_decision || { report; continue; }; fi
  gate $name || { report; continue; }
  runq $name || { say "$name not started (cap)"; report; continue; }
  clean_or_halt $name
  report
done
report
say "driver end"
