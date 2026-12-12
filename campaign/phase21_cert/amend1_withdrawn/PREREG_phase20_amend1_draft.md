# Phase 20 pre-registration: the k = 6 rebuild of R, strata 37 and 38 (draft 8, 1 December 2026; amendment 1 of 3 December 2026 in Section 13)

Not registered. Follows campaign/phase20_strata/concepts_brief_phase20.md and review rounds 1 (draft 1: Reviewers A, B, C
CHANGES 7, 6.5, 6.5) and 2 (draft 2: APPROVE with conditions 8.5, 8.5, 8) and 3 (draft 3: A CHANGES 8.5 with a one-line fix, B APPROVE 9, C
APPROVE 8.5) and 4 (draft 4: APPROVE 9.5, 9.5, 9; two figures corrected in draft 5; the class counts on real rows corrected in draft 6; round 5 on drafts 5 and 6: A APPROVE 9.5, B CHANGES with one sentence, C APPROVE 9;
that sentence is in draft 7); process/REVIEW_phase20.md; Section 12 maps every finding. Planning data from the run node of 1 December
2026 (Q3 snapshot, Phase 16 and 17 rows): campaign/phase20_strata/planning20.md.

## 1. Purpose and expectations

The k = 6 rebuild of R keeps exactly the supports of 17 of R's 23 products and frees the other six, which may take any
support or vanish; the instrument decides whether a scheme of rank at most 23 and support at most 137 exists over a field.
Up to R's automorphism group (order 2) there are 50,601 freed sextuples ("sets"), grouped into strata by s, the sum of R's
supports of the six freed products (R's supports: 7 5 4 7 5 7 5 6 7 6 7 5 7 4 6 4 6 6 7 6 7 7 7). Block T and the strata
27 to 36 are complete with no hit (ledger 627). The strata 37 to 42 hold 21,501 representatives; 6,537 are decided (by
credited rows of Phase 13's Q3 and by rows of E16_T, E16_XT and E17_T), 14,964 are not:

| s | representatives | without a deciding row | of these, known hard (Q3 or C2_Q3 undecided) |
|---|---|---|---|
| 37 | 7,962 | 5,265 | 10 |
| 38 | 6,475 | 4,623 | 11 |
| 39 | 4,104 | 2,904 | 22 |
| 40 | 2,094 | 1,522 | 28 |
| 41 | 756 | 570 | 30 |
| 42 | 110 | 80 | 5 |

make_sets20.py asserts the first two columns. The known-hard sets are the sets without a deciding row that have a Q3 row
(NOT_EXHAUSTED, UNDECIDED or INTERRUPTED) or a C2_Q3 row (C2_Q3 reran Q3's 120 open sets, so it adds none); two of Q3's 12
undecided sets at s = 37 were decided in block T. make_sets20.py records the final counts and the block sizes in manifest20;
the test build of 1 December gave H37 10, H38 11, E20_S37 5,255, E20_S38 4,612 and E20_CAL 125 sets. C2_Q3's rows are not
credited (as in Phases 16 and 17); where one decides a known-hard set of s = 37 or 38, it is an agreement check for that
set's Phase 20 row (a status disagreement is a G20 disagreement).

Phase 20 decides the sets of s = 37 and 38 (9,888 sets) with the raised-limit instrument, and validates that instrument
and its second-solver class on s = 37 to 42. Each decided set is both part of a possible statement and a search for a hit:
since k = 5 on R is complete and negative, a scheme of support at most 137 that keeps 17 of R's product supports appears in
at least one representative, the set of the products it changes. The record so far has no hit in 35,637 decided
representatives (a 95 % upper bound of 8.4 x 10^-5 per set if hits were spread evenly, which they need not be), so a
negative result, read as a rigidity statement around R's pattern, is the likely outcome.

Expected completion. S37: likely. E17_T closed all 37 of block T's time-outs at s = 37 (the longest within 6.7 h after the
cegar step, against 12 h), and Q3's undecided rows at s = 37 are NOT_EXHAUSTED at pattern cap 1,000 or INTERRUPTED, which
the raised pattern cap and the resume pass address. S38: uncertain; it has about 390 sets closed with cores to run, whose
second-solver step grows with s, and no measured closure at 12 h. S39 to S42 are not expected to complete with this
instrument: V1 decided 4 of its 11 hard sets at s = 39 to 42 at 12 h. They are not run in Phase 20 except as controls; the
route for them is decided after the certificate pilot (Section 10).

## 2. Instrument

phase20_cores, a byte copy of the Phase 17 instrument phase17_cores, written by make_cores20.sh from the files that
phase17_closure/pinned17.sha256 lists under ../phase17_cores/ (all but controls.json) after that pin verifies.
check_cores20.sh verifies: each listed file present with its pinned digest; at the top level nothing else except library/
(exactly the 144 pinned files), results/ (k5_counts.json and the controls' ctl14_* folders), __pycache__/, controls.json,
controls.json.r14x.json, controls.json.cores.json, controls.log and E20_* question folders (check_cores17.sh's list with E20_
for E17_); `python r14c.py code_sha` prints d173a4bfecc0c979b0daa14d4ba88688a29287302f386388e70fc6c1c9106ea6 (code_sha hashes
base names and contents); the copy's controls.json (`python r14c.py control controls.json`, run once before the pin) is all_ok
with that code SHA-256. Limits (constants of the copy): CEGAR_TIMEOUT 43,200 s, CEGAR_TIME_LIMIT 42,000 s, CERT_END 43,000 s,
XCORE_TIMEOUT 43,200 s (raised in Phase 17); DECIDE_TIMEOUT 900 s, SET_DECIDE_BUDGET 14,400 s, CERT_LIMIT 900 s, r14x's
XCHECK_TIMEOUT 3,600 s (1-in-100 sample), MAX_PATTERNS 20,000. Run argument: pattern cap 5,000. A set is run once at these
limits (no pass at Phase 16's limits, no closure pass); the only rerun is the resume pass of Section 4. Statuses and reasons
are the instrument's: SOLVED, UNSAT, ALL_REFUTED, NOT_EXHAUSTED, UNDECIDED (second_solver_timeout, cegar_time_limit_42000_s,
cegar_timeout_43200_s, ps_timeout, set_decision_budget), ERROR, INTERRUPTED. Every undecided reason is reported with its count;
none has a further route in this phase.

## 3. Sets and blocks

make_sets20.py (seed 220 for every random choice) refuses to run unless strata17_20261128T065654Z.json, manifest16.json,
manifest17.json, q3snap.json.gz and every E16 and E17 shard file have the digests recorded in manifest17 or the ledger
(entry 627), and C2_Q3's shard files are those of Phase 14's run tree (digests recorded in manifest20). It assigns every
representative of s = 37 to 42 to exactly one category: (a) decided by a credited Q3 row or a deciding E16 or E17 row; (b)
no deciding row. It asserts the table of Section 1, 21,501 representatives in s = 37 to 42 and 29,100 in s = 27 to 36, and
writes the set files, manifest20.json (categories, known-hard sets with their rows, the roles of every set of E20_CAL, the
seeds, the digests) and the controls lists below.

| block | sets | content | budget | seed |
|---|---|---|---|---|
| E20_TC | 9 | threshold control: one credited Q3 UNSAT representative per stratum 37 to 42 (random) and the images under R's involution of the three of s = 40 to 42; each must be SOLVED with a valid support-138 scheme on R's pattern | 138 | 221 |
| E20_CAL | 125 | G20 per stratum 37 to 42: 10 credited Q3 UNSAT representatives (random) and 7 credited Q3 ALL_REFUTED ones (the 4 with the largest Q3 CPU and 3 random; S42: every credited ALL_REFUTED set left), drawn outside E16_G0's, V1's and the rehearsal's sets; the images of one G20 UNSAT set per stratum 40 to 42; then the known-hard sets of s = 37 and 38 (H37, H38) | 137 | 222 |
| E20_S37 | 5,255 | the other sets of s = 37 without a deciding row | 137 | 237 |
| E20_S38 | 4,612 | the other sets of s = 38 without a deciding row | 137 | 238 |

Order: E20_TC, E20_CAL, E20_S37, E20_S38. E20_CAL runs before S37 because a disagreement anywhere uses no Phase 20 row;
finishing the controls first protects S37's compute. A stratum whose G20 is inconclusive still runs (its rows search for a hit
and are reported) but has no statement. Rows are reported by manifest role, not by folder: G20 rows are controls; H37
and H38 rows count for their strata; E20_S37 and E20_S38 hold no known-hard set (h = 0 in their projections). W = min(64, sets) shards per block, fixed for the life of the block. The certificate
pilot (Section 10) runs beside the blocks from its own folder.

## 4. Driver, cap and processes

p20_driver.sh (functions from p17_driver.sh; one block at a time; lock driver20.lock; log driver20.log). Before each block:
the pins, the copy (check_cores20.sh), manifest20 and the set digests verify; our compute processes on the node number at
most 96 - W, counted from the process list (command lines naming our run trees or environments and one of r14x.py run,
r14c.py run, the cegar and xcore children, fbp, bfsdy, exc19, z19, cadical, kissat, drat-trim, lrat-check or the pilot's
scripts), logged with their breakdown; else the driver waits. The node's free memory is logged hourly; below 200 GiB free the
driver writes results/ALERT_E20_MEMORY_<stamp> (the operator may write a STOP). No automatic yield: a STOP written by hand
ends a block. A STOP beginning 'CPU cap', written by run_q14.sh's monitor (its text is checked in the dry test), is final
for the block; any other STOP (a hand STOP, which should begin with 'HAND', or the monitor's 'monitor failed') halts the
driver, and the operator renames the file to STOP.<stamp> before the restart, at which the block resumes (the sets in
progress are lost). Both cases are in the dry test.

Resume: as in Phase 17, a pass that leaves ERROR or INTERRUPTED final rows or unprocessed sets without a STOP is followed by
one resume pass; what is still left is reported by reason.

Cap: 8,000 CPU-h over all E20_ folders, the rehearsal and the pilot (the pilot's own cap 600 CPU-h is part of it),
changeable only by an amendment file holding exactly one line '<cap> ledger=<entry>' with 6,000 <= cap <= 9,000. "Used" is the
CPU of the E20_ folders, of the rehearsal and of the pilot so far, plus the pilot's unspent allowance while the pilot runs. run_q14.sh's monitor sums every
10 minutes the CPU of the question's shards, including the sets in progress, and writes a STOP at the question's CPU cap,
which kills the sets in progress; the question's cap passed to run_q14.sh is the phase cap less the other terms of "used". A block cut by its cap is final in this phase; its unrun sets are listed as "not run (cap)".
Gate before E20_S37 and E20_S38: used + 1.2 x projection + 768 <= cap, where 768 CPU-h (64 shards x 12 h) is the work that a
STOP at the cap can discard; a block that does not fit halts the driver with an alert for a cap amendment (both are
committed); an amendment up to 9,000 CPU-h may be needed before E20_S38 and is granted, with a ledger entry, when the gate
fails; a block that does not fit at 9,000 (E20_S37 or E20_S38) is listed "not run (cap)", and Section 7's S37-only case or
its last case applies. Projection of a block
of n sets, of which h known hard (h = 0 for E20_S37 and E20_S38), in CPU-h:
h T + (n - h) [(1 - a - u) U rho_U + a A rho_A + u T'] / 3600, with T in hours and T' = 3600 T seconds; U and A Q3's mean CPU
seconds of its UNSAT and ALL_REFUTED rows in the stratum; a the ALL_REFUTED share among Q3's rows of the stratum; u, a lower
bound since the second-solver time grows with s: for E20_S37, max(Q3's undecided share at s = 37, 0.52 %, and E16_S36's,
0.75 %); for E20_S38, max(Q3's undecided share at s = 38, the undecided share of E20_S37's rows plus one standard error), or E20_S37's
rule (u = max(Q3's undecided share at s = 38, E16_S36's), rho_U and rho_A as for E20_S37) when E20_S37 has no finished row
(skipped by decision or not run at the cap). The
known-hard sets (H37, H38) and the costliest G20 sets are not a sample of the strata and never enter u or rho. rho_U and rho_A:
for E20_S38, the ratio of E20_S37's rows per status to Q3's means at s = 37; for E20_S37, matched-pair ratios (summed Phase
20 CPU over summed Q3 CPU of the same sets) over the decided random G20 members of s = 37 and 38 pooled (20 UNSAT, 6
ALL_REFUTED) when at least 3 of the status are decided, else 1.40 and 5.0. H rows feed T only; T = max(15, the mean CPU in
hours of Phase 20's undecided rows so far). Values now (CPU-h, the output of summarize20.py project on
empty folders, with the band for rho_A 3.4 to 8 and T 12 to 28; u = 0.75 % for both, E20_S38's by E20_S37's rule before E20_S37
has rows): E20_S37 2,287 (2,008 to 3,100), E20_S38 2,810 (2,443 to 3,756); E20_CAL about 700 (H37 and H38 about 315 of it);
E20_TC about 10; rehearsal at most 120; pilot at most 600; total about 6,530 (5,880 to 8,290). At the central values the gate
of E20_S38 reads about 3,720 used + 1.2 x 2,810 + 768 = 7,860 of 8,000; at the band's upper end E20_S38 does not fit even at
9,000 and is listed "not run (cap)" (Section 7's S37-only case). The driver logs the projection with its terms; before E20_S37 the undecided count of H37
(if it is not 0, S37's statement is already out of reach, and the log says so; if it is above 5, the driver halts for a
decision recorded in the ledger, file s37_decision, as for S38 below); before E20_S38 the undecided count of E20_S37,
H37 and H38 and the expected undecided count of E20_S38 (n x u). Decision gate of E20_S38: if E20_S37, H37 and H38 together
hold more than 25 undecided sets, the driver halts with an alert, and E20_S38 starts only after a decision recorded in the
ledger (file s38_decision holding exactly one line 'run ledger=<entry>' or 'skip ledger=<entry>'); a skipped E20_S38 is
listed "not run (decision)". An undecided count counts every set of the group without a deciding row: no row (also a set
not run), an INTERRUPTED or ERROR row, or a finished row that does not decide; the log gives the three parts.

## 5. Controls, classes and stopping rules

- TC: every E20_TC set SOLVED with a valid support-138 scheme on R's pattern, re-checked exactly by summarize20.py with the
  Phase 13 verifier. A scheme of support 138 off R's pattern is alerted first (a new class) and counts as a TC failure, as
  in Phase 16. A failure (including NOT_EXHAUSTED or UNDECIDED) halts the phase before E20_CAL.
- G20, per stratum 37 to 42 (the rule of summarize16.agree): for every G20 set with a deciding Phase 20 row, the final status
  equals Q3's (SOLVED, UNSAT or ALL_REFUTED; ALL_REFUTED against UNSAT is a disagreement) and, where Q3's row has no
  cap_reason, the row has no more patterns than Q3's. A stratum's G20 passes if no set disagrees, at least 12 of its
  sets (all, if fewer than 12) are decided, and at least 4 of its 7 ALL_REFUTED controls (all, if fewer) are decided; else it
  is inconclusive. G20 is a consistency control: it shares r14x with
  Q3, so a defect common to both is invisible to it, and 17 sets per stratum cannot detect error rates below a few per cent.
- Effects: a disagreement anywhere halts the phase after E20_CAL, uses no Phase 20 row, and opens a ledger review entry on the
  issued statements that rest on Q3 or on this instrument (Phases 13, 16, 17); a SOLVED row of support at most 137 on a set
  Q3 credited is a hit and a Q3 failure, with the same review. An inconclusive G20 at s = 37 or 38 withholds that stratum's
  statement (its rows are reported, hits included); at s = 39 to 42 it is reported for the later phase. An undecided G20 row
  leaves Q3's credit in place.
- Classes (V20): a deciding Phase 20 row is of the second-solver class if its time after the cegar step (wall_s - cegar_s,
  as recorded by the instrument; Phase 17's time_after_cegar) exceeds 3,600 s, and of the cegar class if its cegar_s exceeds
  6,000 s (the old limits; both times depend on the node's load). Evidence: the G20 rows and V1's four decided rows of the same
  code SHA-256 (all agreeing with Q3; by this rule all four are of the second-solver class and two of them, with cegar_s of
  9,878 and 6,647 s, also of the cegar class). A class is checked if at least 5 of its evidence rows
  are decided and agree with Q3 and at least 2 of these are Phase 20 G20 rows (the rule was written with V1's four outcomes
  known); wherever the class is called checked, the number of rows and their composition are given. Five agreeing rows bound
  a disagreement rate only loosely (below roughly 45 % at 95 %). A Phase 20 statement that uses a closure of an unchecked class says so, with the number of
  such sets. The cegar class is expected to stay unchecked (beside V1's two rows it needs at least three G20 rows of the class, and few
  G20 sets reach 6,000 s in the cegar step); if it does, a
  cegar-class closure in S37 or S38 keeps the programme rule from being met. V20 is a Phase 20 statement; Phase 17's record,
  including its programme rule ("not met"), stays as issued.
- A second-solver disagreement (ERROR with a SAT answer of the second solver), a SOLVED row of support at most 137 that fails
  the exact re-check, or an unclean folder (inconsistent headers, a missing shard, a conflicting duplicate, a refuted row
  with cores but without the second solver's UNSAT) halts the phase with the review entry above.
- A hit (SOLVED, support at most 137, re-checked exactly) is reported at once, wherever it occurs; the phase continues.

## 6. Reporting and statements

summarize20.py reads Phase 16's and 17's folders through summarize17.py's combine(), unchanged, and Phase 20's folders with
its own header expectations (scheme R, K 6, the block's budget, pattern cap 5,000, the set file's name and digest from
manifest20, code SHA-256 d173a4bf...). A Phase 20 row decides a set of category (b); a Phase 20 row for a set of category (a)
other than a TC or G20 control is a conflict (the set is then undecided). Regression: with no E20 rows its strata output for
T and the strata 27 to 42 equals the Phase 17 report field by field (tested). The report separates the roles in E20_CAL and
gives, for each stratum 37 to 42: representatives by source (Q3, Phase 16, Phase 17, Phase 20), status counts, undecided
sets by reason, CPU, completeness, the classes used and whether they are checked, G20's result. Statement of a complete
stratum, in Phase 16's form: "no scheme of rank at most 23 (freed products may vanish) and support at most 137 over F keeps
exactly the supports of the 17 products of R outside any freed sextuple whose supports in R sum to s", F the field class of
summarize13 over the ALL_REFUTED rows used, with the sources, the limits and code SHA-256 of the Phase 20 rows, "uncertified
UNSAT answers of one solver", and the flags of unchecked classes. Only reports written after E20_CAL's evaluation go into the
ledger.

## 7. Programme rule and wording

(Phase 17's flags apply to its 120 distinct closure sets, used 169 times across the statements of T and the strata 35 and
36: 86, 12 and 71; the statement of S37 will also use the 37 E17_T closures at s = 37.)

If TC passes, G20 passes at s = 37 and 38 with no disagreement anywhere, no hit occurs, and S37 and S38 complete with no
closure of an unchecked class, the paper states the k = 6 result for s <= 38 in two tiers: the statements of T and the strata
27 to 36 as issued (with Phase 17's flags on its 169 second-solver closures), followed by Phase 20's statements for 37 and 38
and V20's result. For Phase 20's statements and programme rule, every row of code SHA-256 d173a4bf... that a statement uses,
Phase 17's closures included, is classified by Section 5's time rule; the report and the paper give the counts of Phase 17's
120 flagged closures per time class (summarize20.py's phase17_closures_by_time_class), and the paper's added sentence (that a
class was checked in Phase 20 on the same instrument) covers only those of a class V20 checked. Phase 17's own record stays as
issued. It names S39 to S42 (their sets by reason) as the next computation,
by the route that Section 10's rule selects. If S37 and S38 complete negative, the paper recommends ending the rebuild line
around R unless that route is cheap. If S37 completes and S38 does not, the paper states s <= 37 in the same two tiers and
lists S38's undecided sets by reason. If a stratum completes but its statement uses closures of an unchecked class, the
statement is issued with the flag, as Phase 17's were, and the programme rule is recorded as not met. Otherwise the paper names
the incomplete strata and lists their undecided sets by reason.

## 8. Tests (before the pin)

t20_synth.py (stubbed instrument rows): make_sets20's categories and counts; the regression against the Phase 17 report;
TC (on-pattern, off-pattern, undecided), G20 per stratum (agree, disagree, inconclusive, the 4-of-7 rule), the class rule on
real E17 rows (measured on 1 December: of E17_T's 86 closures, 83 are of the second-solver class, one of them also of the cegar
class, and 3 of neither, with 2,353, 3,461 and 3,595 s after the cegar step; V1's 4 decided rows are of the second-solver
class, 2 of them also of the cegar class; the classes by recorded times differ from Phase 17's classes by Phase 16's reasons,
which stay as issued) and the
2-of-5 rule; conflicts, TC and G20 exemptions; statements; the projection (u with its standard error, rho's branches) and the
gate; the cap amendment rule; the "not run (cap)" and "not run (decision)" listings. t20_dry.sh (scratch trees, stub
instrument): block order, the gate's halt, the S37 and S38 decision gates (halt, run, skip), the cap STOP (final) and the hand
STOP (halt, rename, resume with a fixed W), the process count, the memory alert, the lock, the amendment.

## 9. Rehearsal (before the pin; rows not credited; at most 120 CPU-h, counted in "used")

In a scratch sibling of the copy, campaign/phase20_rehearsal (made by make_cores20.sh, never read by summarize20.py or the
driver's checks), with peak resident memory of the cegar and xcore children sampled every 30 s: a TC
set of s = 42 at budget 138 (its own question folder, so that budgets do not mix); the two costliest credited Q3 sets of S42
(excluded from G20's draw); one V1 set of the cegar class; a credited set with at
least 400 Q3 patterns; the longest E17_T closure (6.7 h after the cegar step; its status must equal E17_T's). W x 1.5 x peak
must stay within a quarter of the node's memory (460 GiB), else W is lowered to fit and recorded; the copy's code SHA-256 is
checked in the headers.

## 10. Certificate pilot (unscored, beside the phase)

Purpose: whether a proof of the core-closed formula, checked independently, can replace the glucose4 re-solve where that
re-solve times out. It certifies only that formula, not the pattern enumeration or the core construction (which rest on the
R17 certificates and Phase 14's core identification). Folder campaign/phase20_strata/cert/ (outside phase20_cores), proofs on
/ephemeral/sarang/p20cert/ (disk budget 2 TB; a proof is deleted after its check, keeping its SHA-256, size and the checker
log). Tools built from source on the node at pinned commits and recorded in env20.txt: CaDiCaL (LRAT output) and the LRAT
checker of the drat-trim repository (CaDiCaL 3.1.0's LRAT output works, so the DRAT fallback is not built). Sets: V1's 7
undecided sets; 10 closed Phase 17 sets (controls, known UNSAT; drawn among the closures with core clauses, which all 120
are): 5 random (seed 224) and the 5 with the longest time after the cegar step. The cegar reruns run in a
scratch copy of their own, campaign/phase20_cert (made by make_cores20.sh), never in phase20_cores. Order: 3 of the controls
(the random ones first) and the 3 SAT controls, then V1's 7 sets, then the other 7 controls. Per set: rerun the cegar child of the copy to obtain the cores and the residual patterns; build the
formula exactly as core_nogoods.second_solver (cnf_x without the redundant clauses, the core clauses, the residual no-goods);
write DIMACS (its SHA-256 recorded; on the controls, the clause multiset must equal, by digest, the clauses that
core_nogoods.second_solver passes to its solver for the same cegar output, captured by wrapping the solver class); solve with
a CPU limit of 24 h; check with a CPU limit of 48 h; at most 4 proofs at a time, each killed above 300 GB (the set is then
"inconclusive: proof size"). SAT control: for 3 of
the closed sets, the formula without core clauses and residual no-goods must be SAT (the sets have patterns). At most 8 of our
processes, counted in the bound; at most 600 CPU-h. Criterion, registered now: the route passes if every control run is UNSAT
with a checked proof, every SAT control is SAT, and at least 5 of V1's 7 sets are UNSAT with a checked proof within the
limits, with at least the first 3 controls and the 3 SAT controls completed; it fails if a control is SAT, a SAT control is
UNSAT, a proof is rejected (the checker's explicit 'c NOT VERIFIED' on a normal exit), or fewer than 5 of V1's sets can
still pass, where a V1 set that ended SAT or with a rejected proof cannot pass and a set not run or ended inconclusive is not
counted against it; any other outcome (the cap, the disk limit, a build failure, a solver or checker time-out, a checker
crash, a proof over 300 GB) is inconclusive. A V1 set found SAT is also alerted (it contradicts the cegar step's EXHAUSTED).
If the DIMACS clauses differ from second_solver's (a construction error), the pilot stops, inconclusive. Precedence: fail, then pass, then inconclusive. Rule: if it passes, Phase 21 registers the
certificate route for S39 to S42 and for Phase 20's undecided sets; if it is inconclusive, Phase 21 registers a pilot
extension; if it fails, Phase 21 considers a hit-search sweep of S39 to S42 with Phase 13's instrument (whose rows are
credited evidence of a weaker class), registered with that label, and, for Phase 20's undecided sets of S37 and S38, either
that instrument with the same label or the statement withheld.

## 11. Ledger and files

Entries: PREREG20.pin (this file, the scripts, tests and their outputs, the copy's file list and controls, manifest20 and the
set digests, the rehearsal summary); P20.controls (TC, G20, V20); P20.strata (one entry when the phase ends: S37 and S38
statements or undecided lists, the G20 results at 39 to 42); P20.pilot (note). Files: campaign/phase20_strata/ (this file,
make_cores20.sh, check_cores20.sh, make_sets20.py, p20_driver.sh, summarize20.py, t20_synth.py, t20_dry.sh, pin20.sh,
cert/, env20.txt, pinned20.sha256, results/).

## 12. Review round 1: findings and where they are met

| finding | change |
|---|---|
| A B1, B 1, C 1: the S39 to S41 gate cannot show completion; the cap buys no statement there | S39 to S42 removed from Phase 20 (Section 1); their route is decided by the pilot rule (Section 10) |
| A B1.4, B 7, C cap: commit about 6,000 to 7,000 CPU-h | cap 7,500 including the pilot, band 6,000 to 9,000 (superseded in round 2: cap 8,000) |
| B 2, A S10, C 5: pilot first, with criteria, SAT control, disk, limits, versions, folder, processes | Section 10 |
| A S1, B 4: S37 must not wait on high-s validation; G20 per stratum | G20 per stratum; inconclusive withholds only that stratum (Section 5); CAL kept before S37, with the hard sets of 37 and 38 in it |
| A S2: a disagreement or a hit on a credited set opens a review | Section 5 |
| A S3, C 3: T >= 15 h, known-hard sets at T, rho_A about 5, band | Section 4 |
| A S4: expected completion and basis | Section 1 |
| A S5, C 1: hard sets first or last | first, in E20_CAL (H37, H38), as the early sign of completion; they are few (about 23) |
| A S6, B 8, C 3: cap mechanics | Section 4: the monitor counts sets in progress, a STOP kills them, the 768 term is discarded work |
| A S7 | moot (no gated strata) |
| A S8, C 8: Phase 17 flags in the wording | two tiers (Section 7) |
| A S9: fields of the class rule | class rule on recorded wall_s and cegar_s, tested on E17 rows (Sections 5, 8) |
| A S11, C 7: resume and cap-cut semantics | Section 4 |
| B 3: probes and hard sets of 37 and 38 | H37 and H38 in E20_CAL; the expected undecided count of S38 is logged before it (no separate random probe: both strata are committed) |
| B 5, C 4: cegar class at 6,000 s; costliest sets in G20; S37 in G20 and TC | Sections 3 and 5 |
| B 6: more UNSAT controls | 10 per stratum |
| B 9, C 9: rehearsal of TC at s = 42, a long closure, a set of 400+ patterns | Section 9 |
| C 2: evidence class against cost | Section 10's rule names the Phase 13 instrument sweep, labelled as the weaker class |
| C 6: undecided reasons without a route | reported by reason (Section 2) |
| C 12: expected value and end criterion | Sections 1 and 7 |
| A N1, C 11 | Section 1 wording |
| A N2, C 10 | check_cores20.sh list (Section 2) |
| A N3 | TC and G20 exempt from the conflict rule (Section 6) |
| A N4 | off-pattern 138 alerted and fails TC, as in Phase 16 (Section 5) |
| A N5 | V1 and E16_G0 sets excluded from G20; V1's decided rows used as class evidence (Sections 3, 5) |
| A N6 | memory logged hourly with an alert (Section 4) |
| B 10, B 11 | Sections 5, 6 and 10 |

Round 2 (draft 2: A 8.5, B 8.5, C 8, APPROVE with conditions):

| finding | change |
|---|---|
| A R2-1: rehearsal inside the copy | scratch sibling campaign/phase20_rehearsal, never read by summarize20 or the checks; CPU counted in "used" (Section 9) |
| A R2-2, B R1, C S1 (cap margin): S38's gate does not fit at central values | cap 8,000; an amendment up to 9,000 granted when the gate fails; above that, S38 not run (cap) (Section 4) |
| A R2-3, B R6, C S4: rho biased; u | matched-pair ratios on G20's random members, costliest reported apart, H rows feed T only; u = max(Q3's, measured + one standard error) as a lower bound; h = 0 in S37, S38 (Section 4) |
| A R2-4, B R5, C S2: pilot order, budget, disk, controls, inconclusive | Section 10 |
| A nit, B R7: asserted and recorded counts | Section 1 |
| B R2: AR controls decided | at least 4 of 7 ALL_REFUTED controls decided (Section 5) |
| B R3: wording for S37-only and for unchecked classes | Section 7 |
| B R4, C nit: V1 carries the class check | at least 2 G20 rows among the 5 (Section 5) |
| B R7: 169 versus 120 | Section 7 |
| B R7: cap STOP and hand STOP | Section 4 |
| B R7: H37 count before S37 | Section 4 |
| B R7: rehearsal sets in G20 | excluded from G20's draw (Sections 3, 9) |
| C S1: go/no-go for S38 | decision gate at 25 undecided sets in S37, H37 and H38 (Section 4) |
| C S3: fallback for S37 and S38 undecided sets | Section 10 |
| C nits: S37 or S38 with an inconclusive G20; rehearsal CPU | Sections 3, 4 and 9 |

Round 3 (draft 3: A CHANGES 8.5, B APPROVE 9, C APPROVE 8.5):

| finding | change |
|---|---|
| A C1, B 1, C 1: u pooled the known-hard sets; S37's gate had no defined failure | u from E16_S36 and Q3 for S37 and from E20_S37's rows for S38; H and costliest sets never enter u or rho; "not run (cap)" at 9,000 for either block (Section 4) |
| A nit 1, B 3, C 2: the matched-pair branch could never apply | pooled random G20 members of s = 37 and 38 for S37 (at least 3 per status); E20_S37's block ratio for S38 (Section 4) |
| A nit 2, B 4: other STOP texts | any STOP not beginning 'CPU cap' is a hand STOP (Section 4) |
| A nit 3, B 2: pilot outcomes | minimum for a pass, precedence fail, pass, inconclusive (Section 10) |
| A nit 4: cegar reruns of the pilot | scratch copy campaign/phase20_cert (Section 10) |
| B 5: tests | Section 8 |
| B 6: wording | "may be needed"; the S37-only case named (Section 4) |
| C nit: S37 decision gate | halt for a recorded decision above 5 undecided H37 sets (Section 4) |
| C nit: 37 more Phase 17 closures in S37's statement | Section 7 |
| C nit: band endpoints | 5,650 to 7,740, central 6,240 (Section 4) |

Round 4 (draft 4: A APPROVE 9.5, B APPROVE 9.5, C APPROVE 9; nothing blocking):

| finding | change |
|---|---|
| A nit, B 1: E20_S37's figure used u = 0.52 % | values now are the output of summarize20.py project (u = 0.75 %); E20_S37 2,287, total about 6,530 (Section 4) |
| B 2: E20_S38 without E20_S37 rows | E20_S37's rule for u and rho (Section 4) |

Draft 6 (found by the real-row test of Section 8 before the pin; the rule is unchanged):

| finding | change |
|---|---|
| the test expectation "E17_T's closures come out in the second-solver class; V1's class counts are reproduced" does not hold for the registered rule: 3 E17_T closures took less than 3,600 s after the cegar step, and 2 of V1's 4 decided rows had cegar_s above 6,000 s | Sections 5 and 8 state the measured counts; V1 contributes 2 rows to the cegar class |

Round 5 (drafts 5 and 6: A APPROVE 9.5, B CHANGES with one Section 7 sentence and then APPROVE 9.5 with no further round, C
APPROVE 9). The draft-6 counts were taken from a failing run of the real-row test (its expectation was wrong, the rule
unchanged); the test now holds them as regression values, and they were recounted independently from the raw shard fields
before the pin (Section 11's pin entry).

| finding | change |
|---|---|
| B: Section 7 said the checked second-solver class is the one to which Phase 17's flagged closures belong; by the time rule 3 E17_T closures are in neither class and 1 is also in the cegar class | Section 7: every row a Phase 20 statement uses, Phase 17's closures included, is classified by the time rule; counts of Phase 17's 120 closures per time class are reported; the paper's sentence covers only a class V20 checked (summarize20.py and t20_synth.py changed accordingly) |
| A, B, C notes: the class checks pin measured counts | recorded as regression values; an independent recount from raw shard fields goes into the pin entry |

Draft 8 (code review round 1 of the Phase 20 code; clarifications, no rule changed):

| finding | change |
|---|---|
| code reviewer W2: the undecided counts of the decision gates | every set without a deciding row counts, including no row and unfinished rows (Section 4) |
| code reviewer W11c: the S38 fallback's Q3 share | Q3's share at s = 38 (Section 4) |
| code reviewer W7: the pilot's criterion was ambiguous for inconclusive V1 endings, checker crashes and a construction error | Section 10 states each |
| code reviewer W12: the DRAT fallback; controls with core clauses | not built (LRAT works); controls drawn among closures with core clauses (Section 10) |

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
