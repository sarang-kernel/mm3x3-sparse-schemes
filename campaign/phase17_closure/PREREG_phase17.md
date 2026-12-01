# Phase 17 pre-registration: closure of Phase 16's time-outs with raised limits

Draft 5, 27 November 2026 (Phase 16 data of 26 November 15:37 UTC; rehearsals of 26 November), after pre-registration
review rounds 1 (A 8.5, B 8, C 8) and 2 (A 8.5, B 8.5, C 8.5), each APPROVE with conditions, round 3 (A 9 and C 9 APPROVE
with conditions, B 9 APPROVE with one fix) and round 4 (A 9.5, B 9, C 9, each APPROVE with no blocker), and code review
rounds 1 and 2 (process/REVIEW_phase17.md). Not registered until the pin; the file digests are those of pinned17.sha256. Follows the brief (brief17.md draft 3) after its review rounds 1 (GO with
changes; A 7.5, B 7, C 7) and 2 (GO with changes; A 8.5, B 8.5, C 8; process/REVIEW_phase17.md). Phase 16's record
(ledger entries 609 to 616 and its later entries) stays as issued; this phase adds its own statements.

## 1. Background and planning data (not scored)

Phase 16 (PREREG_phase16.md, entry 609) decides R's freed sextuples at budget 137 with the Phase 14 instrument
(campaign/phase14_cores, r14c.py). A set closed with cores is re-solved by a second solver (the xcore step) before its
residual patterns are decided; the step has a hard limit of 3,600 s (XCORE_TIMEOUT), and a time-out gives an UNDECIDED row
with reason second_solver_timeout. The cegar step has the limits CEGAR_TIME_LIMIT 6,000 s (checked before each SAT call;
reason cegar_time_limit_6000_s), CERT_END 7,000 s (no certificate starts later) and CEGAR_TIMEOUT 7,200 s (hard; reason
cegar_timeout_7200_s). A set that reaches one of these limits stays undecided in Phase 16, and its block or stratum gets
no statement there.

Phase 16 so far. G0: 11 of 144 sets undecided at these limits (7 second_solver_timeout, 4 cegar_timeout_7200_s; entry
615). T: 86 of its 11,806 representatives undecided after T and XT, all second_solver_timeout (entry 616); T's time-out
rate by removed support s was 0 per cent for s <= 34, 0.7 at 35, 3.1 at 36 and 9.6 at 37. The strata 27 to 34 are
complete with no time-out (S34: 2,294 sets, 2,291 UNSAT, 3 ALL_REFUTED). S35 started on 25 November 2026 at 23:00 UTC
with 1,506.6 of Phase 16's 3,600 CPU-h used; when Phase 13 Q4 ended (26 November 08:25 UTC, at its CPU cap of 1,500
CPU-h) S35 yielded to Phase 14's driver as registered, with rows for 3,808 of its 3,811 sets (3,733 UNSAT, 70
ALL_REFUTED, 2 second_solver_timeout, 3 INTERRUPTED). It resumes when Phase 14's driver ends; S36, S37 and the closure
pass X follow if their projections fit.

