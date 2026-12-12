#!/bin/bash
# amend2.sh STEP -- amendment 2 of Phase 21 (the split between shards and pool after Phase 20; PREREG_phase21.md Section 14).
# The amended files wait in /ephemeral/sarang/amend2/ with their SHA-256 in amend2/SHA256SUMS.  Steps, in this order:
#   stopat BLOCK  (background) after phase21_cores/BLOCK/DONE and the driver's 'report written:' line that follows it: if the
#                 driver halts by itself (E21_P20's digest not yet in the ledger), nothing more; if it waits for the pool before
#                 the next block, stop it (SIGKILL of the process of the last 'driver start pid=' line and of its watcher); if a
#                 later block has started, do nothing and say so.
#   stop          check that no Phase 21 driver runs, that Phase 20 has ended, that BLOCK's clean check and report ran and that
#                 no later block (E21_P20, E21_S40b) has a shard file or a running process; write cert/STOP (the pool starts no
#                 job and exits when its running jobs have ended).
#   killpool      30 minutes after stop, if the pool still runs: stop it (a job so ended has no record and runs again).
#   install       only when no driver and no pool runs: keep the first pin and the replaced files in pin_v1/, then install the
#                 amended files (copy to a temporary name, then rename).
#   test          t21_dry.sh, t21_synth.py synth and t21_cert.py on the installed files (tests/dry21.out, synth21.out,
#                 cert21.out), as at the pin.
#   pin           pin21.sh's checks without its not-started guards (no pool; check_cores21.sh of both copies; rehearsal21b and
#                 the self-test ok; the four test outputs end in their OK line, have no FAIL line and at least two DIGEST
#                 lines, each naming the installed file); write pinned21.sha256 again from pin_v1's file list; verify it.
#   start         verify the pin; remove cert/STOP; start the driver (detached, nice 19, as on 6 December), which starts the pool.
# Two cases (code review B8): (1) on the kill path (Phase 20 still running at BLOCK's report) E21_P20.json does not exist yet;
# the restarted driver builds it at its first p20_block and halts once more for the ledger digest (exit 6): record it, write
# p20sets_ledger and start the driver again (the pool, started with 8>&-, keeps running across that halt).  (2) If the report
# after BLOCK exits 2 (a SOLVED row of support <= 137 or HIT files), report() alerts and logs no 'report written:' line, so
# stopat waits and stop refuses: such an event is handled by hand first (Section 6), not by this script.
set -u
C=/data/ruchita-v2/runs/P15_lib_20261122/campaign; S=/ephemeral/sarang/amend2; P21=$C/phase21_cert
set +u; source /ephemeral/sarang/env.sh > /dev/null 2>&1; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib
say() { echo "$(date -u +%FT%TZ) amend2 $*"; }
d21() { pgrep -u "$(id -u)" -f '^(/usr)?(/bin/)?bash ([^ ]*/)?p21_driver\.sh( |$)'; }
pool() { pgrep -u "$(id -u)" -f 'phase21_cert/cert21\.py pool'; }
p20_ended() { [ "$(tail -n 1 "$C/phase20_strata/driver20.log" | cut -d' ' -f2-)" = "driver end" ]; }
okout() {
  [ "$(tail -n 1 "$P21/tests/$1.out")" = "$2" ] || { say "tests/$1.out does not end in $2"; return 1; }
  ! grep -q '^FAIL' "$P21/tests/$1.out" || { say "tests/$1.out has a FAIL line"; return 1; }
  [ "$(grep -c '^DIGEST ' "$P21/tests/$1.out")" -ge 2 ] || { say "tests/$1.out has no DIGEST lines"; return 1; }
  grep '^DIGEST ' "$P21/tests/$1.out" | while read -r _ f h; do
    [ "$(cd "$P21" && sha256sum "$f" | cut -c1-64)" = "$h" ] || { say "tests/$1.out was made with another $f"; exit 1; }; done
}
MAP="p21_driver.sh cert21.py t21_dry.sh PREREG_phase21.md"
case "${1:-}" in
stopat)
  B=$2; echo $$ > "$S/stopat.pid"; say "stopat $B: waiting for $C/phase21_cores/$B/DONE"
  while [ ! -f "$C/phase21_cores/$B/DONE" ]; do sleep 2; done
  t0=$(cat "$C/phase21_cores/$B/DONE"); say "$B/DONE $t0; waiting for the report"
  while ! awk -v t="$t0" '$1 ~ /^20[0-9][0-9]-/ && $1 >= t && /report written:/' "$P21/driver21.log" | grep -q .; do
    [ -n "$(d21)" ] || { say "the driver ended before the report: $(tail -n 2 "$P21/driver21.log" | cut -c1-200)"; exit 1; }; sleep 2; done
  say "report written after $B"
  while true; do
    if [ -z "$(d21)" ]; then say "the driver stopped by itself: $(tail -n 2 "$P21/driver21.log" | cut -c1-250)"; exit 0; fi
    last=$(awk -v t="$t0" '$1 ~ /^20[0-9][0-9]-/ && $1 >= t && /waiting for the pool|: waiting \(|start E21_|HALT|report written/' "$P21/driver21.log" | tail -n 1)
    if awk -v t="$t0" '$1 ~ /^20[0-9][0-9]-/ && $1 >= t && /start E21_(P20|S40b) pass/' "$P21/driver21.log" | grep -q .; then say "a later block started: no stop"; exit 1; fi
    if echo "$last" | grep -Eq 'waiting for the pool|E21_S40b: waiting'; then
      main=$(grep -o 'driver start pid=[0-9]*' "$P21/driver21.log" | tail -1 | cut -d= -f2)
      ps -p "$main" -o args= | grep -q 'p21_driver\.sh' || { say "pid $main is not a running p21_driver.sh"; exit 1; }
      kids=$(ps --ppid "$main" -o pid=,args= | awk '/p21_driver\.sh/ {print $1}' | tr '\n' ' ')
      kill -KILL $main $kids; sleep 1
      say "driver $main [$kids] stopped while waiting ($(echo "$last" | cut -c1-160)); drivers left [$(d21 | tr '\n' ' ')]"; exit 0
    fi
    sleep 2
  done
  ;;
