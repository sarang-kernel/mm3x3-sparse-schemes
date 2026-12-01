#!/bin/bash
# t17_dry.sh -- dry run of p17_driver.sh in scratch trees, with stubs for run_q14.sh, r14c.py, summarize13, check_cores17.sh,
# make_sets17.py and summarize17.py (Phase 17, not scored).  The driver copy differs from p17_driver.sh only in four sed
# edits: workers() returns 0, runs() tests a flag file (stub_running_<name>) instead of the process list, POLL is 1 s and
# P13RUN points to a scratch folder outside the tree.  Prints one line per check and DRY17_OK if all pass.
set -u
HERE0=$(cd "$(dirname "$0")" && pwd -P)
DRV="$HERE0/p17_driver.sh"
W=$(mktemp -d "${TMPDIR:-/tmp}/t17_dry.XXXXXX")
echo "driver sha256 $(sha256sum "$DRV" | cut -c1-64)"
fail=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
mk() {  # mk NAME: scratch tree W/NAME/campaign/{phase13_patterns,phase14_cores,phase16_r6,phase17_cores,phase17_closure}
  local T="$W/$1/campaign"
  mkdir -p "$T/phase13_patterns" "$T/phase14_cores/E16_T" "$T/phase16_r6/sets16" "$T/phase17_cores" "$T/phase17_closure/pilot"
  echo "2026-11-27T00:00:00Z driver end" > "$T/phase16_r6/driver16.log"
  echo '{"m": 16}' > "$T/phase16_r6/sets16/manifest16.json"; echo snapshot > "$T/phase16_r6/q3snap.json.gz"
  echo '{"header": true}' > "$T/phase14_cores/E16_T/shard_0.jsonl"
  ( cd "$T/phase16_r6" && sha256sum sets16/manifest16.json > pinned16.sha256 && sha256sum q3snap.json.gz > started16 )
  sed -e 's/^workers() {  #/workers() { echo 0; }\nworkers_orig() {  #/' \
      -e 's/^runs() {.*/runs() { [ -f "$HERE\/stub_running_$1" ]; }/' \
      -e 's/^POLL=.*/POLL=1/' \
      -e "s#^P13RUN=.*#P13RUN=$W/$1/p13run#" "$DRV" > "$T/phase17_closure/p17_driver.sh"
  mkdir -p "$W/$1/p13run"; echo "R14X" > "$W/$1/p13run/r14x.py"; cp "$W/$1/p13run/r14x.py" "$T/phase13_patterns/r14x.py"
  printf 'import sys\nif sys.argv[1] == "code_sha": print("C17")\n' > "$T/phase17_cores/r14c.py"
  echo '{"all_ok": true, "code_sha256": "C17"}' > "$T/phase17_cores/controls.json"
  cat > "$T/phase17_cores/run_q14.sh" <<'EOF'
#!/bin/bash
# stub: logs its arguments, writes one cpu file (CPU from ../phase17_closure/stub_cpu_<Q> or 1 h); STOP "CPU cap" if
# stub_capped_<Q>; exit 1 if stub_fail_<Q>; sleeps stub_sleep_<Q> seconds (E17_V1: 5 s by default; it runs in the background)
Q=$1; mkdir -p "$Q"; echo "$*" >> ../phase17_closure/calls.log
s=0; [ "$Q" = E17_V1 ] && s=5; [ -f "../phase17_closure/stub_sleep_$Q" ] && s=$(cat "../phase17_closure/stub_sleep_$Q")
sleep "$s"
c=3600; [ -f "../phase17_closure/stub_cpu_$Q" ] && c=$(cat "../phase17_closure/stub_cpu_$Q")
echo "{\"cpu_s\": $c}" > "$Q/cpu_0.json"
if [ -f "$Q/shard_0.jsonl" ]; then grep -q "\"nshards\": $5}" "$Q/shard_0.jsonl" || { echo "header mismatch: nshards" >> "$Q/run.log"; exit 1; }
else echo "{\"header\": true, \"nshards\": $5}" > "$Q/shard_0.jsonl"; fi
[ -f "../phase17_closure/stub_sd_$Q" ] && echo '{"note": "second solver disagrees (stub)"}' >> "$Q/shard_0.jsonl"
[ -f "../phase17_closure/stub_capped_$Q" ] && echo "CPU cap reached (stub)" > "$Q/STOP"
[ -f "../phase17_closure/stub_fail_$Q" ] && exit 1
exit 0
EOF
  cat > "$T/phase13_patterns/summarize13.py" <<'EOF'
import sys
def summarize(qdir): return {"all": {"status": {"UNSAT": 1}}, "missing_count": 0}
if __name__ == "__main__": print('{"summary": "stub"}')
EOF
  cat > "$T/phase17_closure/check_cores17.sh" <<'EOF'
#!/bin/bash
HERE=$(cd "$(dirname "$0")" && pwd -P); [ ! -f "$HERE/stub_cores_bad" ]
EOF
  cat > "$T/phase17_closure/make_sets17.py" <<'EOF'
import glob, hashlib, json, os, sys
p14d, p16, outd = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(here, "stub_sets_fail")):
    sys.exit(1)
