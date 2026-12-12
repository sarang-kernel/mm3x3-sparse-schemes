#!/bin/bash
# p21_driver.sh -- runs Phase 21 (PREREG_phase21.md Sections 3 to 7) with the instrument copy ../phase21_cores (shards with
# P21_CERT_PENDING=1) and the certificate pool cert21.py.  One driver at a time (lock driver21.lock; never driver20.lock);
# log driver21.log.  Order: E21_TC, E21_CTL, E21_H (once CTL can no longer become inconclusive), E21_S42, E21_S41, E21_P20 as
# soon as Phase 20 has ended, E21_S40a-c, E21_S39a-f; then Section 7 (cert/SECTION7_GO) and the end (cert/END).
# Processes: while Phase 20 runs (driver20.log's last line is not "driver end" and no valid p20_ended), our processes outside
# Phase 20's trees stay at most 32: W 24 and pool 8 (20 and 12 when the pool's queue is long); after: W 56 and pool 40 (the same
# when the queue is long; amendment 2, PREREG_phase21.md Section 14).  Counting: p20_driver.sh's procs, copied verbatim.  Gates (summarize21.py project), the reachability decisions
# (s<s>_decision), the cap amendment (cap21_amendment), the live-total STOP, fault propagation (Phase 20's faults halt Phase 21;
# Phase 21's faults of the shared code write results/ALERT_E21_STOP_PHASE20_* for the operator), as registered.
# Exit 5 halt (reason in driver21.log), 6 halt for an amendment, a decision or a ledger entry, 4 another driver runs.
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
P16DIR=$(cd "$HERE/../phase16_r6" && pwd -P)
P17DIR=$(cd "$HERE/../phase17_closure" && pwd -P)
P17D=$(cd "$HERE/../phase17_cores" && pwd -P)
P20S=$(cd "$HERE/../phase20_strata" && pwd -P)
P20D=$(cd "$HERE/../phase20_cores" && pwd -P)
P21D=$(cd "${P21_CORES:-$HERE/../phase21_cores}" && pwd -P) || { echo "no ../phase21_cores"; exit 5; }
cd "$P21D"
exec 8> "$HERE/driver21.lock"
flock -n 8 || { echo "another p21_driver.sh runs"; exit 4; }
set +u; source "${P21_ENV:-/ephemeral/sarang/env.sh}"; set -u
unset P16_CONTROLS P17_CONTROLS P20_CONTROLS P21_CONTROLS P21_CODE21 P21_LIMITS
export PYTHONPATH=${P21_PYTHONPATH:-/ephemeral/sarang/envs/satlib}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P13RUN=${P21_P13RUN:-/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns}
P14RUN=${P21_P14RUN:-/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores}
C2DIR=${P21_C2DIR:-$P14RUN/C2_Q3}
S13="$P21D/../phase13_patterns/summarize13.py"
LOG="$HERE/driver21.log"
RES="$HERE/results"
SETS="$HERE/sets21"
MAN="$SETS/manifest21.json"
MAN20="$P20S/sets20/manifest20.json"
CERT=${P21_CERT_DIR:-$HERE/cert}
LOG20="$P20S/driver20.log"
MAXW=96
CAP_H=8000
CAP_MIN=6000
CAP_MAX=9000
OUTSIDE_MAX=32
W_WITH=24; POOL_WITH=8; W_WITH_B=20; POOL_WITH_B=12
W_AFTER=56; POOL_AFTER=40; W_AFTER_B=56; POOL_AFTER_B=40   # amendment 2 (was 80, 16, 72, 24)
MEM_STOP=200
POLL=${P21_POLL:-300}
WSLEEP=${P21_WSLEEP:-$(( POLL < 60 ? POLL : 60 ))}    # the watcher's sleep (P21_WSLEEP: tests only)
CAPEVERY=600
MEMEVERY=3600
OURS=${P21_OURS:-'(/data/ruchita-v2/runs/|/ephemeral/sarang/)'}
# p20_driver.sh's registered programs and its procs, verbatim (Section 4)
PROGS='(r14x\.py run |r14c\.py (run|cegar|xcore)|cert20\.py (cegar|build)|/fbp[0-9]|bfsdy|exc19|z19\.py|t19\.py|cadical|kissat|drat-trim|lrat-check|xcore)'
P20TREES='phase20_(cores|strata|cert)'
mkdir -p "$RES" "$CERT"
stamp() { date -u +%Y%m%dT%H%M%SZ; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
halt() { say "HALT: $*"; exit 5; }
halt6() { say "HALT (decision): $*"; exit 6; }
num() { [[ "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]; }
if [ -f "$HERE/rh/w21" ]; then                          # the rehearsal's memory bound on W (Section 9)
  w21=$(cat "$HERE/rh/w21"); [[ "$w21" =~ ^[0-9]+$ ]] && [ "$w21" -ge 1 ] && [ "$w21" -le 80 ] || halt "rh/w21 is not a W (1 to 80)"
  for v in W_WITH W_WITH_B W_AFTER W_AFTER_B; do [ "${!v}" -gt "$w21" ] && eval "$v=$w21"; done
fi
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
procs_outside20() {  # the counted roots whose command line does not name Phase 20's trees
  ps -ww -u "$(id -u)" -o pid=,ppid=,args= | awk -v ours="$OURS" -v progs="$PROGS" -v p20="$P20TREES" '
    $0 ~ progs && $0 ~ ours && $0 !~ /awk / { s[$1] = $2; t[$1] = ($0 ~ p20) }
    END { n = 0; for (p in s) if (!(s[p] in s) && !t[p]) n++; print n }'
}
free_gb() { awk '/MemAvailable/ { printf "%d", $2 / 1048576 }' /proc/meminfo; }
s21() { python "$HERE/summarize21.py" "$@"; }
p20_running() {  # exit 0 while Phase 20 runs (Section 4)
  local last
  last=$(tail -n 1 "$LOG20" 2> /dev/null | cut -d' ' -f2-)
  [ "$last" = "driver end" ] && return 1
  if [ -f "$HERE/p20_ended" ] && grep -Eq '^ended ledger=[A-Za-z0-9._-]+$' "$HERE/p20_ended" \
     && ! pgrep -u "$(id -u)" -f "$P20TREES/" > /dev/null; then return 1; fi
  return 0
}
p20_fault() {  # exit 0 if Phase 20 recorded a fault of the shared cegar code (Section 5)
  ls "$P20S"/results/ALERT_E20_HALT_* > /dev/null 2>&1 && return 0
  grep -Eq 'HALT: .*(G20 or a C2_Q3 check disagrees|second solver disagreed|failing the exact re-check|is not clean|unclean)' "$LOG20" 2> /dev/null
}
split() {  # sets W0 and POOL0 for the next block (Section 4)
  local qlen lim
  qlen=$(python -c 'import json, sys; print(json.load(open(sys.argv[1])).get("queued", 0))' "$CERT/state.json" 2> /dev/null || echo 0)
  if p20_running; then lim=$POOL_WITH; W0=$W_WITH; POOL0=$POOL_WITH
    if [ "$qlen" -gt $(( 2 * lim )) ]; then W0=$W_WITH_B; POOL0=$POOL_WITH_B; fi
  else lim=$POOL_AFTER; W0=$W_AFTER; POOL0=$POOL_AFTER
    if [ "$qlen" -gt $(( 2 * lim )) ]; then W0=$W_AFTER_B; POOL0=$POOL_AFTER_B; fi
    date -u +%FT%TZ > "$CERT/P20_ENDED"
  fi
  echo "$POOL0" > "$CERT/pool_limit.part" && mv "$CERT/pool_limit.part" "$CERT/pool_limit"
}
cap_now() {  # the phase cap: CAP_H, or the registered amendment in cap21_amendment
  local c=$CAP_H
  if [ -f "$HERE/cap21_amendment" ]; then
    c=$(python - "$HERE/cap21_amendment" "$CAP_MIN" "$CAP_MAX" <<'EOF'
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
used_total() { s21 used "$P21D" "$CERT" | python -c 'import json, sys; print(json.load(sys.stdin)["total"])'; }
pool_files() {  # cap.json and other_used.json for the pool (Section 4)
  local c u
  c=$(cap_now) || return 1
  u=$(s21 used "$P21D" "$CERT" | python -c 'import json, sys; d = json.load(sys.stdin); print((d["shards"] + d["rehearsal"] + d["measurements"]) * 3600)') || return 1
  python - "$CERT" "$c" "$u" <<'EOF'
import json, os, sys, time
d, c, u = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
for n, v in (("cap.json", {"cap_h": c}), ("other_used.json", {"cpu_s": u, "at": time.time()})):
    json.dump(v, open(os.path.join(d, n + ".part"), "w")); os.replace(os.path.join(d, n + ".part"), os.path.join(d, n))
EOF
}
pool_alive() {  # the pool started for this cert folder (cert/pool.pid) is running
  local p
  p=$(cat "$CERT/pool.pid" 2> /dev/null) && [ -n "$p" ] && tr '\0' ' ' < "/proc/$p/cmdline" 2> /dev/null | grep -q "cert21\.py pool"
}
pool_capped() {  # 0 when the pool runs no job and a cap keeps back every queued job (state.json at most 5 minutes old)
  python - "$CERT/state.json" <<'EOF'
import json, sys, time
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
sys.exit(0 if time.time() - d["at"] < 300 and not d.get("running") and d.get("queued", 0) > 0 and d.get("cap_blocked") == d.get("queued") else 1)
EOF
}
sec7_file() {  # cert/sec7.json: the cap less the reserve and the admitted term (Section 7); the terms are logged
  local c out prc
  c=$(cap_now) || return 1
  out=$(s21 project "$P21D" "$CERT" "$P16DIR" "$MAN" "$P20D" "$c" "$W0" "$POOL0" SEC7 2>> "$LOG"); prc=$?
  [ $prc -le 1 ] || return 1
  echo "$(date -u +%FT%TZ) sec7: $out" >> "$LOG"
  python - "$CERT" "$c" "$out" <<'EOF'
import json, os, sys, time
d, c, t = sys.argv[1], float(sys.argv[2]), json.loads(sys.argv[3])
v = dict(limit_h=round(c - t["admitted_h"] - t["reserve_h"], 2), at=time.time(), cap_h=c, admitted_h=t["admitted_h"], reserve_h=t["reserve_h"])
json.dump(v, open(os.path.join(d, "sec7.json.part"), "w")); os.replace(os.path.join(d, "sec7.json.part"), os.path.join(d, "sec7.json"))
EOF
}
pool_halted() {  # halt for a pool halt; a sat outcome also alerts the operator for Phase 20 (Section 5)
  local r; r=$(head -c 300 "$CERT/POOL_HALT" 2> /dev/null)
  case "$r" in "sat outcome"*) stop20_alert "the pool: $r";; esac
  halt "the pool halted: $r"
}
pool_stalled() {  # 0 when the pool reports no job for 1 h while jobs wait for disk or memory (state.json fresh)
  python -c 'import json, sys, time; d = json.load(open(sys.argv[1])); sys.exit(0 if time.time() - d["at"] < 300 and d.get("stalled") else 1)' "$CERT/state.json" 2> /dev/null
}
start_pool() {  # start_pool [soft]: soft (the watcher) returns 1 instead of halting
  local soft=${1:-}
  if [ -f "$CERT/POOL_HALT" ]; then [ -n "$soft" ] && return 1; pool_halted; fi
  pool_alive && return 0
  [ -f "$CERT/POOL_DONE" ] && return 0                   # the pool ended normally after END
  if [ -f "$CERT/STOP" ]; then
    [ -n "${STOP_SAID:-}" ] || { say "cert/STOP is in place: the pool is not restarted"; STOP_SAID=1; }
    return 0
  fi
  if ! pool_files; then [ -n "$soft" ] && return 1; halt "the pool's cap files failed"; fi
  local now n
  now=$(date +%s)                                         # at most 4 starts of the pool by this driver within 1 h
  n=$(awk -v d="$$" -v t="$now" '$1 == d && t - $2 < 3600' "$CERT/starts.log" 2> /dev/null | wc -l)
  if [ "$n" -ge 4 ]; then
    { echo "the pool exited $n times within 1 h without its normal end, a halt or a STOP; the tail of pool.out:"; tail -20 "$CERT/pool.out"; } \
      > "$RES/ALERT_E21_POOL_RESTARTS_$(stamp)"
    say "the pool exited $n times within 1 h (results/ALERT_E21_POOL_RESTARTS_*)"
    [ -n "$soft" ] && return 1
    halt "the pool exited $n times within 1 h; operator"
  fi
  echo "$$ $now" >> "$CERT/starts.log"
  P21_CORES="$P21D" P21_CERT_DIR="$CERT" nohup setsid python "$HERE/cert21.py" pool >> "$CERT/pool.out" 2>&1 < /dev/null 8>&- &   # 8>&-: the pool does not hold driver21.lock (amendment 2)
  echo "$!" > "$CERT/pool.pid"
  say "pool started (pid $!)"
}
alert_hits() {  # writes results/ALERT_E21_HITS_<stamp> when the list of HIT files of the budget-137 E21_ folders changes
  local now last
  now=$(ls "$P21D"/E21_*/HIT_*.json 2> /dev/null | grep -v '/E21_TC/' | grep -v '/E21_RH_TC/')
  [ -n "$now" ] || return 0
  last=$(ls "$RES"/ALERT_E21_HITS_* 2> /dev/null | tail -1)
  if [ -z "$last" ] || [ "$now" != "$(cat "$last")" ]; then
    echo "$now" > "$RES/ALERT_E21_HITS_$(stamp)"; say "ALERT: HIT files in E21_ folders ($(echo "$now" | wc -l); results/ALERT_E21_HITS_*)"
  fi
}
watch_once() {  # watch_once NAME I: the checks of the watcher (one round); NAME may be empty (waiting for the pool)
  local name=$1 total c f now                            # I (the caller's round counter) is not used: the rounds are timed
  now=$(date +%s)
  alert_hits
  if [ -f "$CERT/POOL_HALT" ]; then
    [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "pool halt (driver)" > "$name/STOP"; return 1
  fi
  if p20_fault; then
    [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "Phase 20 fault of the shared cegar code (driver)" > "$name/STOP"
    touch "$CERT/STOP"; return 2
  fi
  if [ $(( now - ${T_CAP:-0} )) -ge "$CAPEVERY" ]; then  # every CAPEVERY seconds, whatever the caller's sleep
    T_CAP=$now
    pool_files 2>> "$LOG"
    total=$(used_total 2>> "$LOG"); c=$(cap_now)
    if num "$total" && python -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= float(sys.argv[2]) else 1)' "$total" "$c"; then
      [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "CPU cap (live total $total of $c CPU-h; driver)" > "$name/STOP"
      say "live total $total CPU-h reached the cap $c"
    fi
    if ! pool_alive && [ ! -f "$CERT/POOL_DONE" ] && [ ! -f "$CERT/STOP" ]; then
      say "pool not running; restarted"
      if ! start_pool soft; then
        [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "pool restart failed: a pool halt, its cap files or the restart limit (driver)" > "$name/STOP"
        say "the pool could not be restarted (a pool halt, its cap files or the restart limit)"; return 3
      fi
    fi
    if pool_stalled; then
      [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "pool stalled (driver)" > "$name/STOP"
      say "the pool is stalled: no job for 1 h while jobs wait for disk or memory (cert/ALERT_*_STALLED)"; return 4
    fi
  fi
  if [ $(( now - ${T_MEM:-0} )) -ge "$MEMEVERY" ]; then  # every MEMEVERY seconds
    T_MEM=$now
    f=$(free_gb)
    say "free memory ${f} GiB; our compute processes $(procs) ($(procs_detail)); outside Phase 20 $(procs_outside20); pool $(cat "$CERT/state.json" 2> /dev/null | head -c 400)"
    [ "$f" -lt "$MEM_STOP" ] && echo "free memory ${f} GiB at $(date -u +%FT%TZ)" > "$RES/ALERT_E21_MEMORY_$(stamp)"
    if [ -f "$CERT/SECTION7_GO" ]; then
      if sec7_file; then SEC7_FAILS=0
      else
        SEC7_FAILS=$(( ${SEC7_FAILS:-0} + 1 )); say "the Section 7 limit could not be refreshed ($SEC7_FAILS in a row; cert/sec7.json ages out after 2 h)"
        if [ "$SEC7_FAILS" -ge 2 ]; then              # the second hourly failure: sec7.json is about 2 h old, the pool's Section 7 waits
          echo "the Section 7 limit (summarize21 project SEC7) failed twice in a row at $(date -u +%FT%TZ)" > "$RES/ALERT_E21_SEC7_$(stamp)"
          [ -n "$name" ] && [ ! -f "$name/STOP" ] && echo "Section 7 limit not refreshed (driver)" > "$name/STOP"
          return 5
        fi
      fi
    fi
  fi
  return 0
}
watch_rc() {  # the main loops' reading of watch_once's exit code
  case $1 in 0) ;; 1) pool_halted;; 2) halt "Phase 20 recorded a fault of the shared cegar code";; 3) halt "the pool could not be restarted";;
    4) halt "the pool is stalled (disk or memory); operator";; 5) halt "the Section 7 limit could not be refreshed (results/ALERT_E21_SEC7_*)";;
    *) halt "watch_once exit $1";; esac
}
watcher() {  # background during a pass
  local i=0
  while true; do sleep "$WSLEEP"; i=$(( i + 1 )); watch_once "$1" "$i" || true; done
}
wait_slots() {  # wait_slots NAME W POOL: the block-start conditions of Section 4
  local name=$1 w0=$2 pl=$3 waited=0 w o pr
  while true; do
    w=$(procs); o=$(procs_outside20)
    pr=$(python -c 'import json, sys; print(len(json.load(open(sys.argv[1])).get("running", [])))' "$CERT/state.json" 2> /dev/null || echo 0)
    if [ "$w" -le $(( MAXW - w0 - (pl - pr) )) ] && { ! p20_running || [ "$o" -le $(( OUTSIDE_MAX - w0 - (pl - pr) )) ]; } \
       && [ "$(free_gb)" -ge "$MEM_STOP" ]; then
      say "$name: our compute processes $w ($(procs_detail)), outside Phase 20 $o, pool jobs $pr of $pl; starting with W $w0"; return 0
    fi
    [ $(( waited % 3600 )) -eq 0 ] && say "$name: waiting (our processes $w, outside Phase 20 $o, pool $pr of $pl, free $(free_gb) GiB)"
    sleep "$POLL"; waited=$(( waited + POLL ))
  done
}
unfinished() {  # exit 0 if the question has ERROR or INTERRUPTED final rows or unprocessed sets, 1 if not, 2 on an error
  python - "$P21D/$1" <<'EOF'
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
budget_of() { python -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][sys.argv[2]]["budget"])' "$MAN" "$1"; }
seed_of() { python -c 'import json, sys; s = json.load(open(sys.argv[1]))["files"][sys.argv[2]]["seed"]; print("none" if s is None else s)' "$MAN" "$1"; }
nsets() { local n; n=$(python -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$SETS/$1.json") && num "$n" || return 1; echo "$n"; }
q() {  # q NAME W BUDGET SEED CPUCAP SETFILE POOL
  local name=$1 w=$2 pass=1 resumed=0 rc urc wpid=""
  while true; do
    if [ -e "$name/.lock" ]; then flock "$name/.lock" true; fi
    if [ -f "$name/DONE" ]; then return 0; fi
    if [ -f "$name/STOP" ]; then
      if head -c 7 "$name/STOP" | grep -q '^CPU cap'; then say "$name: stopped at the CPU cap earlier; final"; break; fi
      halt "$name: a STOP not from the cap is in place: $(head -c 300 "$name/STOP") (rename it to STOP.<stamp> to resume)"
    fi
    wait_slots "$name" "$w" "$7"
    say "start $name pass $pass: R 6 $3 $w 5000 - $4 $5 $6 P21_CERT_PENDING=1 pool=$7"
    watcher "$name" 8>&- & wpid=$!
    trap 'kill "$wpid" 2> /dev/null' EXIT
    trap 'kill "$wpid" 2> /dev/null; exit 143' TERM INT HUP
    P21_CERT_PENDING=1 bash run_q14.sh "$name" R 6 "$3" "$w" 5000 - "$4" "$5" "$6" 8>&-; rc=$?
    kill "$wpid" 2> /dev/null; wait "$wpid" 2> /dev/null; trap - EXIT TERM INT HUP; wpid=""
    say "$name pass $pass rc=$rc"
    [ $rc -eq 0 ] || halt "$name: run_q14.sh exit $rc in pass $pass"
    pass=$(( pass + 1 ))
    if [ -f "$name/STOP" ]; then
      if head -c 7 "$name/STOP" | grep -q '^CPU cap'; then say "$name: CPU cap reached; final"; break; fi
      halt "$name: STOP not from the cap: $(head -c 300 "$name/STOP") (rename it to STOP.<stamp> to resume)"
    fi
    PYTHONPATH="$P21D/../phase13_patterns:$PYTHONPATH" unfinished "$name" 2>> "$LOG"; urc=$?
    [ $urc -le 1 ] || halt "$name: the check for unfinished work failed"
    if [ $urc -eq 0 ] && [ $resumed -eq 0 ]; then resumed=1; say "$name: resume pass"; continue; fi
    [ $urc -eq 0 ] && say "$name: work left after the resume pass"
    break
  done
  python "$S13" "$name" >> "$LOG" 2>&1 || halt "$name: summary failed"
  date -u +%FT%TZ > "$name/DONE"
}
capfor() {  # capfor NAME: the phase cap less "used" other than the question's own shards
  local c used own
  c=$(cap_now) || return 1
  used=$(used_total) || return 1
  own=$(python - "$P21D/$1" <<'EOF'
import glob, json, sys
print(round(sum(json.load(open(f))["cpu_s"] for f in glob.glob(sys.argv[1] + "/cpu_*.json")) / 3600, 3))
EOF
) || return 1
  num "$used" && num "$own" || return 1
  python -c 'import sys; print(round(float(sys.argv[1]) - (float(sys.argv[2]) - float(sys.argv[3])), 3))' "$c" "$used" "$own"
}
w_header() {
  python - "$P21D/$1" <<'EOF'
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
runq() {  # runq NAME: one question with its budget, seed and W (W and the pool split by Section 4; kept from the headers once started)
  local name=$1 c n w wh
  [ -f "$P21D/$name/DONE" ] && return 0
  checks; started_check
  split
  n=$(nsets "$name") || halt "set count of $name failed"
  w=$(( n < W0 ? n : W0 ))
  wh=$(w_header "$name" 2>> "$LOG") || halt "$name: its shard headers disagree on W"
  if [ -n "$wh" ]; then [ "$wh" != "$w" ] && say "$name: started with W $wh; kept"; w=$wh; fi
  c=$(capfor "$name") || halt "$name: CPU sum or cap amendment failed"
  num "$c" || halt "$name: CPU cap not numeric: '$c'"
  python -c 'import sys; sys.exit(0 if float(sys.argv[1]) > 0.5 else 1)' "$c" || {
    say "$name: less than 0.5 h of the cap left; not started"; echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$name"; return 1; }
  start_pool
  q "$name" "$w" "$(budget_of "$name")" "$(seed_of "$name")" "$c" "$SETS/$name.json" "$POOL0"
}
report() {
  local f rc
  f="$RES/strata21_$(stamp).json"
  s21 strata "$P14D" "$P17D" "$P20D" "$P16DIR" "$P17DIR" "$MAN20" "$P21D" "$CERT" "$MAN" "$f" >> "$LOG" 2>&1; rc=$?
  alert_hits
  if [ $rc -eq 2 ]; then cp "$f" "$RES/ALERT_E21_SOLVED_$(stamp).json"; say "ALERT: SOLVED rows of support <= 137, HIT files or conflicting rows (results/ALERT_E21_SOLVED_*)"; return 0; fi
  if [ $rc -eq 3 ]; then cp "$f" "$RES/ALERT_E21_HALT_$(stamp).json"; halt "strata report: an invalid SOLVED row, a pool halt, a CTL or C2_Q3 disagreement or a Section 7 veto ($f)"; fi
  [ $rc -eq 5 ] && halt "strata report: an input differs from manifest21 or the copy's limits differ ($f)"
  [ $rc -eq 0 ] || halt "strata report failed (exit $rc)"
  say "report written: $f"
}
stop20_alert() {  # Section 5: a fault of the shared cegar code; the operator writes a hand STOP for Phase 20
  echo "$*: write a hand STOP for Phase 20 (Phase 20 Section 4) and a ledger review entry covering Phases 17, 20 and 21" > "$RES/ALERT_E21_STOP_PHASE20_$(stamp)"
  say "ALERT: $* (results/ALERT_E21_STOP_PHASE20_*)"
}
clean_or_halt() {
  local crc
  s21 cleanq "$P21D" "$1" "$MAN" >> "$LOG" 2>&1; crc=$?
  [ $crc -eq 4 ] && halt "$1's header does not match the registration"
  [ $crc -eq 6 ] && say "$1 is clean except for HIT files (alerted); going on"
  if [ $crc -eq 3 ]; then
    head -c 7 "$P21D/$1/STOP" 2> /dev/null | grep -q '^CPU cap' && say "$1 ended at the CPU cap; its unrun sets are listed 'not run (cap)'" || halt "$1 has missing sets"
  fi
  [ $crc -eq 0 ] || [ $crc -eq 6 ] || [ $crc -eq 3 ] || { report; halt "$1 is not clean (exit $crc); review entry"; }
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
started_check() { ( cd "$HERE" && sha256sum -c --quiet started21 ) >> "$LOG" 2>&1 || halt "a set file differs from started21"; }
checks() {
  pgrep -u "$(id -u)" -f "phase21_cores.*r14c\.py control|r14c\.py control.*phase21_cores" > /dev/null && halt "a controls run of the copy is running"
  bash "$HERE/check_cores21.sh" "$P21D" >> "$LOG" 2>&1 || halt "../phase21_cores differs from the registered instrument or holds other files"
  [ -f "$P21D/controls.json" ] || halt "controls.json of phase21_cores missing"
  ( cd "$P17DIR" && sha256sum -c --quiet pinned17.sha256 ) >> "$LOG" 2>&1 || halt "a file differs from pinned17.sha256"
  ( cd "$HERE" && sha256sum -c --quiet pinned21.sha256 ) >> "$LOG" 2>&1 || halt "a file differs from pinned21.sha256"
  [ "$(sha256sum < "$P13RUN/r14x.py")" = "$(sha256sum < "$P21D/../phase13_patterns/r14x.py")" ] || halt "r14x.py of the Phase 13 run tree differs from this tree's"
  [ -f "$CERT/selftest.json" ] || halt "cert/selftest.json (pinned self-test) missing"
  [ -f "$CERT/POOL_HALT" ] && pool_halted
  p20_fault && halt "Phase 20 recorded a fault of the shared cegar code"
  [ "$(free_gb)" -lt "$MEM_STOP" ] && say "free memory below $MEM_STOP GiB; waiting" && while [ "$(free_gb)" -lt 250 ]; do sleep "$POLL"; done
  return 0
}
wait_pool() {  # wait_pool [--main] [--s MAN S] NAME...: until the pool has ended the jobs of those folders' rows
  local n i=0 lab
  lab=$(echo "$*" | sed -e 's/^--main //' -e 's/^--s [^ ]* \([0-9]*\) \(.*\)$/\2 (S\1)/')
  while true; do
    n=$(s21 pending "$P21D" "$CERT" "$@" 2>> "$LOG") || halt "pending count failed"
    num "$n" || halt "pending count not numeric: '$n'"
    [ "$n" -eq 0 ] && return 0
    if pool_capped; then say "the pool runs no job and a cap keeps back every queued job: $n rows of $lab stay without a certificate (cap)"; return 0; fi
    [ $(( i % 12 )) -eq 0 ] && say "waiting for the pool: $n rows of $lab without an ended job"
    watch_once "" "$i"; watch_rc $?
    pool_alive || start_pool
    sleep "$POLL"; i=$(( i + 1 ))
  done
}
admit() {  # admit NAME...: the blocks an earlier gate admitted (Section 4, the admitted term)
  python - "$RES/admitted.json" "$@" <<'EOF'
import json, os, sys
f = sys.argv[1]
a = json.load(open(f)) if os.path.exists(f) else []
a += [n for n in sys.argv[2:] if n not in a]
json.dump(a, open(f + ".part", "w")); os.replace(f + ".part", f)
EOF
}
gate() {  # gate TARGET: 0 to run, 1 not run (cap); exits 6 for an amendment
  local t=$1 c prc
  c=$(cap_now) || halt "cap amendment unreadable"
  split
  s21 project "$P21D" "$CERT" "$P16DIR" "$MAN" "$P20D" "$c" "$W0" "$POOL0" "$t" >> "$LOG" 2>&1; prc=$?
  [ $prc -le 1 ] || halt "projection of $t failed (exit $prc)"
  [ $prc -eq 0 ] && return 0
  if python -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= float(sys.argv[2]) else 1)' "$c" "$CAP_MAX"; then
    say "$t does not fit the cap of $c CPU-h (the registered maximum); not run (cap)"; echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$t"; return 1
  fi
  echo "$t does not fit the cap of $c CPU-h (projection in driver21.log); an amendment up to $CAP_MAX CPU-h is registered" > "$RES/ALERT_E21_CAP_$(stamp)"
  halt6 "$t does not fit the cap; amendment (results/ALERT_E21_CAP_*)"
}
stratum() {  # stratum S: the reachability rule, the decisions and the gates of the bulk blocks of S (Section 4)
  local s=$1 h first=1 b d und blocks
  case $s in 42) blocks="E21_S42";; 41) blocks="E21_S41";; 40) blocks="E21_S40a E21_S40b E21_S40c";; 39) blocks="E21_S39a E21_S39b E21_S39c E21_S39d E21_S39e E21_S39f";; esac
  wait_pool --s "$MAN" "$s" E21_H
  f="$RES/hard${s}_$(stamp).json"; s21 hard "$P21D" "$CERT" "$MAN" "$s" > "$f" 2>> "$LOG"; hrc=$?
  [ $hrc -eq 3 ] && { stop20_alert "S$s: a known-hard set decided differently from C2_Q3"; report; halt "C2_Q3 mismatch ($f)"; }
  [ $hrc -eq 0 ] || halt "E21_H evaluation of S$s failed (exit $hrc)"
  h=$(python -c 'import json, sys; print(json.load(open(sys.argv[1]))["h"])' "$f")
  say "S$s: E21_H undecided sets h = $h ($f)"
  [ "$h" -gt 0 ] && say "S$s: the statement of S$s and the combined k = 6 statement are out of reach"
  for b in $blocks; do
    [ -f "$P21D/$b/DONE" ] && { first=0; continue; }
    [ -f "$RES/NOT_RUN_CAP_S$s" ] && { echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$b"; continue; }
    [ -f "$RES/NOT_RUN_DECISION_S$s" ] && { echo "$(date -u +%FT%TZ) not run (decision)" > "$RES/NOT_RUN_DECISION_$b"; continue; }
    und=0
    if [ "$first" -eq 0 ]; then
      wait_pool --main $blocks
      und=$(s21 undecided "$P21D" "$CERT" "$MAN" "$s" 2>> "$LOG") && num "$und" || halt "undecided count of S$s failed"
    fi
    if [ "$h" -gt 0 ] || [ "$und" -gt 0 ]; then
      d=$(decision "s${s}_decision"); case $? in
        0) ;; 1) echo "S$s: h = $h, undecided in earlier blocks $und; write s${s}_decision ('run ledger=<entry>' or 'skip ledger=<entry>'; default skip)" > "$RES/ALERT_E21_DECISION_$(stamp)"
               halt6 "S$s needs a recorded decision (h = $h, earlier blocks $und undecided)" ;;
        *) halt "s${s}_decision is not one line 'run ledger=<entry>' or 'skip ledger=<entry>'" ;; esac
      say "S$s: decision in s${s}_decision: $d ($(sha256sum < "$HERE/s${s}_decision" | cut -c1-64))"
      if [ "$d" = skip ]; then echo "$(date -u +%FT%TZ) not run (decision)" > "$RES/NOT_RUN_DECISION_S$s"; echo "$(date -u +%FT%TZ) not run (decision)" > "$RES/NOT_RUN_DECISION_$b"; continue; fi
    fi
    gate "S$s" || { echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_S$s"; echo "$(date -u +%FT%TZ) not run (cap)" > "$RES/NOT_RUN_CAP_$b"; continue; }
    [ "$first" -eq 1 ] && admit $blocks
    first=0
    runq "$b" || { say "$b not started (cap)"; report; continue; }
    clean_or_halt "$b"
    report
    p20_block
  done
}
p20_block() {  # E21_P20 as soon as Phase 20 has ended (Section 7)
  local f
  p20_running && return 0
  [ -f "$P21D/E21_P20/DONE" ] && return 0
  if [ ! -f "$SETS/E21_P20.json" ]; then
    python "$HERE/make_sets21.py" p20 "$P20D" "$P20S" "$SETS" >> "$LOG" 2>&1 || halt "E21_P20's set build failed"
    say "E21_P20 written: $(sha256sum "$SETS/E21_P20.json")"
  fi
  f=$(sha256sum < "$SETS/E21_P20.json" | cut -c1-64)
  grep -Eq "^ledger=[A-Za-z0-9._-]+ $f\$" "$HERE/p20sets_ledger" 2> /dev/null || {
    echo "E21_P20.json has SHA-256 $f; record it in a ledger entry and write p20sets_ledger ('ledger=<entry> $f')" > "$RES/ALERT_E21_P20SETS_$(stamp)"
    halt6 "E21_P20's digest must be in the ledger before it runs"; }
  [ "$(nsets_p20)" -eq 0 ] && { say "E21_P20 is empty"; date -u +%FT%TZ > "$P21D/E21_P20.empty"; return 0; }
  gate E21_P20 || return 0
  admit E21_P20
  runq_p20 || return 0
  clean_or_halt E21_P20
  report
}
nsets_p20() { python -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$SETS/E21_P20.json"; }
runq_p20() {  # E21_P20's set file is written after the pin: its digest is checked against p20sets_ledger, not started21
  local name=E21_P20 c n w
  [ -f "$P21D/$name/DONE" ] && return 0
  checks; split
  n=$(nsets_p20); w=$(( n < W0 ? n : W0 ))
  c=$(capfor "$name") || halt "$name: CPU sum failed"
  start_pool
  q "$name" "$w" 137 none "$c" "$SETS/$name.json" "$POOL0"
}

say "driver start pid=$$ python=$(command -v python) MAXW=$MAXW CAP_H=$CAP_H CAP_MIN=$CAP_MIN CAP_MAX=$CAP_MAX free=$(free_gb)GiB"
checks
if [ -f "$HERE/cap21_amendment" ]; then
  c=$(cap_now) || halt "cap21_amendment is not one line '<cap> ledger=<entry>' with $CAP_MIN <= cap <= $CAP_MAX"
  say "cap amendment in force: $c CPU-h (sha256 $(sha256sum < "$HERE/cap21_amendment" | cut -c1-64))"
fi
say "phase cap in force: $(cap_now) CPU-h"
if [ ! -f "$HERE/started21" ]; then
  ls -d "$P21D"/E21_* > /dev/null 2>&1 && halt "E21_ folders exist before the first start"
  python "$HERE/make_sets21.py" sets "$P14D" "$P17D" "$P16DIR" "$P17DIR" "$C2DIR" "$P20S" "$SETS" >> "$LOG" 2>&1 || halt "the set build failed"
  s21 regress "$P14D" "$P17D" "$P20D" "$P16DIR" "$P17DIR" "$MAN20" "$P21D" "$CERT" "$MAN" "$RES/regress21_$(stamp).json" >> "$LOG" 2>&1 || halt "regression check failed"
  if [ -f "$HERE/rh/sets.sha256" ]; then
    ( cd "$SETS" && sha256sum -c --quiet "$HERE/rh/sets.sha256" ) >> "$LOG" 2>&1 || halt "the set files differ from the rehearsal's (rh/sets.sha256)"
  fi
  ( cd "$HERE" && sha256sum sets21/*.json > started21.part && mv started21.part started21 ) || halt "cannot write started21"
  say "first start: set files written, regression equal (started21)"
else
  started_check
fi
split; start_pool
# TC
runq E21_TC || halt "E21_TC not started"
clean_or_halt E21_TC
f="$RES/tc21_$(stamp).json"; s21 tc "$P21D" "$P16DIR" "$MAN" > "$f" 2>> "$LOG"; trc=$?
[ $trc -eq 4 ] && { cp "$f" "$RES/ALERT_E21_HIT_TC_$(stamp).json"; halt "TC: a scheme of support at most 137 (a hit; $f)"; }
[ $trc -eq 5 ] && { cp "$f" "$RES/ALERT_E21_NEW138_TC_$(stamp).json"; halt "TC: a support-138 scheme off R's pattern (alerted; TC fails; $f)"; }
[ $trc -eq 3 ] && { stop20_alert "TC: a set decided wrongly"; halt "TC: a set decided wrongly ($f)"; }
[ $trc -eq 8 ] && halt "TC: a set left undecided ($f; Phase 21 only)"
[ $trc -eq 0 ] || halt "TC failed (exit $trc; $f)"
say "TC passed ($f)"
# CTL
runq E21_CTL || halt "E21_CTL not started"
clean_or_halt E21_CTL
i=0
while true; do
  f="$RES/ctl21_$(stamp).json"; s21 ctl "$P21D" "$CERT" "$P16DIR" "$MAN" "$P20D" > "$f" 2>> "$LOG"; crc=$?
  [ $crc -eq 3 ] && { stop20_alert "CTL: a disagreement"; report; halt "CTL disagreement ($f); review entry"; }
  [ $crc -eq 2 ] && halt "E21_CTL is unclean ($f)"
  [ $crc -eq 8 ] && { say "CTL inconclusive ($f): no Phase 21 statement until a ledger decision; going on"; break; }
  [ $crc -eq 0 ] && { say "CTL passed ($f)"; break; }
  [ $crc -eq 1 ] || halt "CTL evaluation failed (exit $crc)"
  python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))["can_start"] else 1)' "$f" && { say "CTL can no longer become inconclusive ($f); E21_H starts"; break; }
  watch_once "" "$i"; watch_rc $?
  pool_alive || start_pool
  sleep "$POLL"; i=$(( i + 1 ))
done
# H
if [ ! -f "$P21D/E21_H/DONE" ]; then
  gate E21_H || halt "E21_H does not fit the cap"
  admit E21_H
  runq E21_H || halt "E21_H not started"
fi
clean_or_halt E21_H
report
# the bulk, E21_P20 when Phase 20 has ended
for s in 42 41; do stratum $s; p20_block; done
p20_block
for s in 40 39; do stratum $s; p20_block; done
# CTL's final evaluation (both passes)
wait_pool E21_CTL
f="$RES/ctl21_$(stamp).json"; s21 ctl "$P21D" "$CERT" "$P16DIR" "$MAN" "$P20D" > "$f" 2>> "$LOG"; crc=$?
[ $crc -eq 3 ] && { stop20_alert "CTL: a disagreement"; report; halt "CTL disagreement ($f); review entry"; }
say "CTL final evaluation: exit $crc ($f)"
# Section 7, then Phase 20's undecided sets if Phase 20 ends later
sec7_file || halt "the Section 7 limit failed"
date -u +%FT%TZ > "$CERT/SECTION7_GO"; say "Section 7 started (cert/SECTION7_GO; $(head -c 200 "$CERT/sec7.json"))"
i=0
while p20_running; do say "waiting for Phase 20 to end (E21_P20, Phase 20's closures)"; for _ in $(seq 12); do sleep "$POLL"; i=$(( i + 1 )); watch_once "" "$i"; watch_rc $?; done; done
p20_block
split
wait_pool $(cd "$P21D" && ls -d E21_* 2> /dev/null | tr '\n' ' ')
while [ "$(python -c 'import json, sys; d = json.load(open(sys.argv[1])); r, q = len(d.get("running", [])), d.get("queued", 0); print(0 if r == 0 and q == d.get("cap_blocked", -1) else r + q)' "$CERT/state.json" 2> /dev/null || echo 1)" != 0 ]; do
  i=$(( i + 1 )); watch_once "" "$i"; watch_rc $?; pool_alive || start_pool; sleep "$POLL"; done
date -u +%FT%TZ > "$CERT/END"
while pool_alive || { [ ! -f "$CERT/POOL_DONE" ] && [ ! -f "$CERT/STOP" ]; }; do   # until the pool's normal end (a tail retry first)
  i=$(( i + 1 )); watch_once "" "$i"; watch_rc $?; pool_alive || start_pool; sleep "$POLL"; done
report
say "driver end"
