# Review record, Phase 17 brief

## Brief round 1 (25 November 2026, brief17.md draft 2)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | GO with changes | 7.5 | statements are Phase 17's, from a summarize17 with its own header checks, E17 rows replacing only UNDECIDED rows of the named reasons; validate on G0's 11 undecided sets against Q3; decide cegar time-outs now (raise the limit); pilot rows not credited; mark statements by source, limits and code SHA, list undecided sets; relate to Phase 16's programme rule; register after Phase 16 ends with the final list and a projection gate |
| B | GO with changes | 7 | Phase 16's record stays as issued, statements from a pinned summarize17; raise both limits now; 8 h thinly supported, no second escalation; project the strata's time-outs by removed support and size the cap; validate the copy on decided ALL_REFUTED sets near the old limit and the pilot sets; statements by source with the digest of the closed list |
| C | GO with changes | 7 | check every use of the constants; run_q14.sh calls r14c.py by name and the worker count matches 'r14c.py run '; summarize17 with a manifest and a regression test against summarize16; untested supervision beyond 4 h; cegar: drop or raise now; cap and order from the strata's time-out projection |

Disposition (draft 3): Phase 17 is a closure with its own statements and report script; validations V1 (G0's 11 against
Q3) and V2 (10 decided near-limit sets and the 3 pilot sets against Phase 16); both limits raised now, to 12 h, with the
cegar limits scaled together; the instrument is a copy of the Phase 14 folder (campaign/phase17_cores, a sibling, so relative paths resolve) with the same file names (worker count and
run script unchanged), four constants changed, checked mechanically by the driver; no second escalation; time-out
projection by removed support (T: 0, 0.7, 3.1 and 9.6 per cent at s <= 34, 35, 36, 37); cap 2,500 CPU-h with a gate for
each block; statements by source with limits, code SHA and list digest; regression test of summarize17.

## Brief round 2 (25 November 2026, brief17.md draft 3)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | GO with changes (minor) | 8.5 | V2's equality of counts presumes reproducible runs (check, else status only); V1 and V2 need a minimum of decided sets; whether the cegar calls count against the unraised decision limits, and what then; build C17's list per representative; pilot sets once, compared with the pilot rows; the gate's mean overstated by V1's sets |
| B | GO with changes (small) | 8.5 | determinism of counts; minimum decided per reason in V1, and what follows; cap overrun with 12 h steps; Phase 16's programme rule evaluated on Phase 16 alone, Phase 17 with its own rule; Phase 16's X reruns the time-outs at the old limits; the copy's controls run outside the worker count |
| C | GO with changes | 8 | the regime above 4 h untested: list every other limit in the run path and rehearse the longest pilot set under the real driver with the 12 h constants; overrun up to about 770 CPU-h and INTERRUPTED rows restarting from zero (no yield source may remain); V2 equality by status; gate details (skip or stop; T's gate from V1's second-solver sets and the pilot); diff against pinned16.sha256; raised reason strings |

Disposition: the direction is approved (GO with changes, 8.5 / 8.5 / 8); the findings go into PREREG_phase17.md draft 1
and its driver, report script and tests: V2 halts on status only and reports the counts, unless a pre-pin rerun of two
near-limit sets twice shows equal counts; V1 needs at least 5 of its 7 second-solver sets decided and agreeing, else halt
before C17; cegar-class sets closed without an agreement check are reported as such; other limits listed, with the
outcome of a set that reaches an unraised limit (listed by reason, no escalation); a scratch rehearsal of the longest pilot
set under run_q14.sh with the 12 h constants; the gate reserves 64 x 12 h; Phase 17 starts only after Phase 16's and
Phase 14's drivers have ended (no yield source); a block that does not fit is skipped and later blocks may run; T's gate
from V1's second-solver sets and the pilot rows; the copy compared with the bytes of pinned16.sha256 except four lines;
the set list per representative; pilot sets once in C17, compared with the pilot rows; Phase 16's programme rule on Phase
16 alone (not met), Phase 17 with its own rule; Phase 16's X runs as registered.

