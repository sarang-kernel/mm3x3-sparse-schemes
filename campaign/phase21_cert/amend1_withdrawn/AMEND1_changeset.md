# Amendment 1 of Phases 20 and 21 (3 December 2026): process limits. Change set for review

Base digests (pinned): p21_driver.sh 3703ebfa, cert21.py ee5636be, t21_dry.sh 5027b8c7, PREREG_phase21.md 878a81b6, p20_driver.sh c6733c04, t20_dry.sh e068731f, PREREG_phase20.md 7dac4ce4.

## p21_driver.sh

```diff
--- a/p21_driver.sh
+++ b/p21_driver.sh
@@ -6,4 +6,4 @@
 # Processes: while Phase 20 runs (driver20.log's last line is not "driver end" and no valid p20_ended), our processes outside
-# Phase 20's trees stay at most 32: W 24 and pool 8 (20 and 12 when the pool's queue is long); after: W 80 and pool 16 (72 and
-# 24).  Counting: p20_driver.sh's procs, copied verbatim.  Gates (summarize21.py project), the reachability decisions
+# Phase 20's trees stay at most 123: W 104 and pool 16 (96 and 24 when the pool's queue is long); after: W 160 and pool 24 (152
+# and 32); at most 187 of our processes in all (amendment 1, PREREG_phase21.md Section 14).  Counting: p20_driver.sh's procs, copied verbatim.  Gates (summarize21.py project), the reachability decisions
 # (s<s>_decision), the cap amendment (cap21_amendment), the live-total STOP, fault propagation (Phase 20's faults halt Phase 21;
@@ -38,3 +38,3 @@
 LOG20="$P20S/driver20.log"
-MAXW=96
+MAXW=187
 CAP_H=8000
@@ -42,5 +42,5 @@
 CAP_MAX=9000
-OUTSIDE_MAX=32
-W_WITH=24; POOL_WITH=8; W_WITH_B=20; POOL_WITH_B=12
-W_AFTER=80; POOL_AFTER=16; W_AFTER_B=72; POOL_AFTER_B=24
+OUTSIDE_MAX=123
+W_WITH=104; POOL_WITH=16; W_WITH_B=96; POOL_WITH_B=24
+W_AFTER=160; POOL_AFTER=24; W_AFTER_B=152; POOL_AFTER_B=32
 MEM_STOP=200
@@ -61,3 +61,3 @@
 if [ -f "$HERE/rh/w21" ]; then                          # the rehearsal's memory bound on W (Section 9)
-  w21=$(cat "$HERE/rh/w21"); [[ "$w21" =~ ^[0-9]+$ ]] && [ "$w21" -ge 1 ] && [ "$w21" -le 80 ] || halt "rh/w21 is not a W (1 to 80)"
+  w21=$(cat "$HERE/rh/w21"); [[ "$w21" =~ ^[0-9]+$ ]] && [ "$w21" -ge 1 ] && [ "$w21" -le 160 ] || halt "rh/w21 is not a W (1 to 160)"
   for v in W_WITH W_WITH_B W_AFTER W_AFTER_B; do [ "${!v}" -gt "$w21" ] && eval "$v=$w21"; done
```

## cert21.py

```diff
--- a/cert21.py
+++ b/cert21.py
@@ -48,3 +48,3 @@
 MEM_STOP, MEM_RESUME = 200, 250                           # GiB MemAvailable
-MAXPROCS = 96
+MAXPROCS = 187                                     # amendment 1 (was 96)
 JOB_MAIN_H, JOB_TAIL_H = 15, 30                           # the most one job can use in a pass (solve + check)
@@ -679,3 +679,3 @@
     def admit(self, c):
-        """Queued jobs start in priority order while the pool limit, the count (our processes + 1 <= 96) and memory allow; a
+        """Queued jobs start in priority order while the pool limit, the count (our processes + 1 <= MAXPROCS) and memory allow; a
         job that a cap, the tail limit or the disk keeps back is passed over."""
```

## t21_dry.sh

