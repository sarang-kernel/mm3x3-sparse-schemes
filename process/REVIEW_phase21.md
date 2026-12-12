# Review record, Phase 21 (checked proofs for the closures of strata 39 to 42)

## Brainstorm (2 December 2026)

Input: campaign/phase21_cert/concept21.md, with the pilot rows, r14c.py, core_nogoods.py, cert20.py and the Phase 17 and 20
records. Four Goldfish reviewers in brainstorm mode, each with a fresh context: Zoom out, Inventive catalyst, Design critic,
Implementation readiness. Output: campaign/phase21_cert/concepts_brief_phase21.md.

| reviewer | main findings | choices taken |
|---|---|---|
| Zoom out | reuse the shard runner and change one step; reuse Phase 20's controls; certifying UNSAT sets buys no tier; hard sets first; a stage gate with a number for "cheap"; certify Phase 17's closures (about 100 CPU-h) | one substitution; hard sets first; audit instead of certifying all; earlier closures in Section 7 |
| Inventive catalyst | certify-first probe on cnf_x; job pool with Phase 20 detection; stream proofs; staged cap; keep DIMACS files | probe deferred (the audit measures its ratio); detection of Phase 20's end; DIMACS kept; staged gates |
| Design critic | disk admission; the 96 bound beside Phase 20; completion probability; registered-line copy; limits; cap reserve; tree CPU; wording; memory | all taken in some form; wording "checked", trusted base listed |
| Implementation readiness | pending row plus a separate pool (F0); Phase 20's count; grandchildren; disk; row schema; scope of Phase 20's undecided sets; both-way faults; rejected-proof policy; controls comparing routes | F0 taken; xcore_ names for the count; per-attempt records; E21_P20 by reason |

## Council round 1 (draft 1, 2 December 2026)

| reviewer | verdict | score | blockers |
|---|---|---|---|
| Reviewer A | CHANGES | 8 | the unclean rule flags TIME and CAP rows with cores |
| Reviewer B | CHANGES | 7 | zero-core ALL_REFUTED rows and the tiers; pool memory |
| Reviewer C | CHANGES | 7.5 | cap and gate cannot deliver a stratum; two rules misfire on ordinary rows |

A correction to planning21 was sent during the round (the undecided term is 2,488 CPU-h, not 1,980; the bulk at 3 h per
undecided set 4,121, not about 4,500); all three reviewers recomputed it. The lead found during the round that V1's sets are
credited controls, not known-hard sets (Reviewer B found the same). Draft 2's Section 12 maps every finding to its change.

## Council round 2 (draft 2)

| reviewer | verdict | score | items |
|---|---|---|---|
| Reviewer A | APPROVE with conditions | 9 | a registered default for an unreachable stratum; rows r14x writes itself |
| Reviewer B | APPROVE with conditions | 9 | a rejected proof then checked; admitted work not subtracted |
| Reviewer C | APPROVE | 8 | the stratum gate evaluated once; a static shard cap beside the pool; completion estimates; unclean clarifications; decision semantics |

## Council round 3 (draft 3)

| reviewer | verdict | score | items |
|---|---|---|---|
| Reviewer A | APPROVE | 9.5 | nit: rows r14x writes itself (INTERRUPTED) |
| Reviewer B | APPROVE, conditional on one clause | 9.5 | a stratum's re-gate counts its own blocks twice |
| Reviewer C | CHANGES | 8.5 | the same clause (blocker) |

Draft 4 adds the clause and the nits (Section 12, third table).

## Council round 4 (draft 4)

Reviewer A APPROVE 9.5 (nit: measured u with (x + 1) / (n + 2)); Reviewer B APPROVE 9.5 (note: the later-block decision must not
count rows waiting for the tail pass); Reviewer C APPROVE 9. Both folded into draft 5 without a further round.


## Testing stage (2 December 2026, before the code review)

The lead wrote the tests of Section 8 and ran them on the node; the code and the registration changed as follows before the
code review.

1. Rehearsal sets (Section 9). All 10 credited Q3 ALL_REFUTED sets of s = 42 are controls of Phases 16, 17 or 20 (V1, E16_G0,
   manifest20's roles, Phase 20's rehearsal), so make_sets21.py's choice "one of s = 41 and one of s = 42 outside every role
   and block" had no candidate at s = 42. The rehearsal takes one set of s = 40 and one of s = 41 (seed 233).