Phase 14's C2_Q3 (Q3's 120 open sets, run by Phase 14's driver with the same instrument and limits, 26 November 2026)
left 84 undecided: 52 second_solver_timeout and 32 cegar_timeout_7200_s. Of these, the 8 with removed support at most
37 (2 at s = 36, 6 at s = 37) are all second-solver time-outs; the 32 cegar time-outs have s = 39 to 42, outside the
strata of Phase 16. The cegar class in Phase 17 is therefore expected to be small (G0's 4 sets and few others).

Pilot (25 November 2026, approved, not credited; pilot/E17_P_rows.jsonl). Three of T's second-solver time-out sets,
the lowest, median and highest removed support (35, 36, 37), rerun with XCORE_TIMEOUT 14,400 s and pattern cap 1,000:
all ALL_REFUTED (1, 4 and 1 patterns, as many cores), the second solver answering UNSAT; time after the cegar step 3,495,
12,395 and 13,691 s; CPU 1.3, 4.3 and 4.5 h.

Dry run of the set build on Phase 16's rows of 25 November 2026 at about 18:50 UTC (S34 running; not the registered
lists; repeated with draft 3's rules at 16:10 UTC on 26 November): E17_T 86 sets, E17_S35 2 sets (S35 not yet finished),
V1 11 sets, V2 10 sets (time after the cegar step 3,273 to 3,525 s; 5 from E16_T, 3 from E16_XT, 2 from E16_S35). The
registered lists are written at the first start of the driver from Phase 16's final rows.

V1's sets are harder than the C17 sets (Q3 rows, dry run):

| set | s | Phase 16 reason | Q3 status, patterns, CPU h |
|---|---|---|---|
| [0, 4, 8, 9, 18, 21] | 39 | second_solver_timeout | ALL_REFUTED, 13, 0.6 |
| [3, 5, 8, 9, 14, 16] | 39 | second_solver_timeout | ALL_REFUTED, 13, 1.8 |
| [3, 9, 14, 16, 18, 20] | 39 | second_solver_timeout | ALL_REFUTED, 1, 1.8 |
| [6, 8, 16, 18, 20, 22] | 39 | second_solver_timeout | ALL_REFUTED, 202, 2.0 |
| [3, 8, 10, 16, 20, 21] | 41 | second_solver_timeout | ALL_REFUTED, 2, 2.0 |
| [3, 5, 8, 18, 21, 22] | 42 | second_solver_timeout | ALL_REFUTED, 305, 2.5 |
| [3, 8, 10, 12, 20, 22] | 42 | second_solver_timeout | ALL_REFUTED, 296, 1.8 |
| [8, 9, 14, 16, 20, 22] | 39 | cegar_timeout_7200_s | ALL_REFUTED, 44, 1.9 |
| [3, 8, 9, 18, 19, 20] | 40 | cegar_timeout_7200_s | ALL_REFUTED, 278, 1.9 |
| [3, 8, 16, 17, 18, 22] | 40 | cegar_timeout_7200_s | ALL_REFUTED, 538, 2.4 |
| [3, 8, 16, 18, 19, 22] | 40 | cegar_timeout_7200_s | ALL_REFUTED, 522, 2.3 |

The C17 sets have s <= 37, and the pilot's needed 1 to 4 patterns and at most 13,691 s after the cegar step. A V1 set that
stays undecided at 12 h is therefore not evidence of a fault; V1 fails only on a disagreement with Q3, a recorded
second-solver disagreement, a hit or an unclean folder (Section 2).

## 2. Questions and set files

All questions: scheme R, k = 6, budget 137, pattern cap 5,000, the instrument of Section 3, set files written once by
make_sets17.py at the driver's first start (after Phase 16's and Phase 14's drivers have ended) and recorded by digest in
started17 and in the ledger entry of the start. make_sets17.py reads Phase 16's folders E16_T, E16_XT, E16_S27 to E16_S37
and E16_X with summarize16.py's clean() and summarize14's final rows. Per representative F:

- its combined Phase 16 row is summarize16's (folder order; a later deciding row replaces a non-deciding one);
- its finished row is its latest Phase 16 row whose status is not INTERRUPTED or ERROR (so an X pass cut at its cap does
  not hide an earlier time-out);
- if a folder holding a row for F is unclean (clean except for HIT files counts as clean), F is listed under "unclean
  folder" and not run, and the build goes on. This is a deliberate restriction: it applies even when the unclean folder
  holds only undecided rows for F (the statement rule alone would require clean folders only where their rows decide), so
  F's stratum cannot complete here.

1. V2 (validation against Phase 16, the gate before C17): the 10 rows of the clean folders above with status ALL_REFUTED,
   cores, the second solver's UNSAT, no cap reason and a recorded cegar time, whose time after the cegar step (wall_s -
   cegar_s) is the largest below 3,600 s. A decided V2 row must have Phase 16's status; pattern and core counts are
   reported and not compared (a certificate near CERT_LIMIT can move a pattern between cores and residual). V2 passes if
   no row disagrees, there is no hit, the folder is clean, every set has a row and at least 8 of the 10 are decided; else
   the driver halts before any C17 set.