```diff
--- a/t21_dry.sh
+++ b/t21_dry.sh
@@ -192,5 +192,5 @@
 ok "D1 every shard pass runs with P21_CERT_PENDING=1" "[ \"\$(grep -vc 'pending=1\$' $T/phase21_cert/calls.log)\" = 0 ]"
-ok "D1 budgets, W = min(sets, 24) while Phase 20 runs and min(sets, 80) after, cap 5000, seeds" \
-   "cl $T 'E21_TC R 6 138 4 5000 - 231 ' && cl $T 'E21_CTL R 6 137 6 5000 - 232 ' && cl $T 'E21_H R 6 137 5 5000 - none ' && cl $T 'E21_S42 R 6 137 24 5000 - 242 ' && cl $T 'E21_S41 R 6 137 24 5000 - 241 ' && cl $T 'E21_P20 R 6 137 3 5000 - none ' && cl $T 'E21_S40a R 6 137 3 5000 - 240 '"
-ok "D1 the pool limit: 8 while Phase 20 runs, 16 after; P20_ENDED written" "L $T | grep -q 'start E21_S41 pass 1: .* pool=8' && L $T | grep -q 'start E21_S40a pass 1: .* pool=16' && [ -f $T/phase21_cert/cert/P20_ENDED ]"
+ok "D1 budgets, W = min(sets, 104) while Phase 20 runs and min(sets, 160) after, cap 5000, seeds" \
+   "cl $T 'E21_TC R 6 138 4 5000 - 231 ' && cl $T 'E21_CTL R 6 137 6 5000 - 232 ' && cl $T 'E21_H R 6 137 5 5000 - none ' && cl $T 'E21_S42 R 6 137 30 5000 - 242 ' && cl $T 'E21_S41 R 6 137 100 5000 - 241 ' && cl $T 'E21_P20 R 6 137 3 5000 - none ' && cl $T 'E21_S40a R 6 137 3 5000 - 240 '"
+ok "D1 the pool limit: 16 while Phase 20 runs, 24 after; P20_ENDED written" "L $T | grep -q 'start E21_S41 pass 1: .* pool=16' && L $T | grep -q 'start E21_S40a pass 1: .* pool=24' && [ -f $T/phase21_cert/cert/P20_ENDED ]"
 ok "D1 first start: set build, then the regression, then started21" "[ \"\$(sl $T | head -2 | cut -d' ' -f1 | tr '\n' ' ')\" = 'make_sets21 regress ' ] && [ -f $T/phase21_cert/started21 ]"
@@ -228,3 +228,3 @@
 T=$(mk d5b); echo '8500 ledger=P21.cap1' > "$T/phase21_cert/cap21_amendment"; run "$T"
-ok "D5b an amendment of 8,500 sets the caps (gates and cap.json)" "[ \"\$(rc $T)\" = 0 ] && sl $T | grep -q '^project .* 8500 24 8 S42' && python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))[\"cap_h\"] == 8500.0 else 1)' $T/phase21_cert/cert/cap.json"
+ok "D5b an amendment of 8,500 sets the caps (gates and cap.json)" "[ \"\$(rc $T)\" = 0 ] && sl $T | grep -q '^project .* 8500 104 16 S42' && python -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))[\"cap_h\"] == 8500.0 else 1)' $T/phase21_cert/cert/cap.json"
 for a in '9000' '5000 ledger=P21.cap1' '9500 ledger=P21.cap1' '8000 ledger=P21 cap1'; do
@@ -259,3 +259,3 @@
 T=$(mk d8c); st "$T" stub_handstop_E21_S42; run "$T"; r1=$(rc "$T")
-sed -i 's/"nshards": 24}/"nshards": 20}/' "$T/phase21_cores/E21_S42/shard_0.jsonl"; run "$T"; r2=$(rc "$T")
+sed -i 's/"nshards": 30}/"nshards": 20}/' "$T/phase21_cores/E21_S42/shard_0.jsonl"; run "$T"; r2=$(rc "$T")
 mv "$T/phase21_cores/E21_S42/STOP" "$T/phase21_cores/E21_S42/STOP.20261202"; run "$T"
@@ -274,4 +274,4 @@
 T=$(mk d10 running); echo "2026-12-02T00:00:00Z HALT: E20_S37 does not fit the cap" >> "$T/phase20_strata/driver20.log"; TO=45 run "$T"
-ok "D10 Phase 20 halted (no 'driver end'): still running for Phase 21 (W 24, pool 8, no E21_P20); the driver waits at the end" \
-   "cl $T 'E21_S39a R 6 137 2 5000 ' && L $T | grep -q 'start E21_S41 pass 1: R 6 137 24 .* pool=8' && ! cl $T E21_P20 && L $T | grep -q 'waiting for Phase 20 to end'"
+ok "D10 Phase 20 halted (no 'driver end'): still running for Phase 21 (W 100 of S41's 100 sets, pool 16, no E21_P20); the driver waits at the end" \
+   "cl $T 'E21_S39a R 6 137 2 5000 ' && L $T | grep -q 'start E21_S41 pass 1: R 6 137 100 .* pool=16' && ! cl $T E21_P20 && L $T | grep -q 'waiting for Phase 20 to end'"
 echo "ended ledger=P20.end" > "$T/phase21_cert/p20_ended"; run "$T"
@@ -280,13 +280,13 @@
 bash -c "exec -a '/x/dry21_p20_cores/r14c.py run E20_S37' sleep 60" & fk=$!; TO=40 run "$T"; kill $fk 2> /dev/null
-ok "D10b declared ended while a Phase 20 process runs: still running (W 24)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 24 .* pool=8'"
+ok "D10b declared ended while a Phase 20 process runs: still running (pool 16)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 100 .* pool=16'"
 T=$(mk d10c ended); run "$T"
-ok "D10c Phase 20 ended at the start: W 80 (S41's 100 sets), pool 16, E21_P20 after S42" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_S41 R 6 137 80 5000 ' && L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=16' && [ \"\$(calls $T | cut -d' ' -f5)\" = E21_P20 ]"
-T=$(mk d10d); pcfg "$T" '{"queued": 20}'; TO=40 run "$T"
-ok "D10d a pool queue longer than twice its limit: W 20 and pool 12 while Phase 20 runs" "L $T | grep -q 'start E21_S42 pass 1: R 6 137 20 .* pool=12'"
-T=$(mk d10e ended); pcfg "$T" '{"queued": 40}'; TO=40 run "$T"
-ok "D10e ... and W 72, pool 24 after it" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 72 .* pool=24'"
-T=$(mk d11); put "$T" stub_procs 85; ( sleep 6; rm -f "$T/phase21_cert/stub_procs" ) & run "$T"; wait
-ok "D11 a block waits while our processes + W + free pool slots exceed 96 (85 + 4 + 8), then runs" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 85' && L $T | grep -q 'E21_TC: our compute processes 0'"
-T=$(mk d11b); put "$T" stub_outside 21; ( sleep 6; rm -f "$T/phase21_cert/stub_outside" ) & run "$T"; wait
-ok "D11b while Phase 20 runs, a block waits while ours outside Phase 20 + W + free pool slots exceed 32 (21 + 4 + 8)" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 0, outside Phase 20 21'"
+ok "D10c Phase 20 ended at the start: W 100 (S41's 100 sets), pool 24, E21_P20 after S42" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_S41 R 6 137 100 5000 ' && L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=24' && [ \"\$(calls $T | cut -d' ' -f5)\" = E21_P20 ]"
+T=$(mk d10d); pcfg "$T" '{"queued": 40}'; TO=40 run "$T"
+ok "D10d a pool queue longer than twice its limit: W 96 (S42's 30 sets) and pool 24 while Phase 20 runs" "L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=24'"
+T=$(mk d10e ended); pcfg "$T" '{"queued": 60}'; TO=40 run "$T"
+ok "D10e ... and W 152 (S41's 100 sets), pool 32 after it" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 100 .* pool=32'"
+T=$(mk d11); put "$T" stub_procs 170; ( sleep 6; rm -f "$T/phase21_cert/stub_procs" ) & run "$T"; wait
+ok "D11 a block waits while our processes + W + free pool slots exceed 187 (170 + 4 + 16), then runs" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 170' && L $T | grep -q 'E21_TC: our compute processes 0'"
+T=$(mk d11b); put "$T" stub_outside 105; ( sleep 6; rm -f "$T/phase21_cert/stub_outside" ) & run "$T"; wait
+ok "D11b while Phase 20 runs, a block waits while ours outside Phase 20 + W + free pool slots exceed 123 (105 + 4 + 16)" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 0, outside Phase 20 105'"
 T=$(mk d11c ended); put "$T" stub_outside 60; run "$T"
@@ -378,4 +378,4 @@
 ok "D19w the rehearsal's W (rh/w21) bounds W" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_TC R 6 138 4 5000 ' && cl $T 'E21_S42 R 6 137 10 5000 ' && cl $T 'E21_S40a R 6 137 3 5000 '"
-T=$(mk d19x); mkdir -p "$T/phase21_cert/rh"; echo 81 > "$T/phase21_cert/rh/w21"; run "$T"
-ok "D19x a W outside 1 to 80 in rh/w21 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: rh/w21 is not a W'"
+T=$(mk d19x); mkdir -p "$T/phase21_cert/rh"; echo 161 > "$T/phase21_cert/rh/w21"; run "$T"
+ok "D19x a W outside 1 to 160 in rh/w21 halts" "[ \"\$(rc $T)\" = 5 ] && L $T | grep -q 'HALT: rh/w21 is not a W'"
 ok "D19 the controls-run check names the copy's controls command (pattern test, no such process started)" \
@@ -437,8 +437,8 @@
 C.free_bytes = lambda p: free["v"]
-C.our_processes = lambda: 96
+C.our_processes = lambda: 187
 P.queue = [mkj(1)]; P.admit(P.context())
-ok("P1 count: 96 of our processes: no job starts (96 + 1 > 96)", started == [])
-C.our_processes = lambda: 95
+ok("P1 count: 187 of our processes: no job starts (187 + 1 > 187)", started == [])
+C.our_processes = lambda: 186
 P.admit(P.context())
-ok("P1 count: 95: the job starts (95 + 1 <= 96)", started == ["j1"])
+ok("P1 count: 186: the job starts (186 + 1 <= 187)", started == ["j1"])
 P.jobs = []; started.clear()
@@ -498,3 +498,3 @@
 P.jobs = []; started.clear(); P.queue = [mkj(30)]
-C.our_processes = lambda: 96
+C.our_processes = lambda: 187
 P.t_progress = time.time() - 2 * H; P.admit(P.context())
```

