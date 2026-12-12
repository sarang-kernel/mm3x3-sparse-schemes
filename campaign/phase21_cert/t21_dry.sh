#!/bin/bash
# t21_dry.sh -- dry run of p21_driver.sh in scratch trees, and the pool's admission rules in process (PREREG_phase21.md
# Section 8; not scored).  Stubs: run_q14.sh of the copy, summarize13, check_cores21.sh, make_sets21.py, summarize21.py and
# the pool (cert21.py pool).  The driver copy differs from p21_driver.sh only in six sed edits: procs() and
# procs_outside20() read stub files (stub_procs, stub_outside; else 0), free_gb() reads stub_free (else 999), MEMEVERY and
# CAPEVERY are 2 s, and P20TREES names a scratch pattern (dry21_p20_...); P21_POLL=1, P21_ENV, P21_P13RUN, P21_P14RUN,
# P21_C2DIR and P21_OURS point into the scratch tree.  No test process names 'r14c.py control' (Phase 20 halts on it).
# Then: Phase 20's counting function in p21_driver.sh equals the pinned p20_driver.sh's; the count on a fake process list
# with every step of both phases; the pool's admission by count, disk (a fake proof writer) and memory, and the watchdog
# (cert21.py in process).  Prints one line per check and DRY21_OK if all pass.
set -u
HERE0=$(cd "$(dirname "$0")" && pwd -P)
DRV="$HERE0/p21_driver.sh"
W=$(mktemp -d "${TMPDIR:-/tmp}/t21_dry.XXXXXX")
echo "DIGEST p21_driver.sh $(sha256sum "$DRV" | cut -c1-64)"
echo "DIGEST t21_dry.sh $(sha256sum "$0" | cut -c1-64)"
echo "DIGEST cert21.py $(sha256sum "$HERE0/cert21.py" | cut -c1-64)"
fail=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fail=1; fi; }
mk() {  # mk NAME [ended|running]: scratch tree W/NAME/campaign; Phase 20 ends during E21_S41's pass (default), has ended
        # before the start (ended) or runs throughout (running)
  local T="$W/$1/campaign" S
  S="$T/phase21_cert"
  mkdir -p "$T/phase13_patterns" "$T/phase14_cores" "$T/phase16_r6" "$T/phase17_closure" "$T/phase17_cores" "$T/phase20_cores" \
           "$T/phase20_strata/results" "$T/phase21_cores" "$S/cert" "$W/$1/p13run" "$W/$1/p14run/C2_Q3"
  sed -e 's/^procs() {  #/procs() { cat "$HERE\/stub_procs" 2> \/dev\/null || echo 0; }\nprocs_orig() {  #/' \
      -e 's/^procs_outside20() {  #/procs_outside20() { cat "$HERE\/stub_outside" 2> \/dev\/null || echo 0; }\nprocs_outside20_orig() {  #/' \
      -e 's/^free_gb() {.*/free_gb() { cat "$HERE\/stub_free" 2> \/dev\/null || echo 999; }/' \
      -e 's/^MEMEVERY=.*/MEMEVERY=2/' -e 's/^CAPEVERY=.*/CAPEVERY=2/' \
      -e "s/^P20TREES=.*/P20TREES='dry21_p20_(cores|strata|cert)'/" "$DRV" > "$S/p21_driver.sh"
  echo "R14X" > "$W/$1/p13run/r14x.py"; cp "$W/$1/p13run/r14x.py" "$T/phase13_patterns/r14x.py"
  echo '{"all_ok": true, "code_sha256": "C21"}' > "$T/phase21_cores/controls.json"
  echo "x" > "$T/phase17_closure/summarize17.py"; ( cd "$T/phase17_closure" && sha256sum summarize17.py > pinned17.sha256 )
  if [ "${2:-}" = ended ]; then echo "2026-12-01T00:00:00Z driver end" > "$T/phase20_strata/driver20.log"
  else echo "2026-12-01T00:00:00Z free memory 1700 GiB; our compute processes 64" > "$T/phase20_strata/driver20.log"; fi
  [ -z "${2:-}" ] && touch "$S/stub_end20_E21_S41"
  cat > "$T/phase21_cores/run_q14.sh" <<'EOF'
#!/bin/bash
# stub: logs its arguments and P21_CERT_PENDING; one cpu file (stub_cpu_<Q> or 3600 s); a shard header with nshards W (an
# existing header must agree); stub_<kind>_<Q> files: sleep, hit, bump (the live total jumps), end20 (Phase 20 ends), fault20
# (Phase 20 records a fault), left (work left), capped (a monitor STOP), handstop (a hand STOP, once), fail (exit 1).
Q=$1; D=../phase21_cert; mkdir -p "$Q"; echo "$* pending=${P21_CERT_PENDING:-unset}" >> $D/calls.log
[ -f "$D/stub_hit_$Q" ] && echo '{}' > "$Q/HIT_0.json"
if [ -f "$Q/shard_0.jsonl" ]; then grep -q "\"nshards\": $5}" "$Q/shard_0.jsonl" || { echo "header mismatch: nshards" >> "$Q/run.log"; exit 1; }
else echo "{\"header\": true, \"nshards\": $5}" > "$Q/shard_0.jsonl"; fi
[ -f "$D/stub_bump_$Q" ] && echo 9000 > "$D/stub_used_bump"
[ -f "$D/stub_end20_$Q" ] && echo "2026-12-02T00:00:00Z driver end" >> ../phase20_strata/driver20.log
[ -f "$D/stub_fault20_$Q" ] && echo "2026-12-02T00:00:00Z HALT: G20 or a C2_Q3 check disagrees (stub)" >> ../phase20_strata/driver20.log
s=0; [ -f "$D/stub_sleep_$Q" ] && s=$(cat "$D/stub_sleep_$Q"); sleep "$s"
c=3600; [ -f "$D/stub_cpu_$Q" ] && c=$(cat "$D/stub_cpu_$Q")
n=$(ls "$Q"/cpu_*.json 2> /dev/null | wc -l); echo "{\"cpu_s\": $c}" > "$Q/cpu_$n.json"
rm -f "$Q/MISSING"
if [ -f "$D/stub_left_$Q" ]; then k=$(cat "$D/stub_left_$Q"); if [ "$k" -gt 0 ]; then echo $(( k - 1 )) > "$D/stub_left_$Q"; touch "$Q/MISSING"; fi; fi
[ -f "$D/stub_capped_$Q" ] && echo "CPU cap reached (stub)" > "$Q/STOP"
[ -f "$D/stub_handstop_$Q" ] && { echo "stopped by hand (stub)" > "$Q/STOP"; rm "$D/stub_handstop_$Q"; }
[ -f "$D/stub_fail_$Q" ] && exit 1
exit 0
EOF
  cat > "$T/phase13_patterns/summarize13.py" <<'EOF'
import os, sys
def summarize(qdir): return {"all": {"status": {"UNSAT": 1}}, "missing_count": 1 if os.path.exists(os.path.join(qdir, "MISSING")) else 0}
if __name__ == "__main__": print('{"summary": "stub"}')
EOF
  cat > "$S/check_cores21.sh" <<'EOF'
#!/bin/bash
HERE=$(cd "$(dirname "$0")" && pwd -P); [ ! -f "$HERE/stub_cores_bad" ]
EOF
  cat > "$S/make_sets21.py" <<'EOF'
import hashlib, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "stub21.json"))) if os.path.exists(os.path.join(here, "stub21.json")) else {}
open(os.path.join(here, "s21.log"), "a").write("make_sets21 " + sys.argv[1] + "\n")
def put(outd, name, sets, budget, seed, files):
    d = json.dumps(sets); open(os.path.join(outd, name + ".json"), "w").write(d)
    files[name] = dict(sets=len(sets), sha256=hashlib.sha256(d.encode()).hexdigest(), budget=budget, seed=seed)
