# Code review loop ledger: Phase 12 W2/W3 tools and the G02 job script

Reviewer: code reviewer, read only, single reviewer, at most 3 rounds (sol-loop workflow with a code reviewer).
Scope: jobs/g02_cmd.sh, w3/m6_estimate/sweep_m6.py, m6worker.py, control_assume.py, w3/bfsdy12.c, audit/ckpt_census.py,
audit/rec_census.py, w2/w2_lift.py.

## Round 1 (15 November 2026, verdict CHANGES, 0 blockers, 3 should, 8 nits)

Declared limits: no C compiler and no Linux in the reviewer's sandbox (bfsdy12 and g02_cmd.sh not run, cadical153 not
run); the S3 timing comes from the Phase 6 cap 144 log on another machine; ckpt_census tested on one synthetic checkpoint.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | ckpt_census counted HKS starts whose name contains 139 as 139 seeds (142 / 9 / 17,238 instead of 4 / 9 / 17,376) | FIXED: the four seeds are listed explicitly; checked 4 / 9 / 17,376. G01's census on the host used the old code; the G02 job recomputes it from G01's checkpoint (G01/ck_fixed) |
| S2 | should | rec_census raised KeyError on best.jsonl (no key field) | FIXED: key, start, walk read with get |
| S3 | should | cap 145 BFS with room for 40 million states cannot finish visiting them by the deadline, so neither CLOSED nor TRUNCATED would be printed | FIXED: MAXS = remaining seconds x 900,515 / control seconds x 0.8, at most 40 million; PREREG updated |
| N1 | nit | controls do not gate the main runs; m5 control has no timeout | FIXED: cap 145 runs only if cap 144 closes at 900,515 / 12,334,474; the sweep runs only if both m6 controls pass; timeouts added |
| N2 | nit | the sweep may start an instance just before the deadline | FIXED: the sweep gets DEADLINE minus 1,800 s |
| N3 | nit | not every input is hashed | FIXED: all inputs in the sha256sum line |
| N4 | nit | a SAT recorded by an earlier job does not stop a later one | FIXED: sweep_m6 stops at start when the results file holds a SAT |
| N5 | nit | m6worker wrote UNSAT for any falsy solver answer | FIXED: UNSAT only when solve() returned False, otherwise ERROR |
| N6 | nit | w2_lift kept status solved after a failed verify and stopped on an exception | FIXED: verify_failed and check_error statuses; verify printed |
| N7 | nit | off_known.json has no walk index | FIXED: one representative walk index per raw pattern |
| N8 | nit | a failed G02 would leave the job held by W3 for about 11.7 h | FIXED: if G02 produced no summary, the sweep is stopped (results persist) and the BFS is killed (own process only) |

## Round 2 (15 November 2026, verdict CHANGES, 0 blockers, 2 should, 4 nits)

The reviewer confirmed S1 to S3 and N1 to N7 (seed split recomputed as 4 / 9 / 17,376 on the start file) and found the N8
fix incomplete. Declared limits as in round 1 (no Linux, no C compiler; census timing from 64 synthetic keys).

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| R2-1 | should | the G02 failure test also fires after a long G02 that was killed late, and would then kill a long BFS and lose its result | FIXED: the test is the absence of G02/ckpt.npz (written after the first 600 s) |
| R2-4 | should | the final ls exits 2 on a normal run (no hits/), so every job would read as a failed control | FIXED: || true |
| R2-2 | nit | when gpu-run refuses at once, the BFS may not have started yet, so pkill misses it | FIXED: each BFS run is skipped when STOP exists |
| R2-3 | nit | the pkill pattern is not specific to this job on a shared login | FIXED: BFS=$PWD/bfsdy12 (job uuid in the path), pkill -f "$BFS smirnov_dy" |
| R2-5 | nit | the G01 census runs in the foreground before G02 | FIXED: runs in the background, waited for at the end |
| R2-6 | nit | no stated outcome when the cap 145 timeout fires first | FIXED: PREREG adds "stopped at the deadline", reported from the last progress line and dump.txt |

## Round 3 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 5 nits)