## p20_driver.sh

```diff
--- a/p20_driver.sh
+++ b/p20_driver.sh
@@ -46,3 +46,3 @@
 P20W=$(cat "$HERE/rh/w20" 2> /dev/null || echo 64)            # the rehearsal's W (Section 9), else 64
-MAXW=96
+MAXW=187                                                          # amendment 1 (was 96)
 CAP_H=8000
```

## t20_dry.sh

```diff
--- a/t20_dry.sh
+++ b/t20_dry.sh
@@ -188,6 +188,6 @@
 # process count, memory, HIT files, lock
-T=$(mk d13); echo 40 > "$T/phase20_strata/stub_procs"; ( sleep 10; rm -f "$T/phase20_strata/stub_procs" ) & run "$T"; wait
-ok "D13 W 64 waits while more than 96 - 64 of our processes run, then runs; W 9 does not wait at 40" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 40' && L $T | grep -q 'E20_CAL: waiting (our compute processes 40' && L $T | tail -1 | grep -q 'driver end'"
-T=$(mk d13b); echo 87 > "$T/phase20_strata/stub_procs"; ( sleep 5; echo 32 > "$T/phase20_strata/stub_procs" ) & run "$T"; wait
-ok "D13b W 9 starts at 87 processes; W 64 waits until 32" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 87' && L $T | grep -q 'E20_CAL: our compute processes 32'"
+T=$(mk d13); echo 140 > "$T/phase20_strata/stub_procs"; ( sleep 10; rm -f "$T/phase20_strata/stub_procs" ) & run "$T"; wait
+ok "D13 W 64 waits while more than 187 - 64 of our processes run, then runs; W 9 does not wait at 140" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 140' && L $T | grep -q 'E20_CAL: waiting (our compute processes 140' && L $T | tail -1 | grep -q 'driver end'"
+T=$(mk d13b); echo 178 > "$T/phase20_strata/stub_procs"; ( sleep 5; echo 123 > "$T/phase20_strata/stub_procs" ) & run "$T"; wait
+ok "D13b W 9 starts at 178 processes; W 64 waits until 123" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E20_TC: our compute processes 178' && L $T | grep -q 'E20_CAL: our compute processes 123'"
 T=$(mk d14); echo 150 > "$T/phase20_strata/stub_free"; echo 5 > "$T/phase20_strata/stub_sleep_E20_TC"; run "$T"
```

