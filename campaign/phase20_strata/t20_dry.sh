#!/bin/bash
# t20_dry.sh -- dry run of p20_driver.sh in scratch trees (PREREG_phase20.md Section 8; not scored), with stubs for
# run_q14.sh, summarize13, check_cores20.sh, make_sets20.py and summarize20.py.  The driver copy differs from p20_driver.sh
# only in three sed edits: procs() reads a stub file (stub_procs, else 0), free_gb() reads stub_free (else 999) and MEMEVERY
# is 2 s; P20_POLL=1, P20_ENV, P20_P13RUN, P20_P14RUN and P20_OURS point into the scratch tree.  Prints one line per check
# and DRY20_OK if all pass.
set -u
HERE0=$(cd "$(dirname "$0")" && pwd -P)
DRV="$HERE0/p20_driver.sh"
W=$(mktemp -d "${TMPDIR:-/tmp}/t20_dry.XXXXXX")
echo "driver sha256 $(sha256sum "$DRV" | cut -c1-64)"
echo "DIGEST p20_driver.sh $(sha256sum "$DRV" | cut -c1-64)"
echo "DIGEST t20_dry.sh $(sha256sum "$0" | cut -c1-64)"
fail=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
mk() {  # mk NAME: scratch tree W/NAME/campaign/{phase13_patterns,phase14_cores,phase16_r6,phase17_closure,phase17_cores,phase20_cores,phase20_strata}
  local T="$W/$1/campaign" S
  S="$T/phase20_strata"
  mkdir -p "$T/phase13_patterns" "$T/phase14_cores" "$T/phase16_r6" "$T/phase17_closure" "$T/phase17_cores" "$T/phase20_cores" "$S" "$W/$1/p13run" "$W/$1/p14run"
  sed -e 's/^procs() {  #/procs() { cat "$HERE\/stub_procs" 2> \/dev\/null || echo 0; }\nprocs_orig() {  #/' \
      -e 's/^free_gb() {.*/free_gb() { cat "$HERE\/stub_free" 2> \/dev\/null || echo 999; }/' \
      -e 's/^MEMEVERY=.*/MEMEVERY=2/' "$DRV" > "$S/p20_driver.sh"
  echo "R14X" > "$W/$1/p13run/r14x.py"; cp "$W/$1/p13run/r14x.py" "$T/phase13_patterns/r14x.py"
  echo '{"all_ok": true, "code_sha256": "C20"}' > "$T/phase20_cores/controls.json"
  echo "x" > "$T/phase17_closure/summarize17.py"; ( cd "$T/phase17_closure" && sha256sum summarize17.py > pinned17.sha256 )
  cat > "$T/phase20_cores/run_q14.sh" <<'EOF'
#!/bin/bash
# stub: logs its arguments; writes one cpu file (CPU from stub_cpu_<Q> or 3600 s) and a shard header with nshards W (an
# existing header must agree); sleeps stub_sleep_<Q>; STOP "CPU cap" if stub_capped_<Q>, a hand STOP if stub_handstop_<Q>
# (once); a second-solver disagreement note if stub_sd_<Q>; HIT_0.json if stub_hit_<Q>; leaves work (MISSING) while
# stub_left_<Q> counts down; exit 1 if stub_fail_<Q>.
Q=$1; D=../phase20_strata; mkdir -p "$Q"; echo "$*" >> $D/calls.log
[ -f "$D/stub_hit_$Q" ] && echo '{}' > "$Q/HIT_0.json"
if [ -f "$Q/shard_0.jsonl" ]; then grep -q "\"nshards\": $5}" "$Q/shard_0.jsonl" || { echo "header mismatch: nshards" >> "$Q/run.log"; exit 1; }
else echo "{\"header\": true, \"nshards\": $5}" > "$Q/shard_0.jsonl"; fi
[ -f "$D/stub_sd_early_$Q" ] && echo '{"note": "second solver disagrees (stub, early)"}' >> "$Q/shard_0.jsonl"
s=0; [ -f "$D/stub_sleep_$Q" ] && s=$(cat "$D/stub_sleep_$Q"); sleep "$s"
c=3600; [ -f "$D/stub_cpu_$Q" ] && c=$(cat "$D/stub_cpu_$Q")
n=$(ls "$Q"/cpu_*.json 2> /dev/null | wc -l); echo "{\"cpu_s\": $c}" > "$Q/cpu_$n.json"
[ -f "$D/stub_sd_$Q" ] && echo '{"note": "second solver disagrees (stub)"}' >> "$Q/shard_0.jsonl"
rm -f "$Q/MISSING"
if [ -f "$D/stub_left_$Q" ]; then k=$(cat "$D/stub_left_$Q"); if [ "$k" -gt 0 ]; then echo $(( k - 1 )) > "$D/stub_left_$Q"; touch "$Q/MISSING"; fi; fi
[ -f "$D/stub_capped_$Q" ] && echo "CPU cap reached (stub)" > "$Q/STOP"
[ -f "$D/stub_handstop_$Q" ] && { echo "stopped by hand (stub)" > "$Q/STOP"; rm "$D/stub_handstop_$Q"; }
[ -f "$D/stub_mutate_$Q" ] && echo "# changed" >> "$D/summarize20.py"
[ -f "$D/stub_fail_$Q" ] && exit 1
exit 0
EOF
  cat > "$T/phase13_patterns/summarize13.py" <<'EOF'
import os, sys
def summarize(qdir): return {"all": {"status": {"UNSAT": 1}}, "missing_count": 1 if os.path.exists(os.path.join(qdir, "MISSING")) else 0}
if __name__ == "__main__": print('{"summary": "stub"}')
EOF
  cat > "$S/check_cores20.sh" <<'EOF'
#!/bin/bash
HERE=$(cd "$(dirname "$0")" && pwd -P); [ ! -f "$HERE/stub_cores_bad" ]
EOF
  cat > "$S/make_sets20.py" <<'EOF'
import hashlib, json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); outd = sys.argv[6]
open(os.path.join(here, "s20.log"), "a").write("make_sets20 " + " ".join(sys.argv[1:]) + "\n")
if os.path.exists(os.path.join(here, "stub_sets_fail")):
    sys.exit(1)