## Pre-registration round 1 (26 November 2026, PREREG_phase17.md draft 2 and its scripts)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | APPROVE with conditions | 8.5 | the driver never runs the promised regression check; the gate with its reserve can skip a committed block (S36) while S37 runs; the counts flag edits a tested file; a later INTERRUPTED or ERROR row (X at its cap) hides a time-out set from C17; an unclean folder halts the whole phase; the V1 shortfall outcome unregistered; check_cores17 matches by prefix and ignores stray modules; one set can take about 28 h, not 12; pilot comparison after the report; started16 not verified; the cost estimate ignores S35's rate; X reruns time-outs at the old limits; the raised-limit path and memory untested |
| B | APPROVE with conditions | 8 | V1's second-solver sets have s = 39 to 42 and up to 305 Q3 patterns, so requiring 5 of 7 can halt the phase without a fault; regression check not run; the INTERRUPTED/ERROR masking; the bound yield kills multi-hour sets; the class-check count missing from the statement text; check_cores17 prefixes and stray files; stale estimate; labels (every E17 row marked at the raised limits, undecided rows in the closed table, unknown reasons treated as cegar, V2 rows without a cegar time); no pin script, test outputs not pinned; an unclean Phase 16 folder halts for good |
| C | APPROVE with conditions | 8 | the INTERRUPTED/ERROR masking; regression check not run, and its folder comparison sees live CPU; labels for interrupted, errored and not-run sets; the reserve is waste insurance, not an overrun allowance, and can skip S36; the yield watcher kills in-flight sets; memory: 64 children of 32 GB address space each, and an xcore memory failure gives second_solver_no_output; no content digest of Phase 16's shard files; counts should never be gated; V1's slow sets delay C17 by up to 28 h; programme rule and limits checks |

Disposition (draft 3): the regression check runs at the first start and halts if not equal (the folders' CPU and the
statement wording aside); eligibility and replacement use the latest finished Phase 16 row (not INTERRUPTED or ERROR); V2
compares status only, counts reported (no flag); V2 is the gate before C17, and V1 runs in the background alongside C17
with its own cap of 400 CPU-h, halting only on a disagreement, a hit or an unclean folder, with class checks reported in
the statements and statements marked provisional until V1 ends; a committed block that does not fit halts for a registered
cap amendment (exit 6), other blocks are skipped; the gate's reserve is one wave of the block; no automatic yield during a
pass and no other shard run of ours during Phase 17, the CPU of INTERRUPTED rows logged; labels for raised limits,
interrupted or errored rows and sets not run; a table of undecided Phase 17 rows; strict class mapping; V2 candidates need
a cegar time; an unclean Phase 16 folder lists its sets and the build goes on; blocks whose stratum cannot complete are not
run; check_cores17 compares the words exactly and refuses stray files; started16 and the digests of Phase 16's shard files
are checked at every start and by the report, and the report checks r14c.py's limits; the pilot comparison precedes E17_T's
report; the per-set bound is 28 h; estimates updated (about 110 to 160 sets, 300 to 800 CPU-h, provisional); pin17.sh pins
the test outputs and the rehearsal results; R2 records peak memory (P17W lowered if 64 x peak exceeds a quarter of the
node's memory) and R4 runs the raised-limit path with scaled-down limits; Phase 16 is not amended (X's cost is small on
current data). Tests: t17_synth.py 54 checks SYNTH17_OK; t17_dry.sh rewritten, 38 checks DRY17_OK.
## Pre-registration review, round 2 (26 November 2026, draft 3)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | APPROVE with conditions | 8.5 | a failure of the background V1 run is acted on only after every C17 block (P18-01); a restart while V1 still runs (after exit 6 or a halt) starts a second V1 run on the same folder (P18-02); one T representative outside C17 skips the whole committed E17_T (P18-03); V2's rows lower the gate's reference mean (P18-04); R4's criterion cannot pass with scaled-down limits (P18-05); V1 can pass with no class checked (P18-06); the amendment file unlogged and without a ledger reference (P18-07); provisional reports after a V1 failure (P18-08); check the rehearsal copy's top level (P18-09); duplicate alerts from two watchers (P18-10) |
| B | APPROVE with conditions | 8.5 | V1 failure paths halt without a last report, and a failed run leaves V1 "pending"; V1 problems surface only after the blocks; the restart race of two V1 runs; a block cut by the cap gets DONE; the unclean-folder sentence inaccurate; V2's rows in the reference; small items (cap in force not logged, listed sets labelled from Phase 16's combined row, results path in Section 5, block width after V1) |
| C | APPROVE with conditions | 8.5 | V1 evaluated only at the end, a halt inside the V1 subshell exits only the subshell, a nonzero wait fatal even with DONE; the programme rule can be met by closures of an unchecked class, no provisional flag on entries, a class with no set counts as checked, V1 "pending" for ever without V1 sets; no dry scenario for exit 6 or a halt with V1 running, or for malformed amendments; V2's rows in the reference; the amendment unbounded and unrecorded; labels for unused Phase 17 rows; R4's criterion; raw rehearsal files not pinned, path mismatch, a safety factor on the memory peak |

