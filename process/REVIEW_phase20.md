# Review record, Phase 20 (k = 6 rebuild of R, strata 37 to 42)

## Brainstorm (1 December 2026)

Input: campaign/phase20_strata/concept20.md. Four Goldfish reviewers in brainstorm mode, each with a fresh context and the
Phase 16, 17 and 19 records: Zoom out, Inventive catalyst, Design critic, Implementation readiness. Output:
campaign/phase20_strata/concepts_brief_phase20.md.

| reviewer | main findings | choices taken |
|---|---|---|
| Zoom out | high strata unlikely to complete (V1: 4 of 11 closed at 12 h); one pass at raised limits instead of three; the registered certificate route not mentioned; S39 to S42 return least per CPU-h; the driver's process count misses other phases | ascending; smaller cap; no V1 rerun; S37 and S38 now |
| Inventive catalyst | separate deciding from checking: a proof (DRAT or LRAT) of the core-closed formula checked independently, in place of the glucose4 re-solve; merge the passes; a probe block of S42 and samples of S38 to S41 with a decidability gate; Q3 means give about 6,700 CPU-h for one pass (provisional) | mixed order; one cap with gates; class check from in-phase data |
| Design critic | Outcome B not reachable at s >= 39 with this instrument; cost of the time-out tail missing (total perhaps 12,000 to 28,000 CPU-h, provisional); validation absent at s = 38 to 42; memory unmeasured at high s; route (c) departure | calibration slice first; S37, S38; S39 to S42 behind a certificate pilot |
| Implementation readiness | categories of sets (no row, time-out rows only, other); write isolation (own copy, E20 folders); a reader with a regression against the Phase 17 report; failure rules for issued statements; seed collision at 208, 209; wording in Phase 16's form | S42 first as a measurement, then ascending; V20 class check |

Disposition: the brief adopts the calibration slice, one pass with a fresh copy of the raised-limit instrument for S37
and S38, gated S39 to S41, an unscored certificate pilot, the V20 class check, a memory rehearsal, summarize20 with a
regression, fresh seeds and registered failure rules. Rejected: three passes, pure descending order, one large cap
without a decidability gate, and a rerun of V1's three sets at higher limits.

## Council review of PREREG_phase20.md (1 December 2026)

Reviewers A, B and C, each with a fresh context; the finding-by-finding dispositions are in PREREG_phase20.md Section 12.