2. V1 (validation against Q3): the sets of E16_G0 whose finished row is UNDECIDED with one of the three reasons (in the dry
   run 11: 7 second-solver, 4 cegar-class; table in Section 1). Compared with Phase 13 Q3 by G0's rule: same final status,
   and where Q3's row has no cap reason no more patterns than Q3's. V1 runs alongside C17 (Section 4). V1 fails (a
   validation failure) on a disagreement with Q3 (at its end, or among its rows so far, checked before each block and
   about hourly during a pass), a recorded second-solver disagreement, a hit or an unclean folder at its evaluation: the
   driver then writes E17_V1/FAILED, stops the running block, writes a report that uses no Phase 17 row and halts; after a
   V1 failure no Phase 17 row is used in any statement. An unclean V1 folder at the evaluation is such a failure even when
   an operational cause made it unclean (for example a shard header never written): it is terminal for this phase. An
   operational error of V1's run (a nonzero exit of run_q14.sh, a
   failed summary or check, an error of the evaluation script) is not a V1 failure: it is recorded in E17_V1/RUN_ERROR and
   V1 is resumed (Section 4). Class checks: the second-solver class is checked if at least 5 of V1's second-solver sets (all if
   fewer, and at least one) are decided and agree, the cegar class if at least 2 of its cegar-class sets (all if fewer, and
   at least one) are; a set without a row counts as not decided, and a class with no V1 set is unchecked (if manifest17
   lists no V1 set at all, V1's state is "none" and both classes are unchecked). A class that is not checked does not stop
   the phase: every statement that uses a C17 closure of that class says so in its text, with the number of such sets, and
   such closures do not count toward Phase 17's programme rule (Section 6).
3. C17 (closure), per orbit representative F of R's freed sextuples with removed support at most 37 that neither its
   combined Phase 16 row nor a credited Q3 row decides: if its finished row is UNDECIDED with one of the three reasons, F
   goes to E17_T if it is in T's list (E16_T_all.json), else to E17_S<s> by its removed support. Each set is run once.
   Every other such F is listed in manifest17.json by reason and not run: no row, NOT_EXHAUSTED, a pattern-level decision
   limit (Section 3), second_solver_no_output, INTERRUPTED or ERROR as its only rows, an unclean folder. The three pilot
   sets are T's time-outs and run in E17_T; their C17 rows are compared with the pilot rows (decided rows: same status;
   counts reported; a status disagreement halts).

The manifest records, per block, whether its stratum (or T) can complete after the block: it cannot if some undecided
representative of it is outside C17. Such a block is not run unless it is committed (Section 4); a committed block runs
and its closures are reported, though its stratum stays incomplete. The flag is computed from Phase 16's combined rows (a
deciding row counts even in an unclean folder, and conflicts are not seen), so it can be optimistic; it decides only
whether a non-committed block runs, and the report alone decides completeness. It also records the SHA-256 of every shard file
of the E16_ folders, which the driver checks at every start and the report checks at every run.

Order seeds: E17_V2 172, E17_V1 173; the C17 blocks E17_T, E17_S27, ..., E17_S37 get 174 + their position in this list
(E17_T 174, E17_S35 183, E17_S36 184, E17_S37 185).

## 3. Instrument

campaign/phase17_cores/, a sibling of phase14_cores, so that the instrument's relative paths to phase13_patterns and
phase10_search resolve as before: written by make_cores17.sh as a copy of the Phase 14 instrument files pinned in
phase16_r6/pinned16.sha256 (r14c.py, core_nogoods.py, run_q14.sh, summarize14.py and the 144 library files), with
c_sets.py, p14_driver.sh and results/k5_counts.json (hashed by the code SHA-256, not pinned by Phase 16) equal to Phase
14's, byte-identical except four constants of r14c.py, whose comments are unchanged:

| constant | Phases 14 and 16 | Phase 17 |
|---|---|---|
| XCORE_TIMEOUT (hard limit of the second-solver child) | 3,600 s | 43,200 s |
| CEGAR_TIME_LIMIT (checked before each SAT call of the cegar child) | 6,000 s | 42,000 s |
| CERT_END (no certificate starts later in the cegar child) | 7,000 s | 43,000 s |
| CEGAR_TIMEOUT (hard limit of the cegar child) | 7,200 s | 43,200 s |