R2-1 to R2-6 confirmed. Declared limit: nothing executed (bash could not start in the reviewer's sandbox). Nits, all applied
without a further round (nit fixes need none): F1 the plan file says "stopped" when STOP skipped the BFS; F2 the early
failure test uses only the absence of G02/ckpt.npz; F3 a second pkill after 5 s closes the start race; F4 the G01 census
lines are printed in the job summary; F5 TIMEOUT, ERROR and KILLED_AFTER_SAT records carry the solver. Loop closed at
round 3 with APPROVE.

# Change set 2: driver progress log, Hensel fallback, G03 and G04 job scripts (after council round 1)

## Round 1 (15 November 2026, verdict CHANGES, 0 blockers, 1 should, 10 nits)

Declared limits: nothing executed (sandbox could not start; no Linux); Hensel correctness checked by derivation (the lead's
numeric control lifted all 18 R family states); restart count estimate provisional.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | a gpu-run refusal would burn every remaining G03 restart within a minute | FIXED: a unit without summary.json is followed by a 300 s pause; the units with a summary are reported |
| N1 | nit | progress.jsonl is appended and never truncated | FIXED: emptied at start |
| N2 | nit | progress busy_s includes the scramble | FIXED: scramble_busy_s added to each line |
| N3 | nit | step 1 unsolvable repeats for every column order; docstring | FIXED: return at once; docstring corrected |
| N4 | nit | fallback not in try/except; exact solver reason lost; PREREG says every state | FIXED: try/except, exact_reason kept, PREREG says first state of every pattern |
| N5 | nit | the field is not in the W2 rows | FIXED: p written in every row; G04 analysis runs W2 with --p 2 |
| N6 | nit | ledger and PREREG wording disagree with the code | FIXED: SOL_LEDGER (schoolbook control only), COUNCIL_LEDGER (infeasible excluded), PREREG (about 32 restarts, nbest), docstring (no rational scheme on an infeasible pattern) |
| N7 | nit | checkpoints not under the persistent folder per job; may be left on the host | FIXED: G01/G02 checkpoints also copied to the persistent folder with cp -n, unit and G04 checkpoints under a per-job folder with mv -n / cp -n; transfer_limits set at submit |
| N8 | nit | control_assume.py hashed in G03 but not used | FIXED: removed from the list |
| N9 | nit | G04 lacks the early-failure stop | FIXED: STOP when G04 wrote no checkpoint |
| N10 | nit | the control gate checks only that progress.jsonl exists | FIXED: the last line must parse, have tag final and match steps_per_walk |

## Round 2 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 4 nits)

S1 and N1 to N10 confirmed except N6 (wording incomplete, nit). Nits applied without a further round: F1 only restarts that
wrote summary.json count toward the 36 (the attempt index still sets folder, seed and cap); F2 the persistent checkpoint
copies are hashed; F3 docstring, COUNCIL_LEDGER and PREREG say the fallback also runs on every rank <= 22 pattern whatever
the exact answer (cross-check); F4 usage line and PREREG name --p 2 for G04. Loop closed at round 2 with APPROVE.

# Change set 3 (council round 2 amendments)

Files: w2/hensel_fallback.py, w2/w2_lift.py, audit/ckpt_census.py, jobs/g03_cmd.sh, jobs/g04_cmd.sh, PREREG_phase12.md,
against commit 6d9b8c3e. Reviewer Reviewer A; at most 3 rounds.

## Round 1 (15 November 2026, verdict CHANGES, 0 blockers, 2 should, 9 nits)

Declared limits: the reviewer's sandbox did not start, so there was no git diff and nothing was executed; the six files were
read in full. S2 was conditional on gpu-run's exit status, which the reviewer could not see. Run-time estimates are
provisional.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | in G03 attempts 0 to 2 the per-walk record gap (one counter for every rank-23 row) can keep a 137 state out of records.jsonl, and the banner read only records.jsonl | FIXED: new jobs/hitcheck.py reads summary.json (min_best_support, min_rank_now, records_by_rank_support) and records.jsonl line by line (truncated line skipped); PREREG clause on the shared gap and on coverage via first-best states. Tested on the four G00 summaries (no output) and a synthetic folder (verify failure, three hit sources, truncated line) |
| S2 | should | the rc 2 stop relied on gpu-run passing through the driver's status | FIXED: RC is set to 2 when hitcheck reports VERIFY_FAILED or the driver printed EXACT CHECK FAILED. Checked on k999: gpu-run ends with wait $JOB; RC=$?; exit $RC, so it does pass the status through; the new test is a second guard |
| N1 | nit | PREREG: fallback on the first state only; R track records only 137 | FIXED: up to six states plus the all-coordinates try for rank <= 22; R-track sentence names the sampled 138 rows of attempts 0 to 2 |
| N2 | nit | off-known states carry start=None | FIXED: start name from STARTS passed into census() |
| N3 | nit | ckpt_census docstring describes seed139 as names containing 139 | FIXED: explicit four seeds and four categories named |
| N4 | nit | no rank histogram by category for the mobile rank-24 share | FIXED: rank_hist in each best_by_category entry. Tested on a synthetic checkpoint packed from 40 strict starts (categories, start names, exact V round trip) |
| N5 | nit | 300-character cut of rec_census output can drop the off-R fields | FIXED: named keys printed with python -c |
| N6 | nit | G04 has no hit banner | FIXED: hitcheck with threshold 138 over F2, banner and exact-check line; driver tail saved to G04.out |
| N7 | nit | the 300-pattern cap holds only with --limit 300 | FIXED: default 300 |
| N8 | nit | all-coordinates mode runs 8 column orders and may time out with reasons lost | FIXED: tries=3 in all-coordinates mode |
| N9 | nit | sha256sum before set +e | FIXED: set +e first; hitcheck.py added to the hashed inputs. bash -n passes for both scripts on k999 |

## Round 2 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 3 nits)

S1, S2 and N1 to N9 confirmed; the reviewer also checked that the per-walk BEST_S makes the summary-based hit test complete
for rank-23 states at 137 or below. Declared limits: sandbox did not start, nothing executed; files read in full. Nits applied
without a further round: R2-N1 the PREREG sentence and the script comment now say G03 also stops on exit status 2 from
gpu-run (which passes the driver's status through), matching the code; R2-N2 a nonzero hitcheck exit appends HITCHECK_ERROR,
an unparsable summary.json prints BAD_SUMMARY and records.jsonl is still read, and both flags raise the banner in G03 and G04
(tested: clean, truncated summary, no summary); R2-N3 the w2_lift docstring describes the six-state and all-coordinates
fallback and the 300-pattern default. bash -n passes for both scripts on k999. Loop closed at round 2 with APPROVE.

# Change set 4 (council round 3 amendments)

Files: flipgpu.py (driver; kernel unchanged), jobs/hitcheck.py, audit/ckpt_census.py, w2/w2_lift.py, audit/verify_modp.py (new),
jobs/g03_cmd.sh, jobs/g04_cmd.sh, PREREG_phase12.md, against commit 96dc0ef3. Reviewer Reviewer A; at most 3 rounds.

## Round 1 (15 November 2026, verdict CHANGES, 0 blockers, 1 should, 5 nits)

Declared limits: sandbox did not start, nothing executed, no git diff; files read in full. The reviewer checked the
--max-steps loop bound, the last launch length, the summary fields and the max_steps = 0 path against the unchanged kernel.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | the 5,000-line cap on off_known_states.jsonl is applied in walk order, so states at 138 or below (W2 inputs) can be dropped while 139 rows are kept | FIXED: the cap bounds support 139 rows only; states at 138 or below are always written. Tested with a temporary copy (cap 2, empty known keys): two 139 rows written, four 139 rows dropped, both 138 rows written; PREREG 'Census output' says so |
| N1 | nit | --max-steps check never runs the shortened last launch; no exact-check fields; traceback on a missing summary | FIXED: --max-steps 9000 (last launch 1000 steps), the four verify equalities added, the load wrapped (MAXSTEPS_FAILED with the error) |
| N2 | nit | three 'attempts 0 to 2' passages and the 'Analysis' coefficient sentence lack pointers; 'censuses run one at a time' loose | FIXED: pointers inserted; wording 'the unit censuses run one at a time, and the G01/G02 recensus runs beside them' |
| N3 | nit | report loops merge errors into fixed-length tails | FIXED: per-file '2>/dev/null or echo missing', no merged tails; per-unit line also prints V rows written and 139 rows dropped |
| N4 | nit | a scramble state at or below the threshold cannot be verified or lifted | FIXED: before the reset, up to 100 such states are written with coefficients to scramble_best.jsonl (valid flag from the driver's check); PREREG updated |
| N5 | nit | verify_modp reports the stated rank, not a recount | FIXED: products, effective rank (three nonzero factors) and rank_mismatch printed; tested on a 22-row state labelled 23 (flagged, invalid) |

Also: the PREREG and both ledgers had CRLF line endings in the parts appended from Python on Windows; normalised to LF.
bash -n passes for both scripts on k999.

## Round 2 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 4 nits)

S1 and N1 to N5 confirmed (N4 with residual nits). Declared limits: nothing executed; files and the kernel read in full.
Nits applied without a further round: R2-N1 scramble_best.jsonl keeps the 100 lowest states (sorted by support, stable)
rather than the first 100 in walk order; R2-N2 hitcheck text, G03 banner and driver docstring name scramble_best.jsonl (and
progress.jsonl); R2-N3 the scramble_best valid flag also checks the support, and summary.json records scramble_best_written
and scramble_best_valid (outside 'verify'); R2-N4 verify_modp reports rows_given and flags rows_given != rank (tested on
23 rows labelled 22). bash -n passes on k999. Loop closed at round 2 with APPROVE.

# Change set 5 (operational GPU patch after G02's watchdog stop)

Files: jobs/g03_cmd.sh, jobs/g04_cmd.sh, PREREG_phase12.md 'Operational amendment', commit 634f7559 against 4adeb368. G03 was
submitted with this patch before review (otherwise the GPU would have stood idle); the review applies to G04 and Block 2.

## Round 1 (15 November 2026, verdict CHANGES, 0 blockers, 2 should, 4 nits)

Declared limits: no git diff (sandbox did not start); working-tree files and the host notes read; gpu-run behaviour taken
from the brief; S2 figures scaled from G01 and provisional. The reviewer confirmed that no path lets a unit start without
gpu-run's need + 6 GB guard.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | pick_gpu takes the freest GPU even when GPU 1 has room; host rule 'only GPU 1, ask first'; user approval read as conditional | FIXED for G04 and Block 2: GPU 1 whenever it has >= 16 GB free, else the freest qualifying GPU, else GPU 1; PREREG wording 'when GPU 1 is full'. G03 keeps the pinned script (running) |
| S2 | should | duty 0.9 at unchanged wall time buys depth, not speed; G04 record bound (five rows per walk) and Block 1 hours stale | FIXED: G04 190 wall minutes (about its registered 165 busy minutes), so about five rows per walk still hold; job deadline 13,200 s; PREREG states that G03 spends the duty as depth and that Block 1 is about 25 busy hours |
| N1 | nit | pick_gpu edge cases (empty output, non-numeric values, hung nvidia-smi) | FIXED: timeout 60, numeric guards, END block always prints; tested on k999 with real and six simulated inputs (GPU 1 free -> 1; GPU 1 full -> freest; none -> 1; malformed -> 1; empty -> 1; NVML error -> 1) |
| N2 | nit | Host rules and the Block 1 hours sentence lack pointers | FIXED: bracketed pointers added |
| N3 | nit | GPU co-tenant load not logged per unit | FIXED for G04 (utilization, memory used and free logged before the run); Block 2 units will do the same; G03 logs the GPU index only (running) |
| N4 | nit | G04 has no retry when gpu-run refuses at the start | FIXED: one retry after 300 s when neither a checkpoint nor a summary exists |

bash -n passes for g04_cmd.sh on k999.

## Round 2 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 5 nits)

S1, S2 and N1 to N4 confirmed. Declared limits: nothing executed; files read in full; timeline estimates provisional (nominal
G04 job end about T0 + 13,210 s, worst retry case about T0 + 13,400 s). Nits applied without a further round: X2-N1 a first try
that wrote no checkpoint is kept as G04_try1 before the retry (comment and PREREG reworded: the retry starts afresh with seed 301);
X2-N2 timeout 30 on both nvidia-smi logging calls; X2-N3 pointers rewritten (GPU 1 when it has 16 GB free, else the freest such
GPU; G03 the freest; duty 0.9; Block 1 about 25 busy hours) and a 190-minute pointer at the G04 passages; script comment carries
the approval's condition; X2-N4 PREREG states that G03's duty is spent as depth, outside the approval's condition, and that the
user is informed; X2-N5 a G04 stopped after its first checkpoint is reported as partial and not re-run in Block 1.
bash -n passes on k999. Loop closed at round 2 with APPROVE.

# Change set 6 (Block 2 tools)

Files: analysis/b2_stat.py, analysis/b2_decide.py, jobs/b2_ladder_cmd.sh (new, commit e14c38d0), against the binding Block 2
rules of PREREG_phase12.md. Reviewer Reviewer A; at most 3 rounds.

## Round 1 (15 November 2026, verdict CHANGES, 1 blocker, 4 should, 8 nits)

Declared limits: nothing executed (sandbox did not start); files read in full; start supports of hks3, hks1783, hks1784 taken
from the brief (the lead checked them: support 139, all on K139); the 55-minute unit time is an estimate.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| B1 | blocker | the event rule and futility used counts over mobile non-seed walks only; the binding text does not narrow them | FIXED: b2_stat writes an all-walk events block (walks_le138, walks_le137, low_rank, N139_all); b2_decide uses it for the event rule and futility; ranking levels unchanged. The lead checked that the three HKS starts at 139 are on K139, so N139_all is not inflated by starts; patterns of starts (hks2688-2690 at 140, hks1888-1889 at 141, off-known) are excluded from the pattern counts so that unmoved walks count nowhere (registered) |
| S1 | should | events counted walks at <= 137 twice (cand + N138) | FIXED: events = walks_le138 + low_rank, each walk once |
| S2 | should | final 'ls HIT_*' ends a clean job with status 2 | FIXED: '|| true' and 'exit 0' |
| S3 | should | a partial unit gets config None and breaks b2_decide | FIXED: the job passes PPLUS and CAP to b2_stat, used without summary and asserted against it otherwise; b2_decide skips and lists stat files without a configuration |
| S4 | should | a unit admitted with an hour left can outlive the deadline by two hours | FIXED: --minutes is capped by the time left minus 15 minutes |
| N1 | nit | D139 exclusion not registered | FIXED: registered in PREREG 'Block 2 tools' with the start-pattern exclusion |
| N2 | nit | event ties broken silently by key order | FIXED: a tie is reported (choice null, tied list) and decided by the lead; registered |
| N3 | nit | rung-2 reference, unranked configurations, futility scope are readings of the tool | FIXED: docstring and PREREG state them; futility output carries its scope |
| N4 | nit | RC not tested; 'EXACT CHECK FAILED' grep reads two lines only | FIXED: RC = 2 stops the ladder; tail -n 4 |
| N5 | nit | checkpoint not kept on an exact-check stop | FIXED: moved to the persistent folder before the stop |
| N6 | nit | descriptives lack move counters and the mobile rank-23 share | FIXED: counters copied from the summary; final_rank23_fraction_mobile added |
| N7 | nit | ranked ignores exact checks and census mismatch | FIXED: ranked requires the four verify equalities and no support mismatch in ck/census.json |
| N8 | nit | arguments checked after the control (exit 2); _try folders not hit-tested; sleep after the last try | FIXED: arguments checked first (exit 4); hitcheck on each failed try before it is renamed; no sleep after try 3 |

Tests after the fixes: b2_stat on two synthetic checkpoints (40 strict starts: all levels and events 0; 4 seed walks plus 4
R-pattern walks on an immobile start index, no summary, spec 0.0005/165: events walks_le138 = 4, levels 0, not ranked);
b2_decide on five cases (full tie -> reference and futile; a seed-walk event -> event rule, not futile; tied events -> no
choice, tie listed; an off-known 139 pattern only in N139_all -> reference, not futile; a stat file without configuration
skipped and listed).

## Round 2 (15 November 2026, verdict APPROVE, 0 blockers, 0 should, 8 nits)

B1, S1 to S4 and N1 to N8 confirmed; the reviewer checked start_info and pattern_mins (mask packing, broadcasting, both
exclusions). Declared limits: nothing executed; unit timings provisional. Nits applied without a further round: Y2-N1 the
deadline guard is 4,500 s, so an admitted unit has at least 60 minutes; Y2-N2 RC = 2 counts as an exact-check failure only
with a summary.json, otherwise it is logged separately; Y2-N3 the job exits 2 when the ladder stopped on a failed exact check,
0 otherwise; Y2-N4 a partial unit takes low_rank from the checkpoint's current ranks and from records.jsonl; Y2-N5 ranked
requires max_steps 30,000,000 and an existing census without support mismatch; Y2-N6 a failed try with a HIT writes a marker
and a banner; Y2-N7 the futility call must cover every ladder unit of both rungs (docstring, scope string, PREREG (6));
Y2-N8 a sole ranked configuration is not chosen by ranking (docstring, PREREG (4)). bash -n passes on k999.
Loop closed at round 2 with APPROVE.


# Change set 7 (long-run mode and kept-data wrapper)

Files: jobs/b2_ladder_cmd.sh (mode 3; PERS from the environment), jobs/b2_long_job.sh (new), PREREG_phase12.md ('Operational
note on storage'), commit c35fd9d5 against 89cdb389. Reason: the registered long run of Block 2, and the node's storage rule of
17 November (kept data in /data/ruchita-v2, one folder per run, jobs run from inside it). Reviewer Reviewer A; at most 3 rounds.

## Round 1 (17 November 2026, verdict CHANGES, 0 blockers, 2 should, 6 nits)

Declared limits: static review only (a stub simulation could not start in the reviewer's sandbox); env.sh taken from an earlier
probe; gpu-run's environment pass-through assumed; timings from the 15 ladder summaries in the repository. The lead then checked
the node: gpu-run exports its variables and runs the command with taskset and nice, so the environment passes through; env.sh
sets no CuPy cache. A stub dry run of both scripts was executed on the node (jobs/test_cs7_stub.sh; results in round 2's brief).

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | a later job with an overlapping range would rerun units with the same seeds in a new folder (a replacement, and two stat files for one unit) | FIXED: the wrapper refuses (exit 5) any unit for which some runs/B2L_*/B2_units.log has a 'B2/r3_uKK try' line; the run id carries the UTC start time; dry run: 'wrap 11 2' after units 9-11 refused |
| S2 | should | a hit found in a failed try (no checkpoint) does not end a mode-3 job | FIXED: UHIT per unit, set by a try-level HIT; the mode-3 stop tests HC or UHIT and exits 7; dry run: hit in a failed first try of u10 stops the job after u10, exit 7 |
| N1 | nit | a unit started with 75 to 80 minutes left could be cut by its wall limit and waste a unit number | FIXED: start margin 90 minutes in mode 3 (75 otherwise); log text gives the measured 38 to 65 wall minutes |
| N2 | nit | unbound arguments under set -u, N = 0, leading zeros read as octal, units above 35 | FIXED: defaults, regex '^(0|[1-9][0-9]*)$' in both scripts, N >= 1 and FIRST+N-1 <= 35 in the wrapper; dry run: all bad forms exit 4 |
| N3 | nit | non-atomic folder test, unchecked cd, archive overwrite, silent archive failure, nvidia-smi without timeout | FIXED: mkdir without -p, cd checked, existing archive refused, failure reported, timeout 60 |
| N4 | nit | harness timeout shorter than deadline plus census and archive would lose the copy-back | ADOPTED: jobs submitted with run_timeout_s 46,800 |
| N5 | nit | PREREG silent on same-seed retries of a try, shifting first units, manual census after a kill; the copy of earlier data stated before it was done | FIXED: paragraph 'Additions after code review (code review loop Z1 ...)'; the copy was made and checked before that paragraph was written |
| N6 | nit | earlier rungs may have used CuPy's default cache under /home/nvidia | CHECKED: ~/.cupy/kernel_cache (252 KB, created in July, shared by the login) holds files dated 14 and 16 November; nothing deleted; the user is told; the long run sets CUPY_CACHE_DIR in its run folder |

## Round 2 (17 November 2026, verdict APPROVE, 0 blockers, 0 should, 4 nits)

Declared limits: static review (the reviewer's sandbox did not start); node facts and the stub output taken from the brief.
S1, S2 and N1 to N6 of round 1 confirmed. After the verdict the lead fixed the nits and reran the stub dry run on the node
(jobs/test_cs7_stub.sh): modes 1 and 2 identical to the old script in calls and B2_units.log; mode 3 numbering 5309 to 5311;
final hit exit 7; a hit in a failed first try with a clean retry exit 7 (the final hitcheck reports nothing, so the try-level
path is isolated); three tries without a checkpoint exit 8 with no call for the next unit; wrapper arguments exit 4; overlap
refused with exit 5.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| Z2-N1 | nit | the deadline test after a failed try exits 0 although a try-level hit was found, and logs 'not started' for a started unit | FIXED: HITSTOP=7 set there in mode 3; the log line names the try and says the unit counts as killed |
| Z2-N2 | nit | the unit guard does not see a live job's units that have not started | ADOPTED as procedure: jobs with overlapping ranges are never live together; checked before each submission (PREREG) |
| Z2-N3 | nit | the stub test of the try-level hit did not isolate UHIT; the mode 1/2 diff kept the PERS field | FIXED: hit marker written by the failing try only; diff without PERS plus a diff of B2_units.log |
| Z2-N4 | nit | start-up failures could use up every remaining unit number of a job | FIXED: in mode 3 three tries without a checkpoint stop the job (exit 8); registered |

# Change set 8 (long-run reporting: make_report12.py states, build_paper_v9.py pending, analysis/harvest_long.py)

Reviewer Reviewer A; at most 3 rounds. Base e902a1c1; diff of the three paths to the working tree (artifact
cs8_diff.patch). Out of scope: the pinned job scripts and b2_decide.py. The reviewer was asked to read files only, so that
no extra kernel arms the shared host folder.

## Round 1 (17 November 2026, verdict CHANGES, 0 blockers, 1 should, 12 nits)

Declared limits: read files only, ran no code; PREREG lines 300 to 387, make_report12.py outside lines 81 to 171, ledger
entries 562 to 571 and part of one summary.json read. The lead checked S3, S6, S11 and S13 against the files (the ladder's
'!!!' lines for VERIFY_FAILED, BAD_SUMMARY and HITCHECK_ERROR; min_recorded_rank in summary.json; positive_control and budget
in entries 563 and 564; MONTHS at line 59) before fixing.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | the non-futile interim sentence sent every event to W2 'as registered'; W2 takes candidates only and a further block needs a candidate other than known138 or an off-known pattern and a review | FIXED: sentence states the registered consequence; the 'not complete' tail of Section 6 stays when the block has events |
| S2 | nit | a try-level hit before the first checkpoint has no stat.json, so the negative sentence could stand over it | FIXED: hit units of the 'ended' lines of jobs.jsonl block the negative sentence and are named |
| S3 | nit | every '!!!' line counted as a hit; exact-check and summary alarms not recorded; hitcheck continuation lines dropped | FIXED: hit = 'reported a hit', a try-level '!!!' line or a '!!!' block with a HIT line (continuations included); alarms recorded per unit |
| S4 | nit | backslash and drive names could leave the run folder on Windows | FIXED: such names refused; resolved paths checked |
| S5 | nit | side effects not atomic; a failure left a run folder that blocks a re-run | FIXED: all members, the run folder and the fragment checked first; extraction into a temporary folder outside the results, moved in after harvest.json; then jobs.jsonl and the fragment |
| S6 | nit | best_rank from min_rank_now only | FIXED: minimum of min_rank_now and min_recorded_rank |
| S7 | nit | documented exit 2, actual 1 | FIXED: refusals exit 2; other errors exit 1 with nothing in the results (docstring) |
| S8 | nit | a 'submitted' line without run_id, or a BOM, stops the report | FIXED: guarded; utf-8-sig |
| S9 | nit | 'complete' rested on the existence of decision_long.json | FIXED: complete only with a futility block over 36 units |
| S10 | nit | depth summed over summaries only, without saying so | FIXED: 'over the K units with a summary' when K differs |
| S11 | nit | fragment lacked positive_control and budget; outcome outside the ledger vocabulary; files path fixed | FIXED: control verdict and budget recorded; outcome best_support_N; files relative to the repository |
| S12 | nit | JOB_ID not checked against jobs.jsonl | FIXED: refused unless a 'submitted' line has this job (with this run id or none) and no line gives the run to another job |
| S13 | nit | duplicate MONTHS | FIXED: removed |

Checks after the fixes (lead): report branches with stand-in files for a futile block, a futile block with a try-level hit,
a block with events, and a decision over fewer than 36 units (stays 'in progress'); harvest on synthetic archives: normal job
with the fragment, re-run refused (2), hit on a continuation line with an exact-check alarm on another unit, backslash member
refused with nothing written, unregistered job refused, run given to another job refused, corrupt unit file (1, nothing in
the results, jobs.jsonl unchanged); report and paper regenerate; prose linter 0 problems.

## Round 2 (17 November 2026, verdict CHANGES, 0 blockers, 1 should, 5 nits)

Same reviewer, resumed; read files only, changed code and round 1 findings only. S1 to S13 confirmed fixed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S14 | should | requiring a decision over 36 units makes 'complete' unreachable when a unit was killed before a checkpoint (no stat.json), which the registration counts as a unit of the block | FIXED: complete when every unit number 0 to 35 appears in units_started of an 'ended' line and the decision covers every statistic on hand; units without a statistic are named in the interim sentence |
| S15 | nit | the Section 6 tail sent off-known patterns to W2 | FIXED: 'produced events (Section 3)' |
| S16 | nit | the paper treated 'complete with events' as finished | FIXED: pending is keyed on the report's 'so Phase 12 is not complete'; 17.11 has a third sentence for this state |
| S17 | nit | the try-hit sentence was too narrow ('before their first checkpoint') | FIXED: general wording, sources B2_units.log and jobs.jsonl |
| S18 | nit | a move across volumes is not atomic | FIXED: extraction into DIR/.<run id>.partial.<time> on the same volume, then os.replace; a failure leaves only that hidden folder |
| S19 | nit | relpath raises on another drive after the move | FIXED: computed before extraction, absolute path as fallback |

Checks after the fixes (lead): the round 1 harvest cases again (failure leaves only the hidden folder; a re-run then succeeds);
the interim sentence with all 36 unit numbers started and three statistics; a paper build from a copy of the report in the
events state (pending sentences present, the third 17.11 sentence present once); report and paper regenerate unchanged in the
current state; linter 0 problems.

## Round 3 (17 November 2026, verdict APPROVE, 0 blockers, 0 should, 3 nits)

Same reviewer, resumed; read files only. S14 to S19 confirmed fixed. Declared limit: whether 'so Phase 12 is not complete'
occurs elsewhere in the generated report was not read for lines 81 to 171 of make_report12.py; the lead counted it in the
whole generated report: once.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S20 | nit | in the 'complete with events' state the paper's other pending sentences still call the run itself pending | DECLINED as a known limit: a further block needs another review of the plan, and the write-up is revised then |
| S21 | nit | the docstring still said a failure leaves nothing in the results | FIXED: it names the hidden .partial folder |
| S22 | nit | every unit without a statistic was said to be killed before a checkpoint; an exact-check failure also leaves none | FIXED: the reason is referred to the harvest.json of each job; the two parentheticals of the sentence are merged |

Change set 8 closed with APPROVE after three rounds.

# Change set 9 (release 1.3 draft tools: repo_tools/build_release_v13.py, paper/build_long_v13.py)

Reviewer Reviewer A; at most 3 rounds. Base a41d2f06. Intent: build the release archive of version 1.3 (draft) as a
candidate without publishing it. The reviewer was asked to read files only.

## Round 1 (18 November 2026, verdict CHANGES, 0 blockers, 2 should, 11 nits)

Declared limits: the reviewer's python kernel could not start (the sandbox timed out arming the folder grant), so the
candidate archive was not opened (member listing, cited paths against members and v1.2 member modes not checked by it);
parts of the paper read. The lead ran those checks: v1.2 members are files of mode 0o666 and directories of 0o777; of 170
paths the paper cites with a top-level directory of the archive, 30 are not at the archive root: the 14 that are new in
version 1.3 all resolve inside the directory of their phase, and the 16 that were already cited in version 1.2 do not
(follow-up; not introduced here).

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | README keeps a second 'Section 13 of the paper' (disagreements), now Section 17 | FIXED |
| S2 | should | README 'every scheme file', 'every program', 'CODE_INDEX lists all programs' false for the v1.3 archive | FIXED: limited to Phases 1 to 8; one sentence names the four new directories |
| S3 | nit | REPRODUCE: not every run has a summary (G02) | FIXED |
| S4 | nit | README main results cover Phases 1 to 8 only | FIXED: one sentence from paper Section 18.8 |
| S5 | nit | 'complete record' while 58 files are left out | FIXED: first sentence names OMITTED_v13.tsv |
| S6 | nit | working-tree bytes after a git status check | FIXED: new directories read from HEAD (git ls-tree, git cat-file) |
| S7 | nit | --inputs and INCLUDE could pass without checking | FIXED: inputs normalised, entries outside campaign/ refused, count reported; INCLUDE must be in HEAD |
| S8 | nit | long form not tied to the archive built | FIXED: appendices compared with the old archive's; the note's ledger count compared with the archive's ledger |
| S9 | nit | 'byte for byte' check read with newline translation | FIXED: newline='' |
| S10 | nit | carried-over members lose mode and time | FIXED: kept (new members use v1.2's modes) |
| S11 | nit | 'pending' from the report, the date from the paper | FIXED: both from the shipped paper |
| S12 | nit | a failed archive left under the final name | FIXED: OUT.part, renamed after the read-back |
| S13 | nit | ledger and report paths begin with campaign/; EXPERIMENTS.tsv covers Phases 1 to 8 | FIXED: two REPRODUCE sentences |

Also changed by the lead after the cited-path check: paper Section 19.1 (build_paper_v9.py) names the directories of Phases
9 and 10, says that in Sections 13 to 16 a path without a top-level directory is relative to the directory of its phase,
and says that files over 2,000,000 bytes are left out apart from two and listed in OMITTED_v13.tsv (61 Phase 12
statements). Checks: candidate rebuilt at bc3e443e (11,316 files, 58 left out, 149 report inputs present, ledger count
571 in the note and in the archive); paper, README and REPRODUCE pass the prose linter.

## Round 2 (18 November 2026, verdict CHANGES, 0 blockers, 2 should, 2 nits)

Same reviewer, resumed; read files only. S1 to S13 confirmed fixed. The round 2 brief gave the counts of the cited-path check
the wrong way round; the reviewer was sent the correction (14 new, 16 pre-existing) during the round.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S14 | should | the shipped paper and long form were read from the working tree after the HEAD check was removed | FIXED: both are the HEAD blobs of campaign/phase12_gpu/paper; a --paper or --long file must equal them (refusal tested: exit 2) |
| S15 | should | the 19.1 rule sent phase-relative paths that begin with a root directory name (results/...) to the archive root, contradicting Section 16 | FIXED: 'a path that is not found from the archive root is relative to the directory of its phase' |
| S16 | nit | README appendices sentence without scope | FIXED: 'record files of Phases 1 to 8' |
| S17 | nit | 19.1 'every scheme file (data/schemes)' | FIXED: data/schemes for Phases 1 to 8, the phase directories for Phases 9 to 12 |

Checks: paper rebuilt (62 Phase 12 statements) and linted; long form rebuilt; committed as 08495ecd; candidate rebuilt there
(11,316 files, 58 left out, 149 report inputs, ledger count 571); README and REPRODUCE pass the prose linter.

## Round 3 (18 November 2026, verdict APPROVE, 0 blockers, 0 should, 1 nit)

Same reviewer, resumed; read files only. S14 to S17 confirmed fixed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S18 | nit | HEAD resolved four times during one build; a commit in between could mix commits | FIXED: resolved once; git show and git ls-tree use that commit |

Change set 9 closed with APPROVE after three rounds. The candidate archive is built in the workspace and not published;
artifacts/ still holds version 1.2.

# Change set 10 (citations of the paper against the archive: repo_tools/check_citations.py, build_paper_v9.py citation edits, build_release_v13.py EXTRA)

Commits caac8b39 and 9a5cb85f (base c05e94ff). Scope: eleven citations corrected to their archive paths, three run files
annotated with their archive names, the track-P formulas and proofs said to be in the repository only, the 19.1 rule for
relative paths, two Phase 4 run files added to the release (EXTRA), and a checker that classifies every path the paper
cites (473 citations, none missing, on the candidate built at caac8b39).

## Round 1 (18 November 2026, verdict CHANGES, 0 blockers, 5 should, 7 nits)

Reviewer read files only (about 650 of the 5,044 lines of the paper, around the changed citations); it did not list the
archive, so its membership statements rested on the lead's evidence and the checker output.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | Section 20 still sent the reader to reverification/ in the repository, and the checker never saw the token | FIXED: '(verification/ in the archive, summarised in ERRATA.md)' |
| S2 | should | single-part directory tokens (reverification/) were dropped by the checker | FIXED: kept when the part is a top-level directory of the archive or repository; reverification/ then showed as missing until S1 |
| S3 | should | the paper did not say that the packed Lean project leaves out its cnf folder | FIXED: Section 20 says so, and that the folder is in the project repository and not in the archive |
| S4 | should | bare file names were never checked, so '473 citations, none missing' did not cover the paper's file citations; Section 20.4 had lost its slash form | FIXED: file names are checked (basename, flattened, in-bundle, omitted, declared absent); 20.4 cites verification/rebuild_lrat/results/final_summary.json. The candidate's copy is byte-identical to the repository's (finished 13 November 10:55), and its three .jsonl files hold 10,597 lines |
| S5 | should | 'inherited' passed Section 3 paths without looking inside the bundles | FIXED: the inherited bundles of inputs/ and external/ are opened (one level of nesting); a path passes only when found there, the first part may abbreviate the bundle's top folder (laneB-sparse, mm3x3). cores/orderAll3.txt was found in no bundle; the paper now says it is not in the archive |
| S6 | nit | declared-absent window ran past the token's own sentence | FIXED: the clause, split at '. ', ';' and line ends, without the token's trailing period |
| S7 | nit | phase and context classes looser than the 19.1 rule | FIXED: phase uses the section's own phase; context only under a top-level directory that the same section cites |
| S8 | nit | the track-P sentence did not say why the files are left out | FIXED: 'not in the archive because of their size; they are kept in the project repository' (104 files of each kind, among them the checked pairs) |
| S9 | nit | the track-G programs got no archive name | FIXED: '(phase3/code/trackG and phase3/logs/trackG_log.jsonl in the archive)' |
| S10 | nit | one sentence mixed package-relative and root-relative paths | FIXED: hpc/tools/verify_scheme.py in that sentence |
| S11 | nit | EXTRA files counted as added from the new directories | FIXED: counted separately (extra) |
| S12 | nit | appendices not read; extensions and extension-less paths missed; globs crossed '/'; the builder did not run the checker | FIXED: the appendices are checked and reported (appendix-unresolved, not a failure; 19.1 says that they name files as the working notes of version 1.2 named them); more extensions; extension-less paths whose first part is a directory name of the archive; globs match part by part; the builder runs the checker on OUT.part before the rename |

The wider checker found 15 further citations of the paper that no file of the archive matched. Six small files that version
1.2 did not ship were added under its flattened names (data/<run>__control_flip.txt for four runs,
phase2/logs/components__smirnov139__in_frame_of__hks139_c235e.txt, phase6/build_phase56.py); the paper now says 'not in the
archive' for cores/orderAll3.txt (twice), 333x23.tgz and the two collection files of Section 12.1, the addition-reduced files
of Perminov's repository and hks_all.npy (10.8 MB); jobs/J1 and jobs/J9 are written in full. Scheme labels of the census
and the HKS catalogue and the arguments of common/hensel.py are classes of their own (label, argument). Section 19.1 states
the flattened names of the run files of Phases 1 and 2 and the bundles. Two further refinements after the lead read the
indirect rows: '(not in the archive)' no longer counts as an annotation, and a past 'were not in the archive' (Section 17,
about the first archive) no longer counts as a declaration. build_paper_v9.py writes build_log.json with LF line ends.

Checks: paper rebuilt (87 Phase 12 statements) and linted (0 problems); long form rebuilt (its 64 lint findings are in the
appendices and equal those of version 1.2); commits 9b2a3ade and 8e8b97af; candidate rebuilt at 9b2a3ade (11,324 files,
2,399 from the new directories and 8 extra, 58 left out, 149 report inputs, ledger count 571) with the checker inside the
build: 4,683 citations, none of the paper missing, 276 appendix names unresolved.

Open item found during the check, not part of this change set: Section 7.2 says that phase2/logs/sym_k2__specs.json is not
in the archive, so the 23 versus 24 open cases could not be traced; the repository holds campaign/phase2/sym_k2/specs.json
and campaign/phase3/trackP/data/sym_k2_specs.json, from which the discrepancy may be traceable.

## Round 2 (18 November 2026, verdict CHANGES, 0 blockers, 3 should, 7 nits)

Same reviewer, resumed; read files only (the paper rows of the checker output, not the 3,589 appendix rows; it did not list
the archive or its bundles, so S13 and S15 were provisional until the lead listed them). S1 to S12 confirmed fixed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S13 | should | Sections 8.2.8 and 8.5 said mirror_lambda_p5.txt is absent from the archive, but the archive has a file of that name; 'absent from the archive' was not a declaration and basename passed anyway | FIXED: the archive's copy is verification/rebuild_lrat/original/m4_p5/mirror_lambda_p5.txt (the same bytes as the Phase 1 run m4_p5); the track A copy of the campaign archive has none. Sections 8.2.8, 8.5 and 17 (a third sentence, found by the checker) now say that the file was not in the campaign archive that track A read, and 8.2.8 names the copy. Checker: 'absent from the archive' is a declaration; a citation declared absent that a plain archive file has is a conflict (failure) unless the clause names the archive's own file |
| S14 | nit | the collection's smirnov.txt declared absent while data/schemes/smirnov.txt exists; 'The archive holds 64,159 files' meant the collection | FIXED: '...and the collection's smirnov.txt is not the file data/schemes/smirnov.txt of this archive'; 'The collection holds 64,159 files' |
| S15 | should | bworker.py passed as in-bundle, perhaps from an inherited kit; the bundle was not recorded | FIXED: it is in phase4/runs/phase4_trackB_run.tgz (a Phase 4 bundle) and not in phase4/code/trackB; added there by EXTRA (byte-identical to the bundle's copy). Every row now records the file found (bundle!member inside a bundle) |
| S16 | should | 19.1 promised rules the checker did not verify; generic names passed on any file | FIXED: file names resolve first in the directories of the section's phase (shared top-level directories plus the phase's own; Section 3 and inherited sentences add inputs and external), and hits found only elsewhere are reported as 'elsewhere' (15 rows, all cross-phase references the lead checked: Phase 2 tools in Sections 7 and 11, Phase 4 and 6 programs in Section 12, Phase 10 and Phase 8 programs in Sections 15 and 16, Lane B files in Sections 5 and 7, the archive's copy of the multiplier file in Section 8). 19.1 states this rule and says that the text says so where a cited file is not in the archive |
| S17 | nit | labels passed unchecked | FIXED: resolved against the ids of hks_exp.jsonl in data/hks_3x3_rank23_collection.tgz (34 of 34) |
| S18 | nit | the in-bundle fallback for paths ran everywhere and the abbreviation matched any prefix | FIXED: the fallback only in bundles under the section's directories and after the context rule; the abbreviation only for the inherited bundles and only up to a '-' or '_' |
| S19 | nit | flat used any '__' name; flattened names of several runs passed without naming the run | FIXED: only data/ and phase2/logs/; when the files of several runs differ the citation fails. The two control flips of the m4_h142 runs, which differ and which the paper does not cite, were dropped from EXTRA; the two that remain (m45_smirnov, nbhd_6to12) are identical |
| S20 | nit | 'not in the archive of ...' and 'were also not in the archive' | FIXED: '(?!\s+of\b)', and a past 'was' or 'were' up to two words before the phrase; a declaration applies only to citations before it in the clause (this also cleared a false conflict on the report cited after the Section 17 sentence) |
| S21 | nit | the build ran the working-tree checker and decoded its output with the code page | FIXED: the checker blob of HEAD is run from a temporary file; encoding utf-8, errors replace |
| S22 | nit | README and docstring did not describe the extra files | FIXED: README 'and by 7 files of Phases 1 to 6 that the paper cites and version 1.2 did not ship'; docstring 'five run files ... and two programs' |

Also changed by the lead: 19.1 'those four directories' became 'the directories of Phases 9 to 12', since the new sentences
had moved the antecedent. Checks: paper rebuilt (91 Phase 12 statements) and linted (0 problems); long form rebuilt (64
appendix findings, as in version 1.2); committed as 0fb76f70; candidate rebuilt there (11,323 files: 2,399 from the new
directories and 7 extra; 58 left out; 149 report inputs; ledger count 571), the checker inside the build: 4,686
citations, no failure, 15 elsewhere, 281 appendix names unresolved; README lints clean.

## Round 3 (18 November 2026, verdict CHANGES, 0 blockers, 1 should, 5 nits)

Same reviewer, resumed; read files only (the paper rows of the checker output, partly; it did not list the archive or
compare the duplicate copies it named). S13 to S22 confirmed fixed. The code review loop default is three rounds; change set 10
is the release gate, so a fourth round was run under the five-round allowance for correctness-critical code.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S23 | should | when several files share a cited name, the resolved file was arbitrary (set order under hash randomisation) and could be the wrong copy; 19.1 did not settle ties | FIXED: the archive is read in sorted order and a file name is decided by a fixed order (the directory of the section's phase, data/schemes, the shared directories, the rest; a plain file before a bundle member at the same place); the contents at the deciding place are compared. Making every difference a failure gave 328 rows, mostly code-folder programs against older copies inside the run bundles and lane kits with several versions; after the plain-before-bundle rule 9 paper rows remained. Five were made exact in the paper (Sections 4 and 5: code/inherited/gf3lns.py and code/inherited/gfplns.py; 9.5.4: phase5/M5_dyadic/flipdy.c; 17: phase5/S4_algebra_combinatorics/linsat.py twice, the Phase 5 slice whose gates caught both errors, Section 10); a parenthesis that gives the archive file now decides. Four rows are generic and are reported as ambiguous for review, not failures: the progress.jsonl files of the 15 ladder units (Section 16) and flipdy.c, flipbfs_dy.c and flipbfs_exc.c in the compile list of Section 19.2. 19.1 states the order and says that where several different files share a name at that place the text gives the path when it means one of them |
| S24 | nit | no section map for Section 4 and the sections without a phase | FIXED: Section 4 has the shared directories (as Section 5); other sections rank the shared directories first; 19.1 names the shared directories |
| S25 | nit | the annotation test ran before root and phase | FIXED: root and phase first; annotations only for paths not found |
| S26 | nit | the conflict test ignored bundle members, context and bundle tails | FIXED: a declared-absent file name is tested against all files and bundle members of that name, a declared-absent path against its archive tails and bundle tails; a hit is a conflict unless the clause names that file |
| S27 | nit | 8.2.8 said a copy is 'now' in verification/ and set the mirror clause after it, as if the multiplier file did not fix the 138 mod 5 | FIXED: 8.2.8 says the file holds the multiplier of the scaled mirror (Section 6.5.1), names both copies (inputs/lane_b_handover.tgz, the same bytes, in the archive since version 1.0, and verification/rebuild_lrat/original/m4_p5/), and says the 138 mod 5 is not invariant under the unscaled involution of Section 8.2.2; Section 17 likewise |
| S28 | nit | a label line without 'id' crashed the build; near-miss labels were skipped | FIXED: a missing id exits 2 with the member named; a token that begins like an HKS label but misses the pattern is a label check and fails as missing |

Checks: paper rebuilt (96 Phase 12 statements) and linted (0 problems); long form rebuilt; committed as 4634a572; candidate
rebuilt there (11,323 files, 7 extra, 58 left out, 149 report inputs, ledger count 571), the checker of HEAD inside the
build: 4,690 citations, no failure; for review 16 elsewhere (the 15 of round 2 and the inherited bundle
lane_b_handover.tgz named in Section 4) and 4 ambiguous in the paper (86 in the appendices); 281 appendix names unresolved.

## Round 4 (18 November 2026, verdict CHANGES, 0 blockers, 2 should, 4 nits)

Same reviewer, resumed; read files only (parts of the paper rows; it did not list the archive or compare contents). S23 to
S28 confirmed fixed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S29 | should | in Section 3 and inherited sentences the lane bundles outranked the plain campaign copies, against the order of 19.1 | FIXED: Section 3 and inherited sentences have no directory of their own, so data/schemes and code/inherited decide, as 19.1 says. Rows where the plain file equals none of the inherited copies are listed for review (inherited_differs). Before the header rule below, 48 such rows appeared; the lead found that the campaign's copies carry the documentation header of version 1.2 and otherwise equal the lanes' (code/inherited/walk3.c after its header is byte for byte the lane B1 copy). With the header rule one row remained, the 'standalone verify.py' of the Section 3 table, which is the program of the mm3x3 package and not code/verify.py; the row now names mm3x3-rank23-support138/verify.py in inputs/mm3x3-rank23-support138-v1.0.0.tgz, and a parenthesis that gives a bundle member decides |
| S30 | should | hpc ranked as a phase directory in all of Section 12; flipbfs_exc.c of Section 12.3.3 passed as basename on the hpc copy | FIXED: hpc ranks first only in Section 12.4, the passage on the cluster package; 19.1 says 'the directory of the phase or package that the passage describes'. The data/schemes and hpc copies of the scheme files are byte-identical (smirnov.txt three copies, best138_solution.json two). flipbfs_exc.c of 12.3.3 (Phase 8, whose code folder has none) is now 'elsewhere' on hpc/common/flipbfs_exc.c, which equals phase6/flipbfs_exc.c except for the header's File and Identical copies lines |
| S31 | nit | ties among bundle members with differing contents were not listed for review and 19.1 did not state the bundle exception | FIXED: listed (bundle_versions: 9 paper rows, the lane programs of Section 3 held in several versions by the lane archives, walk6s.c of Section 17, and solution.json of the submission package, which holds the 138 and the 139); 19.1 says that where only the bundles hold a name in several versions the name means the version of the lane or run that the passage describes |
| S32 | nit | 'N files differ' counted files, not contents | FIXED: 'N files, M contents' |
| S33 | nit | bundle tails compared literally in the conflict test; 'named' was a substring test; naming one hit excused all | FIXED in part: globs through match() on bundle tails, and a path boundary for a named file. Not changed: one named archive file still settles a declaration, because the declarations concern files outside the archive (the collection's smirnov.txt), and naming one archive file of that name tells the reader that the archive's files are other files; listing every copy would add nothing |
| S34 | nit | near-misses of classic/ labels skipped | FIXED: tokens beginning with classic/ are label candidates and fail when not in the collection |

Also found by the lead: version 1.2 put a documentation header (with File and Identical copies lines) in front of its
programs, so byte digests made identical copies look different. Contents are now compared with line ends normalised and
without that header; 19.1 says that such copies count as the same file. With it the paper has 1 ambiguous row (the
progress.jsonl files of the 15 ladder units, a generic citation), and the compile list of Section 19.2 resolves.

Checks: paper rebuilt (97 Phase 12 statements) and linted (0 problems); long form rebuilt; committed as 4400a20d; candidate
rebuilt there (11,323 files, 7 extra, 58 left out, 149 report inputs, ledger count 571), the checker of HEAD inside the
build: 4,692 citations, no failure; for review in the paper 17 elsewhere, 1 ambiguous, 9 bundle versions, 0 inherited
differs; 276 appendix names unresolved.

## Round 5 (18 November 2026, verdict CHANGES, 0 blockers, 1 should, 5 nits)

Same reviewer, resumed; read files only (TSV rows 12-191, 640-699 and 1038-1051; no listing of the archive). S29 to S34
confirmed fixed, and the partial decline of S33 accepted. The reviewer found that the header rule cannot make copies whose
code differs compare equal.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S35 | should | walk6.c names two different programs (Section 3.3.3 says so), but every mention resolved to code/walk6.c without a review note | FIXED: the three mentions of B1's walk6.c (Sections 3.2.4, 3.3.3 and 3.3.5) give laneB1-sparse3x3-research-archive/code/laneB1/walk6.c in external/laneB1-sparse3x3-research-archive.zip, which differs from code/walk6.c; 'Our walk6.c' resolves to code/walk6.c, which equals the copy in inputs/lane_b_handover.tgz. The checker lists Section 3 rows whose inherited copies come in several versions with the bundles the decided file equals (16 rows: walk3.c, walk5.c, gf3lns.py, mirror_map.txt and pi.txt equal the copies of the handover bundle and both lane archives; walk6.c as above) |
| S36 | nit | the '#' branch dropped the whole leading run of comment lines; 19.1 did not mention line ends | FIXED: exactly the header block and the one blank line that ends it are removed (the C block up to '*/' and its separator line; a '#' block only if every line before the first blank line is a comment); the header is detected in the first two lines (C files begin with '/*'); 19.1 says 'or in their line ends' |
| S37 | nit | the 12.4 subsection carried over into Section 13 | FIXED: a ### heading counts only after the current ## heading |
| S38 | nit | a parenthesis that names a bundle was not checked to hold the member; the bundle was not shown | FIXED: when the parenthesis names a bundle of the archive the member must be in it, and the resolved file is bundle!member |
| S39 | nit | 19.1 'where only the bundles hold a name' differed from the checker's condition | FIXED: 'where at that place only files inside bundles hold the name, in several versions' |
| S40 | nit | members of nested bundles lost the inner bundle in the location | FIXED: locations keep the chain (outer!inner!member); names are matched on the last part |

Checks: paper rebuilt (100 Phase 12 statements) and linted (0 problems); long form rebuilt; committed as b61a42a5; candidate
rebuilt there (11,323 files, 7 extra, 58 left out, 149 report inputs, ledger count 571), the checker of HEAD inside the
build: 4,698 citations, no failure; for review in the paper 17 elsewhere, 1 ambiguous, 9 bundle versions, 16 inherited
versions; 276 appendix names unresolved.

Change set 10 closed at the round limit (five rounds, the allowance for correctness-critical code) with CHANGES in round 5;
its six findings were fixed by the lead and checked as above, but not re-reviewed. The council round on the final write-up
(before the release is published) reads the paper again.

# Change set 11 (two-pair cases at p = 5 counted from the logs: audit/symk2_open_count.py, paper Sections 6.5 to 20.7)

Commit af87c089 (base 754ac4aa). Scope: the audit program and its output, ledger entry 572, the paper pairs after the
comment '# change set 11' in build_paper_v9.py (Sections 6.5.4, 6.9, 7.3.4, 12.4.2, 17.6.2, 18.3, 18.6 and the new 20.7).

## Round 1 (18 November 2026, verdict CHANGES, 0 blockers, 3 should, 10 nits)

Reviewer read files only (the logs, cases.json, gfpbbsym.py, parts of the paper). It recounted all 45 cases by hand and
confirmed 20 empty without a cap, 10 for every multiplier, 2 only under the cap and 23 open, equal to the cases of track P;
from the FREEW branch of gfpbbsym.py it confirmed that every standard solution is a gauge-free one.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | the shape-cap clause said the reverse of what the cap does | FIXED: 'which limits every factor of the seven rebuilt products to at most three nonzeros; these two results exclude only such schemes, and the two cases were not rerun without the cap' (6.5.4, 20.7, ERRATA); 6.9 'empty only among schemes whose rebuilt factors all have at most three nonzeros' |
| S2 | should | 6.5.4 still ended 'the remaining 24' | FIXED: 23 |
| S3 | should | the second paragraph of 6.5.4 still spoke of 'the count of 21' in the present tense | FIXED: past tense, names the case, points to 20.7; ERRATA and 20.7 now say that version 1.2 noted the case there but did not count it |
| S4 | nit | 7.3.1 quotes the pre-registration's 24 without saying so | FIXED: '(the count of the Phase 2 report; 23 after the correction of Section 20.7)'; 20.7 and ERRATA list 7.3.1 among the places that keep the earlier count |
| S5 | nit | the 2 cap-only cases were not named as uncovered in 18.3 and 6.9; neither case list holds them | FIXED: 18.3 '2 are proven only under a shape cap of 3'; 6.9 '(and 2 decided only under a shape cap)'; 12.4.2 and 18.6 say that neither list contains them |
| S6 | nit | invariants computed but not asserted | FIXED: the gate, the 45-case domain, job 04 = the 42 earlier timeouts, job 05 within job 04, and the equality with the case lists are asserted |
| S7 | nit | the counts of version 1.2 hard-coded; 'not reached 19' unchecked | FIXED: derived and asserted (21, 24, and 24 for the rule 'with FREEW unset'), 19 asserted |
| S8 | nit | J6 statements unchecked | FIXED: the program reads the J6 case list (the repository copy under campaign/archive_work, byte-identical to the archive's hpc/jobs/J6_phase2_leftovers/symk2_cases.json and to track P's cases.json) and asserts it equals the open cases; the README's 24 was compared by hand and 20.7 says so |
| S9 | nit | entry 572 says the logs 'decide every case' | FIXED by a new entry: 573 supersedes 572 (rerun with the asserts, new script digest) and says 'classify'; 572 is kept as written (append-only ledger) |
| S10 | nit | the version line is dated 17 November, the audit 18 November | FIXED: the title block adds 'The recount of Section 20.7 was made on 18 November 2026 from logged results'; the date itself comes from the report and changes when the report is regenerated |
| S11 | nit | 7.3.4 presents the track's rule as fact without its script | FIXED: no preparation script of track P was found; the text now says 'the 23 are exactly the cases with no UNSAT verdict at budget 137 in either variant' |
| S12 | nit | (the reviewer's own recount) | no action |
| S13 | nit | optional: cite the FREEW branch | FIXED: 20.7 cites phase2/code/gfpbbsym.py and states the argument |

Also changed by the lead: ERRATA.md gains Section 7 (corrections made for version 1.3: this count, the files said to be
absent, the citations); the release takes ERRATA.md from HEAD only if it begins with the errata of version 1.2, and the
README and the paper's title block say that the corrections to versions 1.0, 1.1 and 1.2 are listed there; 20.7 cites the
case list of track P by its archive name. Checks: paper rebuilt and linted (0 problems); ERRATA lints clean; commits
cc474f54 and the title-block commit; candidate rebuilt at cc474f54 (11,327 files, ledger 573, ERRATA from HEAD), the
checker inside the build: 4,707 citations, no failure.

## Round 2 (18 November 2026, verdict CHANGES, 0 blockers, 1 should, 6 nits)

Same reviewer, resumed; read files only. S1 to S13 confirmed fixed; it read the J6 case list and README and found both as
the paper states.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S14 | nit | 20.7 said the FREEW branch replaces 'only the value ties of the multiplier', which suggests all of them | FIXED: 'replaces the value ties of the multiplier on the W coordinates of the three self-mirror products by ties of the zero pattern and keeps every other clause' |
| S15 | nit | 18.3 said Phase 1 'closed' the 3 cases | FIXED: 'of the 3 cases that Phase 1 found UNSAT with a shape cap of 3, one was proven again without the cap (the gate of Phase 2) and 2 are proven only under the cap' |
| S16 | should | ERRATA Section 7 cited version 1.2 by the section numbers of version 1.3 | FIXED: version 1.2 numbers with those of version 1.3 where they differ (14.3 and 14.6 are 18.3 and 18.6; 13.3 is 17.3), and an opening note that Sections 1 to 6 of the file use the numbering of version 1.2 and that Sections 13 to 16 became 17 to 20 |
| S17 | nit | the README still said ERRATA lists the corrections of versions 1.1 and 1.2 | FIXED: a README pair gives 1.1, 1.2 and 1.3; the opening note of Section 7 says what Sections 1 to 6 cover |
| S18 | nit | the append-only test passed text added to the old last line; docstring item 1 did not list ERRATA.md | FIXED: the new file must begin with the old text and a newline; item 1 lists ERRATA.md |
| S19 | nit | the J6 case list was compared but not hashed | FIXED: hashed among the inputs; rerun recorded as ledger entry 574 (supersedes 573); the paper and ERRATA cite entries 572 to 574 |
| S20 | nit | the candidate was built one commit before HEAD | FIXED: rebuilt at f3172bf4 |

Checks: paper rebuilt and linted (0 problems); ERRATA lints clean; committed as f3172bf4; candidate rebuilt there with the
citation check inside the build (no failure), ERRATA.md in the archive equal to HEAD's, README with the new sentence.

## Round 3 (18 November 2026, verdict APPROVE, 0 blockers, 0 should, 1 nit)

Same reviewer, resumed; read files only. S14 to S20 confirmed fixed; it placed the multiplier-file statement in 17.3.5 and
found the J6 case list's digest equal to that of track P's cases.json.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S21 | nit | ERRATA Section 7 cited 'Paper Section 19.1' without saying it is a number of version 1.3 | FIXED: 'Section 19.1 of paper version 1.3' |

Change set 11 closed with APPROVE after three rounds.

# Change set 12: make_report12.py, end of the long run (21 November 2026)

Change: the generator printed 'The long strict run produced events (Section 3), so Phase 12 is not complete.' for any
interim check that was not futile. The check over the 36 long-run units is not futile only because of unit 11's walk at
138, which W2 lifted to the known class A_variantA (ledger 576); the condition for a further block is not met, and the lead
recorded the reading 'no further block; the long run ends with its 36 units' in ledger entry 595. The change adds
long_end(), long_ended(dec), lift_known() and long_lifts(), one sentence in Section 3, and scopes the sentences that spoke of
a single Phase 12 walk at 138 to G02 where the long-run walk is now also named.

## Round 1 (21 November 2026, verdict APPROVE, score 8, 0 blockers, 0 should, 5 nits)

Code reviewer read the diff, the registration excerpt, ledger entry 595 and the generated paragraphs, and read the file;
nothing was executed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| R1 | nit | the override and the new sentence rested only on the ledger outcome, with different gates | FIXED: one predicate long_ended(dec) for both: outcome, SHA-256 of decision_long.json equal to the entry's, not futile, no low-rank state, no off-known pattern, one known-class lift per walk |
| R2 | nit | 'no other event occurred', mixed tense, plural for one walk | FIXED: 'was recorded', 'is run', count-sensitive |
| R3 | nit | unit, lift record and 'no candidate' not named | FIXED |
| R4 | nit | depth without unit 10's checkpoint | FIXED: ledger 595's depth is given as well |
| R5 | nit | Section 6 'one walk of one run' and Section 3 'the only strict 138' stale | FIXED: both walks named; 'the first strict 138'; one sentence in Section 2.1 |

## Round 2 (21 November 2026, verdict APPROVE, score 9, 0 blockers, 0 should, 4 new nits)

Same reviewer, resumed; R1 to R5 confirmed resolved; nothing was executed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| R6 | nit | the predicate counted records, not walks, did not tie them to the event units and did not check verify | FIXED: distinct (unit, walk) pairs; their units must equal the stat-file event units together with the hit units of jobs.jsonl; lift_known() checks lifted, known class, support 138, verify rank 23, support 138, identities, products |
| R7 | nit | the Section 2.1 and Section 6 additions were not gated | FIXED: printed only when long_ended() holds |
| R8 | nit | other singular references to the walk at 138 | FIXED: Starts, Section 2.1 opening, Section 6 (two paragraphs), lift wording |
| R9 | nit | 'and True', local import, units sorted as strings, literals | FIXED except (d): 36 is the registered block size, unit 10 is named from ledger 595 |

## Round 3 (21 November 2026, verdict APPROVE, score 9, 0 blockers, 0 should, 2 new nits)

Same reviewer, resumed; R6 to R9 confirmed resolved; nothing was executed.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| R10 | nit | displays counted lift records, not walks | FIXED after the round: long_lifts() keeps one record per (unit, walk); the generated report is unchanged |
| R11 | nit | Section 6 fallback G02-only when the gate fails; long_ended() recomputed | FIXED (a): neutral fallback 'and in the long run (Section 3)' when long-run lifts exist but the gate fails; (b) not changed (cost is negligible) |

Change set 12 closed with APPROVE after three rounds. make_report12.py SHA-256 cb053ca6cbc6b57e7ee178f691831eb01644000ebab7f1253fcb86f5d19478f8.

# Change set 14: build_paper_v9.py for Q5, Phase 14 and the library results; change set 13 reviewed with it (22 November 2026)

Change set 14 makes the paper builder read the Q5 harvests (results/Q5/*/harvest.json and lc_u*/lift_classify.jsonl) and
the Phase 14 reports (optional eighth argument: merge reports, library reports, library index) and the ledger entries;
rewrites the Phase 13 paragraph of Section 18.6, adds a Phase 14 paragraph and one sentence on the Q5 walk at 138 (abstract,
1.5, 15.10, 18.2, 18.4), dates the version by the latest record, and extends the release builder to phase14_cores. Change
set 13 (commit 62b57e21: the erratum to entry 449, the second walk at 138, the Phase 13 paragraph, phase13_patterns in the
release) had not been reviewed; it was reviewed in rounds 3 and 4. The reviewer's sandbox could not start a shell or file
a structured report, so every round was static and the findings came in prose.

## Round 1 (22 November 2026, verdict CHANGES, 0 blockers, 3 should, 8 nits)

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | the L3/L4 statement carried none of its caveats | FIXED: uncertified UNSAT answers, the second-solver sample and the re-solution of sets closed with cores, the core identification |
| S2 | should | the title dated the version and the end of computation 21 November, L4 ran until 22 November | FIXED: last_record_date() from the Phase 14 report stamps and the Q5 job ends |
| S3 | should | Section 18.3 still said Phase 13 'runs nine GPU units' | FIXED: 'ran' when the harvests show all nine units |
| S4 to S11 | nit | typed numbers; weaker Q5 test in the abstract; 'G02' and 'the same pattern' without antecedent; core wording; 'if S14' always true; ledger paragraph assigned 546 to 605 to Phase 12 | FIXED: entry numbers from the ledger by method id; one Q5 test; sentence reworded; registration wording; p14 test; 'from entry 579 on, also for Phases 13 and 14' |

## Round 2 (22 November 2026, verdict APPROVE, 0 blockers, 0 should, 7 nits)

Same reviewer, resumed; S1 to S3 resolved.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S4 | nit | 'no walk at support 137 or below' not read from walks_le137 | FIXED |
| S5 | nit | closure claims and caveats typed in | FIXED: from the merge reports (complete, decided_in_c, second-solver field, field class); 'closed by' only when residual is 0; caveat gated |
| S6 | nit | cap, k and 23 - k typed in | FIXED: from the summary parameters |
| S7 | nit | every lift paired with every hit unit | FIXED: each lift carries the unit of its lc_u folder |
| S9 | nit | 'missing cell' for 'missing binomial cell' | FIXED |
| S12 | nit | no record shows Phases 13 and 14 on the node of Phase 12 | WITHDRAWN by the reviewer after the lead cited the Compute sections of PREREG_phase12, 13 and 14 (node k999) |
| S13 | nit | both C entries always cited | FIXED: only the entries of the closed C questions |

## Round 3 (22 November 2026, verdict CHANGES, 0 blockers, 2 should, 4 nits)

Change set 13 added to the review in this round.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S14 | should | the Phase 12 row of Table 2 said one walk reached a known 138, 'once' | FIXED: two walks, 'twice', when the report states the long-run walk |
| S16 | should | the release added phase13_patterns but not phase14_cores; README and REPRODUCE silent on Phase 14 | FIXED: phase14_cores in NEW; README and REPRODUCE sentences |
| S5 | nit | 'over every field' in the Phase 13 paragraph not checked against the merge reports | FIXED |
| S15 | nit | 'complete since Phase 13' for R gated on Q2k3 and Q2k4 | FIXED: gated on Q0 |
| S17 | nit | README sentence on where the computations ran | FIXED with S16 |
| S18 | nit | Q0 erratum counts typed; mod-7 sentence without its reason; Section 18.6 without the caveat | FIXED for the reason and the caveat; DECLINED for the counts (16, 19, 4,461: Q0 rows and the Phase 11 report, checked against entries 580 and 581; a follow-up) |

## Round 4 (22 November 2026, verdict APPROVE, 0 blockers, 0 should, 1 nit)

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S19 | nit | Section 19 named only the directories of Phases 9 to 12 | FIXED after the round (text only): phase13_patterns and phase14_cores, the ledger's entries of Phases 12 to 14, the size rule for Phases 9 to 14 |

Change sets 13 and 14 closed with APPROVE after four rounds.

# Change set 15: build_paper_v9.py and build_release_v13.py for Phase 15; the Q0 erratum counts read from data (22 November 2026)

Change set 15 makes the paper builder read the Phase 15 reports (optional ninth argument: hit reports of summarize15.py,
library reports of summarize14.py, alert files) and adds a Phase 15 paragraph to Section 18.6 after the Phase 14 paragraph;
the version date, the title block, Section 19 and the ledger sentence name Phase 15 when its reports are present. It reads
the counts of the erratum to entry 449 (16, 19, 4,461, 15, the four freed sets, rank 21) from the rows of Phase 13 Q0 and
from entry 449 (S18 of change set 14). The release builder adds phase15_lib. Without the ninth argument the paper is
byte-identical to the change set 14 build. Same reviewer as change set 14, resumed; static review, findings in prose.

## Round 1 (22 November 2026, verdict CHANGES, 0 blockers, 3 should, 3 nits)

S18 of change set 14 resolved.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S20 | should | ALERT file names read but not used; an alert would leave 'was running' wording | FIXED: a sentence names the alerts and says they were being examined |
| S21 | should | 'L5 and B4 were running', although B4 runs after L5; B4 not mentioned once L5 has a report | FIXED: 'B4 runs after L5'; 'L5 was running ...; B4 follows it'; 'B4 had not reported ...' |
| S22 | should | the caveat omitted parts of PREREG_phase15 Section 5 (pattern solver, valid_exact, canon_key; no second-solver check of the exhaustion of SOLVED sets) | FIXED: caveat follows Section 5 |
| S23 | nit | typed numbers; L5 exclusions all called cap stops; 'contradiction' undefined | FIXED: date from PREREG15.pin, count and range of the L5 patterns from the library index; not started and not complete told apart; definition given |
| S24 | nit | the ledger sentence tested S15 instead of p15 | FIXED |
| S25 | nit (check) | B3 question folders and HIT files in the repository | CHECKED: folders stay in the node tree as for Phases 13 and 14; the 152 HIT files and 142 per-pattern summaries added (results/B3_hit_files_20261122.tgz) with an exact re-check, 152 of 152 valid, rank 23, support 138 |

## Round 2 (22 November 2026, verdict APPROVE, 0 blockers, 0 should, 1 nit)

S20 to S25 resolved.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S26 | nit | '1 pattern were not started' / '1 pattern were not complete' | FIXED: verb chosen by the count |

Change set 15 closed with APPROVE after two rounds.

# Change set 16: build_paper_v9.py for Phase 15 complete, Phase 13 Q3 at its cap and the Phase 16 registration (24 November 2026)

Change set 16 makes the paper builder read check_B4_out.json (check_B4.py against the prediction of entry 608) and state
that B4 agrees with the prediction pattern by pattern; words the L5 sentence for all 27 patterns and puts thousands
separators in CPU hours; reports Q3 as a sample ended at its CPU cap (entry 613) from its summary; names Phase 15 complete
and Phases 13 to 16 in the title block and the ledger sentence; and adds a registration paragraph for Phase 16 from
entries 609 and 614. Same reviewer, resumed; static review, findings in prose.

## Round 1 (24 November 2026, verdict CHANGES, 0 blockers, 2 should, 3 nits)

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S27 | nit | the prediction sentence tested only the total | FIXED: also no mismatches and equal per-pattern counts; 'pattern by pattern' |
| S28 | nit | the description of entry 608's prediction simplified | FIXED: 'a combinatorial count from the library pattern files and the images of the pattern of R under the pattern maps' |
| S29 | should | the title block said Phase 15 was running | FIXED: p15_complete(); 'Phase 15 is complete, and Phases 13, 14 and 16 were running' |
| S30 | should | the Phase 13 paragraph said Q3 was running | FIXED: Q3 reported as a sample ended at its cap with its counts (entry 613); Q4 alone keeps 'was running' |
| S31 | nit | the ledger sentence counted Phase 16 entries under Phases 13 to 15 | FIXED: 'Phases 13 to 16' when PREREG16.pin exists |

## Round 2 (24 November 2026, verdict CHANGES, 0 blockers, 1 should, 1 nit)

S27 to S31 resolved.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S32 | nit | 'at a time limit' and 'none solved' typed rather than read | FIXED: read from the UNDECIDED reasons and the SOLVED count |
| S33 | should | the Phase 16 paragraph claimed more than the registration (strata 27 to 37 within 3,600 CPU-h; 38 to 42 excluded; T loosely described) | FIXED: T described as registered, the strata limited to removed support at most 37 within the cap, 38 to 42 named as excluded |

## Round 3 (24 November 2026, verdict APPROVE, no findings)

S32 and S33 resolved. Change set 16 closed with APPROVE after three rounds.
