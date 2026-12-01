# Review record of Phase 13 (pre-registration and programs)

Reviewers: Reviewer A, Reviewer B and Reviewer C (independent, fresh context, read-only, same brief).

## Round 1 (20 November 2026): PREREG_phase13.md, r14x.py, run_q.sh, summarize13.py

| member | score | verdict | findings |
|---|---|---|---|
| Reviewer A | 6/10 | CHANGES | 13 (0 blocker, 8 should, 5 nit) |
| Reviewer B | 5/10 | CHANGES | 19 (0 blocker, 12 should, 7 nit) |
| Reviewer C | 6/10 | CHANGES | 13 (1 blocker, 8 should, 4 nit) |

All three confirmed that the Phase 11 first-pattern gap is real and that lexicographic order with no-goods enumerates
every admissible pattern up to the order of the freed rows.

| finding | members | disposition |
|---|---|---|
| Field coverage conditional on the refutation verdicts; mod-p coverage and entry 449 only for covering qualifiers | A X1, X2; B S1, S3; C X1, X2 | fixed: verdicts infeasible_all_fields (gcd of D = 1), infeasible_char0_except (primes of gcd recorded), infeasible_char0, infeasible_R_Q; summarize13 reports the field class; Sections 1 and 5 conditional; mod-7 sweep dropped only if Q0 covers characteristic 7 |
| Statement must say rank at most 23 | B S2 | fixed (Sections 1 and 5) |
| SOLVED only if valid and within budget; SOLVED takes priority over NOT_EXHAUSTED; HIT file at once | A X5; B S7; C X3, X4 | fixed |
| Hard time limits; exceptions per freed set; STOP and deadline inside a freed set | A X8; B S5; C X4 | fixed: each pattern decided in a child process with a hard 900 s limit; ERROR rows, retried once; stop checked between SAT calls and patterns; an interrupted set is not written |
| Incremental enumeration | A X10; B S5; C X6 | fixed: one incremental solver per freed set |
| Uniform sample is the global prefix of the order, not per-shard prefixes | A X7; B S4; C X7 | fixed: summarize13 computes the prefix m; Section 5 |
| CPU caps measured and enforced as CPU | A X6; B S11; C X5 | fixed: process time including children per freed set; monitor writes STOP at the cap |
| Summary completeness test, header consistency, conflicting duplicates | A X11; B S6; C X5 | fixed |
| Controls for the new paths (enumeration count, refutation path, cap path, S139, cnf agreement) and an enforced gate | A X3, X4; B S8, S9; C X8 | fixed: controls c1 to c10, gated by run_q.sh on the SHA-256 of r14x.py |
| c1 against entry 258 (5 patterns) | A X3; B S9 | explained and controlled: R08 enumerated ordered assignments with a cap of 5; c1 now requires 1 sorted pattern and 6 = 3! ordered solutions |
| Q3 budget below estimate; Q4 start rule; the 5 TIMEOUT sets | B S10; C X6 | fixed: Q3a runs the 5 sets first; Q4 starts when Q3 ends; Q3 stated as expected to end as a sample |
| Estimates omit enumeration and decision cost; Q2 cap | B S11; C X6 | fixed: estimates note the admissible fraction; CPU caps for Q1 and Q2 |
| Q5 is not G02's configuration | B S12; C X13 | fixed: described as G02's temperature, cap and plus settings with the v2 start file; all parameters listed |
| Rank mode admissible by construction | B N1 | fixed: reason stated; rank mode removed from the program |
| Q0 through the same summary path | B N2 | fixed: Q0 runs as a question with a sets file |
| Resume robustness, header check, appended logs, dated summaries | A X11; B N3, N4; C X11 | fixed |
| UNSAT uncertified; second solver | B N5 | fixed: 1 in 100 UNSAT sets re-solved with glucose4 without redundancy; report states UNSAT is uncertified |
| Automorphisms checked | B N6 | fixed: identity, permutations, closure, distinct supports asserted |
| Sign cap explicit; versions and hashes in header | B N7 | fixed |
| Mod-p premise (odd p, entries of R are units) | A X12; C X10 | fixed (Section 1) |
| class_check enforced | C X9 | fixed: Q2/Q4 stop if it fails; c9 gates it |
| Other silent cap of decide (50 iterations) | C X12 | fixed: Section 1 notes it was not reached |
| any instead of all for D = +-1 | A X9; B S3 | fixed via gcd of D |
| Interpreter pinned, argument check | A X13 | fixed in run_q.sh |


## Round 2 (20 November 2026): revised files

| member | score | verdict | findings |
|---|---|---|---|
| Reviewer A | 8/10 | CHANGES | 13 (0 blocker, 5 should, 8 nit) |
| Reviewer B | 7/10 | CHANGES | 13 (0 blocker, 4 should, 9 nit) |
| Reviewer C | 7/10 | CHANGES | 9 (0 blocker, 1 should, 0 nit) |