os.makedirs(outd, exist_ok=True)
names = {"E17_V1": 0 if os.path.exists(os.path.join(here, "stub_nv1_0")) else 11, "E17_V2": 10, "E17_T": 86}
names.update({f"E17_S{s}": (5 if s in (35, 36, 37) else 0) for s in range(27, 38)})
if os.path.exists(os.path.join(here, "stub_big_S35")):
    names["E17_S35"] = 70
files, rsn, blocks = {}, {}, {}
for n, k in names.items():
    sets = [[0, 1, 2, 3, 4, 5 + i + 100 * len(files)] for i in range(k)]
    data = json.dumps(sets); open(os.path.join(outd, n + ".json"), "w").write(data)
    files[n] = dict(sets=k, sha256=hashlib.sha256(data.encode()).hexdigest())
    if n not in ("E17_V1", "E17_V2"):
        rsn.update({",".join(map(str, F)): "second_solver_timeout" for F in sets})
        inc = os.path.exists(os.path.join(here, "stub_incompl_" + n))
        blocks[n] = dict(sets=k, completable=not inc, undecided_outside_c17=3 if inc else 0)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
shards = {os.path.relpath(f, p14d): sha(f) for f in glob.glob(os.path.join(p14d, "E16_*", "shard_*.jsonl"))}
json.dump(dict(reasons=["second_solver_timeout", "cegar_time_limit_6000_s", "cegar_timeout_7200_s"],
               phase16_manifest_sha256=sha(os.path.join(p16, "sets16", "manifest16.json")), q3_snapshot_sha256=sha(os.path.join(p16, "q3snap.json.gz")),
               files=files, blocks=blocks, v1_rows=[{}] * names["E17_V1"], v2_rows=[{}] * 10, c17_reason=rsn, c17_sets=len(rsn), phase16_shards=shards),
          open(os.path.join(outd, "manifest17.json"), "w"))