The file keeps its name, so every worker count (command lines with 'r14c.py run ') and run_q14.sh are unchanged; r14x.py
is imported from the tree's phase13_patterns as before. check_cores17.sh checks at every driver start that the copy has
the pinned digests except r14c.py, which must differ from its pinned bytes in exactly those four lines (the words before
'#' compared exactly, comments unchanged), and that the folder holds nothing else at its top level but library/, results/
(k5_counts.json and the controls' ctl14_* folders), __pycache__/, controls.json and the controls' own files
(controls.json.r14x.json, controls.json.cores.json, controls.log) and E17_* question folders (a stray module could shadow an import). The report reads the four constants from r14c.py and
stops if they differ from the registered values. The copy, written on 25 November 2026, has the code SHA-256
d173a4bfecc0c979b0daa14d4ba88688a29287302f386388e70fc6c1c9106ea6 (Phase 14's differs, as it hashes r14c.py's content).
Reason strings carry the raised values (cegar_time_limit_42000_s, cegar_timeout_43200_s; second_solver_timeout is
unchanged). A controls run in the copy must be all_ok before the pin (rehearsal R1). The four constants are used only as
time limits: XCORE_TIMEOUT only as the xcore child's hard limit; the cegar limits as the cegar child's limits and in the
reason strings; the controls set and restore CEGAR_TIME_LIMIT themselves or use their own limit of 0.5 s; the 1-in-100
sample check uses neither. A raised limit changes nothing for a set that never reached the old one. A second-solver SAT on
a core-closed formula still gives an ERROR row and halts the driver; SOLVED rows and HIT files follow Phase 16's hit rule.
One set can now take up to about 28 h of wall time (12 h cegar, 12 h second solver, 4 h of residual decisions).

Limits in the run path that are not raised, and their outcome (a set that reaches one is listed by reason and is not
escalated again in this phase):

- DECIDE_TIMEOUT 900 s per decision step of a residual pattern (R17 certificate child, pattern-solver child): an R17
  time-out leaves the pattern solver to decide; a pattern-solver time-out leaves the pattern undecided and the row
  UNDECIDED (pattern-level reason ps_timeout).
- SET_DECIDE_BUDGET 14,400 s of residual decisions per set (the cegar and xcore steps do not count against it): later
  patterns are undecided (set_decision_budget).
- CERT_LIMIT 900 s per certificate inside the cegar child: a certificate time-out sends the pattern to the residual list,
  decided by the steps above; it does not by itself leave the set undecided.
- XCHECK_TIMEOUT 3,600 s of r14x's 1-in-100 second-solver sample of UNSAT sets: a time-out is recorded on the row, the
  status is unchanged (as in Phases 13 to 16).
- The pattern cap 5,000: NOT_EXHAUSTED.
- The child processes' memory limit (RLIMIT_AS 32 GB each): the cegar child then gives no output and the set an ERROR
  row; r14x retries such a set once in the same pass, and two ERROR rows are final (a later resume pass finds nothing to
  do for it); the xcore child gives an UNDECIDED row with reason
  second_solver_no_output, which is not one of the three reasons and is not rerun.

## 4. Driver

p17_driver.sh, in campaign/phase17_closure, runs the questions with run_q14.sh of ../phase17_cores. One driver at a time
(lock driver17.lock, not held by the background V1 run).

1. Start. The driver waits (hourly log line) while Phase 16's driver (p16_driver.sh) or Phase 14's driver (p14_driver.sh)
   runs, and starts only if driver16.log ends with 'driver end'.
2. Checks at every start: no controls process runs; check_cores17.sh; pinned16.sha256, Phase 16's started16 and
   pinned17.sha256 verify; the copy's controls.json is all_ok with its code SHA-256; r14x.py of the Phase 13 run tree equals
   this tree's; this tree is not the Phase 13 or 14 run tree; a cap amendment, if present, is exactly one line
   "<cap> ledger=<entry>" with 2,500 <= cap <= 4,000 CPU-h (else the driver halts), and its content and SHA-256 are
   logged. At the first start (no started17): no E17_ folder may
   exist; make_sets17.py writes the set files; the regression check (summarize17.py regress: its reading of the final
   Phase 16 folders without Phase 17 rows equals summarize16's strata output, field by field, statement wording and the
   folders' CPU aside) must be equal; the set-file digests go to started17. At a later start the digests are checked. At
   every start the manifest is checked against the set files, Phase 16's manifest, the Q3 snapshot and the digests of the
   Phase 16 shard files (a shard file not recorded in the manifest also halts; the report checks the same).
3. E17_V2 with W = its number of sets, then the V2 gate (summarize17.py v2). A hit halts after an alert; a disagreement,
   an unclean folder, a missing set or fewer than 8 decided halts. No C17 set runs before V2 passes.
4. E17_V1 starts in the background with W = its number of sets (11) and its own CPU cap V1_CAP = 400 CPU-h (11 sets of up
   to 28 h, plus a margin); its pid and start time go to v1.pid. A start that finds that run alive adopts it: no second V1
   run is started, and the driver waits for it at the end. A halt or exit 6 of the driver leaves V1 running under its own
   cap. When V1's run ends, the background run itself evaluates V1 (summarize17.py v1; exit and file in E17_V1/V1RC). Its
   failures (Section 2) write E17_V1/FAILED and a STOP beginning "V1" into the running C17 block (named in current17); the
   driver halts on that STOP after a report. Before each block, and about hourly from the watcher during a pass, the
   driver reads FAILED and V1RC and checks V1's rows so far (summarize17.py v1 --partial; a disagreement or hit writes
   FAILED, stops V1 and the running block, and halts after a report). An operational error of the background run (Section
   2) writes E17_V1/RUN_ERROR only: the blocks go on; after them the driver resumes and evaluates V1 in the foreground,
   where such an error is an ordinary halt; at the next start an existing RUN_ERROR is kept as RUN_ERROR.<stamp> and V1 is
   resumed in the background from its rows. While the driver is halted (for example for a cap amendment) no watcher runs,
   so a HIT file in E17_V1 is alerted when the driver restarts or V1 ends. Files left by a halt, exit 6 or a killed driver
   are harmless: a stale current17 is used only for a block without DONE and STOP, and v1_alive checks the start time in
   v1.pid. A watcher stopped at the end of a pass may leave its last check's process and file; a cap STOP written by the
   monitor replaces a STOP beginning "V1", and the failure is then caught by the check before the next block.
5. C17 blocks in the order E17_T, E17_S27, ..., E17_S37, W = min(64, sets) less V1's 11 while V1 runs (min(53, sets)); a
   block already started keeps the W of its shard headers (nshards), since the instrument refuses a resume with another W.
   A block is skipped, its sets listed, if it has no set, or if it is not committed and its stratum (or T) cannot complete
   after it (Section 2). Gate before each block (summarize17.py project): used + 1.2 x projection + one wave <= cap -
   V1_CAP, where used is the CPU of the E17_ folders other than E17_V1; the projection is the block's sets not yet run,
   each at the mean CPU of the reference rows of its class (the three pilot rows, E17_V1's finished rows and the finished
   rows of earlier C17 blocks; not E17_V2's rows, which by selection finished under the old limits; 28 h per set for a class
   without one; while a class has no C17 reference row its mean is at least the pilot rows' mean for the second-solver
   class and 28 h for the cegar class); one wave is min(W, sets) x the larger class mean, the CPU lost if the cap stopped
   the block with a full wave of sets in progress (a STOP kills the sets in progress, and the monitor reads CPU every 10
   minutes, so the cap itself is overrun by little). The factor 1.2 is Phase 16's. If a block does not fit, a committed
   block (E17_T, E17_S30 to E17_S36, those of the programme rule) halts the driver with exit 6 and an alert file (which
   also says whether the block's stratum can complete after it): the lead
   then asks the owner for a cap amendment, records it in the ledger and writes it to cap17_amendment as one line
   "<cap> ledger=<entry>" (2,500 <= cap <= 4,000 CPU-h; a larger cap needs a new registration) before restarting the
   driver; a block that is not committed (E17_S27 to E17_S29, E17_S37) is skipped and later blocks may run. Each
   question's CPU cap (run_q14.sh's monitor) is V1_CAP for E17_V1 and, for the others, the cap minus V1_CAP minus the CPU
   of the other E17_ folders except E17_V1. A block cut by the CPU cap is final in this phase (its unrun sets are listed);
   an amendment applies to blocks not yet started.
6. After each block: summarize13's summary; a second-solver disagreement halts; cleanq (a header mismatch halts; missing
   sets halt unless the block ended at its CPU cap, then they are listed; HIT files are alerted and the driver goes on);
   after E17_T the pilot comparison (a disagreement halts before E17_T's report); then the report (summarize17.py strata;
   SOLVED rows, HIT files or conflicting rows give an alert file and the driver goes on; changed Phase 16 shard files or
   limits halt).