2. The pool at a cap (Section 4). The draft pool kept jobs that a cap kept back in its queue, and the driver's waits (the
   pending count, the last wait on the pool's state) would not have ended. Now a capped job is passed over, the jobs a cap
   keeps back while none runs are recorded with outcome cap at END, and the waits end when the pool runs no job and a cap
   keeps back every queued job. A tail retry found after the last scan is run before the pool ends at END.
3. Section 7's limits. The draft pool had no audit cap (200 CPU-h), no closure cap (400 CPU-h) and no "cap less reserve and
   admitted" limit. The driver now writes cert/sec7.json (summarize21 project SEC7) at SECTION7_GO and hourly; the pool
   applies the three limits.
4. A finished proof larger than the proof limit counts as cut by it (the draft checked the size only while the solve ran).
5. xcore_decode ran under RLIMIT_AS 16 GB, and r14x's R17 child could not set its own 32 GB limit (found by t21_cert D1):
   the decode step has no address-space limit now.
6. Phase 20's closures in Section 7 use summarize20.classes_of's rule exactly (no second-solver class without cegar_s).
7. The driver's pool check reads cert/pool.pid (a rehearsal pool has the same command line as the main pool).
8. The rehearsal's W bound (rh/w21) is read by the driver; the pilot re-solve's CPU counts in "used".
9. Test code: k16's set is also one of k1's, so t21_cert keys records by folder and set.

Results at this stage: t21_cert.py CERT21_OK (54 checks), t21_synth.py real T21_REAL_OK, synth T21_SYNTH_OK (60 checks);
t21_dry.sh in progress. The copy's controls (phase21_cores/controls.json, 21:20Z) are all_ok with CODE21.

t21_dry.sh then passed 92 of 93 checks; the failing check (P1) had the wrong boundary in the test (95 + 1 <= 96 is allowed),
and the test was corrected to 96 (no start) and 95 (start).


## Code review, round 1 (2 December 2026; council/code_r1.md)

The code reviewer read cert21.py, summarize21.py, p21_driver.sh, make_sets21.py, the tests and rh21.sh against draft 5 (a
static review; r14x.py and run_q14.sh were not available to it). Verdict CHANGES, 8/10, no blocker: no path was found by which
an unsound record could count as checked. 11 should-level and 15 nit findings (X1 to X26); every one is answered in
council/code_r1.md and in PREREG Section 12. The changes in short:

1. Reports and vetoes: Section 7's report (audit counts, r, discrepancies; closures by source; the pilot closures' clause
   digests against the pilot's), and a veto of every statement on a Section 7 sat outcome, a pilot digest difference, a
   C2_Q3 mismatch (SOLVED included) or Phase 20's unclean or HIT vetoes (X1, X2, X5).
2. Counting: missing sets, ERROR rows and unended jobs count as undecided in h_s and in the undecided count (X3, X4).
3. The join: a checked record must agree with the row and the pin in every field (build, read-back, written and captured
   digests, the check, CODE21, the tool digests) (X22); halt records do not end a job and do not hide a rejected-then-checked
   comparison (X9; the second part was found while answering X9).
4. The pool: the stall rule (X8), requeue after a halt (X9), the cut-proof self-test case (X11), the work folder in the
   start-up kill (X12), the hourly pin check (X13), the fallback of the cap kill to the last known count file (X16), the
   digest cache's safe write (X17), the pool lock (X18).
5. The driver: a failed pool restart halts with a STOP in the running block (X6); a sat outcome alerts for Phase 20 (X7);
   no restart under cert/STOP (X15); the report after the pool's exit (X14); the stratum's own E21_H rows (X19); counters in
   the loops (X20).
6. Text: cap outcomes final (X26), mU's rows (X23), the combined statement by hand (X24). X10 and X21 were verified in
   r14x.py, r14c.py and run_q14.sh; no change.
7. Tests for each (X25).

