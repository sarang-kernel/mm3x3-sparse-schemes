# Amendment 2 of Phase 21: change set, revision 2 (7 December 2026; findings B1 to B6 addressed)

Base: the pinned files (pinned21.sha256 1993086a..., PREREG_phase21.md 878a81b6, p21_driver.sh 3703ebfa, cert21.py ee5636be, t21_dry.sh 5027b8c7). Amended digests: p21_driver.sh b0bbb8b916a6209e, cert21.py 9934f959932e3a3b, t21_dry.sh 830bccf82cc92d5e, PREREG_phase21.md e8eee496bcf30225.

Dispositions: B1 the pool is started with 8>&- (start_pool), dry check D22 (driver killed while its pool lives starts again, takes the lock, keeps the pool), Section 14 names the defect. B2 the stop is after the boundary's clean check and report: planned as the driver's own halt at E21_P20 (digest not yet in the ledger), else a kill while it waits for the pool before E21_S40b; amend2.sh stop refuses unless the report after E21_S40a/DONE is in driver21.log, no HALT on E21_S40a, and no shard file or process of E21_P20 or E21_S40b. B3 the net reserve change is stated. B4 the pool limit applies from the restart (split at start, gates, block starts). B5 the disk conditions at 40 jobs are stated. B6 the driver is started under nice 19, as on 6 December (my start at 05:17:59 UTC used nohup setsid nice -n 19).

## p21_driver.sh

```diff
--- pinned/p21_driver.sh
+++ amend2/p21_driver.sh
@@ -5,6 +5,6 @@
 # soon as Phase 20 has ended, E21_S40a-c, E21_S39a-f; then Section 7 (cert/SECTION7_GO) and the end (cert/END).
 # Processes: while Phase 20 runs (driver20.log's last line is not "driver end" and no valid p20_ended), our processes outside
-# Phase 20's trees stay at most 32: W 24 and pool 8 (20 and 12 when the pool's queue is long); after: W 80 and pool 16 (72 and
-# 24).  Counting: p20_driver.sh's procs, copied verbatim.  Gates (summarize21.py project), the reachability decisions
+# Phase 20's trees stay at most 32: W 24 and pool 8 (20 and 12 when the pool's queue is long); after: W 56 and pool 40 (the same
+# when the queue is long; amendment 2, PREREG_phase21.md Section 14).  Counting: p20_driver.sh's procs, copied verbatim.  Gates (summarize21.py project), the reachability decisions
 # (s<s>_decision), the cap amendment (cap21_amendment), the live-total STOP, fault propagation (Phase 20's faults halt Phase 21;
 # Phase 21's faults of the shared code write results/ALERT_E21_STOP_PHASE20_* for the operator), as registered.
@@ -43,5 +43,5 @@
 OUTSIDE_MAX=32
 W_WITH=24; POOL_WITH=8; W_WITH_B=20; POOL_WITH_B=12
-W_AFTER=80; POOL_AFTER=16; W_AFTER_B=72; POOL_AFTER_B=24
+W_AFTER=56; POOL_AFTER=40; W_AFTER_B=56; POOL_AFTER_B=40   # amendment 2 (was 80, 16, 72, 24)
 MEM_STOP=200
 POLL=${P21_POLL:-300}
@@ -186,5 +186,5 @@
   fi
   echo "$$ $now" >> "$CERT/starts.log"
-  P21_CORES="$P21D" P21_CERT_DIR="$CERT" nohup setsid python "$HERE/cert21.py" pool >> "$CERT/pool.out" 2>&1 < /dev/null &
+  P21_CORES="$P21D" P21_CERT_DIR="$CERT" nohup setsid python "$HERE/cert21.py" pool >> "$CERT/pool.out" 2>&1 < /dev/null 8>&- &   # 8>&-: the pool does not hold driver21.lock (amendment 2)
   echo "$!" > "$CERT/pool.pid"
   say "pool started (pid $!)"
```

## cert21.py

```diff
--- pinned/cert21.py
+++ amend2/cert21.py
@@ -44,5 +44,5 @@
 LIMITS.update(json.loads(os.environ.get("P21_LIMITS", "{}")))
 TAIL_MAX = 4
-RESERVE_MAX = 3 * 1000 * GB                               # reservations of running jobs (3 TB)
+RESERVE_MAX = 4 * 1000 * GB                               # reservations of running jobs (4 TB; amendment 2, was 3 TB)
 FREE_MIN, FREE_KILL = 1000 * GB, 750 * GB                 # free space of /ephemeral: start floor, watchdog
 MEM_STOP, MEM_RESUME = 200, 250                           # GiB MemAvailable
```