EOF
  cat > "$T/phase17_closure/summarize17.py" <<'EOF'
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "stub17.json"))) if os.path.exists(os.path.join(here, "stub17.json")) else {}
c = sys.argv[1]
open(os.path.join(here, "s17.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
if c == "strata":
    open(sys.argv[6], "w").write("{}"); sys.exit(cfg.get("strata", 0))
if c == "v1" and sys.argv[-1] == "--partial":
    print("{}"); sys.exit(cfg.get("v1p", 0))
if c in ("v1", "v2", "pilot", "regress"):
    print("{}"); sys.exit(cfg.get(c, 0))
if c == "project":
    sys.exit(cfg.get("project_" + sys.argv[7], 0))
if c == "cleanq":
    print("{}"); sys.exit(cfg.get("cleanq_" + sys.argv[3], 0))
if c == "interrupted":
    print('{"rows": 0}'); sys.exit(0)
EOF
  echo '{"header": true}' > "$T/phase17_closure/pilot/E17_P_rows.jsonl"
  ( cd "$T/phase17_closure" && sha256sum p17_driver.sh summarize17.py make_sets17.py check_cores17.sh pilot/E17_P_rows.jsonl > pinned17.sha256 )
  echo "$T"
}
run() { ( cd "$1/phase17_closure" && timeout 300 bash p17_driver.sh > drv.out 2>&1; echo $? > rc ); sleep 4; }
L() { cat "$1/phase17_closure/driver17.log" 2>/dev/null; }
rc() { cat "$1/phase17_closure/rc"; }
calls() { cut -d' ' -f1 "$1/phase17_closure/calls.log" 2>/dev/null | sort | tr '\n' ' '; }
first() { head -1 "$1/phase17_closure/calls.log" | cut -d' ' -f1; }
cl() { grep -q "^$2" "$1/phase17_closure/calls.log"; }
# D1
T=$(mk d1); run "$T"
ok "D1 driver end, exit 0" "[ \"\$(rc $T)\" = 0 ] && L $T | tail -1 | grep -q 'driver end'"
ok "D1 questions: V2 first, then V1 and the blocks" "[ \"\$(first $T)\" = E17_V2 ] && [ \"\$(calls $T)\" = 'E17_S35 E17_S36 E17_S37 E17_T E17_V1 E17_V2 ' ]"
ok "D1 W, pattern cap, seeds and caps: V2 10/172/2100, V1 11/173/400, T 53/174/2099, S35 5/183/2098" "cl $T 'E17_V2 R 6 137 10 5000 - 172 2100' && cl $T 'E17_V1 R 6 137 11 5000 - 173 400' && cl $T 'E17_T R 6 137 53 5000 - 174 2099' && cl $T 'E17_S35 R 6 137 5 5000 - 183 2098'"
ok "D1 regression check at the first start, before E17_V2" "grep -q '^regress ' $T/phase17_closure/s17.log && grep -q 'regression check equal' $T/phase17_closure/driver17.log"
ok "D1 gates: v2 before the blocks; one V1 evaluation (in the background) and a V1 check of the rows so far before each run block" "[ \"\$(grep -n '^v2 ' $T/phase17_closure/s17.log | cut -d: -f1)\" -lt \"\$(grep -n '^project ' $T/phase17_closure/s17.log | head -1 | cut -d: -f1)\" ] && [ \"\$(grep -c '^v1 .*json\$' $T/phase17_closure/s17.log)\" = 1 ] && [ \"\$(grep -c '^v1 .*--partial\$' $T/phase17_closure/s17.log)\" -ge 1 ] && L $T | grep -q 'E17_V1 evaluated in the background: exit 0' && [ -f $T/phase17_cores/E17_V1/V1RC ]"
ok "D1 pilot comparison after E17_T's cleanq and before its report" "p=\$(grep -n '^pilot ' $T/phase17_closure/s17.log | cut -d: -f1); c=\$(grep -n 'cleanq .* E17_T ' $T/phase17_closure/s17.log | cut -d: -f1); s=\$(grep -n '^strata ' $T/phase17_closure/s17.log | head -1 | cut -d: -f1); [ \$p -gt \$c ] && [ \$p -lt \$s ]"
ok "D1 projection with the cap less V1's and the block's W" "grep -q '^project .* 2100.0 53 E17_T' $T/phase17_closure/s17.log && [ \"\$(grep -c '^project ' $T/phase17_closure/s17.log)\" = 4 ]"
ok "D1 started17 written, DONE files" "[ -f $T/phase17_closure/started17 ] && [ -f $T/phase17_cores/E17_T/DONE ] && [ -f $T/phase17_cores/E17_V1/DONE ]"
ok "D1 INTERRUPTED CPU logged after each pass" "grep -q 'INTERRUPTED and ERROR rows so far' $T/phase17_closure/driver17.log"
n1=$(wc -l < "$T/phase17_closure/calls.log"); run "$T"
ok "D19 restart after the end runs nothing again" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(wc -l < $T/phase17_closure/calls.log)\" = $n1 ]"
# V2 gate
T=$(mk d2); echo '{"v2": 3}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D2 V2 disagreement halts before V1 and C17" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: V2: a status disagreement' && [ \"\$(calls $T)\" = 'E17_V2 ' ]"
T=$(mk d3); echo '{"v2": 2}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D3 V2 with too few decided sets halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: V2: unclean folder, missing sets or too few'"
T=$(mk d4); echo '{"v2": 4}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D4 a hit in V2 alerts and halts" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase17_closure/results/ALERT_E17_HIT_V2_* > /dev/null 2>&1"
# gates of the blocks
T=$(mk d5); echo '{"project_E17_S37": 1}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D5 S37 (not committed) that does not fit is skipped" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(calls $T)\" = 'E17_S35 E17_S36 E17_T E17_V1 E17_V2 ' ] && L $T | grep -q 'E17_S37 does not fit'"
T=$(mk d5b); echo '{"project_E17_S36": 1}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D5b a committed block that does not fit halts with exit 6 and an alert" "[ \"\$(rc $T)\" = 6 ] && ls $T/phase17_closure/results/ALERT_E17_CAP_* > /dev/null 2>&1 && ! cl $T 'E17_S36 '"
T=$(mk d5c); echo '3000 ledger=P17.cap1' > "$T/phase17_closure/cap17_amendment"; run "$T"
ok "D5c a registered cap amendment sets the gate's cap; its content and digest are logged" "[ \"\$(rc $T)\" = 0 ] && grep -q '^project .* 2600.0 53 E17_T' $T/phase17_closure/s17.log && cl $T 'E17_V2 R 6 137 10 5000 - 172 2600' && L $T | grep -q \"cap amendment in force: 3000 CPU-h ('3000 ledger=P17.cap1 ', sha256 \""
for a in '3000' '2000 ledger=P17.cap1' '5000 ledger=P17.cap1' '3000 ledger=P17 cap1'; do
  T=$(mk "d5d_${a// /_}"); echo "$a" > "$T/phase17_closure/cap17_amendment"; run "$T"
  ok "D5d a malformed, lowered or too high amendment ('$a') halts at the start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: cap17_amendment is not one line' && [ ! -f $T/phase17_closure/calls.log ]"
done
T=$(mk d24); touch "$T/phase17_closure/stub_incompl_E17_S36" "$T/phase17_closure/stub_incompl_E17_S37"; run "$T"
ok "D24 a block whose stratum cannot complete: committed (S36) runs, not committed (S37) is skipped" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E17_S36 ' && ! cl $T E17_S37 && L $T | grep -q 'E17_S36: its stratum cannot complete .*a committed block, run' && L $T | grep -q 'E17_S37: its stratum cannot complete .*skipped'"
# start checks
T=$(mk d6); mkdir -p "$T/phase17_cores/E17_V2"; run "$T"
ok "D6 E17_ folders before the first start halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E17_ folders exist'"
T=$(mk d7); touch "$T/phase17_closure/stub_cores_bad"; run "$T"
ok "D7 a copy differing from the pinned instrument halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: ../phase17_cores differs'"
T=$(mk d8); echo "2026-11-27T00:00:00Z HALT: something" > "$T/phase16_r6/driver16.log"; run "$T"
ok "D8 Phase 16 not ended with driver end halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: Phase 16's driver did not end\""
T=$(mk d11); echo "# changed" >> "$T/phase17_closure/summarize17.py"; run "$T"
ok "D11 a file differing from pinned17.sha256 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned17.sha256'"
T=$(mk d25); echo changed > "$T/phase16_r6/q3snap.json.gz"; ( cd "$T/phase16_r6" && sha256sum sets16/manifest16.json > pinned16.sha256 ); run "$T"
ok "D25 Phase 16's started16 not verifying halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: a file differs from Phase 16's\""
T=$(mk d15); touch "$T/phase17_closure/stub_sets_fail"; run "$T"
ok "D15 a failed set build halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: the set build failed'"
T=$(mk d20); echo '{"regress": 1}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D20 a regression check that is not equal halts before any question" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: regression check' && [ ! -f $T/phase17_closure/calls.log ]"
T=$(mk d16); touch "$T/phase17_closure/stub_running_p14_driver.sh"; ( sleep 4; rm -f "$T/phase17_closure/stub_running_p14_driver.sh" ) & run "$T"; wait
ok "D16 waits while Phase 14's driver runs, then runs" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q \"waiting for Phase 16's and Phase 14's drivers\" && L $T | grep -q 'driver end'"
T=$(mk d17); echo '{"all_ok": true, "code_sha256": "OLD"}' > "$T/phase17_cores/controls.json"; run "$T"
ok "D17 stale controls halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: controls.json of phase17_cores'"
# restarts
T=$(mk d10); run "$T"; echo '[[0, 1, 2, 3, 4, 99]]' > "$T/phase17_closure/sets17/E17_T.json"; run "$T"
ok "D10 restart with a changed set file halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a set file differs from started17'"
T=$(mk d21); run "$T"; echo '{"header": 2}' > "$T/phase14_cores/E16_T/shard_0.jsonl"; run "$T"
ok "D21 a Phase 16 shard file changed since the first start halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: set files differ from the manifest, or the manifest from Phase 16'"
# alerts, pilot, headers, caps, report
T=$(mk d9); echo '{"strata": 2}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D9 SOLVED rows or HIT files alert and the driver goes on" "[ \"\$(rc $T)\" = 0 ] && ls $T/phase17_closure/results/ALERT_E17_SOLVED_* > /dev/null 2>&1"
T=$(mk d12); echo '{"pilot": 3}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D12 a pilot disagreement halts after E17_T, before its report" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a pilot set' && ! grep -q '^strata ' $T/phase17_closure/s17.log && ! cl $T 'E17_S35 '"
T=$(mk d13); echo '{"cleanq_E17_T": 4}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D13 a header mismatch halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: E17_T's header\""
T=$(mk d14); echo '{"cleanq_E17_T": 3}' > "$T/phase17_closure/stub17.json"; touch "$T/phase17_closure/stub_capped_E17_T"; run "$T"
ok "D14 E17_T at the CPU cap with unrun sets goes on" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E17_T ended at the CPU cap' && cl $T 'E17_S35 '"
T=$(mk d14b); echo '{"cleanq_E17_T": 3}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D14b missing sets without the cap halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E17_T has missing sets'"
T=$(mk d18); echo '{"strata": 9}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D18 an error of the report halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report failed (exit 9)'"
T=$(mk d18b); echo '{"strata": 5}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D18b a report finding changed Phase 16 shards or limits halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report: a Phase 16 shard file'"
# V1 failures, restarts and adoption
T=$(mk d22); echo '{"v1": 3}' > "$T/phase17_closure/stub17.json"; echo 12 > "$T/phase17_closure/stub_sleep_E17_T"; run "$T"
ok "D22 a failed V1 evaluation in the background stops the running block, reports and halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E17_T: stopped: V1 failed: evaluation exit 3' && grep -q '^V1 failed' $T/phase17_cores/E17_T/STOP && [ -f $T/phase17_cores/E17_V1/FAILED ] && ! cl $T 'E17_S35 ' && [ \"\$(tail -1 $T/phase17_closure/s17.log | cut -d' ' -f1)\" = strata ]"
T=$(mk d22b); echo '{"v1": 4}' > "$T/phase17_closure/stub17.json"; echo 12 > "$T/phase17_closure/stub_sleep_E17_T"; run "$T"
ok "D22b a hit in V1 alerts, stops the running block and halts" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase17_closure/results/ALERT_E17_HIT_V1_* > /dev/null 2>&1 && L $T | grep -q 'HALT: E17_T: stopped: V1 failed: evaluation exit 4' && ! cl $T 'E17_S35 '"
T=$(mk d23); touch "$T/phase17_closure/stub_fail_E17_V1"; echo 12 > "$T/phase17_closure/stub_sleep_E17_T"; run "$T"
ok "D23 an operational error of the background V1 run: RUN_ERROR only, the blocks go on, V1 resumed in the foreground (an ordinary halt there)" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'V1 run error (operational' && [ -f $T/phase17_cores/E17_V1/RUN_ERROR ] && [ ! -f $T/phase17_cores/E17_V1/FAILED ] && [ ! -f $T/phase17_cores/E17_T/STOP ] && cl $T 'E17_S37 ' && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 2 ] && L $T | tail -1 | grep -q 'HALT: E17_V1: run_q14.sh exit 1'"
T=$(mk d23b); touch "$T/phase17_closure/stub_fail_E17_V1"; echo '{"project_E17_T": 1}' > "$T/phase17_closure/stub17.json"; run "$T"
r1=$(rc $T); sleep 3; rm "$T/phase17_closure/stub_fail_E17_V1" "$T/phase17_closure/stub17.json"; echo '3000 ledger=P17.cap1' > "$T/phase17_closure/cap17_amendment"; run "$T"
ok "D23b after an operational V1 error the restart keeps RUN_ERROR as a record and resumes V1 in the background" "[ $r1 = 6 ] && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'operational error of an earlier background run' && ls $T/phase17_cores/E17_V1/RUN_ERROR.* > /dev/null 2>&1 && [ ! -f $T/phase17_cores/E17_V1/RUN_ERROR ] && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 2 ] && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d23c); touch "$T/phase17_closure/stub_fail_E17_V1"; echo 12 > "$T/phase17_closure/stub_sleep_E17_T"
( sleep 8; rm -f "$T/phase17_closure/stub_fail_E17_V1" ) & run "$T"; wait
ok "D23c after an operational V1 error the foreground resume after the blocks succeeds and the driver ends" "[ \"\$(rc $T)\" = 0 ] && [ -f $T/phase17_cores/E17_V1/RUN_ERROR ] && [ \"\$(cut -d' ' -f1 $T/phase17_cores/E17_V1/V1RC)\" = 0 ] && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 2 ] && L $T | grep -q 'E17_V1.s background run stopped with an operational error' && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d35); touch "$T/phase17_closure/stub_sd_E17_V1"; echo 12 > "$T/phase17_closure/stub_sleep_E17_T"; run "$T"
ok "D35 a second-solver disagreement in V1 is a validation failure: FAILED, the running block stopped, a report, a halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'V1 HALT: E17_V1: a second solver disagreed' && [ -f $T/phase17_cores/E17_V1/FAILED ] && grep -q '^V1 failed' $T/phase17_cores/E17_T/STOP && [ \"\$(tail -1 $T/phase17_closure/s17.log | cut -d' ' -f1)\" = strata ]"
T=$(mk d36); touch "$T/phase17_closure/stub_sd_E17_S35"; run "$T"; r1=$(rc $T); n1=$(grep -c '^strata ' $T/phase17_closure/s17.log); run "$T"
ok "D36 a second-solver disagreement in a C17 block halts after a report, also at a restart" "[ $r1 = 5 ] && [ \"\$(rc $T)\" = 5 ] && [ \"\$(L $T | grep -c 'HALT: E17_S35: a second solver disagreed (no Phase 17 row is used)')\" = 2 ] && [ \"\$(grep -c '^strata ' $T/phase17_closure/s17.log)\" -gt $n1 ] && [ ! -f $T/phase17_cores/E17_S35/DONE ]"
T=$(mk d34); echo '{"v1": 9}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D34 an evaluation error of V1 (exit 9) is operational: no FAILED, the blocks go on, an ordinary halt at the end" "[ \"\$(rc $T)\" = 5 ] && [ ! -f $T/phase17_cores/E17_V1/FAILED ] && [ ! -f $T/phase17_cores/E17_V1/V1RC ] && cl $T 'E17_S37 ' && L $T | tail -1 | grep -q 'HALT: V1 evaluation failed (exit 9'"
T=$(mk d33); touch "$T/phase17_closure/stub_fail_E17_T"; echo 10 > "$T/phase17_closure/stub_sleep_E17_V1"; run "$T"
r1=$(rc $T); sleep 10; rm "$T/phase17_closure/stub_fail_E17_T"; run "$T"
ok "D33 a block restarted after V1 ended keeps the W of its shard headers (53)" "[ $r1 = 5 ] && [ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E17_T R 6 137 53 ' $T/phase17_closure/calls.log)\" = 2 ] && L $T | grep -q 'E17_T: started with W 53; kept' && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d26); echo '{"v1p": 3}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D26 a disagreement among V1's rows so far halts before the next block, stops V1, reports" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: V1 failed: a disagreement among the rows so far' && ! cl $T 'E17_T ' && [ -f $T/phase17_cores/E17_V1/FAILED ] && grep -q '^V1 failed' $T/phase17_cores/E17_V1/STOP && grep -q '^strata ' $T/phase17_closure/s17.log"
T=$(mk d26b); echo '{"v1p": 4}' > "$T/phase17_closure/stub17.json"; run "$T"
ok "D26b a hit among V1's rows so far alerts and halts" "[ \"\$(rc $T)\" = 5 ] && ls $T/phase17_closure/results/ALERT_E17_HIT_V1_* > /dev/null 2>&1 && ! cl $T 'E17_T '"
T=$(mk d26c); echo '{"v1p": 0}' > "$T/phase17_closure/stub17.json"; echo 40 > "$T/phase17_closure/stub_sleep_E17_V1"; echo 30 > "$T/phase17_closure/stub_sleep_E17_T"
( sleep 8; echo '{"v1p": 3}' > "$T/phase17_closure/stub17.json" ) & run "$T"; wait
ok "D26c the watcher's V1 check during a pass stops the running block" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E17_T: stopped: V1' && grep -q '^V1' $T/phase17_cores/E17_T/STOP"
T=$(mk d27); echo '{"project_E17_T": 1}' > "$T/phase17_closure/stub17.json"; echo 15 > "$T/phase17_closure/stub_sleep_E17_V1"; run "$T"
r1=$(rc $T); rm "$T/phase17_closure/stub17.json"; echo '3000 ledger=P17.cap1' > "$T/phase17_closure/cap17_amendment"; run "$T"
ok "D27 exit 6 while V1 runs; the restart with an amendment adopts V1 (one V1 run) and ends" "[ $r1 = 6 ] && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'adopted, not started again' && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 1 ] && L $T | tail -1 | grep -q 'driver end' && L $T | grep -q 'V1 passed'"
T=$(mk d28); echo '{"cleanq_E17_T": 4}' > "$T/phase17_closure/stub17.json"; echo 15 > "$T/phase17_closure/stub_sleep_E17_V1"; run "$T"
r1=$(rc $T); rm "$T/phase17_closure/stub17.json"; run "$T"
ok "D28 a halt leaves V1 running; the restart adopts it and ends" "[ $r1 = 5 ] && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'adopted, not started again' && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 1 ] && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d31); touch "$T/phase17_closure/stub_nv1_0"; run "$T"
ok "D31 no V1 set: no V1 run, T with W 64, driver end" "[ \"\$(rc $T)\" = 0 ] && ! cl $T E17_V1 && cl $T 'E17_T R 6 137 64 5000 - 174' && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d32); touch "$T/phase17_closure/stub_big_S35"; echo 3 > "$T/phase17_closure/stub_sleep_E17_V1"; echo 8 > "$T/phase17_closure/stub_sleep_E17_T"; run "$T"
ok "D32 W is 53 while V1 runs and 64 after it" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E17_T R 6 137 53 5000 - 174' && cl $T 'E17_S35 R 6 137 64 5000 - 183'"
T=$(mk d29); echo '{"project_E17_T": 1}' > "$T/phase17_closure/stub17.json"; echo 30 > "$T/phase17_closure/stub_sleep_E17_V1"; run "$T"
r1=$(rc $T); kill "$(cut -d' ' -f1 "$T/phase17_closure/v1.pid")" 2> /dev/null
for p in $(pgrep -f 'run_q14.sh E17_V1'); do [ "$(readlink -f /proc/$p/cwd)" = "$(readlink -f "$T/phase17_cores")" ] && kill "$p"; done
sleep 1; echo 1 > "$T/phase17_closure/stub_sleep_E17_V1"; rm "$T/phase17_closure/stub17.json"; echo '3000 ledger=P17.cap1' > "$T/phase17_closure/cap17_amendment"; run "$T"
ok "D29 a V1 run that died without DONE is started again at the restart" "[ $r1 = 6 ] && [ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E17_V1 ' $T/phase17_closure/calls.log)\" = 2 ] && [ \"\$(L $T | grep -c 'E17_V1 started in the background')\" = 2 ] && L $T | tail -1 | grep -q 'driver end'"
echo "the four sed edits:"; diff "$DRV" "$W/d1/campaign/phase17_closure/p17_driver.sh" | grep '^>' | head -8
[ $fail -eq 0 ] && echo DRY17_OK || echo DRY17_FAILED
exit $fail