stop)
  [ -z "$(d21)" ] || { say "a Phase 21 driver runs: $(d21 | tr '\n' ' ')"; exit 1; }
  p20_ended || { say "Phase 20 has not ended"; exit 1; }
  B=${2:-E21_S40a}; t0=$(cat "$C/phase21_cores/$B/DONE" 2> /dev/null) || { say "no $B/DONE"; exit 1; }
  awk -v t="$t0" '$1 ~ /^20[0-9][0-9]-/ && $1 >= t && /report written:/' "$P21/driver21.log" | grep -q . || { say "no report after $B/DONE"; exit 1; }
  ! grep -q "HALT: $B" "$P21/driver21.log" || { say "the driver halted on $B: $(grep "HALT: $B" "$P21/driver21.log" | tail -1)"; exit 1; }
  for q in E21_P20 E21_S40b; do ! ls "$C/phase21_cores/$q"/shard_*.jsonl > /dev/null 2>&1 || { say "$q has shard files"; exit 1; }; done
  ! pgrep -u "$(id -u)" -f "phase21_cores/r14c\.py run|run_q14\.sh E21_" > /dev/null || { say "a Phase 21 shard or run_q14.sh runs"; exit 1; }
  ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) || { say "staged files do not match SHA256SUMS"; exit 1; }
  [ -f "$P21/cert/STOP" ] || echo "$(date -u +%FT%TZ) operator: amendment 2 (PREREG_phase21.md Section 14)" > "$P21/cert/STOP"
  say "cert/STOP: $(cat "$P21/cert/STOP"); pool [$(pool | tr '\n' ' ')]; state $(head -c 300 "$P21/cert/state.json")"
  ;;
killpool)
  p=$(pool | tr '\n' ' '); say "pool [$p]; state $(head -c 400 "$P21/cert/state.json")"
  [ -n "$p" ] && kill -TERM $p; sleep 10; say "after: pool [$(pool | tr '\n' ' ')]"
  ;;