## PREREG_phase21.md: new Section 14 (and the title line)

## 14. Amendment 1 (3 December 2026): process limits

Reason. With the registered limits (at most 96 of our processes on the node, of which at most 32 outside Phase 20's trees
while Phase 20 runs) the remaining work could not end before 15 December. At 16:55 UTC on 3 December, with the measured rates
of E21_CTL's rows and pool jobs (pool CPU per checked job 0.86 h on average), summarize21.py project gave E21_H 1,020 CPU-h,
S42 177, S41 1,356, S40 1,617 and S39 2,315, with Section 7 at most 600 more; at W 24 and 8 pool jobs while Phase 20 runs
(Phase 20's E20_S37 and E20_S38, about 5,100 CPU-h at W 64, until about 8 December) and W 80 after, and with a tail of up to
12 h at the end of every block, Phase 21 would end about 16 to 17 December. The node has 208 cores; the operator raised the
ceiling of our processes to 90 % of them, 187.

Changes (Section 4 and Section 9 are read with these numbers; nothing else changes): at most 187 of our processes in all
(MAXW, and the pool's count rule: our processes + 1 <= 187); while Phase 20 runs, at most 123 outside Phase 20's trees
(187 less Phase 20's W of 64), W 104 and at most 16 pool jobs (96 and 24 when the pool's queue holds more than twice the pool
limit); after Phase 20 ends, W 160 and at most 24 pool jobs (152 and 32). The rehearsal's bound on W (rh/w21) is computed by
Section 9's rule with 160 in place of 80: min(160, floor(quarter of the node's memory / (1.5 x peak))) = min(160,
floor(460.5 GiB / (1.5 x 0.354 GiB))) = 160 (rh/rehearsal21b.json); rh/w21 holds 160 and the driver accepts 1 to 160. The
overshoot of the live-total check becomes at most 187 processes x 10 minutes, about 31 CPU-h, plus the pool's kill. The disk
rules are unchanged (the 3 TB of reservations allow at most 30 main-pass jobs at once).