Round-1 findings still open after round 2: Reviewer A X6, X8, X13 (operational parts), Reviewer B S4 (prefix split),
Reviewer C X8 (controls); all are covered by the round-2 dispositions below.

| finding | members | disposition |
|---|---|---|
| Enumeration and second-solver check without hard limits or interruption | A Y2; B Y3; C Y1 | fixed: both run in child processes with hard limits (7,200 s and 3,600 s); STOP and the deadline are polled every 2 s; an enumeration time-out makes the set UNDECIDED |
| Process-group kill and memory limit for children | A Y1; B Y8; C Y5 | fixed: own session, killpg on time-out or stop, 32 GB address-space limit |
| CPU caps must include work in progress | A Y3; B Y7 | fixed: per-shard cumulative CPU file, summed by the monitor; INTERRUPTED rows carry their CPU |
| Per-set decision cost unbounded | A Y4 | fixed: at most 14,400 s of decisions per freed set; the rest undecided (set_decision_budget) |
| Gate and hashes must cover all instrument files and inputs | A Y5; B Y9 | fixed: code SHA-256 over the instrument files and scheme files in controls.json, every header and the gate; sets and order hashes in the headers |
| Summary must split the prefix sample from the rest | B Y1 | fixed |
| infeasible_char0 must require a saturated lattice | B Y2; C Y3 | fixed, and the qbar statuses are quoted in the registration |
| Controls for the verdict mapping, qbar branch, time-outs, second solver, run/resume/refusal | A Y6; B Y4; C Y2 | fixed: controls c11 to c16 |
| Pilot figures not traceable; rank rows excluded | C Y4 | fixed: sources named per figure |
| Prefix sample wording | A Y12; C Y7 | fixed: counts reported, not rates; the prefix is over orbit representatives |
| Open sets list untruncated; covers flags; missing indices; HIT files; skipped lines | A Y9, Y10; B Y5, Y6, Y12; C Y8 | fixed |
| Retry rule needs a registered resume pass | A Y11; B Y10 | fixed: one resume pass after each question unless a cap was reached |
| Q5 parameter wording | A Y13; C Y9 | fixed: the two differing parameters are named |
| Commands, seeded orders for all questions, sets-file hashes, lock, shard exit codes | B Y9, Y10, Y13 | fixed |
| c1/c3 canonical key, c6 expected verdict, c8 status-level cap, c10 with SAT sets | A Y7, Y8; B Y11 | fixed |
| Keep certificates | B Y13 | partly: the pattern, freed rows and D values are stored so that the certificate can be recomputed; full certificates are not stored |
| Weight by orbit size | A Y12 | declined: counts are reported over orbit representatives and no rates are quoted |


## Round 3 (20 November 2026): revised files

| member | score | verdict | findings |
|---|---|---|---|
| Reviewer A | 6/10 | CHANGES | 12 (1 blocker, 3 should, 8 nit) |
| Reviewer B | 4/10 | CHANGES | 10 (2 blocker, 4 should, 4 nit) |
| Reviewer C | 5/10 | CHANGES | 11 (0 blocker, 6 should, 5 nit) |

| finding | members | disposition |
|---|---|---|
| The scheme (exact fractions) was sent as JSON to the enumeration and check children, so every non-trivial set failed | A Y1; B Y1; C Z1 | fixed: the children get 0/1 support masks; the payload is serialised before the child starts; controls rerun on the node on this version |
| c16 read keys that the summary does not return | B Y2; C Z2 | fixed |
| infeasible_R_Q overclaims for pattern-solver refutations | A Y3; B Y3 | fixed: split into infeasible_R (no real signs) and infeasible_Q (pattern solver), with separate field classes |
| decided counted ERROR and INTERRUPTED rows; prefix definition | A Y4; B Y5, Y6; C Z3 | fixed: processed and decided counted separately; the prefix is over processed sets; a set that failed twice is processed and open |
| CPU of work in progress | A Y2; B Y9; C Z5 | fixed: the shard's CPU file is updated every 30 s from /proc while a child runs; the lag bound is stated |
| Children outlive a killed shard | C Z4 | fixed: parent-death signal in every child; control c17 |
| HIT path without a control; verify.py not in the gate | C Z6 | fixed: c1 and c9 write HIT files and c1's passes verify.py; verify.py is hashed |
| More controls: monitor, STOP during a child, forced ERROR, grandchild kill | A Y8; B Y4; C Z8 | fixed: c13 (grandchild), c16 (failure injection, STOP, monitor), c17 |
| Certificate values 0 or empty | A Y6; B Y7; C Z9 | fixed: no verdict from them; c11 covers them; certificate semantics quoted |
| Pattern solver squeezed inside one 900 s child | A Y12 | fixed: R17 and the pattern solver run in separate children, 900 s each |
| Child stderr pipe could stall | A Y5; B Y10 | fixed: stderr to a temporary file, communicate with short time-outs |
| Second-solver check should use the Phase 11 encoder; count all outcomes; STOPPED handling | A Y7; C Z10 | fixed |
| Wall-clock limits depend on load | A Y9 | stated in Section 3; child wall and CPU recorded |
| Smirnov orbit counts | A Y10 | checked: computed on Smirnov's pattern; equal to R's by Burnside's count (145 fixed five-sets) |
| Gate coverage by a hand-kept list; versions; interpreter path | A Y11; B Y8; C Z11 | partly: summarize13.py, run_q.sh and verify.py added to the list; resolved interpreter path and library versions gated; a sys.modules-based hash is not used |
| Field class reported for incomplete questions | C Z7 | fixed: the statement block is n/a unless complete |
| Sets file entries checked | C Z11 | fixed: each freed set must have K distinct products in range |


