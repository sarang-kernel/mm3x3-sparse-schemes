# Phase 21 result: checked proofs for the closures of strata 39 to 42, and Phase 20's undecided sets (3 December to 12 December 2026)

Registration: `PREREG_phase21.md` (pinned, ledger entry 635; Amendment 2 in its Section 14, entry 641; a first amendment
of the process limits was withdrawn before it was installed, records in `amend1_withdrawn/`). Results: ledger entries
636 (P21.controls), 637 (P21.restart), 642 (P21.p20sets), 643 (P21.strata) and 644 (P21.strata.correction1). Report:
`results/strata21_20261212T070629Z.json` (SHA-256 9e55571f02d7bc87...), log `driver21.log`, pool records
`cert/xcert.jsonl`. Driver from 11:50:45 UTC on 3 December to 07:06:42 UTC on 12 December 2026; stopped between E21_CTL
and E21_H at 17:08 UTC on 3 December and started again at 05:17:58 UTC on 6 December (entry 637), ended by the stop
helper of Amendment 2 at 11:53:21 UTC on 8 December, as planned (entry 641), and started again at 17:05:14 UTC on 8
December with Amendment 2 installed. CPU 4,970.15 CPU-h (3,201.02 in the shards, 1,762.54 in the pool, 2.51 for the
rehearsal and 4.07 for the measurements) of the cap of 8,000.

## Outcome

No hit: no block produced a SOLVED row of support at most 137. No veto, no error, every folder clean, no block stopped
at the cap. E21_TC: 4 of 4 SOLVED at support 138 on R's pattern, none off the pattern. E21_CTL: 46 of 46 decided and
agreeing with their known answers, 38 pending rows certified with proofs verified by lrat-check and 8 UNSAT (41.02 CPU-h
in the shards, 40.19 in the pool). E21_H gave decisions on 22 of 22, 28 of 28, 30 of 30 and 5 of 5 known-hard sets at
$s$ = 39, 40, 41 and 42, 11 of them UNSAT and 74 ALL_REFUTED with checked proofs, so that $h_s$ = 0 at every stratum,
with no disagreement with C2_Q3. By the rule of reachability, every stratum kept a reachable statement, and no decision
was needed. E21_P20: 19 of 19 ALL_REFUTED, each with an LRAT proof verified by lrat-check (tier checked 19, one-solver
0), pool jobs of 3,809.8 to 11,924.0 CPU-s each, 40.16 CPU-h in all, shard rows 28.455 CPU-h from 17:05:35 to 19:01:49
UTC on 8 December.

| stratum | sets run | UNSAT | ALL_REFUTED (checked) | undecided | not run | complete |
|---|---|---|---|---|---|---|
| 42 | 80 | 41 | 39 | 0 | 0 | yes |
| 41 | 570 | 310 | 260 | 0 | 0 | yes |
| 40 | 1,522 | 1,180 | 342 | 0 | 0 | yes |
| 39 | 2,904 | 2,331 | 573 | 0 | 0 | yes |

The table shows that all four strata 39 to 42 are complete. Counts by tier: at $s$ = 42, 71 in tier (i), 0 in tier (ii)
and 39 in tier (iii); at $s$ = 41, 496 in tier (i), 0 in tier (ii) and 260 in tier (iii); at $s$ = 40, 1,752 in tier
(i), 0 in tier (ii) and 342 in tier (iii); at $s$ = 39, 3,531 in tier (i), 0 in tier (ii) and 573 in tier (iii). Tier
(i), the one-solver tier, holds the UNSAT rows and the credited ALL_REFUTED rows of Q3, 10, 75, 110 and 197 at $s$ = 42,
41, 40 and 39; for these 392 representatives the exhaustion of patterns rests on one solver, and no proof exists, so
that 1,214 of the 1,606 ALL_REFUTED representatives of strata 39 to 42 have checked proofs.

## Run