The rehearsal's first run (rh21.sh, 21:57 to 22:31 UTC) passed every check but the pilot re-solve: its proof was written into
the pool's proof folder, and the pool's start-up kill of processes naming that folder ended the solve after 1.8 CPU-s. The
pool's rule worked as coded; the rehearsal script was wrong. rh21b.sh runs the pool again on the same rows with the reviewed
code (rh/cert_b) and the re-solve with its proof in a folder no pool names; the pin requires its summary (rh/rehearsal21b.json)
to pass. PREREG Section 2 now states the start-up kill as coded (every process of ours that names the proof or work folder).


## Code review, round 2 (2 December 2026; council/code_r2.md)

Every round-1 finding was verified resolved. Verdict CHANGES, no blocker; nine new findings (Y1 to Y9, three should-level),
none on the proof soundness path. The changes: unit tests of the requeue after a halt (Y1); every test rerun on the final
files (Y2); the audit clause counts the jobs selected, run and not run (Y3, Y5); a Section 7 job waiting for sec7.json is not a
stall (Y4); the start-up kill logs what it kills (Y6); the rehearsal pools' CPU files and the pilot's build files pinned (Y7);
cert/POOL_DONE marks the pool's normal end, and the driver restarts a pool that exits after END without it (Y8); the
rehearsal's re-solve runs with limits and a parent-death signal (Y9). PREREG draft 7.


## Code review, round 3 (3 December 2026; council/code_r3.md)

Y1 to Y9 were verified resolved. Verdict CHANGES, no blocker; four new findings (Z1 to Z4, two should-level), none on the
proof soundness path: a dry check that read another test's tree (Z1); a driver that could wait without end when the Section
7 limit cannot be refreshed (Z2) or the pool exits at every start (Z3); the scope of the pinned pilot files (Z4, checked: the
folder is frozen). PREREG draft 8.


## Code review, round 4 (3 December 2026; council/code_r4.md)

Z1 to Z3 were verified resolved; Z4 was accepted on the node evidence reported (static review, the node not inspected).
Verdict CHANGES, no blocker: the driver's main loops ran the registered 10-minute and hourly
checks by call count, so with their 300 s sleep the hourly check (and the Section 7 limit's refresh) ran every 5 h (W1); the
checks are now timed. The restart limit is named in the log and the STOP (W2). PREREG draft 9.


## Code review, round 5 (3 December 2026; council/code_r5.md)

Round 5 reviewed draft 9 and the code with the W1 and W2 changes. Verdict APPROVE, no new finding; static review. Over the five rounds the code reviewer
raised 41 findings (X1 to X26, Y1 to Y9, Z1 to Z4, W1 and W2), none blocking and none on the path by which a proof record
counts as checked. The round-5 record restates the verdict and totals as the session that ran the round reported them; the
reviewer's full text for this round was not carried into the session that wrote the record. PREREG Section 12 carries a
round-5 line, and its round-4 line now says that Z4 was accepted on reported node evidence (the draft-9 text said Z1 to Z4
were verified). Nothing else in the PREREG changed: draft 9 (75052b6d) became 878a81b6.


## Pin and start (3 December 2026; ledger 635, PREREG21.pin)

Run on the node by campaign/phase21_cert/ops/p21_pin_start.sh, which checks the node's state before any write (draft 9 or
the noted file, nothing pinned or started, no Phase 21 driver or pool), adds the Section 12 note, runs pin21.sh and starts
p21_driver.sh detached at nice 19; outputs in ops/.

1. First attempt (11:48 UTC): the Section 12 note was added; pin21.sh then stopped in check_cores21.sh because a
   non-interactive ssh shell has no `python` on its PATH (code_sha could not be computed). No pinned21.sha256 was written.
   Output: ops/p21_pin_start.run1_pin_failed.out.
2. Second attempt (11:50 UTC, the node environment loaded first): check_cores21 OK for both copies (code SHA-256 07bd5d96),
   PIN21_OK with 101 files, pinned21.sha256 1993086a, env21.txt b5aaf0bc. The four test outputs end in their OK lines,
   rehearsal21b.json ok (rehearsal21.json not ok, as recorded in Section 9), tool self-test ok, W 80.
3. p21_driver.sh started at 11:50:45 UTC: set files written and the regression against Phase 20's records equal
   (started21); pool started; E21_TC (4 sets, budget 138) started with W 4 beside Phase 20's E20_CAL.
