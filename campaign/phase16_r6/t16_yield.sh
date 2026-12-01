#!/bin/bash
# t16_yield.sh -- runs the driver's own functions (q, watch_yield, wait_slots, alert_e16; text taken unchanged from
# p16_driver.sh, the lines from 'stamp() {' to the line before 'say "driver start') with stubs for the detectors
# (yield_due, workers, unfinished), the instrument (run_q14.sh) and the summary (summarize13.py), in a scratch folder.
# Scenarios: (1) a yield during a pass, rename and second pass; (2) the bound watchdog: one short excess writes no STOP,
# a lasting excess writes one after three checks; (3) a CPU-cap STOP ends the question; (4) a STOP of another kind
# halts with exit 5; (5) one resume pass after unfinished work; (6) alert_e16 writes a new file only when the list grows
# (including a HIT file in E16_XT).
# Prints one line per check and YIELD16_OK at the end if every check passed; exit 1 otherwise.
set -u
HERE0=$(cd "$(dirname "$0")" && pwd -P)
DRV="$HERE0/p16_driver.sh"
W=$(mktemp -d "${TMPDIR:-/tmp}/t16_yield.XXXXXX")
FN="$W/functions.sh"
sed -n '/^stamp() {/,/^say "driver start/p' "$DRV" | sed '$d' > "$FN"
echo "driver sha256 $(sha256sum "$DRV" | cut -c1-64); function lines $(wc -l < "$FN")"
fail=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
mk() {  # scratch tree for one scenario
  local d="$W/$1"; mkdir -p "$d/P14D" "$d/RES"
  cat > "$d/P14D/run_q14.sh" <<'EOF'
#!/bin/bash
# stub instrument: behaviour chosen by the file MODE in the question folder
name=$1; mode=$(cat "$name/MODE" 2>/dev/null); n=$(( $(cat "$name/PASSES" 2>/dev/null || echo 0) + 1 )); echo $n > "$name/PASSES"
case "$mode" in
  wait_stop) for i in $(seq 1 120); do [ -e "$name/STOP" ] && break; sleep 1; done
             if [ -e "$name/STOP" ]; then echo "pass $n saw STOP after ${i}s: $(cat "$name/STOP")" >> "$name/seen"; rm -f "$name/../YIELD" ; echo 32 > "$name/../WORKERS"; echo off > "$name/MODE"; fi ;;
  cap)       echo "CPU cap reached (stub)" > "$name/STOP" ;;
  other)     echo "hand stop (stub)" > "$name/STOP" ;;
  *)         sleep 1 ;;
esac
exit 0
EOF
  echo 'print("summary stub")' > "$d/s13stub.py"
  echo "$d"
}
setup() {  # globals the functions use, then the stubs
  local d=$1
  set +u; source "$FN"; set -u
  export PYTHONPATH="${PYTHONPATH:-}"   # exported by the driver; q() reads it
  LOG="$d/log"; RES="$d/RES"; P14D="$d/P14D"; HERE="$d"; S13="$d/s13stub.py"; P16W=64; MAXW=96
  yield_due() { [ -e "$P14D/YIELD" ]; }
  workers() { cat "$P14D/WORKERS" 2>/dev/null || echo 32; }
  unfinished() { local c=$(( $(cat "$P14D/$1/UNF" 2>/dev/null || echo 0) + 1 )); echo $c > "$P14D/$1/UNF"; [ -e "$P14D/$1/UNF_ONCE" ] && [ $c -eq 1 ] && return 0; return 1; }
  cd "$P14D"
}
command -v python > /dev/null || python() { python3 "$@"; }