Unchanged: the sets, blocks, order, budgets and seeds; every per-set and per-job limit; the cap of 8,000 CPU-h and its
amendment rule; the gates, decisions, controls, statements and reports; the counting function (Phase 20's procs). Blocks
keep the W of their headers (r14x refuses another W), so only blocks started after the amendment use the new numbers.

Effect on results. Part of the per-set limits are wall time (the cegar child's certificate limit and the second solver's
limit), so a busier node can turn more sets into time-outs; such rows stay undecided with their reasons, as before, and no
row can change status because of the change. The controls ran before it: E21_TC passed (4 of 4 SOLVED with valid support-138
schemes on R's pattern) and E21_CTL's 46 rows were written at W 24.

Procedure. Phase 21's driver was stopped at 17:08 UTC on 3 December between blocks (E21_CTL's shards had ended, E21_H had not
started); the pool ran on. Then: cert/STOP is written so that the pool starts no job and exits when its running jobs have
ended; the amended p21_driver.sh, cert21.py, t21_dry.sh and rh/w21 are installed together with Phase 20's amendment 1; the
tests that name a changed file are run again (tests/dry21.out, tests/synth21.out, tests/cert21.out); pinned21.sha256 is
written again (the first pin is kept as pin_v1/pinned21.sha256, with the replaced files); cert/STOP is removed and the driver
is started again, which starts the pool. The code reviewer reviews the change before it is installed; a ledger entry
(PREREG21.amend1) records the old and new digests.

## PREREG_phase20.md: new Section 13 (and the title line)

## 13. Amendment 1 (3 December 2026): process limit

Reason. Phase 21's amendment 1 raises the ceiling of our processes on the node from 96 to 187 (90 % of its 208 cores), of
which at most 123 outside Phase 20's trees while Phase 20 runs. Section 4's rule "our compute processes on the node number at
most 96 - W" at a block start would then hold Phase 20's next block (E20_S38, or a resume pass) until our processes fell to 32,
that is, until Phase 21 had drained.

Change: in Section 4, 96 is replaced by 187: a pass starts when our compute processes number at most 187 - W (123 for W 64).
Nothing else changes: W stays 64 (rh/w20), as do the sets, blocks, order, budgets, seeds, limits, cap, gates, decisions,
controls and statements. Part of the per-set limits are wall time, so a busier node can turn more sets into time-outs; such
rows stay undecided with their reasons.

Procedure. The driver's bash processes (the driver and its watcher) are stopped; run_q14.sh and its shards are not touched and
keep the running question's lock. The amended p20_driver.sh and t20_dry.sh are installed, the dry test is run again
(tests/dry20.out; its checks D13 and D13b use 140, 178 and 123 in place of 40, 87 and 32), pinned20.sha256 is written again
(the first pin is kept as pin_v1/pinned20.sha256, with the replaced files), and the driver is started again. As registered for
a restart, it waits for the running question's lock, runs that question's resume pass (sets already finished are not run
again), and goes on. The code reviewer reviews the change before it is installed; a ledger entry (PREREG20.amend1) records the
old and new digests.

## Other changes

rh/w21: 80 becomes 160 (Section 14). The first pins are kept as pin_v1/pinned21.sha256 and pin_v1/pinned20.sha256 with the replaced files; pinned21.sha256 lists ../phase20_strata/pinned20.sha256, so both pins are rewritten in one step.