E21_TC ran from 11:50:52 to 12:51:13 UTC on 3 December and E21_CTL from 12:51:17 to 15:42:21 UTC on 3 December, each in
one pass with return code 0. After the restart of 6 December the driver started a new pool at 05:17:59 UTC, recorded TC
and CTL as passed at 05:18:02 and 05:18:06 UTC, and started E21_H's first pass at 05:18:08 UTC with W = 24 and a pool
limit of 8 (gate: projection 1,020 CPU-h, 89.82 used, reserve 232). E21_H ended at 16:19:36 UTC on 6 December. Later
blocks, each one pass with return code 0 after a fitting gate (projections for the stratum's remaining sets; reserves
235.2 to 462.4 CPU-h; h_s = 0 logged for every stratum): E21_S42 16:35:00 to 21:01:27 UTC on 6 December (W 20, pool 12;
projection 129.3 CPU-h, 338.77 used); E21_S41 23:17:00 UTC on 6 December to 17:50:44 UTC on 7 December (W 24, pool 8;
823.4, 477.59); E21_S40a 17:56:23 UTC on 7 December to 11:52:29 UTC on 8 December (W 20, pool 12; 1,362.4, 986.52).
Driver waiting for the pool at 11:53:20 UTC on 8 December, after E21_S40a's clean check and report; the stop helper of
Amendment 2 ended the driver at 11:53:21 UTC, as planned (entry 641). Phase 20 ended at 12:16:37 UTC. The installation
waited for the operator's connection to the node, lapsed at about 04:30 UTC and restored at about 16:10 UTC; cert/STOP
written at 16:11:22 UTC, Amendment 2 installed at 16:11:38 UTC, restart at 17:05:14 UTC. The driver log records only the
last line at 11:53:20 and the restart. New pool 17:05:16 UTC, TC and CTL passed 17:05:19 UTC. E21_P20 17:05:35 to
19:01:49 UTC on 8 December (W 19, pool 40; 69.2, 1,469.67, admitted 909.6, reserve 461.4); then W 56, pool 40: E21_S40b
19:02:09 UTC on 8 December to 06:48:38 UTC on 9 December (758, 1,506.04); E21_S40c 08:44:23 to 19:14:49 UTC on 9
December (446.9, 2,053.07); E21_S39a 19:15:27 UTC on 9 December to 02:45:12 UTC on 10 December (1,855 for 2,882 sets,
2,525.85); E21_S39b 03:35:48 to 10:33:12 and E21_S39c 11:13:44 to 18:00:16 UTC on 10 December; E21_S39d 20:00:50 UTC on
10 December to 02:58:42 UTC on 11 December; E21_S39e 03:34:17 to 11:32:43 and E21_S39f 11:38:21 to 19:45:07 UTC on 11
December (336.8 for 480 sets, 4,202.05). Waits for the pool between blocks of a stratum of up to about two hours. CTL
final evaluation passed at 19:45:39 UTC on 11 December (`results/ctl21_20261211T194539Z.json`); Section 7 (audit and
earlier closures) started at 19:45:40 UTC with a limit of 7,552.2 CPU-h; final report and driver end at 07:06:42 UTC on
12 December 2026. No STOP, halt, alert, stall or tail pass.

## Controls

TC passed and CTL passed (entry 636; `results/ctl21_20261206T051802Z.json`, and the final evaluation
`results/ctl21_20261211T194539Z.json` with the same result): the counts of cores and residual patterns were equal on the
23 sets whose Phase 20 row is a glucose4 closure, the clause digests equalled the pilot's on V1's 7 sets, and the folder
was clean. Pool: 1,903 jobs (1,271 pending rows, 69 audit rows, 563 earlier closures), every one checked at its first
attempt in the main pass, none in the tail pass; largest checked proof 26,561,175,164 bytes; 1,762.54 CPU-h (pending
1,351.99, audit 31.8, closures 378.75; `xcert_summary.json`). Audit (one sample of about 2 percent of Phase 21's own
UNSAT rows): 69 rows in all (46, 19, 1 and 3 from the blocks of s = 39, 40, 41 and 42), 69 re-solved on the pattern
formula alone with checked proofs, 0 discrepancies, 0 without a decision, 0 not run; r median 0.923, max 1.55. The
phrase "a 2 % sample of 69 rows" in each stratum statement refers to this one sample; zero discrepancies in 69 rows
bound the rate of false UNSAT answers among Phase 21's own UNSAT rows at about 4.3 percent at 95 percent confidence. The
UNSAT rows of Q3 and Phases 16 to 20 were not audited. Earlier closures: all 120 of Phase 17 and all 443 of Phase 20
selected for these checks were checked, among them the 8 cegar-class closures of strata 37 and 38, each for the formula
rebuilt from its row with its core clauses and without a cegar rerun; all 10 pilot digests equal.