| round | draft | verdicts (score of 10) | outcome |
|---|---|---|---|
| 1 | 1 | A CHANGES 7, B CHANGES 6.5, C CHANGES 6.5 | draft 2 |
| 2 | 2 | A, B, C APPROVE with conditions 8.5, 8.5, 8 | draft 3 |
| 3 | 3 | A CHANGES 8.5 (one line: u must not pool the H sets), B APPROVE 9, C APPROVE 8.5 | draft 4 |
| 4 | 4 | A APPROVE 9.5, B APPROVE 9.5, C APPROVE 9; two figure nits | draft 5 (values are the projection's output; S38 fallback) |
| 5 | 5 and 6 | A APPROVE 9.5, B CHANGES (one Section 7 sentence, then APPROVE 9.5), C APPROVE 9 | draft 7 |

Draft 6 came from a failing run of the real-row test before the pin. The test had expected all of E17_T's closures in the
second-solver class and V1's class counts of Phase 17 reproduced. By the registered time rule 3 of E17_T's 86 closures took
less than 3,600 s after the cegar step and 2 of V1's 4 decided rows had cegar_s above 6,000 s. The rule was unchanged; the
counts were written into Sections 5 and 8. The lead's first round-5 message said the real-row checks passed before the
corrected test had been rerun; a correction was sent to all three reviewers, and the rerun passed. The counts were then
recounted from the raw shard fields without the project's code: E17_T 83 second-solver (1 also cegar, cegar_s 6,961 s), 3 in
neither (2,353, 3,461 and 3,595 s after the cegar step); V1 4 second-solver, 2 also cegar (6,647 and 9,878 s); all 120 Phase
17 closures 115 second-solver only, 1 both, 4 neither.

## Code review (code reviewer)

Round 1 (1 December 2026, static review; the reviewer's sandbox could not run code): CHANGES, 1 blocker, 8 should, 6 nits.

| finding | disposition |
|---|---|
| W1 (blocker): a hit beside a disagreement let the driver go on; statements ignored disagreements elsewhere, second-solver notes, a failed TC and unclean folders | g20 exits 7 (alert and halt) on a hit with a disagreement, 3 on a disagreement or an invalid SOLVED row; a veto in summarize20 withholds every statement with Phase 20 rows on any G20 or H disagreement, second-solver note, TC not passed, unclean E20_ folder or invalid SOLVED row; synthetic and dry tests |
| W2: undecided counts | every set without a deciding row counts (no row, unfinished, finished not deciding); parts logged; PREREG Section 4 states it (draft 8) |
| W3: SOLVED rows of support <= 137 failing the re-check were not reported | listed as invalid in g20 and the report; the report exits 3 and the driver halts |
| W4: checks only at the start | checks and the started20 check before every block; dry test D29 |
| W5: E17 shard digests not compared | make_sets20 asserts the digest of the 108 E17 shard files' list |
| W6: the pilot's cap path could crash | kill all, then reap with a blocking wait4; kill by process tree; tested on the node (t20_cert.py) |
| W7: the pilot's criterion | 'rejected' only on the checker's 'c NOT VERIFIED'; checker crashes inconclusive; inconclusive V1 endings not counted as unable to pass; V1 SAT alerted; a construction mismatch stops the pilot (PREREG Section 10, draft 8); tests of evaluate() |
| W8: test outputs pinned unchecked | the tests print DIGEST lines; pin20.sh checks the OK lines, no FAIL line and every digest |
| W9: procs() untested | dry test D33 with a fake ps; D34 checks the monitor's STOP text and its reading |
| W10: nits | NOT_RUN_CAP written below 0.5 h; H sets of a CAL at the cap read 'not run (cap)'; the watcher writes STOP on a second-solver note; procs_detail lists roots |
| W11: nits | Phase 17 conflicts kept undecided; statements withheld on input errors; the S38 fallback's share stated; the statement cites PREREG_phase17.md Section 2 for the limits |
| W12: nits | cutime and cstime counted; CPU of steps lost at a restart kept from cpu.json; controls drawn among closures with cores; tool digests compared with the pinned self-test; the pilot checks the process bound before each set; DRAT fallback dropped from Section 10 |
| W13: cpu files across passes | r14x.run reads the shard's cpu file as its base (r14x.py lines 536 to 546): the files accumulate |
| W14: nits | make_sets20 uses summarize14's final_rows and asserts one cegar-class V1 set; the driver compares the set files with the rehearsal's; rh20 alerts on a hit |
| W15: nits | the 120-closure class counts are a regression check of the real test; q18.py's exclusion from the count stated |

Round 2 (static review): W1 to W15 resolved; CHANGES with 4 should and 4 nits.

| finding | disposition |
|---|---|
| W16: the veto treated a valid hit's HIT file as an unclean folder | Section 5's definition (clean or clean except for HIT files) for the veto and for completeness; a HIT file without its SOLVED row vetoes; a valid hit on an H38 set leaves S37's statement and makes S38 incomplete |
| W17: a construction error did not force the pilot's outcome | inconclusive (a fail still takes precedence); running steps killed and reaped at the stop; no step starts after a halt |
| W18: the dry case of the watcher could not see the note | the stub writes the note before its pass (D30) |
| W19: a restart ran another pass after a recorded disagreement | q() checks for the note before a pass; D12 requires one pass |
| W20: CPU lost in a crash dropped out at the end; a finished check was closed as capped | maximum of the results and cpu.json kept; a check that ended keeps its result, only its digest is skipped |
| W21: nits | a Phase 17 conflict case; the driver's header comment; DIGEST lines for summarize13 and summarize14 |
| W22: the phase copy's controls came from the shared run | rerun alone; pin20.sh refuses two copies with the same control folder |
| W23: the pilot's build and cegar steps were not counted | added to the registered programs in the driver and the pilot |

Round 3 (static review): APPROVE. W16 to W23 resolved; two nits fixed before the pin: W24 (the real test prints the
digests of the modules it imported, not of fixed paths) and W25 (pin20.sh resolves the control folders under r14x's own
folder and refuses the shared folder ctl_20261201T170019Z). Condition of the pin: the phase copy's controls rerun alone
(W22), done (control folder ctl_20261201T191814Z, all_ok at 20:15:23Z). The reviewer could not execute code in any round;
every test result in this record comes from runs on the node.

## Pin (2 December 2026)

Rehearsal (50.78 CPU-h, rows not credited): the TC set of s = 42 at budget 138 SOLVED on R's pattern (33,757 CPU-s); the two
costliest S42 sets, the 400-pattern set and the longest E17_T closure ALL_REFUTED; the V1 cegar-class set UNDECIDED again
(second-solver time-out); peak resident memory of a worker tree 0.58 GiB, W = 64. Tests: t20_synth synth 72 PASS, real 10
PASS, t20_dry 66 PASS, t20_cert 17 PASS. pin20.sh: PIN20_OK, 59 files, pinned20.sha256 6790eec5...; ledger entry 633
(PREREG20.pin). The driver and the certificate pilot started at 09:52Z.

Found while testing: the two copies' controls were started in the same second, and r14x's control folder is named by the
second, so the rehearsal copy's controls shared a folder with the other run and failed c1 and c16_stop (the phase copy's
passed). Both records of the concurrent runs are kept under campaign/phase20_strata/tests/; the controls of both copies were
rerun one copy at a time.