7. After the blocks the driver waits for E17_V1 (its own background run, or an adopted one) and reads its evaluation from
   V1RC; if no background run finished V1, the driver resumes and evaluates it in the foreground. A hit (after an alert),
   a disagreement or an unclean folder writes E17_V1/FAILED and a report, which then uses no Phase 17 row, and halts.
   Before each block the log names an operational error of the background run, if any. A STOP in E17_V1 that is neither
   the CPU cap nor one beginning "V1" (for example "monitor failed" from run_q14.sh's monitor) makes every resume of V1 halt
   again; the lead removes it, with a ledger note, before restarting the driver. Otherwise the driver writes the final report and 'driver end'.
8. Workers: a pass starts only when at most 96 - W shard processes of this user run. A block started with W 64 while V1
   was not running keeps 64 if V1 is resumed while it runs (75 processes, within the bound of 96; 75 x 1.5 x R2's peak =
   54.6 GiB). There is no automatic yield during a
   pass, since a STOP would discard every set in progress and the resume restarts them from zero; no other shard run of
   ours (pilots, rehearsals, other phases) is started while Phase 17 runs. One resume pass follows a pass that left ERROR
   or INTERRUPTED rows or unprocessed sets without a STOP; the CPU of INTERRUPTED and ERROR rows is logged after each pass
   and reported. Shards take sets by position (pos mod W), so a block's wall time is set by its slowest shard. A STOP
   that is not the CPU cap halts. The watcher runs only in the foreground driver (HIT alerts every minute, the V1 check
   about hourly); in a question folder, a pass of an earlier start is waited for (its lock) before every pass.
9. The driver halts (exit 5, reason in driver17.log) on every failed check above, a nonzero exit of run_q14.sh, a failed
   summary, a non-numeric CPU sum or set count, and an error of summarize17.py; in the background V1 run these are
   operational errors instead (item 4). An exception of V1's evaluation inside the report leaves V1 "pending" (statements
   stay provisional), so the report itself does not fail on it. A second-solver disagreement in a C17 block is seen when
   its pass ends (for E17_T up to a day or more after it occurred; V1's rows are checked about hourly); the driver then
   halts after a report at every restart, so the ledger report after V1's end is written by hand with summarize17.py
   strata once V1 has been evaluated.

## 5. Rehearsals before the pin (approved 26 November 2026; not credited)

At most six processes for about 8 h, about 15 CPU-h, at nice 19 (approved with up to six processes above the bound of
96; when they started, about 28 of our shard processes ran, so they stay within it). R1 runs in phase17_cores; R2 to R4
run in a scratch sibling of it (campaign/phase17_rehearsal, a copy made after R1 with the copy's controls.json), never in
phase17_cores itself:

- R1: the controls run of phase17_cores (python r14c.py control controls.json); must be all_ok.
- R2: the longest pilot set, [3, 11, 13, 18, 20, 22], as a question of one set under the copy's run_q14.sh (header, code
  SHA-256 and controls checks of the real path), pattern cap 5,000; reported: status, counts, time after the cegar step,
  CPU and the peak resident memory of its process tree (sampled every 30 s). The sampler can miss short peaks and R2 is
  a second-solver set, so a factor 1.5 is applied: if 64 x 1.5 x that peak exceeds a quarter of the node's memory, P17W is
  lowered before the pin so that it does not.
- R3: the two V2 candidates with the largest time after the cegar step, [1, 3, 9, 11, 14, 21] (3,525 s, E16_XT) and
  [0, 1, 8, 9, 11, 16] (3,465 s, E16_T), each run twice with the copy: status, counts and times are reported; run-to-run
  equality is judged on the two runs (status, patterns, cores), and each run's status against Phase 16's row separately
  (cores may differ legitimately with CERT_END raised); V2 compares status only in any case.
- R4: the path of a set that reaches a raised limit, end to end: in a further scratch copy with the four constants scaled
  down (XCORE_TIMEOUT 60, CEGAR_TIME_LIMIT 50, CERT_END 55, CEGAR_TIMEOUT 60), r14c.py run on two sets (one that needs a
  long second-solver step, one with a long cegar step); the rows must be UNDECIDED with reason strings that carry the
  constants in force (second_solver_timeout; cegar_time_limit_50_s or cegar_timeout_60_s), and reason_of must return
  them; the collector also reads the four constants of each scaled copy and requires the scaled values. The mapping of the real strings (cegar_time_limit_42000_s, cegar_timeout_43200_s) by label17 is tested in
  t17_synth.py.

Results (26 November 2026; rehearsal/rehearsal17.json, SHA-256 4a6f5130...): R1 all_ok. R2: ALL_REFUTED, 1 pattern, 1
core, the second solver UNSAT, 11,879 s after a cegar step of 1,608 s, 3.74 CPU-h; peak resident memory 0.485 GiB, so 64
x 1.5 x peak = 46.6 GiB against a quarter of the node's 1,843 GiB (460.6 GiB): P17W stays 64. R3: both sets ALL_REFUTED
with 2 patterns and 2 cores in both runs and in Phase 16 (run to run equal; time after the cegar step 1,976 and 1,946 s,
2,313 and 2,290 s, against 3,465 and 3,525 s in Phase 16 on a busier node). R4a ([0, 1, 8, 9, 11, 16], XCORE_TIMEOUT 60):
UNDECIDED second_solver_timeout; R4b ([8, 9, 14, 16, 20, 22], cegar limits 50/55/60): UNDECIDED cegar_timeout_60_s; both
copies carry the scaled constants, and reason_of returns the strings. R4b reached the hard limit, not the soft check; the
string cegar_time_limit_<n>_s is covered only by the label test of t17_synth.py. R2 is a short-cegar set, so the memory of a
12-hour cegar step is not measured; it is bounded by the 32 GB address-space limit of each child, on a few cegar-class sets. The rehearsal copy's top level after R2 and R3 holds
only the RH_ question folders, sets/ (made by rh17.sh) and __pycache__/ beyond the instrument files.

The rehearsal results go into rehearsal/rehearsal17.json (written by rehearsal/rh17_collect.py), pinned with the raw files
of the RH_ folders (shard, cpu, run.log and mem_peak.json files), and into the pin's ledger entry. After R2 and R3 the top
level of the rehearsal copy is listed against check_cores17.sh's allowed list (a question run must add nothing else).

## 6. Reporting and statements

summarize17.py (pinned) reads Phase 16's folders with summarize16.py's rules unchanged and Phase 17's folders with its own
header expectations (scheme R, K 6, budget 137, pattern cap 5,000, the set file's name and digest from manifest17, the
copy's code SHA-256 from its controls.json). A C17 row replaces the combined Phase 16 row of a set in manifest17's C17 list
that Phase 16 does not decide; any other C17 row is a conflict, and the set is then undecided. Phase 17 rows are used only
after V2 has passed, not after a V1 failure, and not if any Phase 17 folder records a second-solver disagreement (such a
disagreement puts the core logic in doubt; Phase 16's statements are then reviewed before any use, in a ledger entry of
their own); SOLVED rows and HIT files of Phase 17 folders are reported whether or not their rows are used; until V1 has ended, statements that use them start with "PROVISIONAL (V1
pending)". For T and each stratum, the block or stratum is complete when every representative has a deciding row (Phase
16's or Phase 17's) or a credited Q3 row and every folder used is clean. Each statement has the form of Phase 16's and
gives the representatives by source (Q3, Phase 16, Phase 17); when Phase 17 rows are used it adds the raised limits, the
copy's code SHA-256, the digest of the list closed here and, if V1 did not check a class, the number of closures of that
class. Each entry lists the sets still undecided by reason: "at the raised limits" for the three raised-form reasons,
"interrupted or errored in Phase 17, not at a limit" for INTERRUPTED or ERROR rows, "not run in Phase 17" for a listed
set without a Phase 17 row (a skipped or cut block) and "Phase 17 rows not used: <reason>" (V2 not passed, V1 failed, or
a second-solver disagreement in Phase 17) for a listed set whose Phase 17 row is not used; a listed set is labelled with
its manifest reason. A table gives, per closed set, its stratum, Phase 16 reason, status,
counts, time after the cegar step and CPU; a second table lists the Phase 17 rows that did not decide their set. The report
gives the CPU of INTERRUPTED and ERROR rows per folder, and the cap in force with the amendment's content and SHA-256.
Each entry carries "provisional" and the classes of its closures that V1 did not check; the complete strata whose
statements are provisional are listed separately. Only reports written after V1's evaluation (V1 passed, failed or
"none") go into the ledger; provisional reports are working files. A hit (a valid scheme of support at most 137, re-checked exactly)
is reported as such wherever it occurs.