## Statements

Statements of strata 39 to 42 (report, as issued): The stratum 42 gives the statement "no scheme of rank at most 23
(freed products may vanish) and support at most 137 over every field keeps exactly the supports of the 17 products of R
outside any freed sextuple whose supports in R sum to 42 (30 of the representatives rest on Phase 13 Q3's rows and
instrument, 0 on Phase 16's rows, 0 on Phase 17's rows and 80 on Phase 21's rows (limits of PREREG_phase17.md Section 2,
code SHA-256 07bd5d96226e06c1...); by tier: 71 one-solver exhaustion, 0 two-solver closures, 39 checked closures; every
Phase 21 ALL_REFUTED row has a checked proof (CaDiCaL 3.1.0, lrat-check of drat-trim commit 2e3b2dc0...) that no
admissible pattern exists outside those excluded by its core clauses and its refuted residual patterns; the encoding,
the R17 certificates, the cores, the residual decisions and the orbit reduction are trusted code covered by controls;
UNSAT rows are uncertified answers of one solver; audit of a 2 % sample of 69 rows: 69 re-solved on the pattern formula
alone (69 with a checked proof, 0 discrepancies, 0 without a decision), 0 not run (cap))". The stratum 41 gives the
statement "no scheme of rank at most 23 (freed products may vanish) and support at most 137 over every field keeps
exactly the supports of the 17 products of R outside any freed sextuple whose supports in R sum to 41 (186 of the
representatives rest on Phase 13 Q3's rows and instrument, 0 on Phase 16's rows, 0 on Phase 17's rows and 570 on Phase
21's rows (limits of PREREG_phase17.md Section 2, code SHA-256 07bd5d96226e06c1...); by tier: 496 one-solver exhaustion,
0 two-solver closures, 260 checked closures; every Phase 21 ALL_REFUTED row has a checked proof (CaDiCaL 3.1.0,
lrat-check of drat-trim commit 2e3b2dc0...) that no admissible pattern exists outside those excluded by its core clauses
and its refuted residual patterns; the encoding, the R17 certificates, the cores, the residual decisions and the orbit
reduction are trusted code covered by controls; UNSAT rows are uncertified answers of one solver; audit of a 2 % sample
of 69 rows: 69 re-solved on the pattern formula alone (69 with a checked proof, 0 discrepancies, 0 without a decision),
0 not run (cap))". The stratum 40 gives the statement "no scheme of rank at most 23 (freed products may vanish) and
support at most 137 over every field keeps exactly the supports of the 17 products of R outside any freed sextuple whose
supports in R sum to 40 (572 of the representatives rest on Phase 13 Q3's rows and instrument, 0 on Phase 16's rows, 0
on Phase 17's rows and 1522 on Phase 21's rows (limits of PREREG_phase17.md Section 2, code SHA-256
07bd5d96226e06c1...); by tier: 1752 one-solver exhaustion, 0 two-solver closures, 342 checked closures; every Phase 21
ALL_REFUTED row has a checked proof (CaDiCaL 3.1.0, lrat-check of drat-trim commit 2e3b2dc0...) that no admissible
pattern exists outside those excluded by its core clauses and its refuted residual patterns; the encoding, the R17
certificates, the cores, the residual decisions and the orbit reduction are trusted code covered by controls; UNSAT rows
are uncertified answers of one solver; audit of a 2 % sample of 69 rows: 69 re-solved on the pattern formula alone (69
with a checked proof, 0 discrepancies, 0 without a decision), 0 not run (cap))". The stratum 39 gives the statement "no
scheme of rank at most 23 (freed products may vanish) and support at most 137 over every field keeps exactly the
supports of the 17 products of R outside any freed sextuple whose supports in R sum to 39 (1200 of the representatives
rest on Phase 13 Q3's rows and instrument, 0 on Phase 16's rows, 0 on Phase 17's rows and 2904 on Phase 21's rows
(limits of PREREG_phase17.md Section 2, code SHA-256 07bd5d96226e06c1...); by tier: 3531 one-solver exhaustion, 0
two-solver closures, 573 checked closures; every Phase 21 ALL_REFUTED row has a checked proof (CaDiCaL 3.1.0, lrat-check
of drat-trim commit 2e3b2dc0...) that no admissible pattern exists outside those excluded by its core clauses and its
refuted residual patterns; the encoding, the R17 certificates, the cores, the residual decisions and the orbit reduction
are trusted code covered by controls; UNSAT rows are uncertified answers of one solver; audit of a 2 % sample of 69
rows: 69 re-solved on the pattern formula alone (69 with a checked proof, 0 discrepancies, 0 without a decision), 0 not
run (cap))".