## t21_dry.sh

```diff
--- pinned/t21_dry.sh
+++ amend2/t21_dry.sh
@@ -191,7 +191,7 @@
 ok "D1 block order: TC, CTL, H, S42, S41, then E21_P20 once Phase 20 has ended, S40a-c, S39a-f, once each" "[ \"\$(calls $T)\" = '$ALL' ]"
 ok "D1 every shard pass runs with P21_CERT_PENDING=1" "[ \"\$(grep -vc 'pending=1\$' $T/phase21_cert/calls.log)\" = 0 ]"
-ok "D1 budgets, W = min(sets, 24) while Phase 20 runs and min(sets, 80) after, cap 5000, seeds" \
+ok "D1 budgets, W = min(sets, 24) while Phase 20 runs and min(sets, 56) after, cap 5000, seeds" \
    "cl $T 'E21_TC R 6 138 4 5000 - 231 ' && cl $T 'E21_CTL R 6 137 6 5000 - 232 ' && cl $T 'E21_H R 6 137 5 5000 - none ' && cl $T 'E21_S42 R 6 137 24 5000 - 242 ' && cl $T 'E21_S41 R 6 137 24 5000 - 241 ' && cl $T 'E21_P20 R 6 137 3 5000 - none ' && cl $T 'E21_S40a R 6 137 3 5000 - 240 '"
-ok "D1 the pool limit: 8 while Phase 20 runs, 16 after; P20_ENDED written" "L $T | grep -q 'start E21_S41 pass 1: .* pool=8' && L $T | grep -q 'start E21_S40a pass 1: .* pool=16' && [ -f $T/phase21_cert/cert/P20_ENDED ]"
+ok "D1 the pool limit: 8 while Phase 20 runs, 40 after; P20_ENDED written" "L $T | grep -q 'start E21_S41 pass 1: .* pool=8' && L $T | grep -q 'start E21_S40a pass 1: .* pool=40' && [ -f $T/phase21_cert/cert/P20_ENDED ]"
 ok "D1 first start: set build, then the regression, then started21" "[ \"\$(sl $T | head -2 | cut -d' ' -f1 | tr '\n' ' ')\" = 'make_sets21 regress ' ] && [ -f $T/phase21_cert/started21 ]"
 ok "D1 gates: tc, ctl, E21_H's gate, hard 42 then S42's gate, ..., E21_P20's gate, SEC7 last (then its timed refreshes only)" \
@@ -281,9 +281,9 @@
 ok "D10b declared ended while a Phase 20 process runs: still running (W 24)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 24 .* pool=8'"
 T=$(mk d10c ended); run "$T"
-ok "D10c Phase 20 ended at the start: W 80 (S41's 100 sets), pool 16, E21_P20 after S42" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_S41 R 6 137 80 5000 ' && L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=16' && [ \"\$(calls $T | cut -d' ' -f5)\" = E21_P20 ]"
+ok "D10c Phase 20 ended at the start: W 56 (S41's 100 sets), pool 40, E21_P20 after S42" "[ \"\$(rc $T)\" = 0 ] && cl $T 'E21_S41 R 6 137 56 5000 ' && L $T | grep -q 'start E21_S42 pass 1: R 6 137 30 .* pool=40' && [ \"\$(calls $T | cut -d' ' -f5)\" = E21_P20 ] && sl $T | grep -q '^project .* 56 40 S41\$'"
 T=$(mk d10d); pcfg "$T" '{"queued": 20}'; TO=40 run "$T"
 ok "D10d a pool queue longer than twice its limit: W 20 and pool 12 while Phase 20 runs" "L $T | grep -q 'start E21_S42 pass 1: R 6 137 20 .* pool=12'"
-T=$(mk d10e ended); pcfg "$T" '{"queued": 40}'; TO=40 run "$T"
-ok "D10e ... and W 72, pool 24 after it" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 72 .* pool=24'"
+T=$(mk d10e ended); pcfg "$T" '{"queued": 81}'; TO=40 run "$T"
+ok "D10e ... and after it a queue longer than twice the pool limit (81 > 80): W 56, pool 40 (the same split)" "L $T | grep -q 'start E21_S41 pass 1: R 6 137 56 .* pool=40' && sl $T | grep -q '^project .* 56 40 S41\$'"
 T=$(mk d11); put "$T" stub_procs 85; ( sleep 6; rm -f "$T/phase21_cert/stub_procs" ) & run "$T"; wait
 ok "D11 a block waits while our processes + W + free pool slots exceed 96 (85 + 4 + 8), then runs" "[ \"\$(rc $T)\" = 0 ] && L $T | grep -q 'E21_TC: waiting (our processes 85' && L $T | grep -q 'E21_TC: our compute processes 0'"
@@ -292,4 +292,11 @@
 T=$(mk d11c ended); put "$T" stub_outside 60; run "$T"
 ok "D11c after Phase 20 the outside count does not hold a block" "[ \"\$(rc $T)\" = 0 ] && ! L $T | grep -q 'waiting (our processes'"
+T=$(mk d22 ended); put "$T" stub_sleep_E21_TC 6; B22=$(dirname "$T")
+( cd "$T/phase21_cert" && env -u P21_CORES -u P21_CERT_DIR P21_P13RUN="$B22/p13run" P21_P14RUN="$B22/p14run" P21_C2DIR="$B22/p14run/C2_Q3" \
+    P21_OURS="$B22/" bash p21_driver.sh > drv1.out 2>&1 ) & d22p=$!
+sleep 4; d22m=$(grep -o 'driver start pid=[0-9]*' "$T/phase21_cert/driver21.log" | tail -1 | cut -d= -f2)
+kill -KILL $d22m $(ps --ppid "$d22m" -o pid=,args= | awk '/p21_driver\.sh/ {print $1}') 2> /dev/null; wait $d22p 2> /dev/null; sleep 7
+rm -f "$T/phase21_cert/stub_sleep_E21_TC"; run "$T"
+ok "D22 a driver killed while its pool lives starts again: it takes the lock and keeps the running pool" "[ \"\$(rc $T)\" = 0 ] && ! grep -q 'another p21_driver.sh runs' $T/phase21_cert/drv.out && [ \"\$(grep -c '^pool start' $T/phase21_cert/pool.log)\" = 1 ]"
 T=$(mk d12); put "$T" stub_free 150; put "$T" stub_sleep_E21_TC 6; ( sleep 5; rm -f "$T/phase21_cert/stub_free" ) &
 ( while [ ! -f "$T/phase21_cert/calls.log" ]; do sleep 0.2; done; echo 150 > "$T/phase21_cert/stub_free"; sleep 4; rm -f "$T/phase21_cert/stub_free" ) &
@@ -452,7 +459,10 @@
 P.jobs = []; started.clear()
 open(os.path.join(d, "pool_limit"), "w").write("64\n")
-P.jobs = [mkj(200 + i) for i in range(30)]
+P.jobs = [mkj(200 + i) for i in range(40)]
 P.queue = [mkj(12)]; P.admit(P.context())
-ok("P4 disk: 30 running main jobs reserve 3 TB: no further job", started == [])
+ok("P4 disk: 40 running main jobs reserve 4 TB: no further job", started == [])
+P.jobs = [mkj(200 + i) for i in range(39)]; P.admit(P.context())
+ok("P4 disk: 39 running main jobs: a 40th starts (4 TB at the limit)", started == ["j12"])
+P.jobs = []; started.clear()
 P.jobs = []; started.clear(); open(os.path.join(d, "pool_limit"), "w").write("16\n")
 free["v"] = 1000 * GB + 100 * GB - 1
```

