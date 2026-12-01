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