Stratum 38 (PREREG_phase21.md Section 7): with E21_P20 every one of its 6,475 representatives is decided, 1,852 on Q3's
rows, 4,604 on Phase 20's and 19 on Phase 21's, the 19 all ALL_REFUTED with checked proofs. Its statement follows Phase
20's conditions with Phase 21's rows added (entry 643, corrected by entry 644): "no scheme of rank at most 23 (freed
products may vanish) and support at most 137 over every field keeps exactly the supports of the 17 products of R outside
any freed sextuple whose supports in R sum to 38 (uncertified UNSAT answers of one solver with the second-solver checks
of PREREG_phase16.md Section 3; 1852 of the representatives rest on Phase 13 Q3's rows and instrument, 0 on Phase 16's
rows, 0 on Phase 17's rows, 4604 on Phase 20's rows and 19 on Phase 21's rows, the rows of Phases 20 and 21 obtained
with the limits of PREREG_phase17.md Section 2 (XCORE_TIMEOUT 43200, CEGAR_TIME_LIMIT 42000, CERT_END 43000,
CEGAR_TIMEOUT 43200 s; code SHA-256 d173a4bfecc0c979... for Phase 20 and 07bd5d96226e06c1... for Phase 21); the 19 rows
of Phase 21 (block E21_P20, set file SHA-256 c506cd5a186abbf7...) are each ALL_REFUTED with a checked proof (CaDiCaL
3.1.0, lrat-check of drat-trim commit 2e3b2dc0...) that no admissible pattern exists outside those excluded by its core
clauses and its refuted residual patterns; the encoding, the R17 certificates, the cores, the residual decisions and the
orbit reduction are trusted code covered by controls; their second-solver check, which timed out in Phase 20, is
replaced by the proof; closed: 7 cegar-class sets of Phase 20 without an agreement check of their class in V20, each
re-checked in Phase 21 Section 7, where the formula rebuilt by Phase 21's code (07bd5d96...) from its Phase 20 row, with
its core clauses and without a cegar rerun, has a checked proof of unsatisfiability; the cores rest on the cegar step,
so the class remains unchecked; 6 of the 19 rows of Phase 21 are of the cegar class by the same time rule, and their
cores likewise rest on a cegar step that ran beyond the old limit; list digest of Phase 20's closures
70f5d968ab864242...)". The report's flag combined_k6 reads stratum 38 through Phase 20's entry alone, which stays
incomplete because E21_P20's rows are reported beside it (strata['38'].phase21_p20); the completeness below counts
stratum 38 with those rows, as Section 7 of the registration provides.