## Round 4 (20 November 2026): revised files and the controls run on the node

| member | score | verdict | findings |
|---|---|---|---|
| Reviewer A | 8/10 | CHANGES | 7 (0 blocker, 1 should, 6 nit) |
| Reviewer B | 7/10 | CHANGES | 9 (0 blocker, 1 should, 8 nit) |
| Reviewer C | 7/10 | CHANGES | 9 (0 blocker, 3 should, 6 nit) |

| finding | members | disposition |
|---|---|---|
| An R17 time-out ended the pattern before the pattern solver ran | A Y1; B Y1; C Y1 | fixed: after an R17 time-out or failure the pattern-solver child runs within the set budget; Section 3 states it |
| CPU monitor not fail-safe | C Y2 | fixed: the monitor reads only the CPU files and writes STOP on any failure; run_q.sh writes STOP if the monitor itself fails; control c16_monitor_failsafe |
| c13 and c17 could pass vacuously | A Y4; C Y3 | fixed: c13 records the grandchild's process id and checks it is gone; c17 observes the enumeration child before the kill and checks it is gone |
| processed counted a once-failed set; latest open row | A Y2; B Y3; C Y4 | fixed: same predicate in every block; the latest open row is kept |
| ERROR retry only on a later pass | B Y4 | fixed: retried at once in the same pass |
| Second-solver outcomes; trivial sets; CPU after the check | A Y3; B Y7; C Y6 | fixed: every outcome counted; trivial UNSAT sets are not sampled; CPU taken after the check |
| HIT-to-classification path; classify_hits not hashed | C Y5 | fixed: c1 runs classify_hits on the HIT scheme (R's pattern); classify_hits.py is hashed |
| Certificate semantics, integer D, no known D other than +-1 | B Y6; C Y8 | fixed: semantics quoted with file and function; non-integer D gives no verdict; Section 3 states that no D other than +-1 is known; c6 also runs the pattern solver |
| Statement for sets-file questions | B Y2 | fixed (Section 5) |
| Commands in full | C Y7 | fixed |
| Child CPU from the final usage | A Y7 | fixed: children CPU from os.times around the wait |
| Control flag for the failure hook; monitor wait; datetime | B Y8; C Y9 | fixed |
| controls.json of the frozen files; measured control time | A Y5; C Y9 | fixed: controls rerun on the round-4 files (all 22 checks pass); the ledger gets that file; measured time stated |
| Hash coverage by a list | A Y6 | kept as a list (declined: the list names every imported campaign module, and the controls exercise them) |

## Round 5 (20 to 21 November 2026; approval round)

Material: the revised `PREREG_phase13.md`, `r14x.py` (SHA-256 0439f9ec...), `run_q.sh` (f4e7386e...), `summarize13.py`
(b147a862...), the `controls.json` written by the node on exactly those files (all 22 checks true, code SHA-256
feadfa51...), and `sat_rebuild.py` and `t2core.py` for context. Each reviewer also had its own round-4 findings and the
round-4 dispositions. Findings: `campaign/phase13_patterns/results/review_round5_findings.json`.

| reviewer | verdict | score | blockers | should | nits |
|---|---|---|---|---|---|
| A | APPROVE | 9 | 0 | 0 | 6 |
| B | APPROVE | 8 | 0 | 0 | 10 |
| C | APPROVE | 8 | 0 | 0 | 5 |

All three approve; every round-4 should-level finding is resolved. The remaining findings are nits. The code is frozen
at the hashes above (a code change would need a new control run and a new review round), so the nits are handled in
the text of the pre-registration where they concern its wording, and otherwise recorded as known limits.

| topic | findings | disposition |
|---|---|---|
| R17 time-out fall-through has no positive control; ps meta overwrites r17 meta | A Y1; B Y1; C Y14 | text: Section 3 lists the path as uncontrolled; the row keeps the pattern solver's times (code frozen) |
| Second-solver tally counts final rows; sampling not exercised by a control; ALL_REFUTED not covered | A Y2; B Y4, Y6; C Y13 | text: Section 3 states that the sample covers UNSAT sets only, that ALL_REFUTED exhaustion rests on one solver, that the choice of the sampled set has no control, and the expected cost; any SAT on a second solver is reported from the rows of all passes |
| Monitor does not notice a CPU file that was never written; rule after a STOP from a monitor failure | A Y3; B Y7; C Y12 | text: Section 4 registers the rule (record, remove, resume with the same cap) and states the limit; each ledger entry gives the number of CPU files against W |
| Stated control time | A Y4; C Y11 | text: 3.5 minutes of the pinned control run (22:08:19Z to 22:11:49Z) |
| Undecided pattern after a ps exception has no reason | A Y5 | known limit (code frozen); the row keeps the error text |
| gone() and PermissionError; c16_error counted after two passes | A Y6; B Y3 | text: Section 3 says the two ERROR rows are counted after the run and its resume pass; gone() kept: a PermissionError makes c13 fail rather than pass, so it cannot hide a surviving grandchild |
| Pre-scored dry run of run_q.sh gate and monitor | B Y2 | the gate and the monitor are covered by c16_monitor_failsafe and c16_stop; no separate dry run |
| SOLVED among the open sets | B Y5 | text: Section 5 says SOLVED sets are listed as open as well as under hits |
| Docstring and text mismatches | B Y8 | the PREREG texts named were corrected; docstrings stay (code frozen) |
| Versions in the run header; r17 times under their own names | B Y9 | known limit; run_q.sh checks the versions against controls.json before every run |
| HIT check procedure | B Y10; C Y10 | text: Section 3 gives the file name, the key `scheme`, `verify.check` and `classify_hits.py`, as in c1 |
| W per row of the table | C Y11 | text: the table header gives W per question |

Outcome: approved; the files are pinned in the ledger before the first scored run.


## Code review loop for Q5 (20 to 21 November 2026; code reviewer, three rounds)

Change: `jobs/b2_ladder_cmd.sh` takes the temperature range as optional arguments 6 and 7 of mode 3 (both or neither;
default 0.3 2.0, so a long-run call is unchanged on the walk command line); `jobs/q5_job.sh` is a new wrapper derived
from `jobs/b2_long_job.sh` (which stays as pinned in entry 570) for units 100 to 108 (seeds 5400 to 5408) at plus
probability 0.0005, cap 165 and T 0.5 to 3.0; `analysis/harvest_long.py` reads a profile per run-id prefix (B2L, P13Q5)
and unit numbers of any length. Findings: `campaign/phase13_patterns/results/code_review_Q5_findings.json`.

| round | verdict | score | should | nits | main points |
|---|---|---|---|---|---|
| 1 | APPROVE | 8 | 2 | 5 | log-line consumers; deadline; hashes in run_info; tests for rungs 1 and 2; T in the fragment |
| 2 | APPROVE | 8 | 4 | 4 | T and plus probability from what ran, not from constants; per-unit full length; real hashes in the test; pin all files |
| 3 | APPROVE | 8 | 3 | 2 | harvest test output; event totals of full-length units; later long-run jobs and the ladder hash |

Found by the authors while answering round 1: `harvest_long.py` read unit numbers with exactly two digits and accepted
only run ids `B2L_u..-.._...`, so the Q5 units would have been skipped without an error. Fixed in round 2.

Dispositions of round 3: S1, the harvest test (`analysis/test_harvest_q5.py`) prints its own hash and that of
`harvest_long.py`, re-harvests long-run job 4 (harvest.json equal up to the new keys; fragment equal up to the files path
and the note added by hand) and runs seven synthetic Q5 archives and three refused run ids, all passing
(`results/q5_harvest_test_output.txt`); S2, `harvest.json` and the Q5 fragment carry the event totals of full-length units
and the list of short units; S3, all 36 long-run units are assigned to jobs 1 to 5 (job 5 runs units 30 to 35 from its own
copy of the pinned ladder); a further long-run job, if one were needed, would upload the ladder of entry 570 from the
repository history; S4, the wrapper header lists every difference; S5, the dry-run copies are edited by `sed` (KEEP, the
environment script), so their hashes in the dry run's run_info.txt differ from the pinned ones, while in the real run
they must be equal.

Outcome: approved; the files are pinned in the ledger (PREREG13.pin_Q5) before Q5 starts.
