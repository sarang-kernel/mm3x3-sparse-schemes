#!/bin/bash
# t16_dry.sh -- dry run of p16_driver.sh's main body (the code after the function block) in scratch trees, with stubs for
# run_q14.sh, r14c.py, summarize13/14, snapshot16.py, make_sets16.py and summarize16.py (Phase 16, not scored).  The
# driver copy differs from p16_driver.sh only in four sed edits, printed below: workers() returns 0, yield_due() is false,
# Phase 15's driver pattern cannot match, and P13RUN points to a scratch folder outside the tree.  Scenarios: D1 happy path; D2 G0
# disagreement; D3 a hit in a control; D4 T ends at the CPU cap; D5 a stratum does not fit; D6 E16_ folders before the
# first start; D7 a pinned file changed; D8 Phase 15 did not end; D9 SOLVED rows in a stratum (alert, go on); D10 restart
# with a changed set file; D11 Q3 without DONE (waits); D12 T with missing sets; D13 a non-numeric CPU sum; D14 an error of
# summarize16.py; D15 T's projection above its cap; D16 r14x.py differing between the trees; D17 T unclean; D18 T clean
# except for HIT files; D19 an error of the control report; D20 Q3's code SHA-256 differing; D21 XT at its cap; D22 XT
# unclean.  Prints one line per check and DRY16_OK if all pass.
set -u
HERE0=$(cd "$(dirname "$0")" && pwd -P)
DRV="$HERE0/p16_driver.sh"
W=$(mktemp -d "${TMPDIR:-/tmp}/t16_dry.XXXXXX")
echo "driver sha256 $(sha256sum "$DRV" | cut -c1-64)"
fail=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
mk() {  # mk NAME: scratch tree W/NAME/campaign/{phase13_patterns,phase14_cores,phase15_lib,phase16_r6,phase10_search/rebuild}
  local T="$W/$1/campaign"
  mkdir -p "$T/phase13_patterns/Q3" "$T/phase14_cores/library" "$T/phase15_lib" "$T/phase16_r6" "$T/phase10_search/rebuild"
  echo "2026-11-24T00:00:00Z driver end" > "$T/phase15_lib/driver15.log"
  echo 23 > "$T/phase10_search/rebuild/R.txt"
  sed -e 's/^workers() {  #/workers() { echo 0; }\nworkers_orig() {  #/' \
      -e 's/^yield_due() {.*/yield_due() { return 1; }/' \
      -e 's/p15_driver\\\.sh( |\$)/p15_driver_dryrun_none\\.sh( |$)/' \
      -e "s#^P13RUN=.*#P13RUN=$W/$1/p13run#" "$DRV" > "$T/phase16_r6/p16_driver.sh"
  mkdir -p "$W/$1/p13run/Q3"; touch "$W/$1/p13run/Q3/DONE"
  printf 'def code_sha():\n    return "Q3SHA"\n' > "$W/$1/p13run/r14x.py"; cp "$W/$1/p13run/r14x.py" "$T/phase13_patterns/r14x.py"
  cat > "$T/phase14_cores/r14c.py" <<'EOF'
import sys
if sys.argv[1] == "code_sha": print("C0DE")
EOF
  echo '{"all_ok": true, "code_sha256": "C0DE"}' > "$T/phase14_cores/controls.json"
  cat > "$T/phase14_cores/run_q14.sh" <<'EOF'
#!/bin/bash
# stub: logs its arguments, writes one cpu file (CPU from ../phase16_r6/stub_cpu_<Q> or 1 h); STOP "CPU cap" if stub_capped_<Q>
Q=$1; mkdir -p "$Q"; echo "$*" >> ../phase16_r6/calls.log
c=3600; [ -f "../phase16_r6/stub_cpu_$Q" ] && c=$(cat "../phase16_r6/stub_cpu_$Q")
echo "{\"cpu_s\": $c}" > "$Q/cpu_0.json"
[ -f "../phase16_r6/stub_capped_$Q" ] && echo "CPU cap reached (stub)" > "$Q/STOP"
exit 0
EOF
  cat > "$T/phase13_patterns/summarize13.py" <<'EOF'
import sys
def summarize(qdir): return {"all": {"status": {"UNSAT": 1}}, "missing_count": 0}
if __name__ == "__main__": print('{"summary": "stub"}')
EOF
  cat > "$T/phase14_cores/summarize14.py" <<'EOF'
import os
def final_rows(qdir):
    st = "NOT_EXHAUSTED" if os.path.exists(os.path.join(qdir, "..", "..", "phase16_r6", "stub_bad_T")) else "UNSAT"
    return [], {(0, 1, 2, 3, 4, 5): {"status": st if st == "UNSAT" else "ERROR"}}, None
EOF
  cat > "$T/phase16_r6/snapshot16.py" <<'EOF'
import sys
open(sys.argv[2], "wb").write(b"snapshot")
EOF
  cat > "$T/phase16_r6/make_sets16.py" <<'EOF'
import hashlib, json, os, sys
snap, outd = sys.argv[3], sys.argv[4]; os.makedirs(outd, exist_ok=True)
PCS = ["L000", "L003", "L012", "L014", "L015", "L034", "L035"]
names = {"E16_G0": 3, "E16_TC": 2, "E16_T": 5, "E16_T_all": 11806}
names.update({"E16_PC_" + p: 1 for p in PCS})
names.update({f"E16_S{s}": (0 if s < 30 else 4) for s in range(27, 38)})
files = {}
for n, k in names.items():
    data = json.dumps([[0, 1, 2, 3, 4, i] for i in range(5, 5 + k)]); open(os.path.join(outd, n + ".json"), "w").write(data)
    files[n] = dict(sets=k, sha256=hashlib.sha256(data.encode()).hexdigest())
json.dump(dict(automorphisms_verified_on_R=True, R_exact=True, q3_done=True, representatives=50601, q3_header={"code_sha256": "Q3SHA"},
               replaced_sets=[[1, 2], [1, 2, 4], [1, 2, 4, 6, 17], [1, 2, 6, 15], [1, 2, 11, 13], [1, 9, 11], [6, 15]],
               positive_controls={p: {} for p in PCS},
               q3_snapshot_sha256=hashlib.sha256(open(snap, "rb").read()).hexdigest(), files=files),
          open(os.path.join(outd, "manifest16.json"), "w"))
EOF
  cat > "$T/phase16_r6/summarize16.py" <<'EOF'
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "stub16.json"))) if os.path.exists(os.path.join(here, "stub16.json")) else {}
c = sys.argv[1]
open(os.path.join(here, "s16.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
if c == "strata":
    open(sys.argv[5], "w").write("{}"); sys.exit(cfg.get("strata", 0))
if c == "leftover":
    open(sys.argv[4], "w").write(json.dumps([[0, 1, 2, 3, 4, 9]] * cfg.get("leftover", 1))); sys.exit(0)
if c == "project":
    if sys.argv[5] == "T":
        sys.exit(cfg.get("project_T", 0))
    sys.exit(1 if int(sys.argv[5]) >= cfg.get("nofit_from", 99) else 0)
if c == "cleanq":
    print("{}"); sys.exit(cfg.get("cleanq_" + sys.argv[3], cfg.get("cleanq", 0)))
if c == "control":
    if cfg.get("control_" + sys.argv[3]) == 9:
        sys.exit(9)
    print('{"new_pattern_hits": []}'); sys.exit(cfg.get("control_" + sys.argv[3], 0))
if c == "agree":
    print("{}"); sys.exit(cfg.get("agree", 0))
EOF
  ( cd "$T/phase16_r6" && sha256sum p16_driver.sh summarize16.py make_sets16.py snapshot16.py > pinned16.sha256 )
  echo "$T"
}
run() { ( cd "$1/phase16_r6" && timeout 300 bash p16_driver.sh > drv.out 2>&1; echo $? > rc ); }
L() { cat "$1/phase16_r6/driver16.log" 2>/dev/null; }
# D1
T=$(mk d1); run "$T"
ok "D1 driver end, exit 0" "[ \"\$(cat $T/phase16_r6/rc)\" = 0 ] && grep -q 'driver end' $T/phase16_r6/driver16.log"
ok "D1 question order" "[ \"\$(cut -d' ' -f1 $T/phase16_r6/calls.log | tr '\n' ' ')\" = 'E16_G0 E16_TC E16_PC_L000 E16_PC_L003 E16_PC_L012 E16_PC_L014 E16_PC_L015 E16_PC_L034 E16_PC_L035 E16_T E16_XT E16_S30 E16_S31 E16_S32 E16_S33 E16_S34 E16_S35 E16_S36 E16_S37 E16_X ' ]"
ok "D1 caps: G0 200, TC 50, T 1500, XT 150, S30 3600 minus 11 h" "grep -q '^E16_G0 R 6 137 64 1000 - 161 200.0 ' $T/phase16_r6/calls.log && grep -q '^E16_TC R 6 138 64 1000 - 164 50.0 ' $T/phase16_r6/calls.log && grep -q '^E16_T R 6 137 64 1000 - 163 1500.0 ' $T/phase16_r6/calls.log && grep -q '^E16_XT R 6 137 64 5000 - 209 150.0 ' $T/phase16_r6/calls.log && grep -q '^E16_S30 R 6 137 64 1000 - 200 3589.0 ' $T/phase16_r6/calls.log"
ok "D1 X's leftover covers XT and the strata run" "grep -q '^leftover .*E16_X.json E16_S30 E16_S31 .*E16_S37 E16_XT:unrun$' $T/phase16_r6/s16.log"
ok "D1 X with pattern cap 5000" "grep -q '^E16_X R 6 137 64 5000 - 208 ' $T/phase16_r6/calls.log"
ok "D1 started16 written" "[ -s $T/phase16_r6/started16 ]"
# D2
T=$(mk d2); echo '{"agree": 3}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D2 G0 disagreement halts" "[ \"\$(cat $T/phase16_r6/rc)\" = 5 ] && grep -q 'HALT: G0: disagreement' $T/phase16_r6/driver16.log && ! grep -qs '^E16_TC' $T/phase16_r6/calls.log"
# D3
T=$(mk d3); echo '{"control_E16_PC_L034": 4}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D3 hit in a control: alert file and halt" "[ \"\$(cat $T/phase16_r6/rc)\" = 5 ] && ls $T/phase16_r6/results/ALERT_E16_HIT_E16_PC_L034_* > /dev/null 2>&1 && ! grep -qs '^E16_T ' $T/phase16_r6/calls.log"
# D4
T=$(mk d4); touch "$T/phase16_r6/stub_capped_E16_T"; run "$T"
ok "D4 T at the CPU cap halts" "grep -q 'HALT: E16_T ended at the CPU cap' $T/phase16_r6/driver16.log && ! grep -qs '^E16_S30' $T/phase16_r6/calls.log"
# D5
T=$(mk d5); echo '{"nofit_from": 33}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D5 stratum 33 does not fit: no S33 to S37, X still runs, driver end" "grep -q 'E16_S33 does not fit' $T/phase16_r6/driver16.log && ! grep -qs '^E16_S33' $T/phase16_r6/calls.log && grep -q '^E16_X' $T/phase16_r6/calls.log && grep -q 'driver end' $T/phase16_r6/driver16.log"
# D6
T=$(mk d6); mkdir "$T/phase14_cores/E16_G0"; run "$T"
ok "D6 E16_ folder before the first start halts" "grep -q 'HALT: E16_ folders exist before the first start' $T/phase16_r6/driver16.log"
# D7
T=$(mk d7); echo "# changed" >> "$T/phase16_r6/summarize16.py"; run "$T"
ok "D7 changed pinned file halts" "grep -q 'HALT: a pinned file differs' $T/phase16_r6/driver16.log"
# D8
T=$(mk d8); echo "2026-11-24T00:00:00Z HALT: something" > "$T/phase15_lib/driver15.log"; run "$T"
ok "D8 Phase 15 not ended halts" "grep -q \"HALT: Phase 15's driver did not end\" $T/phase16_r6/driver16.log"
# D9
T=$(mk d9); echo '{"strata": 2}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D9 SOLVED rows alerted, driver goes on to the end" "ls $T/phase16_r6/results/ALERT_E16_SOLVED_* > /dev/null 2>&1 && grep -q 'driver end' $T/phase16_r6/driver16.log"
# D10
T=$(mk d10); run "$T"; rm -f "$T/phase16_r6/driver16.log"; for q in "$T"/phase14_cores/E16_*; do rm -f "$q/DONE"; done
echo '[]' > "$T/phase16_r6/sets16/E16_S35.json"; sleep 6; run "$T"   # 6 s: a watcher's last sleep holds the lock briefly
ok "D10 restart with a changed set file halts" "grep -q 'HALT: the Q3 snapshot or a set file differs from started16' $T/phase16_r6/driver16.log"
# D11
T=$(mk d11); rm "$W/d11/p13run/Q3/DONE"; ( cd "$T/phase16_r6" && timeout 20 bash p16_driver.sh > drv.out 2>&1 )
ok "D11 waits for Q3's DONE before the snapshot" "grep -q 'waiting for Phase 13 Q3 to end' $T/phase16_r6/driver16.log && [ ! -f $T/phase16_r6/started16 ]"
pkill -f "$T/phase16_r6" 2>/dev/null; sleep 1
# D12
T=$(mk d12); echo '{"cleanq": 3}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D12 T with missing sets halts" "grep -q 'HALT: E16_T has missing sets' $T/phase16_r6/driver16.log && ! grep -qs '^E16_XT' $T/phase16_r6/calls.log"
# D13
T=$(mk d13); echo '"abc"' > "$T/phase16_r6/stub_cpu_E16_G0"; run "$T"
ok "D13 a non-numeric CPU sum halts" "grep -q 'HALT: E16_TC: CPU sum failed' $T/phase16_r6/driver16.log"
# D14
T=$(mk d14); echo '{"strata": 9}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D14 a summarize16 error halts" "grep -q 'HALT: strata report failed (exit 9)' $T/phase16_r6/driver16.log"
# D15
T=$(mk d15); echo '{"project_T": 1}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D15 T's projection above its cap halts before T" "grep -q \"HALT: E16_T's projection does not fit\" $T/phase16_r6/driver16.log && ! grep -qs '^E16_T ' $T/phase16_r6/calls.log"
# D16
T=$(mk d16); echo "# other" > "$W/d16/p13run/r14x.py"; run "$T"
ok "D16 r14x.py differing between trees halts" "grep -q 'HALT: r14x.py of the Phase 13 run tree differs' $T/phase16_r6/driver16.log"
# D17
T=$(mk d17); echo '{"cleanq_E16_T": 2}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D17 T unclean (not through HIT files) halts before XT" "grep -q 'HALT: E16_T is not clean (exit 2' $T/phase16_r6/driver16.log && ! grep -qs '^E16_XT' $T/phase16_r6/calls.log"
# D18
T=$(mk d18); echo '{"cleanq_E16_T": 6}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D18 T clean except for HIT files goes on to the end" "grep -q 'E16_T is clean except for HIT files' $T/phase16_r6/driver16.log && grep -q 'driver end' $T/phase16_r6/driver16.log"
# D19
T=$(mk d19); echo '{"control_E16_TC": 9}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D19 control error halts without a new-pattern alert" "grep -q 'HALT: E16_TC: control failed (exit 9' $T/phase16_r6/driver16.log && ! ls $T/phase16_r6/results/ALERT_E16_PC_NEW_* > /dev/null 2>&1"
# D20
T=$(mk d20); printf 'def code_sha():\n    return "OTHER"\n' > "$W/d20/p13run/r14x.py"; cp "$W/d20/p13run/r14x.py" "$T/phase13_patterns/r14x.py"; run "$T"
ok "D20 Q3's header code SHA-256 differing from the Phase 13 tree halts" "grep -q \"HALT: Q3's header code SHA-256 differs\" $T/phase16_r6/driver16.log && ! grep -qs '^E16_G0' $T/phase16_r6/calls.log"
# D21
T=$(mk d21); touch "$T/phase16_r6/stub_capped_E16_XT"; echo '{"cleanq_E16_XT": 3}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D21 XT at its cap goes on; its sets go to X" "grep -q 'E16_XT ended at its cap of 150 h' $T/phase16_r6/driver16.log && grep -q '^E16_S30' $T/phase16_r6/calls.log && grep -q 'driver end' $T/phase16_r6/driver16.log"
# D22
T=$(mk d22); echo '{"cleanq_E16_XT": 2}' > "$T/phase16_r6/stub16.json"; run "$T"
ok "D22 XT unclean halts" "grep -q 'HALT: E16_XT is not clean (exit 2)' $T/phase16_r6/driver16.log && ! grep -qs '^E16_S30' $T/phase16_r6/calls.log"
cp -r "$W" "$HERE0/results/dev/t16_dry_scratch" 2>/dev/null
[ $fail -eq 0 ] && echo DRY16_OK || { echo DRY16_FAILED; exit 1; }
