# Code review of amendment 2 to PREREG_phase21.md

This file records the code reviewer's verdicts on amendment 2 (PREREG_phase21.md Section 14). The change set is AMEND2_changeset.md (SHA-256 0be1ede70da4c2afc87a7b44327b2cbece7f94efe0d0b734fc3f08f58155ff71). Ledger entry 641 (PREREG21.amend2) holds the digests of the files before and after the amendment.

## Revision 1 (verdict CHANGES, 2026-12-07 18:31 UTC)

**B1** (should; p21_driver.sh:22-23, 188 (start_pool)). The pool is launched without closing descriptor 8, so it inherits and holds driver21.lock. The watcher (line 302) and run_q14.sh (line 305) close it with 8>&-. Any driver restart while the pool lives therefore fails with exit 4 ('another p21_driver.sh runs'). After a halt, an operator decision or a fault review, the pool would have to be stopped first, losing the CPU of its running jobs. A pool restarted by the main shell repeats the problem; one restarted by the watcher does not.

Fix or check: Add 8>&- to the pool's launch in start_pool and say so in Section 14. Add a dry check: SIGKILL the driver while the stub pool lives, then start it again; it must take the lock and leave the pool running. amend2.sh needs no change: install and start already require that no pool runs.

**B2** (should; amend2.sh:34-50 (stopat, stop); p21_driver.sh:321, 383-392, 464-487). stopat kills the driver within about 2 s of E21_S40a/DONE. In the driver, q() writes DONE (line 321), and only then do runq return, clean_or_halt E21_S40a (header vs registration, missing sets, unclean rows: a halt) and report (strata: halts on exit 3 or 5, alerts on exit 2) run. The kill therefore pre-empts both. After the restart, the stratum loop skips blocks with DONE (line 465), so the driver never runs the registered clean check for E21_S40a; the next report's 'unclean E21_ folders' veto would withhold statements, but the halt and review entry would not happen. Separately, nothing checks that no later block (E21_P20, E21_S40b) started under the old split before the kill. Such a block would keep W 80 from its header, and with pool 40 its resume would wait for ours <= 96 - 80 - (40 - running), which can never hold.

Fix or check: In stop, run 'summarize21.py cleanq P21D E21_S40a MAN' and the strata report as the driver would, record their exit codes, and refuse to continue where the driver would halt (accept 0, 6, or 3 with a 'CPU cap' STOP). Also refuse if any E21_P20 or E21_S40b shard file, or any run_q14.sh or r14c.py run process of phase21_cores, exists. As an alternative to the first check, stopat can wait for the 'report written:' line logged after DONE.

**B3** (nit; PREREG_phase21.md Section 14 ('the reserve term grows by 16 pool jobs x 2 h'); Section 4 lines 208-210; summarize21.py:589). The reserve is W x max(4 h, p95 shard CPU) + pool x max(2 h, p95 pool CPU) + 4 x 30 h. Against the normal split (80, 16) it changes by 24 x (max(2 h, p95 pool) - max(4 h, p95 shard)), at least 48 h lower at the floors. Against the long-queue split (72, 24) it changes by 16 x (the same difference), at least 32 h lower. The sentence names only the pool term.

Fix or check: State the net change: the reserve falls by at least 48 h against 80/16 and 32 h against 72/24, unless the pool's 95th percentile exceeds the shards' by more than 2 h.

**B4** (nit; PREREG_phase21.md Section 14 ('the new pool limit applies from the first block started after the installation'); p21_driver.sh:94-104, 356, 444, 539). split() writes cert/pool_limit at the driver's start (line 539) and in every gate and runq. So pool 40 applies from the restart itself, not from the first new block. At the planned boundary nothing runs and this is harmless, but the sentence is inaccurate, and it matters for B2's resume case.

Fix or check: Reword: 'from the driver's restart (split at start, at every gate and block start)'.

**B5** (nit; PREREG_phase21.md Section 14 (Disk); cert21.py:671-677). The free-space rule reduces to F0 - (n + 1) x 100 GB >= 1 TB, where F0 is the free space plus the running proofs' sizes. 40 main jobs therefore need F0 >= 5.0 TB; at about 5.1 TB the margin is one job. Each running tail job (300 GB) takes the place of three main jobs (two more than a main job), so with 4 tails at most 28 main jobs fit under 4 TB. The watchdog cannot fire from our own proofs (free stays >= F0 - reservations >= 1 TB) unless other use of /ephemeral grows. The stall rule is unaffected while jobs run.

Fix or check: State these conditions in Section 14, so that a disk-held pool below 40 jobs is read as the disk rule working, not as a fault.

**B6** (nit; amend2.sh:88 (start); PREREG_phase21.md Section 14 (Effect on results)). start launches the driver under nice -n 19, which run_q14.sh and the shards inherit (the pool steps set nice 19 themselves). If the 6 December start ran the driver at nice 0, shards from the next block on would compete at a lower priority against other users' work. With wall-time per-set limits that could raise time-outs, against Section 14's statement that the load on each process does not rise.

Fix or check: Start the driver at the niceness of the 6 December start and record it in PREREG21.amend2 (or state the change and its effect).

Scope declared by the reviewer: Static review only; the analysis kernel was unavailable, files were read in the control-plane kernel. The staging dry-run result was not yet available; the niceness of the 6 December driver start could not be checked.

## Revision 2 (verdict APPROVE, 2026-12-07 18:42 UTC)

**B1** (should; p21_driver.sh:188; t21_dry.sh D22; PREREG Section 14). the pool inherited driver21.lock