# (1) yield during a pass
D=$(mk s1); ( setup "$D"; mkdir T1; echo wait_stop > T1/MODE; ( sleep 8; touch YIELD ) & q T1 stub-args; echo "rc=$?" > "$D/rc" ) ; 
ok "s1 question DONE" "[ -f $D/P14D/T1/DONE ]"
ok "s1 two passes" "[ \"\$(cat $D/P14D/T1/PASSES)\" = 2 ]"
ok "s1 yield text seen by pass 1" "grep -q '^pass 1 saw STOP.*yield: Phase 13 Q4 is DONE' $D/P14D/T1/seen"
ok "s1 STOP renamed" "ls $D/P14D/T1/STOP.yield.* > /dev/null 2>&1 && [ ! -e $D/P14D/T1/STOP ]"
ok "s1 log: yielded, pass 2, summary" "grep -q 'T1: yielded' $D/log && grep -q 'start T1 pass 2' $D/log && grep -q 'T1 summary written' $D/log"

# (2) bound watchdog: a short excess, then a lasting one
D=$(mk s2); ( setup "$D"; mkdir T2; echo wait_stop > T2/MODE
  ( sleep 6; echo 97 > WORKERS; sleep 7; echo 40 > WORKERS; sleep 14; date +%s > "$D/t_excess"; echo 97 > WORKERS ) &
  q T2 stub-args; echo "rc=$?" > "$D/rc" )
ok "s2 question DONE" "[ -f $D/P14D/T2/DONE ]"
ok "s2 STOP from the bound" "grep -q 'three checks in a row (bound 96)' $D/P14D/T2/seen"
ok "s2 no STOP from the short excess" "[ \$(( \$(stat -c %Y $D/P14D/T2/seen) - \$(cat $D/t_excess) )) -ge 10 ]"

# (3) CPU-cap STOP
D=$(mk s3); ( setup "$D"; mkdir T3; echo cap > T3/MODE; q T3 stub-args )
ok "s3 cap ends the question" "[ -f $D/P14D/T3/DONE ] && grep -q 'T3: CPU cap reached' $D/log && [ \"\$(cat $D/P14D/T3/PASSES)\" = 1 ]"

# (4) a STOP of another kind halts
D=$(mk s4); ( setup "$D"; mkdir T4; echo other > T4/MODE; q T4 stub-args ); rc4=$?
ok "s4 exit 5 and HALT" "[ $rc4 -eq 5 ] && grep -q 'HALT: T4: STOP not from the cap or a yield' $D/log && [ ! -f $D/P14D/T4/DONE ]"

# (5) one resume pass
D=$(mk s5); ( setup "$D"; mkdir T5; touch T5/UNF_ONCE; q T5 stub-args )
ok "s5 resume pass then DONE" "grep -q 'T5: resume pass' $D/log && [ \"\$(cat $D/P14D/T5/PASSES)\" = 2 ] && [ -f $D/P14D/T5/DONE ]"

# (6) alert_e16
D=$(mk s6); ( setup "$D"; alert_e16; echo "n0=$(ls "$RES" | grep -c ALERT_E16_)" > "$D/a"; mkdir E16_S30; echo '{}' > E16_S30/HIT_1.json
  alert_e16; sleep 1; alert_e16; echo "n1=$(ls "$RES" | grep -c ALERT_E16_)" >> "$D/a"; sleep 1; echo '{}' > E16_S30/HIT_2.json; alert_e16; echo "n2=$(ls "$RES" | grep -c ALERT_E16_)" >> "$D/a"
  sleep 1; mkdir E16_XT; echo '{}' > E16_XT/HIT_1.json; alert_e16; echo "n3=$(ls "$RES" | grep -c ALERT_E16_)" >> "$D/a" )
ok "s6 alerts 0, 1, 2, 3 (the last from XT)" "[ \"\$(tr '\n' ' ' < $D/a)\" = 'n0=0 n1=1 n2=2 n3=3 ' ]"

cp -r "$W" "$HERE0/results/dev/t16_yield_scratch" 2>/dev/null
[ $fail -eq 0 ] && echo YIELD16_OK || { echo YIELD16_FAILED; exit 1; }