os.makedirs(outd, exist_ok=True)
files = {}
for i, (n, k, b, sd) in enumerate((("E20_TC", 9, 138, 221), ("E20_CAL", 125, 137, 222), ("E20_S37", 70, 137, 223), ("E20_S38", 5, 137, 224),
                                   ("E20_RH", 5, 137, 225), ("E20_RH_TC", 1, 138, 226))):
    sets = [[0, 1, 2, 3, 4, 100 * i + j] for j in range(k)]
    d = json.dumps(sets); open(os.path.join(outd, n + ".json"), "w").write(d)
    files[n] = dict(sets=k, sha256=hashlib.sha256(d.encode()).hexdigest(), budget=b, seed=sd)
json.dump(dict(files=files, roles={}, known_hard={}), open(os.path.join(outd, "manifest20.json"), "w"))
EOF
  cat > "$S/summarize20.py" <<'EOF'
import glob, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "stub20.json"))) if os.path.exists(os.path.join(here, "stub20.json")) else {}
def used_h(p20d):
    t = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(p20d, "E20_*", "cpu_*.json"))) / 3600
    return {"total": round(t + cfg.get("used_extra", 0), 3)}
if __name__ == "__main__":
    c = sys.argv[1]
    open(os.path.join(here, "s20.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
    if c == "strata":
        open(sys.argv[8], "w").write("{}"); sys.exit(cfg.get("strata", 0))
    if c in ("regress", "tc", "g20"):
        if c == "regress":
            open(sys.argv[8], "w").write("{}")
        print("{}"); sys.exit(cfg.get(c, 0))
    if c == "project":
        sys.exit(cfg.get("project_" + sys.argv[8], 0))
    if c == "undecided":
        print(cfg.get("und_" + sys.argv[4], 0)); sys.exit(0)
    if c == "cleanq":
        print("{}"); sys.exit(cfg.get("cleanq_" + sys.argv[3], 0))
    if c == "interrupted":
        print('{"rows": 0}'); sys.exit(0)
EOF
  ( cd "$S" && sha256sum p20_driver.sh summarize20.py make_sets20.py check_cores20.sh > pinned20.sha256 )
  echo "$T"
}
export P20_POLL=1 P20_ENV=/dev/null
run() {  # run T: the driver of tree T in the foreground (timeout 300 s)
  local B; B=$(dirname "$1")
  ( cd "$1/phase20_strata" && P20_P13RUN="$B/p13run" P20_P14RUN="$B/p14run" P20_C2DIR="$B/p14run/C2_Q3" P20_OURS="$B/" \
      timeout 300 bash p20_driver.sh > drv.out 2>&1; echo $? > rc ); sleep 1
}
L() { cat "$1/phase20_strata/driver20.log" 2> /dev/null; }
rc() { cat "$1/phase20_strata/rc"; }
calls() { cut -d' ' -f1 "$1/phase20_strata/calls.log" 2> /dev/null | tr '\n' ' '; }
cl() { grep -q "^$2" "$1/phase20_strata/calls.log" 2> /dev/null; }
sl() { cat "$1/phase20_strata/s20.log" 2> /dev/null; }
cfg() { echo "$2" > "$1/phase20_strata/stub20.json"; }
st() { touch "$1/phase20_strata/$2"; }
# D1: the whole run
T=$(mk d1); run "$T"
ok "D1 driver end, exit 0" "[ \"\$(rc $T)\" = 0 ] && L $T | tail -1 | grep -q 'driver end'"
ok "D1 block order TC, CAL, S37, S38, once each" "[ \"\$(calls $T)\" = 'E20_TC E20_CAL E20_S37 E20_S38 ' ]"
ok "D1 budget, W = min(64, sets), pattern cap 5000, seed and the cap less the other folders' CPU" \
   "cl $T 'E20_TC R 6 138 9 5000 - 221 8000.0 ' && cl $T 'E20_CAL R 6 137 64 5000 - 222 7999.0 ' && cl $T 'E20_S37 R 6 137 64 5000 - 223 7998.0 ' && cl $T 'E20_S38 R 6 137 5 5000 - 224 7997.0 '"
ok "D1 first start: set build, then the regression, then started20, before any question" \
   "[ \"\$(sl $T | head -2 | cut -d' ' -f1 | tr '\n' ' ')\" = 'make_sets20 regress ' ] && [ -f $T/phase20_strata/started20 ] && L $T | grep -q 'first start: set files written, regression equal'"
ok "D1 gates in order: tc after TC, g20 after CAL, undecided and project before S37 and S38" \
   "[ \"\$(sl $T | grep -v -e '^cleanq' -e '^interrupted' -e '^strata' | cut -d' ' -f1 | tr '\n' ' ')\" = 'make_sets20 regress tc g20 undecided project undecided project ' ]"
ok "D1 the projection uses the cap and the block's W" "sl $T | grep -q '^project .* 8000 64 E20_S37' && sl $T | grep -q '^project .* 8000 5 E20_S38'"
ok "D1 reports after CAL, S37, S38 and at the end; DONE files" "[ \"\$(sl $T | grep -c '^strata ')\" = 4 ] && [ -f $T/phase20_cores/E20_S38/DONE ] && [ -f $T/phase20_cores/E20_TC/DONE ]"
ok "D1 the phase cap and the process count logged" "L $T | grep -q 'phase cap in force: 8000 CPU-h' && L $T | grep -q 'E20_S37: our compute processes 0'"
n1=$(wc -l < "$T/phase20_strata/calls.log"); run "$T"
ok "D2 a restart after the end runs nothing again" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(wc -l < $T/phase20_strata/calls.log)\" = $n1 ]"
# TC and G20 gates
T=$(mk d3); cfg "$T" '{"tc": 3}'; run "$T"
ok "D3 a failed TC halts before CAL" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: TC failed (exit 3' && [ \"\$(calls $T)\" = 'E20_TC ' ]"
T=$(mk d3b); cfg "$T" '{"tc": 4}'; run "$T"
ok "D3b a hit in TC alerts and halts" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase20_strata/results/ALERT_E20_HIT_TC_* > /dev/null 2>&1"
T=$(mk d3c); cfg "$T" '{"tc": 5}'; run "$T"
ok "D3c a support-138 scheme off R's pattern alerts and halts" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase20_strata/results/ALERT_E20_NEW138_TC_* > /dev/null 2>&1"
T=$(mk d4); cfg "$T" '{"g20": 3}'; run "$T"
ok "D4 a G20 disagreement reports, then halts before S37" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: G20 or a C2_Q3 check disagrees' && ! cl $T E20_S37 && [ \"\$(sl $T | tail -1 | cut -d' ' -f1)\" = strata ]"
T=$(mk d4b); cfg "$T" '{"g20": 4}'; run "$T"
ok "D4b a hit in CAL alerts and the driver goes on" "[ \"\$(rc $T)\" = 0 ] && ls $T/phase20_strata/results/ALERT_E20_HIT_CAL_* > /dev/null 2>&1 && cl $T E20_S38"
T=$(mk d4c); cfg "$T" '{"g20": 2}'; run "$T"
ok "D4c an unclean CAL in the G20 evaluation halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E20_CAL is unclean'"
# projection gate and the cap amendment
T=$(mk d5); cfg "$T" '{"project_E20_S37": 1}'; run "$T"
ok "D5 S37 that does not fit halts with exit 6 and an alert, before S37" "[ \"\$(rc $T)\" = 6 ] && ls $T/phase20_strata/results/ALERT_E20_CAP_* > /dev/null 2>&1 && ! cl $T E20_S37"
echo '9000 ledger=P20.cap1' > "$T/phase20_strata/cap20_amendment"; run "$T"
ok "D5 with the amendment at 9,000 a block that still does not fit is 'not run (cap)'; S38 runs" \
   "[ \"\$(rc $T)\" = 0 ] && [ -f $T/phase20_strata/results/NOT_RUN_CAP_E20_S37 ] && ! cl $T E20_S37 && cl $T 'E20_S38 R 6 137 5 5000 - 224 8998.0 ' && L $T | grep -q 'cap amendment in force: 9000 CPU-h'"
T=$(mk d5b); echo '8500 ledger=P20.cap1' > "$T/phase20_strata/cap20_amendment"; run "$T"
ok "D5b an amendment of 8,500 sets the caps" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E20_TC R 6 138 9 5000 - 221 8500.0 ' && sl $T | grep -q '^project .* 8500 64 E20_S37'"
for a in '9000' '5000 ledger=P20.cap1' '9500 ledger=P20.cap1' '8000 ledger=P20 cap1'; do
  T=$(mk "d5c_${a// /_}"); echo "$a" > "$T/phase20_strata/cap20_amendment"; run "$T"
  ok "D5c a malformed, too low or too high amendment ('$a') halts at the start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: cap20_amendment is not one line' && [ ! -f $T/phase20_strata/calls.log ]"
done
# decision gates
T=$(mk d6); cfg "$T" '{"und_h37": 6}'; run "$T"
ok "D6 more than 5 undecided H37 sets: exit 6, an alert, S37 not run" "[ \"\$(rc $T)\" = 6 ] && ls $T/phase20_strata/results/ALERT_E20_DECISION_* > /dev/null 2>&1 && ! cl $T E20_S37 && L $T | grep -q \"S37's statement is out of reach\""
echo 'run ledger=P20.d1' > "$T/phase20_strata/s37_decision"; run "$T"
ok "D6 a recorded 'run' decision runs S37" "[ \"\$(rc $T)\" = 0 ] && cl $T E20_S37 && L $T | grep -q 'E20_S37: decision in s37_decision: run'"
T=$(mk d6b); cfg "$T" '{"und_h37": 6}'; echo 'skip ledger=P20.d1' > "$T/phase20_strata/s37_decision"; run "$T"
ok "D6b a recorded 'skip' lists S37 'not run (decision)'; S38 runs" "[ \"\$(rc $T)\" = 0 ] && ! cl $T E20_S37 && cl $T E20_S38 && [ -f $T/phase20_strata/results/NOT_RUN_DECISION_E20_S37 ]"
T=$(mk d6c); cfg "$T" '{"und_h37": 6}'; echo 'go ahead' > "$T/phase20_strata/s37_decision"; run "$T"
ok "D6c a malformed decision file halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: s37_decision is not one line'"
T=$(mk d6d); cfg "$T" '{"und_h37": 5}'; run "$T"
ok "D6d 5 undecided H37 sets do not need a decision" "[ \"\$(rc $T)\" = 0 ] && cl $T E20_S37"
T=$(mk d7); cfg "$T" '{"und_s38": 26}'; run "$T"
ok "D7 more than 25 undecided sets before S38: exit 6, S37 done, S38 not run" "[ \"\$(rc $T)\" = 6 ] && cl $T E20_S37 && ! cl $T E20_S38"
echo 'skip ledger=P20.d2' > "$T/phase20_strata/s38_decision"; run "$T"
ok "D7 a recorded skip ends the driver with S38 'not run (decision)'" "[ \"\$(rc $T)\" = 0 ] && ! cl $T E20_S38 && [ -f $T/phase20_strata/results/NOT_RUN_DECISION_E20_S38 ] && L $T | tail -1 | grep -q 'driver end'"
# STOP files and resume passes
T=$(mk d8); st "$T" stub_capped_E20_S37; cfg "$T" '{"cleanq_E20_S37": 3}'; run "$T"
ok "D8 a CPU-cap STOP is final for the block (no resume); the unrun sets are 'not run (cap)'; S38 runs" \
   "[ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E20_S37 ' $T/phase20_strata/calls.log)\" = 1 ] && L $T | grep -q 'E20_S37: CPU cap reached; final' && L $T | grep -q 'E20_S37 ended at the CPU cap' && cl $T E20_S38"
T=$(mk d8b); cfg "$T" '{"cleanq_E20_S37": 3}'; run "$T"
ok "D8b missing sets without the cap halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E20_S37 has missing sets'"
T=$(mk d9); st "$T" stub_handstop_E20_S37; run "$T"; r1=$(rc $T)
sed -i 's/"nshards": 64}/"nshards": 50}/' "$T/phase20_cores/E20_S37/shard_0.jsonl"; run "$T"; r2=$(rc $T)
mv "$T/phase20_cores/E20_S37/STOP" "$T/phase20_cores/E20_S37/STOP.20261201"; run "$T"
ok "D9 a hand STOP halts, also at a restart; renamed, the block resumes with the W of its headers" \
   "[ $r1 = 5 ] && [ $r2 = 5 ] && [ \"\$(L $T | grep -c 'STOP not from the cap\\|a STOP not from the cap is in place')\" = 2 ] && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_S37: started with W 50; kept' && cl $T 'E20_S37 R 6 137 50 5000 '"
T=$(mk d10); echo 1 > "$T/phase20_strata/stub_left_E20_TC"; run "$T"
ok "D10 one resume pass after unfinished work" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E20_TC ' $T/phase20_strata/calls.log)\" = 2 ] && L $T | grep -q 'E20_TC: resume pass'"
T=$(mk d10b); echo 2 > "$T/phase20_strata/stub_left_E20_TC"; cfg "$T" '{"cleanq_E20_TC": 3}'; run "$T"
ok "D10b only one resume pass; work left after it is logged and the missing sets halt" "[ \"\$(rc $T)\" = 5 ] && [ \"\$(grep -c '^E20_TC ' $T/phase20_strata/calls.log)\" = 2 ] && L $T | grep -q 'E20_TC: work left after the resume pass'"
T=$(mk d11); st "$T" stub_fail_E20_CAL; run "$T"
ok "D11 a nonzero exit of run_q14.sh halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E20_CAL: run_q14.sh exit 1'"
T=$(mk d12); st "$T" stub_sd_E20_S37; run "$T"; r1=$(rc $T); run "$T"
ok "D12 a second-solver disagreement reports, then halts, also at a restart without another pass" "[ $r1 = 5 ] && [ \"\$(rc $T)\" = 5 ] && [ \"\$(L $T | grep -c 'HALT: E20_S37: a second solver disagreed')\" = 2 ] && [ ! -f $T/phase20_cores/E20_S37/DONE ] && [ \"\$(grep -c '^E20_S37 ' $T/phase20_strata/calls.log)\" = 1 ]"
# process count, memory, HIT files, lock
T=$(mk d13); echo 40 > "$T/phase20_strata/stub_procs"; ( sleep 10; rm -f "$T/phase20_strata/stub_procs" ) & run "$T"; wait
ok "D13 W 64 waits while more than 96 - 64 of our processes run, then runs; W 9 does not wait at 40" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 40' && L $T | grep -q 'E20_CAL: waiting (our compute processes 40' && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d13b); echo 87 > "$T/phase20_strata/stub_procs"; ( sleep 5; echo 32 > "$T/phase20_strata/stub_procs" ) & run "$T"; wait
ok "D13b W 9 starts at 87 processes; W 64 waits until 32" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 87' && L $T | grep -q 'E20_CAL: our compute processes 32'"
T=$(mk d14); echo 150 > "$T/phase20_strata/stub_free"; echo 5 > "$T/phase20_strata/stub_sleep_E20_TC"; run "$T"
ok "D14 free memory below 200 GiB during a pass is logged and alerted" "ls $T/phase20_strata/results/ALERT_E20_MEMORY_* > /dev/null 2>&1 && L $T | grep -q 'free memory 150 GiB'"
T=$(mk d15); st "$T" stub_hit_E20_S37; echo 4 > "$T/phase20_strata/stub_sleep_E20_S37"; cfg "$T" '{"cleanq_E20_S37": 2}'; run "$T"
ok "D15 HIT files of a budget-137 block are alerted during the pass; an unclean block reports and halts" \
   "ls $T/phase20_strata/results/ALERT_E20_HITS_* > /dev/null 2>&1 && grep -q E20_S37/HIT_0.json $T/phase20_strata/results/ALERT_E20_HITS_* && [ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E20_S37 is not clean (exit 2)'"
T=$(mk d15b); cfg "$T" '{"cleanq_E20_CAL": 6}'; run "$T"
ok "D15b clean but HIT files goes on" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_CAL is clean except for HIT files'"
T=$(mk d15c); cfg "$T" '{"cleanq_E20_TC": 4}'; run "$T"
ok "D15c a header mismatch halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: E20_TC's header\""
T=$(mk d16); echo 6 > "$T/phase20_strata/stub_sleep_E20_TC"; run "$T" & sleep 2; run "$T"; r2=$(rc $T); wait
ok "D16 a second driver exits 4 while one runs" "[ $r2 = 4 ] && grep -q 'another p20_driver.sh runs' $T/phase20_strata/drv.out"
# reports
T=$(mk d17); cfg "$T" '{"strata": 2}'; run "$T"
ok "D17 SOLVED rows, HIT files or conflicts in the report alert and the driver goes on" "[ \"\$(rc $T)\" = 0 ] && ls $T/phase20_strata/results/ALERT_E20_SOLVED_* > /dev/null 2>&1"
T=$(mk d17b); cfg "$T" '{"strata": 5}'; run "$T"
ok "D17b a report finding a changed input halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report: an input differs'"
T=$(mk d17c); cfg "$T" '{"strata": 9}'; run "$T"
ok "D17c an error of the report halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report failed (exit 9)'"
# start checks and restarts
T=$(mk d18); mkdir -p "$T/phase20_cores/E20_TC"; run "$T"
ok "D18 E20_ folders before the first start halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E20_ folders exist'"
T=$(mk d19); st "$T" stub_cores_bad; run "$T"
ok "D19 a copy differing from the Phase 17 instrument halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: ../phase20_cores differs'"
T=$(mk d20); echo "# changed" >> "$T/phase20_strata/summarize20.py"; run "$T"
ok "D20 a file differing from pinned20.sha256 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned20.sha256'"
T=$(mk d20b); echo "y" > "$T/phase17_closure/summarize17.py"; run "$T"
ok "D20b a file differing from pinned17.sha256 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned17.sha256'"
T=$(mk d21); echo "R14Y" > "$T/phase13_patterns/r14x.py"; run "$T"
ok "D21 r14x.py differing from the Phase 13 run tree's halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: r14x.py of the Phase 13 run tree differs'"
T=$(mk d22); st "$T" stub_sets_fail; run "$T"
ok "D22 a failed set build halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: the set build failed'"
T=$(mk d23); cfg "$T" '{"regress": 1}'; run "$T"
ok "D23 a regression that is not equal halts before any question" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: regression check failed' && [ ! -f $T/phase20_strata/calls.log ] && [ ! -f $T/phase20_strata/started20 ]"
T=$(mk d24); echo '{"all_ok": true}' > "$T/phase20_cores/controls.json.x"; rm "$T/phase20_cores/controls.json"; run "$T"
ok "D24 a copy without controls.json halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: controls.json of phase20_cores missing'"
T=$(mk d25); cfg "$T" '{"project_E20_S37": 1}'; run "$T"; echo '[[0, 1, 2, 3, 4, 99]]' > "$T/phase20_strata/sets20/E20_S37.json"; run "$T"
ok "D25 a restart with a changed set file halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a set file differs from started20'"
T=$(mk d26); mkdir -p "$T/phase20_strata/rh"; echo 40 > "$T/phase20_strata/rh/w20"; run "$T"
ok "D26 the rehearsal's W (rh/w20) bounds W" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E20_TC R 6 138 9 5000 ' && cl $T 'E20_CAL R 6 137 40 5000 ' && cl $T 'E20_S38 R 6 137 5 5000 '"
T=$(mk d26b); mkdir -p "$T/phase20_strata/rh"; echo 65 > "$T/phase20_strata/rh/w20"; run "$T"
ok "D26b a W outside 1 to 64 in rh/w20 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: rh/w20 is not a W'"
T=$(mk d27); cfg "$T" '{"g20": 7}'; run "$T"
ok "D27 a hit with a disagreement in CAL (g20 exit 7) alerts, reports and halts before S37" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase20_strata/results/ALERT_E20_HIT_CAL_* > /dev/null 2>&1 && ! cl $T E20_S37 && L $T | grep -q 'HALT: G20 or a C2_Q3 check disagrees, or an invalid SOLVED row'"
T=$(mk d28); cfg "$T" '{"strata": 3}'; run "$T"
ok "D28 a report finding an invalid SOLVED row or a second-solver disagreement (exit 3) halts with an alert" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase20_strata/results/ALERT_E20_HALT_* > /dev/null 2>&1 && ! cl $T E20_S37"
T=$(mk d29); st "$T" stub_mutate_E20_TC; run "$T"
ok "D29 a pinned file changed while a block runs halts before the next block" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned20.sha256' && [ \"\$(calls $T)\" = 'E20_TC ' ]"
T=$(mk d30); st "$T" stub_sd_early_E20_S37; echo 4 > "$T/phase20_strata/stub_sleep_E20_S37"; run "$T"
ok "D30 the watcher writes STOP on a second-solver disagreement during the pass; the driver reports and halts" "[ \"\$(rc $T)\" = 5 ] && grep -q 'second solver disagreement (driver)' $T/phase20_cores/E20_S37/STOP && L $T | grep -q 'HALT: E20_S37: a second solver disagreed'"
T=$(mk d31); cfg "$T" '{"used_extra": 7999.6}'; run "$T"
ok "D31 less than 0.5 h of the cap left: the block is not started, listed 'not run (cap)', the driver halts" "[ \"\$(rc $T)\" = 5 ] && [ -f $T/phase20_strata/results/NOT_RUN_CAP_E20_TC ] && ! cl $T E20_TC"
T=$(mk d32); mkdir -p "$T/phase20_strata/rh"; echo "0000000000000000000000000000000000000000000000000000000000000000  E20_TC.json" > "$T/phase20_strata/rh/sets.sha256"; run "$T"
ok "D32 set files differing from the rehearsal's halt at the first start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: the set files differ from the rehearsal's\" && [ ! -f $T/phase20_strata/started20 ]"
# the counting rule of procs() with a fake ps (W9)
F="$W/fakeps"; mkdir -p "$F/bin"
sed -n -e '/^OURS=/p' -e '/^PROGS=/p' -e '/^procs() {/,/^}/p' -e '/^procs_detail() {/,/^}/p' "$DRV" > "$F/fn.sh"
cat > "$F/bin/ps" <<'EOF'
#!/bin/bash
cat <<'LIST'
  101     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py run E20_S37 R 6 137
  102   101 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py cegar
  103     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py run E20_S37 R 6 137
  104   103 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py xcore
  201     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase17_cores/r14c.py run E17_T R 6 137
  202   201 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase17_cores/r14c.py xcore
  301     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P18/q18.py census
  302   301 /ephemeral/sarang/bin/fbp3 --states 3000000
  401     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_strata/cert20.py run
  402   401 /ephemeral/sarang/p20tools/bin/cadical --lrat=true --binary=false -q formula.cnf proof.lrat
  403   401 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_strata/cert20.py cegar 3,5,8,9,14,16
  404   403 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cert/r14c.py cegar
  501     1 /usr/bin/python /home/other/r14c.py run E20_S37
  601     1 awk -v ours=(/data/ruchita-v2/runs/|/ephemeral/sarang/) -v progs=(r14x\.py run |r14c\.py (run|cegar|xcore)|cadical)
LIST
EOF
chmod +x "$F/bin/ps"
n=$(PATH="$F/bin:$PATH" bash -c "source '$F/fn.sh'; procs")
d=$(PATH="$F/bin:$PATH" bash -c "source '$F/fn.sh'; procs_detail")
ok "D33 procs: 2 phase-20 workers with their children, a Phase 17 worker, fbp3 under q18.py, cadical and a cegar step with its child under cert20.py run = 6; not another user's tree, not the awk line" "[ \"$n\" = 6 ]"
ok "D33 procs_detail lists the 6 roots by program" "echo '$d' | grep -q '3 r14c.py run' && echo '$d' | grep -q '1 /fbp3' && echo '$d' | grep -q '1 cadical' && echo '$d' | grep -q '1 cert20.py cegar'"
m1=0; grep -qF 'write("CPU cap %s h reached at %s' "$HERE0/../phase13_patterns/summarize13.py" && m1=1
m2=0; grep -qF -- '--monitor' "$HERE0/../phase20_cores/run_q14.sh" && m2=1
m3=0; grep -qF "grep -q '^CPU cap'" "$DRV" && m3=1
ok "D34 the cap STOP text: the monitor of the pinned summarize13.py writes 'CPU cap ...', run_q14.sh runs it, the driver reads it as final" "[ $m1$m2$m3 = 111 ]"
echo "the three sed edits:"; diff "$DRV" "$W/d1/campaign/phase20_strata/p20_driver.sh" | grep '^>' | head -6
[ $fail -eq 0 ] && echo DRY20_OK || echo DRY20_FAILED
exit $fail