Fix or check: Verified: the pool is launched with 8>&-, the only driver change in revision 2. D22 kills the driver while its stub pool lives and restarts it: rc 0, no 'another p21_driver.sh runs', one pool start. It would fail without the fix. D16 (a second driver exits 4) still holds. Section 14 names the defect.

**B2** (should; amend2.sh stopat/stop; PREREG Section 14 Procedure; p21_driver.sh:464-508, 575-577). stop pre-empted E21_S40a's clean check and report; a later block could start unseen

Fix or check: Verified: stopat waits for the 'report written:' line logged after DONE, and exits if the driver stops by itself or a later block starts. stop refuses without that report line, on any 'HALT: E21_S40a' line, or on any E21_P20 or E21_S40b shard file or Phase 21 shard process. The planned halt at p20_block (halt6 for the E21_P20 digest) comes after S40a's clean_or_halt and report. After a restart, p20_block runs after stratum 41 (main flow line 576), so E21_P20 still precedes E21_S40b. See B7 for the fallback kill path.

**B3** (nit; PREREG Section 14 (Effect on results)). reserve change stated incompletely

Fix or check: Verified: the net change is stated (at least 48 h lower against 80/16, at least 32 h against 72/24, with the stated exception).

**B4** (nit; PREREG Section 14 (Unchanged)). pool limit applies from the restart, not the first new block

Fix or check: Verified: the reworded text matches split() at start, at gates and at block starts.

**B5** (nit; PREREG Section 14 (Disk at 40 jobs)). disk conditions at 40 jobs unstated

Fix or check: Verified: F0 >= 5.0 TB for 40 main jobs, tail jobs take three main places (28 main with 4 tails), and the watchdog cannot fire from our own proofs.

**B6** (nit; amend2.sh start; PREREG Section 14). nice 19 at restart may change shard priority

Fix or check: Resolved by the operator's statement that the 6 December start also used nohup setsid nice -n 19; Section 14 records it. The command itself was not seen here.

**B7** (nit; amend2.sh stopat (second loop: last=$(tail -n 1 ...))). The kill fires only if the last line of driver21.log is a 'waiting for the pool' or 'E21_S40b: waiting' line. In wait_pool the waiting line (every 12th call) is followed in the same call by watch_once. That call runs the memory round when 3,600 s have passed, and the round always logs a 'free memory ...' line. At wait_pool's entry the main shell's memory stamp is old (the watcher subshell ran the rounds during the pass), so the first memory round coincides with the first waiting line. Twelve calls of 300 s and more keep the two in step, so the last line is then usually the memory line and the fallback kill may never fire. The driver would go on to E21_S40b under the registered split; stopat would then exit 'a later block started' and the amendment would wait for the next boundary. That costs time, not results.

Fix or check: Test the last progress line after the report rather than the last line, e.g. the last line after t0 that matches 'waiting for the pool|: waiting \(|start E21_|HALT|report written', and kill when it is a waiting line.

**B8** (nit; PREREG Section 14 Procedure; amend2.sh stopat first loop; p21_driver.sh:373, 499-501). Two cases are not described. (1) On the kill path (Phase 20 still running at S40a's report), E21_P20.json does not yet exist. The restarted driver builds it at its first p20_block and halts once more (halt6) for the ledger digest, so the operator records it and starts the driver again; with B1 fixed, the pool keeps running across that halt. (2) If the report after S40a exits 2 (SOLVED rows of support <= 137 or HIT files), report() alerts and returns without a 'report written:' line. stopat then waits indefinitely and stop refuses. That is acceptable for such an event, but it is not described.

Fix or check: State both in Section 14 (or in amend2.sh's header).

Scope declared by the reviewer: Static review only; the revision 2 staging dry run (with D22) had not reported yet; the 6 December start command was taken as stated.

## Finding raised during the install (8 December 2026, 16:25 UTC)

**B9** (should; amend2.sh test/pin order; pin21.sh:34-36 (tests/*.out are pinned files); cert21.py:896-902). The proposed fix repeats the failure with another file. pinned21.sha256 lists tests/cert21.out. If the v2 pin is written before the rerun, the pin holds the failed cert21.out's digest. Running 't21_cert.py > tests/cert21.out' truncates that file when the run starts, so test C's pool, which checks every pinned file at its start, halts with 'a file differs from pinned21.sha256: tests/cert21.out'. Only the real pool of test C runs digests_ok. The dry and synth pool units do not, which is why dry21 and synth21 were unaffected.

Fix: Run t21_cert.py as at the first pin, with no phase21_cert/pinned21.sha256 present: nothing reads it while neither driver nor pool runs, and pin_v1/ keeps v1. Remove the file (and any pre-test v2), write tests/cert21.out, then run amend2.sh pin, which writes v2 from pin_v1's list and checks all four outputs. A workable alternative is to write the output to a temporary file and move it into place after the run. Record in PREREG21.amend2 that the first test-C run failed on the v1 pin check and that the tests ran without a pin file.

Disposition: the operator moved pinned21.sha256 (identical to pin_v1/pinned21.sha256) to /ephemeral/sarang/amend2/pinned21.sha256.v1_live and reran t21_cert.py with no pin file present. The run ended with 55 PASS, 0 FAIL and CERT21_OK. amend2.sh pin then wrote pinned21.sha256 v2 (SHA-256 6813410805223615d89fa1b092e7240816c78b10fc6d0d22a321106df247c031, 101 files) at 16:59:54 UTC. The failed first run is kept as cert21_run1_failed.out. No code file changed.