Programme rules. Phase 16's rule is evaluated on Phase 16's statements alone (as issued; expected not met for T and the
strata 35 and 36). Phase 17's rule: if V1 and V2 pass, C17 ends with no hit, by the combined statements T and every
stratum 30 to 36 are complete, and none of their Phase 17 closures is of a class that V1 did not check, no further
rebuild question on R is registered before version 1.3 is published, and the
remaining strata and undecided sets are named in the paper as the next computation. Otherwise the paper names the
incomplete blocks and strata and lists their undecided sets by reason; the route for them is a proof certificate of the
core-closed formula (alternative (c) of the brief), a later phase with its own registration.

Phase 16's closure pass X reruns the time-out sets of the strata at the old limits, as registered; on current data
(S35: 2 time-outs in 3,808 rows) this costs little. Phase 16's registration is not amended.

Programme-rule decision (review round 2): a closure of a class that V1 did not check keeps its statement, with the flag in
the text, but does not count toward the rule; the lead took this stricter of the two options offered. The second-solver
class needs 5 of V1's 7 second-solver sets decided and agreeing. Four of them needed 1 to 13 patterns in Q3; the other
three needed 202, 305 and 296, so at least one of these must decide within the raised limits and the unraised
SET_DECIDE_BUDGET. If none does, the rule is not met even when T and the strata 30 to 36 complete; that outcome is read as
a capacity limit of V1, not as a fault of the closures, and is reported as such.