install)
  [ -z "$(d21)" ] && [ -z "$(pool)" ] || { say "a driver or the pool runs: [$(d21)] [$(pool)]"; exit 1; }
  ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) || { say "staged files do not match SHA256SUMS"; exit 1; }
  [ ! -e "$P21/pin_v1" ] || { say "$P21/pin_v1 exists"; exit 1; }
  mkdir -p "$P21/pin_v1/tests"
  cp -p "$P21/pinned21.sha256" "$P21/p21_driver.sh" "$P21/cert21.py" "$P21/t21_dry.sh" "$P21/PREREG_phase21.md" "$P21/pin_v1/"
  cp -p "$P21/tests/dry21.out" "$P21/tests/synth21.out" "$P21/tests/cert21.out" "$P21/pin_v1/tests/"
  for f in $MAP; do cp "$S/$f" "$P21/$f.tmp" && mv "$P21/$f.tmp" "$P21/$f" || { say "install of $f failed"; exit 1; }; done
  for f in $MAP; do echo "  $(sha256sum < "$P21/$f" | cut -c1-16) $f (was $(sha256sum < "$P21/pin_v1/$f" | cut -c1-16))"; done
  say "installed"
  ;;
test)
  ( cd "$P21" && nice -n 19 bash t21_dry.sh > tests/dry21.out 2>&1 ) &
  ( cd "$P21" && nice -n 19 python t21_synth.py synth /ephemeral/sarang/p21test/sets21b > tests/synth21.out 2>&1 ) &
  ( cd "$P21" && nice -n 19 python t21_cert.py > tests/cert21.out 2>&1 ) &
  wait
  for f in dry21 synth21 cert21; do say "$f: $(grep -c '^PASS' "$P21/tests/$f.out") PASS, $(grep -c '^FAIL' "$P21/tests/$f.out") FAIL, last: $(tail -1 "$P21/tests/$f.out")"; done
  ;;
pin)
  [ -z "$(pool)" ] || { say "a pool runs"; exit 1; }
  ( cd "$P21" && bash check_cores21.sh ../phase21_cores && bash check_cores21.sh ../phase21_rehearsal ) > /dev/null 2>&1 || { say "check_cores21 failed"; exit 1; }
  python3 -c 'import json, sys; sys.exit(0 if all(json.load(open(f))["ok"] for f in sys.argv[1:]) else 1)' \
    "$P21/rh/rehearsal21b.json" "$P21/cert/selftest.json" || { say "rehearsal21b or the self-test is not ok"; exit 1; }
  for x in "synth21 T21_SYNTH_OK" "real21 T21_REAL_OK" "dry21 DRY21_OK" "cert21 CERT21_OK"; do set -- $x; okout "$1" "$2" || exit 1; done
  ( cd "$P21" && awk '{print $2}' pin_v1/pinned21.sha256 | xargs sha256sum > pinned21.sha256.tmp && mv pinned21.sha256.tmp pinned21.sha256 && sha256sum -c --quiet pinned21.sha256 ) || { say "pin failed"; exit 1; }
  echo "pinned21.sha256 v2 $(sha256sum "$P21/pinned21.sha256" | cut -c1-64) ($(wc -l < "$P21/pinned21.sha256") files); v1 $(sha256sum "$P21/pin_v1/pinned21.sha256" | cut -c1-64); changed:"
  diff <(sort -k2 "$P21/pin_v1/pinned21.sha256") <(sort -k2 "$P21/pinned21.sha256") | grep '^>' | sed 's/^> /  /'
  say "pinned21 written"
  ;;
start)
  [ -z "$(d21)" ] && [ -z "$(pool)" ] || { say "a driver or the pool runs"; exit 1; }
  ( cd "$P21" && sha256sum -c --quiet pinned21.sha256 ) || { say "the pin does not verify"; exit 1; }
  rm -f "$P21/cert/STOP"
  ( cd "$P21" && nohup setsid nice -n 19 bash "$P21/p21_driver.sh" >> /ephemeral/sarang/p21_driver.out 2>&1 < /dev/null & )
  sleep 45
  say "driver [$(d21 | tr '\n' ' ')] pool [$(pool | tr '\n' ' ')]"; tail -n 8 "$P21/driver21.log" | cut -c1-220
  ;;
*) echo "usage: amend2.sh stopat BLOCK|stop [BLOCK]|killpool|install|test|pin|start"; exit 2 ;;
esac