## PREREG_phase21.md

Title line changed and Section 14 appended:

```
# Phase 21 pre-registration: checked proofs for the closures of strata 39 to 42 of the k = 6 rebuild of R (draft 9, 3 December 2026; amendment 2 of 7 December 2026 in Section 14)

## 14. Amendment 2 (7 December 2026): the split between shards and pool after Phase 20

Amendment 1 (a higher ceiling of our processes, drafted on 3 December) was withdrawn before installation (ledger entry 637;
campaign/phase21_cert/amend1_withdrawn/); none of its text is in force.

Reason. The pool, not the shards, now sets the end of the phase. By 18:00 UTC on 7 December the pool had checked 275 jobs (the
bulk jobs of E21_S42 and E21_S41 about 1.0 CPU-h each, proofs about 7 GB and at most 21 GB), at about 0.75 jobs per pool slot
and hour, with about 90 jobs queued; about 43 % of the bulk rows so far are pending (E21_S42 34 of 75, E21_S41 230 of 540).
About 4,400 sets remain in E21_S40a to E21_S39f. At that share and rate the pool has about 1,900 more jobs and Section 7 before
it, about 3,200 slot-hours, against about 2,600 slot-hours of shards. At the registered split after Phase 20 (W 80 and 16 pool
jobs, or 72 and 24 with a long queue) the shards would end about 2.5 days after Phase 20 and the pool about 5.5 days after it,
with most of our 96 processes idle for the last 3 days; the phase would end about 13 to 14 December. These figures use the
rates measured so far and are estimates.

Change. After Phase 20 ends, W = min(56, sets) and at most 40 pool jobs, also when the pool's queue holds more than twice the
pool limit (the long-queue split becomes the same, 56 and 40). The ceiling of 96 of our processes, its counting, the block-start
rule and the split while Phase 20 runs (24 and 8, or 20 and 12) are unchanged. So that 40 main-pass jobs can run, the bound on
the reservations of running jobs (Section 4, Disk) rises from 3 TB to 4 TB; the free-space floor (1 TB of /ephemeral less the
unused reservations) and the watchdog (0.75 TB) are unchanged, and a proof is still deleted after its check, so the disk in use
stays near the sum of the running proofs. Sections 4 and 8 (the dry test's W, pool and disk checks) are read with these
numbers. One defect is mended at the same time: the driver started the pool without closing the descriptor of its lock
(driver21.lock), so a pool started by the driver's main shell held the lock and a driver could not start again while that pool
lived, as happened on 6 December (ledger entry 637); the pool is now started with that descriptor closed, as the watcher and
run_q14.sh already were (dry check D22). Nothing else changes.

Disk at 40 jobs. The start rule reduces to F0 - (n + 1) x 100 GB >= 1 TB, where F0 is the free space of /ephemeral plus the
sizes of the running proofs and n the running main-pass jobs, so 40 main-pass jobs need F0 of at least 5.0 TB (about 5.1 TB
now). A running tail-pass job reserves 300 GB, the place of three main-pass jobs, so with 4 tail jobs at most 28 main-pass jobs
fit under 4 TB. Our own proofs cannot set off the watchdog (the free space stays at least F0 less the reservations, 1 TB or
more) unless other use of /ephemeral grows. A pool held below 40 jobs by these rules is the disk rule working, not a fault.

Unchanged: the sets, blocks, order, budgets and seeds; every per-set and per-job limit; the cap of 8,000 CPU-h and its
amendment rule; the gates, decisions, controls, statements and reports. Blocks keep the W of their headers, so a block started
before the installation keeps its W. The driver writes the pool limit at its start, at every gate and at every block start, so
the new pool limit applies from the driver's restart.

Effect on results. Our processes stay at most 96, about the node's 104 physical cores (Section 4 and ledger entry 637), so the
load on each process does not rise; only the order in which shard work and pool work are done changes, and no row can change
status because of the change. The projections and gates take the new W and pool limit as their arguments. The reserve,
W x max(4 h, the shards' 95th percentile) + pool x max(2 h, the pool's 95th percentile) + 4 x 30 h, falls by at least 48 h
against 80 and 16 and by at least 32 h against 72 and 24, unless the pool's 95th percentile exceeds the shards' by more than
2 h. The driver is started as on 6 December, under nice 19, so the shards' priority does not change.

Procedure. The driver is stopped at a block boundary after Phase 20 has ended, after the boundary's clean check and report.
Planned: once Phase 20 has ended, the driver reaches E21_P20 after E21_S40a's clean check and report and halts there by itself,
because E21_P20's digest is not yet in the ledger (Section 7); if Phase 20 has not ended by then, the driver is stopped while it
waits for the pool before E21_S40b (SIGKILL of the process named in the last 'driver start pid=' line of driver21.log and of its
watcher). In either case the operator first checks that E21_S40a's clean check and report have run, and that no later block
(E21_P20, E21_S40b) has a shard file or a running process. The operator then writes cert/STOP, so that the pool starts no job; when the pool has exited, or 30 minutes after cert/STOP by stopping the pool (a job so
ended has no record and runs again from the start, as the restart rule of Section 2 provides), the first pin and the replaced
files are kept in pin_v1/ and the amended p21_driver.sh, cert21.py, t21_dry.sh and this file are installed. No pinned file
changes while a pool runs, because the pool checks pinned21.sha256 every hour. tests/dry21.out, tests/synth21.out and
tests/cert21.out are run again on the installed files; pinned21.sha256 is written again from the first pin's file list, with
the checks of pin21.sh other than those that the phase has not started (pin21.sh refuses once sets21 exists); cert/STOP is
removed and the driver is started again, which starts the pool. The code reviewer reviews the change before it is installed; a
ledger entry (PREREG21.amend2) records the old and new digests and the stop and restart times.

```