## 7. Tests (before the pin)

- t17_synth.py (stubs for summarize13, 14 and 15; the pinned summarize16.py; 73 checks): make_sets17's lists, the
  finished-row rule, completability, V2 selection, shard digests and an unclean folder; the regression without Phase 17
  rows; statements with V1 pending, passed with and without class checks, failed (by evaluation or by a FAILED file) and
  "none"; provisional flags and the programme rule with an unchecked class; labels, including listed sets not run and
  unused Phase 17 rows; conflicts, hits, an unclean Phase 17 folder, changed shard files and changed limits; cleanq; V1
  (also --partial and recorded second-solver disagreements) and V2 rules; the pilot comparison; the gate and its reference
  rows; the cap record; a second-solver disagreement in a C17 folder; hits in unused folders; shard files not in the
  manifest; the manifest's reasons for sets not run; a block folder holding only a STOP; an exception of V1's evaluation;
  the CPU of INTERRUPTED rows. SYNTH17_OK on 27 November 2026 (summarize17.py 9feba67b..., make_sets17.py ca9076b7...).
- t17_dry.sh (the driver with four sed edits in scratch trees; its run_q14.sh stub refuses a W that differs from an
  existing shard header, as the instrument does, and can write a second-solver disagreement line; 56 checks): order, worker counts, pattern caps, seeds,
  caps, the background V1 and W after it, gates, the cap amendment (valid, malformed, lowered, too high), skipping of
  non-committed blocks that cannot complete and running of committed ones, restarts, start checks, halts and alerts; V1
  failures in the background (run, evaluation, hit), among its rows so far before a block and from the watcher during a
  pass; operational errors of V1 (a failed background run, an evaluation exception), the successful foreground resume
  and the restart after one; a second-solver disagreement in V1 and in a block (also at a restart); exit 6
  and a halt with V1 running and the restart adopting it; a V1 run that died without DONE; a block restarted after V1
  ended keeping its W; no V1 set. DRY17_OK on 27 November 2026 (p17_driver.sh ba5c7b15...).