Disposition (draft 4). V1 supervision: the background run writes its pid and start time to v1.pid; a start that finds it
alive adopts it (no second run) and waits for it at the end; a halt or exit 6 leaves it running under its own cap. The
background run evaluates V1 when it ends (E17_V1/V1RC); its own halts and a failed evaluation write E17_V1/FAILED and a
STOP beginning "V1" into the running C17 block (current17); before each block and about hourly from the watcher the driver
reads FAILED and V1RC and checks V1's rows so far (summarize17.py v1 --partial, which also reads recorded second-solver
disagreements); a failure stops V1 and the running block, writes a report that uses no Phase 17 row and halts. The wait at
the end reads the files, not the exit status; if no background run finished V1, the driver resumes it in the foreground.
q() waits for an earlier start's pass (the question lock) and re-checks DONE before every pass; the watcher runs only in
the foreground. Committed blocks run even when their stratum cannot complete (closures reported); non-committed ones are
skipped. W is min(64, sets) less V1's 11 while V1 runs. The gate leaves out V2's rows and, until a class has C17 rows, uses
at least the pilot mean (second solver) or 28 h (cegar). Cap amendment: exactly one line "<cap> ledger=<entry>" with 2,500
<= cap <= 4,000 CPU-h, checked at every start (else a halt), its content and SHA-256 logged and recorded in every report
with the cap in force; a block cut by the cap is final. summarize17: V1 states "none" (no V1 set) and "failed" from
E17_V1/FAILED; a class counts as checked only with at least one set; entries carry "provisional" and their unchecked
classes, and complete strata with provisional statements are listed; the programme rule is not met when a closure of an
unchecked class is used (the stricter option; Section 6); listed sets are labelled by their manifest reason, with "Phase 17
rows not used (V1 failed or V2 not passed)" where rows exist; only reports written after V1's evaluation go into the
ledger. PREREG: the unclean-folder rule stated as a deliberate restriction; R4's criterion restated (the reason strings
carry the constants in force); R2's memory rule with a factor 1.5; rehearsal results in rehearsal/rehearsal17.json, the
raw files of the RH_ folders pinned; the rehearsal copy's top level checked after R2 and R3. Tests: t17_synth.py 67 checks
SYNTH17_OK (summarize17.py 652a07a9...); t17_dry.sh 50 checks DRY17_OK (p17_driver.sh 333d22a9...), new scenarios for V1
failures in the background and among its rows so far, the watcher's check, exit 6 and a halt with V1 running and the
restart adopting it, a V1 run that died, malformed, lowered and too high amendments, committed and non-committed blocks
that cannot complete, no V1 set, and W after V1.