if sys.argv[1] == "sets":
    outd = sys.argv[8]
    if os.path.exists(os.path.join(here, "stub_sets_fail")):
        sys.exit(1)
    os.makedirs(outd, exist_ok=True)
    files = {}
    blocks = [("E21_TC", 4, 138, 231), ("E21_CTL", 6, 137, 232), ("E21_H", 5, 137, None), ("E21_S42", 30, 137, 242), ("E21_S41", 100, 137, 241)]
    blocks += [("E21_S40" + c, 3, 137, 240) for c in "abc"] + [("E21_S39" + c, 2, 137, 239) for c in "abcdef"]
    blocks += [("E21_RH", 2, 137, 233), ("E21_RH_TC", 1, 138, 234)]
    for i, (n, k, b, sd) in enumerate(blocks):
        put(outd, n, [[0, 1, 2, 3, 4, 100 * i + j] for j in range(k)], b, sd, files)
    json.dump(dict(files=files, roles={}, known_hard={}), open(os.path.join(outd, "manifest21.json"), "w"))
if sys.argv[1] == "p20":
    outd = sys.argv[4]; files = {}
    put(outd, "E21_P20", [[1, 2, 3, 4, 5, 10 + j] for j in range(cfg.get("p20_sets", 3))], 137, None, files)
    json.dump(dict(files=files, other_undecided={}), open(os.path.join(outd, "manifest21_p20.json"), "w"))
EOF
  cat > "$S/summarize21.py" <<'EOF'
import glob, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "stub21.json"))) if os.path.exists(os.path.join(here, "stub21.json")) else {}
def seq(name, default):                                  # a list: one value per call, the last one repeated
    v = cfg.get(name, default)
    if isinstance(v, list):
        st = os.path.join(here, "stub_seq_" + name)
        i = int(open(st).read()) if os.path.exists(st) else 0
        open(st, "w").write(str(i + 1))
        return v[min(i, len(v) - 1)]
    return v
def used(p21d):
    sh = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(p21d, "E21_*", "cpu_*.json"))) / 3600
    b = os.path.join(here, "stub_used_bump")
    sh += cfg.get("used_extra", 0) + (float(open(b).read()) if os.path.exists(b) else 0)
    return dict(shards=round(sh, 3), pool=0.0, rehearsal=0.0, measurements=0.0, total=round(sh, 3))