- Regression on the real Phase 16 folders (summarize17.py regress): equal on 26 November 2026 at 16:10 UTC; the driver
  repeats it on the final folders at the first start.
- make_sets17.py dry run on the real folders (Section 1); check_cores17.sh on the real copy: OK.

## 8. Cost and approvals

Cap 2,500 CPU-h for the phase (approved 26 November 2026), of which V1_CAP = 400 CPU-h for V1; 64 worker processes within
the bound of 96 (11 for V1 and 53 for C17 while V1 runs; 75 in the case of Section 4 item 8), nice 19. Expected (provisional): T's 86 sets, the time-outs of
the strata that Phase 16 reaches (S35 so far 2 in 3,808 rows, about 0.05 per cent, against 0.7 per cent of T's sets at
s = 35; S36 perhaps a few to some tens), V2's 10 and V1's 11 sets: about 110 to 160 sets, about 300 to 800 CPU-h. The gate
is conservative: it leaves out V2's rows and, until a class has C17 rows, uses at least the pilot mean (second-solver
class) or 28 h (cegar class) per set. Wall time: about one to two days for
E17_T (86 sets on 53 workers, up to 28 h per set), and up to about 28 h for V1 alongside.

## 9. Not in this phase

A second escalation of the limits; the sets undecided for other reasons (Section 2); proof certificates (alternative (c));
any new rebuild question; changes to Phase 16's record.

## 10. Pin

pin17.sh writes pinned17.sha256 in campaign/phase17_closure, verified by the driver at every start: PREREG_phase17.md,
p17_driver.sh, make_sets17.py, summarize17.py, check_cores17.sh, make_cores17.sh, pin17.sh, t17_synth.py, t17_dry.sh,
their outputs (dry/synth17.out, dry/dry17.out), pilot/E17_P_rows.jsonl, the rehearsal scripts, their summary
rehearsal/rehearsal17.json and the raw files of the RH_ folders; ../phase17_cores
(r14c.py, core_nogoods.py, run_q14.sh, summarize14.py, c_sets.py, p14_driver.sh, results/k5_counts.json, the library files,
controls.json); ../phase16_r6/summarize16.py, pinned16.sha256 and started16; ../phase13_patterns/summarize13.py and r14x.py;
../phase15_lib/summarize15.py. If R2's memory rule lowers P17W before the pin, the worker figures of Sections 4 and 8
(64, 53, 11) and the dry test's expectations are updated and the tests rerun before the pin. The pin's ledger entry (PREREG17.pin) records the file digests, the environment, the
rehearsal results and the council's and the code reviewer's verdicts.