## Pre-registration review, round 3 (26 November 2026, draft 4)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | APPROVE with one condition | 9 | operational errors of the background V1 run (a nonzero exit of run_q14.sh, a failed summary or check, an evaluation exception) were recorded as V1 failures, which is terminal (P19-01); the cap alert should say whether the block's stratum can complete (P19-02); Section 1's last sentence contradicts Section 2.2 (P19-03); the programme rule depends on at least one of V1's three heavy second-solver sets deciding (P19-04) |
| B | APPROVE with one fix | 9 | an evaluation exit 9 cached as a V1 failure (P17-18); SOLVED rows and HIT files of unused Phase 17 folders missing from the report (P17-19); HIT files in E17_V1 alerted late while the driver is halted (P17-20); the TERM trap leaves current17 (P17-21) |
| C | APPROVE with conditions | 9 | a block started with W 53 and resumed after V1 ended gets W 64, which the instrument refuses (P18-01); operational V1 failures treated as validation failures (P18-02); a second-solver disagreement judged only in E17_V1 (P18-03); watcher leftovers and a cap STOP replacing a V1 STOP (P18-04); worker figures if P17W is lowered (P18-05); stale current17 and v1.pid (P18-06) |

## Code review, round 1 (26 November 2026, change set 17 at draft 4: p17_driver.sh 333d22a9..., summarize17.py 652a07a9...)