Complete after Phase 21: block T and the strata 27 to 42. Coverage: strata 27 to 42 hold 50,601 representatives, the
number of orbit representatives of freed sextuples, and the support sums of R's sextuples run from 27 to 42; block T
(11,806 representatives) is a separate statement (entry 643, config.coverage). Combined six-product result (entries 643
and 644), in Phase 20 Section 7's tiered form, extended by a third tier, and under the conditions named in each
stratum's statement: no scheme of rank at most 23 and support at most 137 over any field keeps exactly the supports of
the 17 products of R outside any freed sextuple. Tiers: the statements of strata 27 to 36 as issued, with Phase 17's
flags on its closures; of Phase 17's 120 closures, the 116 of the second-solver class by recorded times lie in a class
that V20 checked, 1 of them (s = 37) also belongs to the unchecked cegar class, and 4 belong to neither class. Phase
20's statements of 37 and 38, flagged for 14 rows of the unchecked cegar class: 1 Phase 17 closure in S37 (an E17_T
closure), 7 Phase 20 closures and 6 E21_P20 rows in S38. Phase 21's statements of 39 to 42, with checked proofs for
their Phase 21 ALL_REFUTED rows, while their UNSAT rows and Q3's credited ALL_REFUTED rows rest on one solver's
exhaustion. UNSAT rows are uncertified one-solver answers in every stratum; only Phase 21's own were audited (a sample
of 69 rows, all checked, no discrepancy). Phase 20's programme rule stays not met because of the 14 cegar-class rows, of
which 8 are closures: Phase 21's checks of earlier closures re-checked the 8 with proofs of the rebuilt formulas (core
clauses kept, no cegar rerun), and the 6 E21_P20 rows have checked proofs, but none of these proofs checks the cegar
step that produced the cores, so the class remains unchecked and the flags stand.

Disclosures (entry 644). Block T: the one Phase 17 closure of the cegar class by Phase 20's time rule is an E17_T
closure at s = 37; it is flagged in stratum 37's statement and also belongs to block T's statement, which Phase 17
issued before the time rule existed. Time rule on Phase 21's own rows, as a read-only tally (PREREG_phase21.md did not
register the rule for Phase 21's statements, so their wording stands as registered): of Phase 21's 5,076 deciding rows
in strata 39 to 42, 269 ALL_REFUTED rows have a cegar time above 6,000 s (110, 105, 44 and 10 at s = 39, 40, 41 and 42);
their cores come from a cegar run beyond the old limit and their final step is proved, so they rest on the cegar step as
the flagged closures do. 97 UNSAT rows also have a cegar time above 6,000 s (46, 47, 4 and 0); they use no cores (none
of Phase 21's 3,862 UNSAT rows has cores), so their answer is the one-solver UNSAT of the cegar step after more than
6,000 s, which the statements' words on uncertified UNSAT answers cover. 13 UNSAT rows have more than 3,600 s after the
cegar step and fall in the second-solver class, which V20 checked; no flag applies to them by analogy. The 6 E21_P20
rows of the cegar class are in stratum 38's corrected statement.

## Failures

None of the following was recorded after the restart of 6 December: failure, error, halt, alert, veto, rejected proof,
satisfiable formula. Four observations. First, E21_S41 started at 23:17:00 UTC on 6 December with 12 pool jobs running
against its pool limit of 8 (admitted under E21_S42's limit of 12; the limit stops new jobs, not running ones), so up to
36 of our processes could run outside Phase 20's trees against the bound of 32 until 4 jobs ended; the hourly check at
00:02:03 UTC on 7 December showed 32, and our compute processes in both phases were at most 59 at that night's checks.
Second, no log line from 11:53:20 to 17:05:14 UTC on 8 December: by the record, the stop helper of Amendment 2 ended the
driver at 11:53:21 UTC after E21_S40a's clean check and report, as planned (entry 641); the installation waited for the
operator's connection to the node, which had lapsed at about 04:30 UTC and was restored at about 16:10 UTC (cert/STOP at
16:11:22 UTC, installation at 16:11:38 UTC); no shard block was running, and the gap was not a fault of the phase.
Third, the report's combined_k6 flag is false although every stratum is decided, because it reads stratum 38 through
Phase 20's entry alone; entry 643 records combined_k6_with_stratum38_closed, which is true. Fourth, entry 644 corrected
entry 643: stratum 38's statement had named the 7 cegar-class closures of Phase 20 but not the 6 cegar-class rows of
E21_P20, and the reason why Phase 20's programme rule is not met is restated with them (14 rows); it also discloses the
tally above.