c = sys.argv[1]
open(os.path.join(here, "s21.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
if c == "used":
    if os.path.exists(os.path.join(here, "stub_used_fail")):
        sys.exit(1)
    print(json.dumps(used(sys.argv[2]))); sys.exit(0)
if c == "pending":
    print(seq("pending", 0)); sys.exit(0)
if c == "undecided":
    print(cfg.get("und_" + sys.argv[5], 0)); sys.exit(0)
if c == "hard":
    print(json.dumps({"h": cfg.get("h_" + sys.argv[5], 0)})); sys.exit(cfg.get("hard_rc", 0))
if c == "project":
    print(json.dumps(dict(target=sys.argv[10], admitted_h=10.0, reserve_h=500.0, projection_h=1.0)))
    sys.exit(seq("project_" + sys.argv[10], 0))
if c == "tc":
    print("{}"); sys.exit(seq("tc", 0))
if c == "ctl":
    rc = seq("ctl", 0); print(json.dumps(dict(can_start=cfg.get("ctl_can_start", False), rc=rc))); sys.exit(rc)
if c == "cleanq":
    print("{}"); sys.exit(cfg.get("cleanq_" + sys.argv[3], 0))
if c in ("strata", "regress"):
    open(sys.argv[11], "w").write("{}"); sys.exit(cfg.get(c, 0))
sys.exit(9)
EOF
  cat > "$S/cert21.py" <<'EOF'
import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
cert = os.environ.get("P21_CERT_DIR") or os.path.join(here, "cert")
open(os.path.join(here, "pool.log"), "a").write("pool start %s %s\n" % (sys.argv[1], os.environ.get("P21_CORES")))
while True:
    f = os.path.join(here, "stubpool.json")
    cfg = json.load(open(f)) if os.path.exists(f) else {}
    if cfg.get("halt"):
        open(os.path.join(cert, "POOL_HALT"), "w").write(cfg.get("halt_text", "stub halt") + "\n"); sys.exit(5)
    if cfg.get("exit_always"):
        print("stub pool: an exception at start"); sys.exit(1)
    if cfg.get("die_on") and os.path.exists(os.path.join(os.environ.get("P21_CORES", ""), cfg["die_on"], "shard_0.jsonl")):
        open(os.path.join(here, "stub_used_fail"), "w").write("t\n")       # the restart's cap files then fail
        open(os.path.join(here, "pool.log"), "a").write("pool died\n"); sys.exit(0)
    st = dict(at=time.time(), running=[{"job": "x"}] * cfg.get("running", 0), queued=cfg.get("queued", 0), cap_blocked=cfg.get("cap_blocked", 0),
              stalled=bool(cfg.get("stalled")))
    json.dump(st, open(os.path.join(cert, "state.json.part"), "w")); os.replace(os.path.join(cert, "state.json.part"), os.path.join(cert, "state.json"))
    if os.path.exists(os.path.join(cert, "END")) and cfg.get("crash_at_end") and not os.path.exists(os.path.join(here, "stub_crashed")):
        open(os.path.join(here, "stub_crashed"), "w").write("t\n")
        open(os.path.join(here, "pool.log"), "a").write("pool crashed\n"); sys.exit(1)
    if os.path.exists(os.path.join(cert, "END")) or os.path.exists(os.path.join(cert, "STOP")):
        time.sleep(cfg.get("linger", 0))
        if os.path.exists(os.path.join(cert, "END")) and not os.path.exists(os.path.join(cert, "STOP")):
            open(os.path.join(cert, "POOL_DONE"), "w").write("{}\n")
        open(os.path.join(here, "pool.log"), "a").write("pool end\n"); sys.exit(0)
    time.sleep(0.5)
EOF
  echo '{"ok": true, "tools": {}}' > "$S/cert/selftest.json"
  ( cd "$S" && sha256sum p21_driver.sh summarize21.py make_sets21.py check_cores21.sh cert21.py > pinned21.sha256 )
  mkdir -p "$W/$1/p20probe"; python "$S/make_sets21.py" p20 x x "$W/$1/p20probe" > /dev/null 2>&1
  echo "ledger=P21.p20sets $(sha256sum < "$W/$1/p20probe/E21_P20.json" | cut -c1-64)" > "$S/p20sets_ledger"
  rm -f "$S/s21.log"
  echo "$T"
}
export P21_POLL=1 P21_ENV=/dev/null
run() {  # run T: the driver of tree T in the foreground (timeout TO or 300 s); the tree's stub pool is stopped after
  local B; B=$(dirname "$1")
  ( cd "$1/phase21_cert" && env -u P21_CORES -u P21_CERT_DIR P21_P13RUN="$B/p13run" P21_P14RUN="$B/p14run" P21_C2DIR="$B/p14run/C2_Q3" \
      P21_OURS="$B/" timeout "${TO:-300}" bash p21_driver.sh > drv.out 2>&1; echo $? > rc )
  pkill -f "$1/phase21_cert/cert21.py pool" 2> /dev/null; sleep 1
}
L() { cat "$1/phase21_cert/driver21.log" 2> /dev/null; }
rc() { cat "$1/phase21_cert/rc"; }
calls() { cut -d' ' -f1 "$1/phase21_cert/calls.log" 2> /dev/null | tr '\n' ' '; }
cl() { grep -q -- "^$2" "$1/phase21_cert/calls.log" 2> /dev/null; }
sl() { cat "$1/phase21_cert/s21.log" 2> /dev/null; }
cfg() { echo "$2" > "$1/phase21_cert/stub21.json"; }
pcfg() { echo "$2" > "$1/phase21_cert/stubpool.json"; }
st() { touch "$1/phase21_cert/$2"; }
put() { echo "$3" > "$1/phase21_cert/$2"; }
R() { ls "$1/phase21_cert/results/$2"* > /dev/null 2>&1; }
ALL="E21_TC E21_CTL E21_H E21_S42 E21_S41 E21_P20 E21_S40a E21_S40b E21_S40c E21_S39a E21_S39b E21_S39c E21_S39d E21_S39e E21_S39f "
# ------------------------------------------------------------------------------------------------ D1: the whole run
T=$(mk d1); run "$T"
ok "D1 driver end, exit 0" "[ \"\$(rc $T)\" = 0 ] && L $T | tail -1 | grep -q 'driver end'"
ok "D1 block order: TC, CTL, H, S42, S41, then E21_P20 once Phase 20 has ended, S40a-c, S39a-f, once each" "[ \"\$(calls $T)\" = '$ALL' ]"
ok "D1 every shard pass runs with P21_CERT_PENDING=1" "[ \"\$(grep -vc 'pending=1\$' $T/phase21_cert/calls.log)\" = 0 ]"
ok "D1 budgets, W = min(sets, 24) while Phase 20 runs and min(sets, 56) after, cap 5000, seeds" \
   "cl $T 'E21_TC R 6 138 4 5000 - 231 ' && cl $T 'E21_CTL R 6 137 6 5000 - 232 ' && cl $T 'E21_H R 6 137 5 5000 - none ' && cl $T 'E21_S42 R 6 137 24 5000 - 242 ' && cl $T 'E21_S41 R 6 137 24 5000 - 241 ' && cl $T 'E21_P20 R 6 137 3 5000 - none ' && cl $T 'E21_S40a R 6 137 3 5000 - 240 '"
ok "D1 the pool limit: 8 while Phase 20 runs, 40 after; P20_ENDED written" "L $T | grep -q 'start E21_S41 pass 1: .* pool=8' && L $T | grep -q 'start E21_S40a pass 1: .* pool=40' && [ -f $T/phase21_cert/cert/P20_ENDED ]"
ok "D1 first start: set build, then the regression, then started21" "[ \"\$(sl $T | head -2 | cut -d' ' -f1 | tr '\n' ' ')\" = 'make_sets21 regress ' ] && [ -f $T/phase21_cert/started21 ]"
ok "D1 gates: tc, ctl, E21_H's gate, hard 42 then S42's gate, ..., E21_P20's gate, SEC7 last (then its timed refreshes only)" \
   "sl $T | grep -E '^(tc|ctl|hard|project) ' | awk '{print \$1, (\$1 == \"project\" ? \$10 : (\$1 == \"hard\" ? \$5 : \"\"))}' | tr '\n' ',' | grep -Eq '^tc ,ctl ,project E21_H,hard 42,project S42,hard 41,project S41,project E21_P20,hard 40,project S40,project S40,project S40,hard 39,project S39,project S39,project S39,project S39,project S39,project S39,ctl ,project SEC7,(project SEC7,)*\$'"
ok "D1 each stratum waits for its own E21_H rows (pending --s MAN S E21_H)" "sl $T | grep -q '^pending .* --s .*manifest21.json 42 E21_H\$' && sl $T | grep -q '^pending .* --s .*manifest21.json 39 E21_H\$'"
ok "D1 later blocks of a stratum wait for the main pass and count undecided sets" "sl $T | grep -q '^pending .* --main E21_S40a E21_S40b E21_S40c' && sl $T | grep -q '^undecided .* 40\$'"
ok "D1 admitted blocks recorded; sec7.json, SECTION7_GO and END written; the pool started with the copy" \
   "python -c 'import json, sys; a = json.load(open(sys.argv[1])); sys.exit(0 if a == [\"E21_H\", \"E21_S42\", \"E21_S41\", \"E21_P20\", \"E21_S40a\", \"E21_S40b\", \"E21_S40c\", \"E21_S39a\", \"E21_S39b\", \"E21_S39c\", \"E21_S39d\", \"E21_S39e\", \"E21_S39f\"] else 1)' $T/phase21_cert/results/admitted.json && [ -f $T/phase21_cert/cert/sec7.json ] && [ -f $T/phase21_cert/cert/SECTION7_GO ] && [ -f $T/phase21_cert/cert/END ] && grep -q 'pool start pool /.*/phase21_cores\$' $T/phase21_cert/pool.log"
ok "D1 sec7.json holds the cap less admitted and reserve (8000 - 10 - 500)" "python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))[\"limit_h\"] == 7490.0 else 1)' $T/phase21_cert/cert/sec7.json"
ok "D1 the pool's cap files: cap.json 8000, other_used.json the shards' CPU" "python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))[\"cap_h\"] == 8000.0 else 1)' $T/phase21_cert/cert/cap.json && [ -f $T/phase21_cert/cert/other_used.json ]"
n1=$(wc -l < "$T/phase21_cert/calls.log"); run "$T"
ok "D2 a restart after the end runs nothing again" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(wc -l < $T/phase21_cert/calls.log)\" = $n1 ]"
# ------------------------------------------------------------------------------------------------ TC and CTL
T=$(mk d3); cfg "$T" '{"tc": 3}'; run "$T"
ok "D3 a set decided wrongly in TC halts before CTL, with the alert for Phase 20" "[ \"\$(rc $T)\" = 5 ] && [ \"\$(calls $T)\" = 'E21_TC ' ] && R $T ALERT_E21_STOP_PHASE20_"
T=$(mk d3b); cfg "$T" '{"tc": 4}'; run "$T"
ok "D3b a hit in TC alerts and halts" "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_HIT_TC_"
T=$(mk d3c); cfg "$T" '{"tc": 8}'; run "$T"
ok "D3c a TC set left undecided halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: TC: a set left undecided'"
T=$(mk d4); cfg "$T" '{"ctl": [1, 1, 0]}'; run "$T"
ok "D4 CTL not final and E21_H not yet allowed: the driver waits, then CTL passes and E21_H runs" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(sl $T | grep -c '^ctl ')\" -ge 4 ] && L $T | grep -q 'CTL passed' && cl $T E21_H"
T=$(mk d4b); cfg "$T" '{"ctl": [1, 0], "ctl_can_start": true}'; run "$T"
ok "D4b CTL can no longer become inconclusive: E21_H starts before CTL is final; CTL's final evaluation at the end" \
   "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'CTL can no longer become inconclusive' && L $T | grep -q 'CTL final evaluation: exit 0'"
T=$(mk d4c); cfg "$T" '{"ctl": 8}'; run "$T"
ok "D4c CTL inconclusive: logged, the driver goes on" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'CTL inconclusive' && cl $T E21_S39f"
T=$(mk d4d); cfg "$T" '{"ctl": 3}'; run "$T"
ok "D4d a CTL disagreement reports, alerts Phase 20 and halts before E21_H" "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_STOP_PHASE20_ && ! cl $T E21_H && sl $T | grep -q '^strata '"
# ------------------------------------------------------------------------------------------------ gates, cap, decisions
T=$(mk d5); cfg "$T" '{"project_E21_H": 1}'; run "$T"
ok "D5 E21_H that does not fit halts with exit 6 and an alert" "[ \"\$(rc $T)\" = 6 ] && R $T ALERT_E21_CAP_ && ! cl $T E21_H"
echo '9000 ledger=P21.cap1' > "$T/phase21_cert/cap21_amendment"; run "$T"
ok "D5 with the amendment at 9,000 it is 'not run (cap)' and the driver halts" "[ \"\$(rc $T)\" = 5 ] && R $T NOT_RUN_CAP_E21_H && L $T | grep -q 'cap amendment in force: 9000 CPU-h'"
T=$(mk d5b); echo '8500 ledger=P21.cap1' > "$T/phase21_cert/cap21_amendment"; run "$T"
ok "D5b an amendment of 8,500 sets the caps (gates and cap.json)" "[ \"\$(rc $T)\" = 0 ] && sl $T | grep -q '^project .* 8500 24 8 S42' && python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))[\"cap_h\"] == 8500.0 else 1)' $T/phase21_cert/cert/cap.json"
for a in '9000' '5000 ledger=P21.cap1' '9500 ledger=P21.cap1' '8000 ledger=P21 cap1'; do
  T=$(mk "d5c_${a// /_}"); echo "$a" > "$T/phase21_cert/cap21_amendment"; run "$T"
  ok "D5c a malformed, too low or too high amendment ('$a') halts at the start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: cap21_amendment is not one line' && [ ! -f $T/phase21_cert/calls.log ]"
done
T=$(mk d6); cfg "$T" '{"h_42": 1}'; run "$T"
ok "D6 h_42 > 0: exit 6 before S42 with a decision alert; the k = 6 statement is out of reach" "[ \"\$(rc $T)\" = 6 ] && R $T ALERT_E21_DECISION_ && ! cl $T E21_S42 && L $T | grep -q 'S42: the statement of S42 and the combined k = 6 statement are out of reach'"
echo 'run ledger=P21.d42' > "$T/phase21_cert/s42_decision"; run "$T"
ok "D6 a recorded 'run' runs S42" "[ \"\$(rc $T)\" = 0 ] && cl $T E21_S42 && L $T | grep -q 'S42: decision in s42_decision: run'"
T=$(mk d6b); cfg "$T" '{"h_42": 1}'; echo 'skip ledger=P21.d42' > "$T/phase21_cert/s42_decision"; run "$T"
ok "D6b a recorded 'skip' lists S42 'not run (decision)'; S41 runs" "[ \"\$(rc $T)\" = 0 ] && ! cl $T E21_S42 && cl $T E21_S41 && R $T NOT_RUN_DECISION_E21_S42 && R $T NOT_RUN_DECISION_S42"
T=$(mk d6c); cfg "$T" '{"h_42": 1}'; echo 'go ahead' > "$T/phase21_cert/s42_decision"; run "$T"
ok "D6c a malformed decision file halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: s42_decision is not one line'"
T=$(mk d6d); cfg "$T" '{"und_40": 2}'; run "$T"
ok "D6d undecided sets in S40a: a decision before S40b (exit 6), S40a done" "[ \"\$(rc $T)\" = 6 ] && cl $T E21_S40a && ! cl $T E21_S40b"
echo 'skip ledger=P21.d40' > "$T/phase21_cert/s40_decision"; run "$T"
ok "D6d a skip lists S40b and S40c 'not run (decision)'; S39 runs" "[ \"\$(rc $T)\" = 0 ] && ! cl $T E21_S40b && ! cl $T E21_S40c && R $T NOT_RUN_DECISION_E21_S40c && cl $T E21_S39a"
T=$(mk d7 ended); cfg "$T" '{"project_S41": 1}'; run "$T"
ok "D7 S41 that does not fit: exit 6, S42 done" "[ \"\$(rc $T)\" = 6 ] && cl $T E21_S42 && ! cl $T E21_S41"
echo '9000 ledger=P21.cap1' > "$T/phase21_cert/cap21_amendment"; run "$T"
ok "D7 at 9,000 still not fitting: S41 'not run (cap)', S40 runs" "[ \"\$(rc $T)\" = 0 ] && R $T NOT_RUN_CAP_E21_S41 && ! cl $T E21_S41 && cl $T E21_S40a"
T=$(mk d7b); cfg "$T" '{"project_S40": [0, 1]}'; echo '9000 ledger=P21.cap1' > "$T/phase21_cert/cap21_amendment"; run "$T"
ok "D7b a re-gate that does not fit lists the stratum's remaining blocks 'not run (cap)'" "[ \"\$(rc $T)\" = 0 ] && cl $T E21_S40a && ! cl $T E21_S40b && R $T NOT_RUN_CAP_E21_S40b && R $T NOT_RUN_CAP_E21_S40c"
# ------------------------------------------------------------------------------------------------ STOP files, passes
T=$(mk d8); st "$T" stub_capped_E21_S42; cfg "$T" '{"cleanq_E21_S42": 3}'; run "$T"
ok "D8 a monitor CPU-cap STOP is final for the block; its unrun sets 'not run (cap)'; S41 runs" \
   "[ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E21_S42 ' $T/phase21_cert/calls.log)\" = 1 ] && L $T | grep -q 'E21_S42: CPU cap reached; final' && L $T | grep -q 'E21_S42 ended at the CPU cap' && cl $T E21_S41"
T=$(mk d8b); st "$T" stub_bump_E21_S42; put "$T" stub_sleep_E21_S42 5; cfg "$T" '{"cleanq_E21_S42": 3}'; TO=120 run "$T"
ok "D8b the live total reaching the cap during a pass: the driver writes the STOP 'CPU cap (live total ...)', final" \
   "grep -q '^CPU cap (live total' $T/phase21_cores/E21_S42/STOP && L $T | grep -q 'live total .* reached the cap' && L $T | grep -q 'E21_S42: CPU cap reached; final'"
T=$(mk d8c); st "$T" stub_handstop_E21_S42; run "$T"; r1=$(rc "$T")
sed -i 's/"nshards": 24}/"nshards": 20}/' "$T/phase21_cores/E21_S42/shard_0.jsonl"; run "$T"; r2=$(rc "$T")
mv "$T/phase21_cores/E21_S42/STOP" "$T/phase21_cores/E21_S42/STOP.20261202"; run "$T"
ok "D8c a hand STOP halts, also at a restart; renamed, the block resumes with the W of its headers" \
   "[ $r1 = 5 ] && [ $r2 = 5 ] && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_S42: started with W 20; kept' && cl $T 'E21_S42 R 6 137 20 5000 '"
T=$(mk d9); put "$T" stub_left_E21_TC 1; run "$T"
ok "D9 one resume pass after unfinished work" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(grep -c '^E21_TC ' $T/phase21_cert/calls.log)\" = 2 ] && L $T | grep -q 'E21_TC: resume pass'"
T=$(mk d9b); st "$T" stub_fail_E21_CTL; run "$T"
ok "D9b a nonzero exit of run_q14.sh halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E21_CTL: run_q14.sh exit 1'"
T=$(mk d9c); st "$T" stub_hit_E21_S42; put "$T" stub_sleep_E21_S42 4; cfg "$T" '{"cleanq_E21_S42": 6}'; run "$T"
ok "D9c HIT files of a budget-137 block are alerted during the pass; clean but HIT files goes on" \
   "R $T ALERT_E21_HITS_ && grep -q E21_S42/HIT_0.json $T/phase21_cert/results/ALERT_E21_HITS_* && [ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_S42 is clean except for HIT files'"
T=$(mk d9d); cfg "$T" '{"cleanq_E21_H": 2}'; run "$T"
ok "D9d an unclean block reports and halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E21_H is not clean (exit 2)'"
# ------------------------------------------------------------------------------------------------ Phase 20's states, the split, the count
T=$(mk d10 running); echo "2026-12-02T00:00:00Z HALT: E20_S37 does not fit the cap" >> "$T/phase20_strata/driver20.log"; TO=45 run "$T"
ok "D10 Phase 20 halted (no 'driver end'): still running for Phase 21 (W 24, pool 8, no E21_P20); the driver waits at the end" \
   "cl $T 'E21_S39a R 6 137 2 5000 ' && L $T | grep -q 'start E21_S41 pass 1: R 6 137 24 .* pool=8' && ! cl $T E21_P20 && L $T | grep -q 'waiting for Phase 20 to end'"
echo "ended ledger=P20.end" > "$T/phase21_cert/p20_ended"; run "$T"
ok "D10 declared ended (p20_ended with a ledger entry, no Phase 20 process): E21_P20 runs, the driver ends" "[ \"\$(rc $T)\" = 0 ] && cl $T E21_P20 && [ -f $T/phase21_cert/cert/P20_ENDED ]"
T=$(mk d10b running); echo "ended ledger=P20.end" > "$T/phase21_cert/p20_ended"
bash -c "exec -a '/x/dry21_p20_cores/r14c.py run E20_S37' sleep 60" & fk=$!; TO=40 run "$T"; kill $fk 2> /dev/null
ok "D10b declared ended while a Phase 20 process runs: still running (W 24)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 24 .* pool=8'"
T=$(mk d10c ended); run "$T"
ok "D10c Phase 20 ended at the start: W 56 (S41's 100 sets), pool 40, E21_P20 after S42" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_S41 R 6 137 56 5000 ' && L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=40' && [ \"\$(calls $T | cut -d' ' -f5)\" = E21_P20 ] && sl $T | grep -q '^project .* 56 40 S41\$'"
T=$(mk d10d); pcfg "$T" '{"queued": 20}'; TO=40 run "$T"
ok "D10d a pool queue longer than twice its limit: W 20 and pool 12 while Phase 20 runs" "L $T | grep -q 'start E21_S42 pass 1: R 6 137 20 .* pool=12'"
T=$(mk d10e ended); pcfg "$T" '{"queued": 81}'; TO=40 run "$T"
ok "D10e ... and after it a queue longer than twice the pool limit (81 > 80): W 56, pool 40 (the same split)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 56 .* pool=40' && sl $T | grep -q '^project .* 56 40 S41\$'"
T=$(mk d11); put "$T" stub_procs 85; ( sleep 6; rm -f "$T/phase21_cert/stub_procs" ) & run "$T"; wait
ok "D11 a block waits while our processes + W + free pool slots exceed 96 (85 + 4 + 8), then runs" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 85' && L $T | grep -q 'E21_TC: our compute processes 0'"
T=$(mk d11b); put "$T" stub_outside 21; ( sleep 6; rm -f "$T/phase21_cert/stub_outside" ) & run "$T"; wait
ok "D11b while Phase 20 runs, a block waits while ours outside Phase 20 + W + free pool slots exceed 32 (21 + 4 + 8)" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 0, outside Phase 20 21'"
T=$(mk d11c ended); put "$T" stub_outside 60; run "$T"
ok "D11c after Phase 20 the outside count does not hold a block" "[ \"\$(rc $T)\" = 0 ] && ! L $T | grep -q 'waiting (our processes'"
T=$(mk d22 ended); put "$T" stub_sleep_E21_TC 6; B22=$(dirname "$T")
( cd "$T/phase21_cert" && env -u P21_CORES -u P21_CERT_DIR P21_P13RUN="$B22/p13run" P21_P14RUN="$B22/p14run" P21_C2DIR="$B22/p14run/C2_Q3" \
    P21_OURS="$B22/" bash p21_driver.sh > drv1.out 2>&1 ) & d22p=$!
sleep 4; d22m=$(grep -o 'driver start pid=[0-9]*' "$T/phase21_cert/driver21.log" | tail -1 | cut -d= -f2)
kill -KILL $d22m $(ps --ppid "$d22m" -o pid=,args= | awk '/p21_driver\.sh/ {print $1}') 2> /dev/null; wait $d22p 2> /dev/null; sleep 7
rm -f "$T/phase21_cert/stub_sleep_E21_TC"; run "$T"
ok "D22 a driver killed while its pool lives starts again: it takes the lock and keeps the running pool" "[ \"\$(rc $T)\" = 0 ] && ! grep -q 'another p21_driver.sh runs' $T/phase21_cert/drv.out && [ \"\$(grep -c '^pool start' $T/phase21_cert/pool.log)\" = 1 ]"
T=$(mk d12); put "$T" stub_free 150; put "$T" stub_sleep_E21_TC 6; ( sleep 5; rm -f "$T/phase21_cert/stub_free" ) &
( while [ ! -f "$T/phase21_cert/calls.log" ]; do sleep 0.2; done; echo 150 > "$T/phase21_cert/stub_free"; sleep 4; rm -f "$T/phase21_cert/stub_free" ) &
run "$T"; wait
ok "D12 free memory below 200 GiB: the driver waits for 250 GiB, alerts during a pass" "R $T ALERT_E21_MEMORY_ && L $T | grep -q 'free memory below 200 GiB; waiting' && [ \"\$(rc $T)\" = 0 ]"
# ------------------------------------------------------------------------------------------------ faults, the pool, checks
T=$(mk d13); echo "2026-12-02T00:00:00Z HALT: G20 or a C2_Q3 check disagrees" >> "$T/phase20_strata/driver20.log"; run "$T"
ok "D13 a fault of the shared cegar code recorded by Phase 20 halts Phase 21 at the start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: Phase 20 recorded a fault of the shared cegar code' && [ ! -f $T/phase21_cert/calls.log ]"
T=$(mk d13b); st "$T" stub_fault20_E21_S42; put "$T" stub_sleep_E21_S42 4; run "$T"
ok "D13b ... during a pass: the watcher writes the block's STOP and cert/STOP, the driver halts" \
   "[ \"\$(rc $T)\" = 5 ] && grep -q 'Phase 20 fault of the shared cegar code (driver)' $T/phase21_cores/E21_S42/STOP && [ -f $T/phase21_cert/cert/STOP ]"
T=$(mk d13c); touch "$T/phase20_strata/results/ALERT_E20_HALT_20261202T000000Z.json"; run "$T"
ok "D13c Phase 20's ALERT_E20_HALT file halts Phase 21" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: Phase 20 recorded a fault'"
T=$(mk d14); pcfg "$T" '{"halt": true}'; run "$T"
ok "D14 a pool halt stops the driver (no Phase 20 alert)" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: the pool halted' && ! R $T ALERT_E21_STOP_PHASE20_"
T=$(mk d14d); pcfg "$T" '{"halt": true, "halt_text": "sat outcome on pending:E21_S42:0,1,2,3,4,5:x (decode: hit)"}'; run "$T"
ok "D14d a sat outcome's pool halt: the Phase 20 alert, then the halt" "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_STOP_PHASE20_ && L $T | grep -q 'HALT: the pool halted: sat outcome'"
T=$(mk d14e); pcfg "$T" '{"stalled": true}'; put "$T" stub_sleep_E21_TC 6; run "$T"
ok "D14e a stalled pool (disk or memory) halts the driver" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'the pool is stalled' && ! cl $T E21_CTL"
T=$(mk d14f); pcfg "$T" '{"die_on": "E21_TC"}'; put "$T" stub_sleep_E21_TC 8; run "$T"
ok "D14f the pool dies during a pass and cannot be restarted: the block's STOP 'pool restart failed', then the halt" \
   "[ \"\$(rc $T)\" = 5 ] && grep -q 'pool restart failed: .*(driver)' $T/phase21_cores/E21_TC/STOP && L $T | grep -q 'could not be restarted' && ! cl $T E21_CTL"
T=$(mk d14g); pcfg "$T" '{"linger": 4}'; run "$T"
ok "D14g after END the driver waits for the pool's normal end (the pool lingers 4 s; killed early it would not log its end)" "[ \"\$(rc $T)\" = 0 ] && [ \"\$(tail -1 $T/phase21_cert/pool.log)\" = 'pool end' ] && [ -f $T/phase21_cert/cert/POOL_DONE ] && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d14h); pcfg "$T" '{"crash_at_end": true}'; run "$T"
ok "D14h a pool that exits after END without its normal end is restarted; the report follows its normal end" \
   "[ \"\$(rc $T)\" = 0 ] && grep -A1 'pool crashed' $T/phase21_cert/pool.log | grep -q 'pool start' && [ \"\$(tail -1 $T/phase21_cert/pool.log)\" = 'pool end' ] && [ -f $T/phase21_cert/cert/POOL_DONE ]"
T=$(mk d14i); cfg "$T" '{"project_SEC7": [0, 9]}'; pcfg "$T" '{"queued": 1}'; TO=120 run "$T"   # exit 9: an error (0 and 1 are fit / no fit)
ok "D14i the Section 7 limit not refreshed twice in a row (cert/sec7.json then 2 h old): an alert and a halt" \
   "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_SEC7_ && L $T | grep -q 'HALT: the Section 7 limit could not be refreshed'"
T=$(mk d14k ended); pcfg "$T" '{"queued": 1}'; P21_POLL=6 P21_WSLEEP=1 TO=420 run "$T"
ok "D14k the watch rounds are timed: in the final wait (POLL 6 s, watcher sleep 1 s, MEMEVERY 2 s) a memory round at every call" \
   "python3 -c 'import sys, datetime as D
L = open(sys.argv[1]).read().splitlines()
i = next(k for k, l in enumerate(L) if \"Section 7 started\" in l)
t = [D.datetime.strptime(l[:20], \"%Y-%m-%dT%H:%M:%SZ\") for l in L[i:] if \"free memory\" in l]
g = [(b - a).total_seconds() for a, b in zip(t, t[1:])]
sys.exit(0 if len(t) >= 4 and max(g) <= 10 else 1)' $T/phase21_cert/driver21.log"
T=$(mk d14j); pcfg "$T" '{"exit_always": true}'; TO=120 run "$T"
ok "D14j a pool that exits at every start: after 4 starts within 1 h an alert with the tail of pool.out and a halt" \
   "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_POOL_RESTARTS_ && L $T | grep -q 'the pool exited' && [ \"\$(grep -c 'pool start' $T/phase21_cert/pool.log)\" -le 4 ]"
T=$(mk d14b); cfg "$T" '{"pending": 5}'; pcfg "$T" '{"queued": 5, "cap_blocked": 5}'; TO=120 run "$T"
ok "D14b a cap that keeps back every queued job with none running: the waits end (rows stay without a certificate)" \
   "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'a cap keeps back every queued job: 5 rows' && L $T | tail -1 | grep -q 'driver end'"
T=$(mk d14c); cfg "$T" '{"pending": [3, 3, 0]}'; TO=60 run "$T"
ok "D14c E21_H's rows: the strata wait for the pool's jobs (pending count) before the reachability rule" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'waiting for the pool: 3 rows of E21_H'"
T=$(mk d15 running); cfg "$T" '{"p20_sets": 3}'; st "$T" stub_end20_E21_S42; rm -f "$T/phase21_cert/p20sets_ledger"; run "$T"
ok "D15 E21_P20 without its ledger entry: exit 6 with an alert naming its SHA-256" "[ \"\$(rc $T)\" = 6 ] && R $T ALERT_E21_P20SETS_ && ! cl $T E21_P20"
T=$(mk d15b ended); cfg "$T" '{"p20_sets": 0}'; mkdir -p "$W/d15b/p0"; python "$T/phase21_cert/make_sets21.py" p20 x x "$W/d15b/p0"
echo "ledger=P21.p20sets $(sha256sum < "$W/d15b/p0/E21_P20.json" | cut -c1-64)" > "$T/phase21_cert/p20sets_ledger"; rm -f "$T/phase21_cert/s21.log"; run "$T"
ok "D15b an empty E21_P20 is recorded (E21_P20.empty) and the driver ends" "[ \"\$(rc $T)\" = 0 ] && [ -f $T/phase21_cores/E21_P20.empty ] && ! cl $T E21_P20"
T=$(mk d16); put "$T" stub_sleep_E21_TC 6; run "$T" & sleep 2; run "$T"; r2=$(rc "$T"); wait
ok "D16 a second driver exits 4 while one runs" "[ $r2 = 4 ] && grep -q 'another p21_driver.sh runs' $T/phase21_cert/drv.out"
T=$(mk d17); echo "# changed" >> "$T/phase21_cert/summarize21.py"; run "$T"
ok "D17 a file differing from pinned21.sha256 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned21.sha256'"
T=$(mk d17b); echo "y" > "$T/phase17_closure/summarize17.py"; run "$T"
ok "D17b a file differing from pinned17.sha256 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a file differs from pinned17.sha256'"
T=$(mk d17c); echo "R14Y" > "$T/phase13_patterns/r14x.py"; run "$T"
ok "D17c r14x.py differing from the Phase 13 run tree's halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: r14x.py of the Phase 13 run tree differs'"
T=$(mk d17d); st "$T" stub_cores_bad; run "$T"
ok "D17d a copy differing from the registered instrument halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: ../phase21_cores differs'"
T=$(mk d17e); rm "$T/phase21_cert/cert/selftest.json"; run "$T"
ok "D17e no pinned self-test of the tools halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: cert/selftest.json'"
T=$(mk d17f); rm "$T/phase21_cores/controls.json"; run "$T"
ok "D17f a copy without controls.json halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: controls.json of phase21_cores missing'"
T=$(mk d17g); mkdir -p "$T/phase21_cores/E21_TC"; run "$T"
ok "D17g E21_ folders before the first start halt" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: E21_ folders exist before the first start'"
T=$(mk d17h); st "$T" stub_sets_fail; run "$T"
ok "D17h a failed set build halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: the set build failed'"
T=$(mk d17i); cfg "$T" '{"regress": 1}'; run "$T"
ok "D17i a regression that is not equal halts before any question" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: regression check failed' && [ ! -f $T/phase21_cert/calls.log ] && [ ! -f $T/phase21_cert/started21 ]"
T=$(mk d17j); cfg "$T" '{"project_S42": 1}'; run "$T"; echo '[[0, 1, 2, 3, 4, 99]]' > "$T/phase21_cert/sets21/E21_S42.json"; run "$T"
ok "D17j a restart with a changed set file halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: a set file differs from started21'"
T=$(mk d17k); mkdir -p "$T/phase21_cert/rh"; echo "0000000000000000000000000000000000000000000000000000000000000000  E21_TC.json" > "$T/phase21_cert/rh/sets.sha256"; run "$T"
ok "D17k set files differing from the rehearsal's halt at the first start" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q \"HALT: the set files differ from the rehearsal's\" && [ ! -f $T/phase21_cert/started21 ]"
for x in 2 3 5 9; do
  T=$(mk "d18_$x"); cfg "$T" "{\"strata\": $x}"; run "$T"
  case $x in
    2) ok "D18 a report with SOLVED rows, HIT files or conflicts alerts and the driver goes on" "[ \"\$(rc $T)\" = 0 ] && R $T ALERT_E21_SOLVED_" ;;
    3) ok "D18 a report with an invalid SOLVED row, a pool halt or a CTL disagreement halts with an alert" "[ \"\$(rc $T)\" = 5 ] && R $T ALERT_E21_HALT_" ;;
    5) ok "D18 a report finding a changed input halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report: an input differs'" ;;
    9) ok "D18 an error of the report halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: strata report failed (exit 9)'" ;;
  esac
done
T=$(mk d19w); mkdir -p "$T/phase21_cert/rh"; echo 10 > "$T/phase21_cert/rh/w21"; run "$T"
ok "D19w the rehearsal's W (rh/w21) bounds W" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_TC R 6 138 4 5000 ' && cl $T 'E21_S42 R 6 137 10 5000 ' && cl $T 'E21_S40a R 6 137 3 5000 '"
T=$(mk d19x); mkdir -p "$T/phase21_cert/rh"; echo 81 > "$T/phase21_cert/rh/w21"; run "$T"
ok "D19x a W outside 1 to 80 in rh/w21 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: rh/w21 is not a W'"
ok "D19 the controls-run check names the copy's controls command (pattern test, no such process started)" \
   "grep -qF 'phase21_cores.*r14c\\.py control|r14c\\.py control.*phase21_cores' $DRV && echo '/e/py /data/x/campaign/phase21_cores/r14c.py control controls.json' | grep -Eq 'phase21_cores.*r14c\\.py control|r14c\\.py control.*phase21_cores'"
# ------------------------------------------------------------------------------------------------ the count rule
P20DRV="$HERE0/../phase20_strata/p20_driver.sh"
f21=$(sed -n -e '/^PROGS=/p' -e '/^procs() {/,/^}/p' "$DRV"); f20=$(sed -n -e '/^PROGS=/p' -e '/^procs() {/,/^}/p' "$P20DRV")
ok "D20 p21_driver.sh's PROGS and procs() equal the pinned p20_driver.sh's" "[ -n \"\$f21\" ] && [ \"\$f21\" = \"\$f20\" ] && ( cd $HERE0/../phase20_strata && sha256sum -c --quiet pinned20.sha256 )"
F="$W/fakeps"; mkdir -p "$F/bin"
sed -n -e '/^OURS=/p' -e '/^PROGS=/p' -e '/^P20TREES=/p' -e '/^procs() {/,/^}/p' -e '/^procs_detail() {/,/^}/p' -e '/^procs_outside20() {/,/^}/p' "$DRV" > "$F/fn.sh"
cat > "$F/bin/ps" <<'EOF'
#!/bin/bash
cat <<'LIST'
  101     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py run E20_S37 R 6 137
  102   101 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py cegar
  103     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py run E20_S37 R 6 137
  104   103 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase20_cores/r14c.py xcore
  201     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cores/r14c.py run E21_S42 R 6 137
  202   201 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cores/r14c.py cegar
  203     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cores/r14c.py run E21_S42 R 6 137
  204   203 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase13_patterns/r14x.py r17
  205     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cores/r14c.py run E21_S42 R 6 137
  206   205 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase13_patterns/r14x.py ps
  301     1 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cert/cert21.py pool
  302   301 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cert/cert21.py xcore_build /data/ruchita-v2/runs/P15/campaign/phase21_cert/cert/work/E21_S42/1_2/pending_a1/job.json
  303   301 /ephemeral/sarang/p20tools/bin/cadical --lrat=true --binary=false -q f.cnf /ephemeral/sarang/p21cert/xcore_E21_S42_1_3_pending_a1.lrat
  304   301 /ephemeral/sarang/p20tools/bin/lrat-check f.cnf /ephemeral/sarang/p21cert/xcore_E21_S42_1_4_pending_a1.lrat
  305   301 sha256sum /ephemeral/sarang/p21cert/xcore_E21_S42_1_5_pending_a1.lrat
  306   301 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase21_cert/cert21.py xcore_decode /data/ruchita-v2/runs/P15/campaign/phase21_cert/cert/work/E21_S42/1_6/pending_a1/job.json
  307   306 /ephemeral/sarang/envs/qc/bin/python /data/ruchita-v2/runs/P15/campaign/phase13_patterns/r14x.py r17
  501     1 /usr/bin/python /home/other/r14c.py run E20_S37
  601     1 awk -v ours=(/data/ruchita-v2/runs/|/ephemeral/sarang/) -v progs=(r14x\.py run |r14c\.py (run|cegar|xcore)|cadical)
LIST
EOF
chmod +x "$F/bin/ps"
n=$(PATH="$F/bin:$PATH" bash -c "source '$F/fn.sh'; procs"); o=$(PATH="$F/bin:$PATH" bash -c "source '$F/fn.sh'; procs_outside20")
d=$(PATH="$F/bin:$PATH" bash -c "source '$F/fn.sh'; procs_detail")
ok "D21 the count: 2 Phase 20 shards, 3 Phase 21 shards (cegar, R17 and pattern-solver children not again), 5 pool steps (xcore_build, solve, check, digest, decode with its R17 child) = 10; the pool process itself, another user's tree and the awk line not ($n)" "[ \"$n\" = 10 ]"
ok "D21 outside Phase 20's trees: 8 ($o)" "[ \"$o\" = 8 ]"
ok "D21 procs_detail lists the roots by program ($d)" "echo '$d' | grep -q '5 r14c.py run' && echo '$d' | grep -q '1 cadical' && echo '$d' | grep -q '1 lrat-check'"
# ------------------------------------------------------------------------------------------------ the pool's admission (cert21.py in process)
PW="$W/poolunit"; mkdir -p "$PW/cert" "$PW/proofs" "$PW/q"
P21_CERT_DIR="$PW/cert" P21_PROOFS="$PW/proofs" P21_QROOT="$PW/q" P21_MANIFEST="$PW/none.json" python - "$HERE0" > "$PW/out.txt" 2>&1 <<'EOF'
import json, os, sys, time, subprocess
sys.path.insert(0, sys.argv[1])
import cert21 as C
GB, H = C.GB, C.H
res = []
def ok(name, cond):
    res.append(("PASS " if cond else "FAIL ") + name)
d = C.CERT
json.dump({"cap_h": 8000.0}, open(os.path.join(d, "cap.json"), "w"))
json.dump({"cpu_s": 0.0, "at": time.time()}, open(os.path.join(d, "other_used.json"), "w"))
P = C.Pool(); P.tools = {}
started = []
P.start = lambda j: (started.append(j["id"]), P.jobs.append(j))
mkj = lambda i, pass_="main", mode="pending": dict(id="j%d" % i, pass_=pass_, mode=mode, F=[i], proof=os.path.join(C.PROOFS, "p%d" % i))
free = {"v": 10 * 1000 * GB}
C.free_bytes = lambda p: free["v"]
C.our_processes = lambda: 96
P.queue = [mkj(1)]; P.admit(P.context())
ok("P1 count: 96 of our processes: no job starts (96 + 1 > 96)", started == [])
C.our_processes = lambda: 95
P.admit(P.context())
ok("P1 count: 95: the job starts (95 + 1 <= 96)", started == ["j1"])
P.jobs = []; started.clear()
open(os.path.join(d, "pool_limit"), "w").write("2\n")
P.queue = [mkj(i) for i in range(2, 6)]; P.admit(P.context())
ok("P2 the pool limit (2) bounds the running jobs", started == ["j2", "j3"])
P.jobs = []; started.clear(); open(os.path.join(d, "pool_limit"), "w").write("16\n")
P.jobs = [mkj(100 + i, "tail") for i in range(4)]
P.queue = [mkj(10, "tail"), mkj(11)]; P.admit(P.context())
ok("P3 at most 4 tail jobs: a fifth waits, a main job passes it", started == ["j11"])
P.jobs = []; started.clear()
open(os.path.join(d, "pool_limit"), "w").write("64\n")
P.jobs = [mkj(200 + i) for i in range(40)]
P.queue = [mkj(12)]; P.admit(P.context())
ok("P4 disk: 40 running main jobs reserve 4 TB: no further job", started == [])
P.jobs = [mkj(200 + i) for i in range(39)]; P.admit(P.context())
ok("P4 disk: 39 running main jobs: a 40th starts (4 TB at the limit)", started == ["j12"])
P.jobs = []; started.clear()
P.jobs = []; started.clear(); open(os.path.join(d, "pool_limit"), "w").write("16\n")
free["v"] = 1000 * GB + 100 * GB - 1
P.queue = [mkj(13)]; P.admit(P.context())
ok("P4 disk: free space less one job's reservation below 1 TB: no start", started == [])
free["v"] = 1000 * GB + 100 * GB
P.admit(P.context())
ok("P4 disk: exactly 1 TB left after the reservation: the job starts", started == ["j13"])
P.jobs = []; started.clear()
C.mem_available_gib = lambda: 150.0
P.t_disk = 0; P.watchdog()
P.queue = [mkj(14)]; P.admit(P.context())
ok("P5 memory: MemAvailable 150 GiB: an alert, no start", P.mem_low and started == [] and any(n.endswith("_MEMORY") for n in os.listdir(d)))
C.mem_available_gib = lambda: 230.0
P.t_disk = 0; P.watchdog(); P.admit(P.context())
ok("P5 memory: 230 GiB (between 200 and 250): still no start", P.mem_low and started == [])
C.mem_available_gib = lambda: 260.0
P.t_disk = 0; P.watchdog(); P.admit(P.context())
ok("P5 memory: 260 GiB: starts again", not P.mem_low and started == ["j14"])
# the watchdog with a fake proof writer: free space falls as the newest solve writes its proof
P.jobs = []; started.clear()
w = "import sys, time\nf = open(sys.argv[1], 'wb')\nfor i in range(600):\n    f.write(b'0' * (1 << 20)); f.flush(); time.sleep(0.05)\n"
old = {"name": "solve", "proof": os.path.join(C.PROOFS, "old.lrat"), "pass_": "main", "mode": "pending", "id": "old"}
new = {"name": "solve", "proof": os.path.join(C.PROOFS, "new.lrat"), "pass_": "main", "mode": "pending", "id": "new"}
old["step"] = C.Step([sys.executable, "-c", "import time; time.sleep(60)"], os.path.join(C.PROOFS, "old.log"))
time.sleep(0.2)
new["step"] = C.Step([sys.executable, "-c", w, new["proof"]], os.path.join(C.PROOFS, "new.log"))
P.jobs = [old, new]
C.free_bytes = lambda p: C.FREE_KILL + 5 * (1 << 20) - (os.path.getsize(new["proof"]) if os.path.exists(new["proof"]) else 0)
t0 = time.time(); killed = False
while time.time() - t0 < 20:
    P.t_disk = 0; C.mem_available_gib = lambda: 999.0; P.watchdog()
    if new.get("disk_killed"):
        killed = True; break
    time.sleep(0.2)
time.sleep(0.5)
ok("P6 the watchdog kills the newest solve when the free space falls below 0.75 TB (fake proof writer); the older solve runs on",
   killed and new["step"].poll() is not None and old["step"].poll() is None and os.path.getsize(new["proof"]) >= 5 * (1 << 20))
old["step"].kill(); old["step"].reap()
# the stall rule: a wait for the count is not a stall; a wait for the disk or memory is; jobs a cap keeps back are not
C.free_bytes = lambda p: 10 * 1000 * GB
C.mem_available_gib = lambda: 999.0; P.mem_low = False
P.jobs = []; started.clear(); P.queue = [mkj(30)]
C.our_processes = lambda: 96
P.t_progress = time.time() - 2 * H; P.admit(P.context())
ok("P7 stall: the count keeps the queue back for 2 h: not stalled (the clock restarts)", started == [] and not P.stall_state(P.context(), time.time())[1])
C.our_processes = lambda: 10
free["v"] = 1000 * GB; C.free_bytes = lambda p: free["v"]
P.t_progress = time.time() - 2 * H; P.admit(P.context())
ok("P7 stall: the disk keeps the queue back for 2 h: stalled", started == [] and P.stall_state(P.context(), time.time())[1])
ok("P7 stall: the same for 30 min: not stalled", not P.stall_state(P.context(), P.t_progress + 1800)[1])
C.free_bytes = lambda p: 10 * 1000 * GB
P.mem_low = True; P.t_progress = time.time() - 2 * H; P.admit(P.context())
ok("P7 stall: memory keeps the queue back for 2 h: stalled", started == [] and P.stall_state(P.context(), time.time())[1])
P.mem_low = False
os.rename(os.path.join(d, "other_used.json"), os.path.join(d, "other_used.away"))
P.t_progress = time.time() - 2 * H; P.admit(P.context())
ok("P7 stall: the driver's files missing (the driver away): not stalled", started == [] and not P.stall_state(P.context(), time.time())[1])
os.rename(os.path.join(d, "other_used.away"), os.path.join(d, "other_used.json"))
P.queue = [mkj(31, mode="audit")]
P.t_progress = time.time() - 2 * H; P.admit(P.context())
ok("P7 stall: a Section 7 job waiting for cert/sec7.json (missing) for 2 h: not stalled", started == [] and P.context()["sec7"] is None
   and not P.stall_state(P.context(), time.time())[1])
P.queue = [mkj(30)]
cp = P.capped; P.capped = lambda j, c: True
ok("P7 stall: every queued job kept back by a cap: not stalled", not P.stall_state(P.context(), time.time())[1])
P.capped = cp
print("\n".join(res))
EOF
cat "$PW/out.txt" | grep -E '^(PASS|FAIL)'; grep -q '^FAIL' "$PW/out.txt" && fail=1; grep -q '^PASS P6' "$PW/out.txt" && grep -c '^PASS P7' "$PW/out.txt" | grep -q '^7$' || { fail=1; tail -5 "$PW/out.txt"; }
echo "the six sed edits:"; diff "$DRV" "$W/d1/campaign/phase21_cert/p21_driver.sh" | grep '^>' | head -8
[ $fail -eq 0 ] && { echo DRY21_OK; rm -rf "$W"; } || echo DRY21_FAILED
exit $fail