Verdict CHANGES (code reviewer; read only, tests not run): one blocker, S34 (the W of a part-run block recomputed at a
restart; the instrument refuses a different nshards), and should-fix items S35 (an evaluation exception cached as a V1
failure), S36 (unused Phase 17 folders not scanned for hits), S37 (sets listed as not run labelled from the combined row,
not the manifest reason), S38 (the foreground V1 resume), S49 (stubs that cannot fail on S34 or S35); nits S39 to S48
(stop_block before the folder exists; the pass inheriting the driver lock; optimistic completability; new shard files not
detected; pin17.sh without pipefail; messages and duplicate FAILED lines, a missing pilot set; the wording of ERROR retries;
rh17.sh's rc lines under set -e; the scaled constants not asserted; R3's equality including Phase 16's row and no R4 flag).

Disposition (draft 4 with round 3's changes, change set 17 revised). V1 errors split: a validation failure (a
disagreement with Q3, a recorded second-solver disagreement, a hit, an unclean folder at evaluation, also among the rows
so far) writes E17_V1/FAILED, stops the running block and halts after a report; an operational error of the background
run (any other halt there, an evaluation exit other than 0, 2, 3 or 4) writes E17_V1/RUN_ERROR only, the blocks go on, V1
is resumed in the foreground after them (where such an error is an ordinary halt) or in the background at the next start
(RUN_ERROR kept as RUN_ERROR.<stamp>); V1RC is written only for exits 0, 2, 3, 4 (A P19-01, B P17-18, C P18-02, S35, S38).
A started block keeps the W of its shard headers (C P18-01, S34); the dry stub now refuses a different W as the
instrument does. A second-solver disagreement in any Phase 17 folder makes Phase 17's rows unused, with the reason stated,
and the driver halts after a report (C P18-03). Unused Phase 17 folders are still read for SOLVED rows and HIT files (B
P17-19, S36). Sets listed as not run are labelled with the manifest's reason (S37). The cap alert states completability
(A P19-02); Section 1 corrected (A P19-03); the programme rule's dependency on V1's heavy sets stated (A P19-04); the
alert latency while halted, stale files, watcher leftovers and the cap STOP documented (B P17-20, C P18-04, C P18-06); the
TERM trap removes current17 (B P17-21); the worker figures re-checked at the pin if P17W changes (C P18-05). stop_block
makes the block folder, so a pass not yet started stops at once (S39); the pass runs with the driver lock closed (S40);
completability documented as optimistic (S41); shard files not in the manifest halt the driver and the report (S42);
pin17.sh with pipefail, folder checks and xargs -r (S43); distinct V2 messages, each FAILED reason once, a missing pilot
set logged (S44); the ERROR-retry wording corrected (S45); rh17_collect.py judges R3 run to run and against Phase 16
separately, reads the scaled constants and flags R4 (S47, S48). rh17.sh was not changed while the rehearsals ran (S46):
its rc lines record only successful runs, and rh17_collect.py reads the rows directly.

## Pre-registration review, round 4 (confirmation, 27 November 2026; draft 4 with round 3's changes, p17_driver.sh c51e4109..., summarize17.py bb71a38e...)

| reviewer | verdict | score | remaining findings |
|---|---|---|---|
| A | APPROVE, no blocker | 9.5 | optional: name an operational V1 error in the log before each block |
| B | APPROVE, no blocker | 9 | a block folder holding only a STOP may make the report fail; Section 4.7's sentence on a hit |
| C | APPROVE, no blocker | 9 | relabel the draft and state the digests from pinned17.sha256 (P19-01); pin17.sh's self-check is not fatal (P19-02); state that an unclean V1 folder is terminal even for an operational cause, the detection latency of a second-solver disagreement in a block, that R4b covered only the hard cegar limit, and that R2 is a short-cegar set (P19-03 to P19-06); record the rehearsal copy's top-level listing (P19-07) |

## Code review, round 2 (27 November 2026, same versions)

Verdict CHANGES: S34 to S49 resolved or accepted (S46: rh17.sh's rc lines, documented). New: S50 (should; an exception of
V1's evaluation inside the report makes every later report fail, because v_state evaluates V1 without a guard); nits S51
(w_header reads only shard_0's first line), S52 (75 workers when V1 resumes during a block started with 64), S53 (after a
second-solver disagreement in a block no report after V1's end is written by the driver), S54 (the programme rule does not
check second-solver disagreements), S55 (docstring, the "V1 resumed" log line, FAILED lines repeated with prefixes), S56
(pin17.sh's self-check), S57 (Section 4.9 and an operational STOP in E17_V1), S58 (no dry case for a second-solver
disagreement or a successful foreground resume).

Disposition (draft 5). v_state turns an exception of an evaluation into "pending" with the error text, so reports go on
and statements stay provisional (S50; synth check). w_header reads nshards from every parsable header line of every shard
file and halts if they disagree (S51). PREREG Section 4: 75 workers in that case, within 96 (S52); the ledger report after
a second-solver disagreement in a block is written by hand once V1 is evaluated (S53); the operational STOP in E17_V1 is
removed by the lead with a ledger note (S57); Section 4.9 refers to item 4 (S57). The programme rule also requires no
second-solver disagreement (S54). The v_state docstring updated, the RUN_ERROR log line no longer says "resumed", FAILED is
de-duplicated on the reason without its prefixes (S55). pin17.sh exits 1 if its self-check fails (S56, C P19-02). The dry
test's run_q14 stub can write a second-solver disagreement line; new cases for one in V1 (a validation failure) and in a
block (a halt after a report, again at a restart), and for a successful foreground resume after an operational error
(S58). The report skips C17 folders without a shard file (B). Section 4.7 aligned (B). The operational error is logged
before each block (A). The draft is relabelled 5 and the digests are stated by the pin (C P19-01); Sections 2, 4 and 5
state C's P19-03 to P19-06; the pin entry records the rehearsal copy's top-level listing (P19-07).

## Code review, round 3 (27 November 2026; p17_driver.sh 3a8138ed..., summarize17.py 9feba67b..., PREREG draft 5)

Verdict APPROVE (read only): S50 to S58 resolved. Nits, fixed before the pin: S59 (Section 8 and the two "Workers" items
of Section 4: merged into item 8, Section 8 refers to it), S60 (w_header's message and its stderr now go to the log), S61
(the hit wording of the rows-so-far check matches the FAILED reason). The dry test was rerun on the final driver
(p17_driver.sh ba5c7b15..., 56 checks DRY17_OK); summarize17.py was unchanged (73 checks SYNTH17_OK).

## Pin (27 November 2026, ledger entry 620, PREREG17.pin)

pin17.sh: PIN17_OK, 194 files, pinned17.sha256 e0b81b75...; PREREG_phase17.md 56a6ee8c..., p17_driver.sh ba5c7b15...,
summarize17.py 9feba67b..., make_sets17.py ca9076b7...; instrument copy code SHA-256 d173a4bf.... The driver started on
the node at 07:04:48Z and waits for Phase 16's driver (S36 running).
