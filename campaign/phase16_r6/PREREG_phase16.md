# Phase 16 pre-registration: k = 6 on R in ascending removed support

Draft 5, 23 November 2026 (round-4 findings addressed; changes listed in process/REVIEW_phase16.md). Not pinned. The brief that led here is campaign/phase16_plan/concepts_brief.md
(draft 5, three review rounds, process/REVIEW_phase16.md).

## 1. Background and planning data (not scored)

Phases 13 to 15 asked whether a scheme of rank at most 23 and support at most 137 keeps the supports of 23 - k products of
a known pattern. All completed questions are negative: k = 3, 4 and 5 for R (Phase 13 with Phase 14 C1), k = 3 and 4 for
the 142 library patterns (ledger 604 and 605), and k = 5 for the library patterns of support 139 to 141 completed so far
(Phase 15 L5). Phase 13 Q3 (R, k = 6, budget 137, random order, cap 2,500 CPU-h) decides R's freed sextuples in random
order and will not finish. The 100,947 freed sextuples of R form 50,601 orbit representatives under the automorphism group of
R's support pattern (order 2: the identity and one involution); every freed set of Q3 is the lexicographically smallest member
of its orbit (9,114 of 9,114 in the test snapshot of 23 November, 01:10Z, and 9,571 of 9,571 at 03:50Z), so Q3 and this
phase use the same representatives.
make_sets16.py checks exactly that R is a scheme of the tensor sum a_ij b_jk c_ki (R.txt's convention) and that the image of
R's coefficients under each automorphism of its pattern is again an exact scheme on the same pattern; it refuses to write
set files otherwise (the check passed on the node on 23 November).

Pilots (23 November, 03:19 to 03:40Z, three worker processes, not scored): the real instrument on real set files and
headers. G0 smoke: two credited Q3 representatives of s = 28 at budget 137, both UNSAT as in Q3 (14 CPU-s each). TC: one
representative of s = 37 at budget 138, SOLVED with a valid support-138 scheme on R's pattern (902 CPU-s, one pattern, no
cap). PC: L012's set at budget 138, SOLVED on R's pattern. agree, control and cleanq of summarize16.py accepted all three
folders (set-file name and digest as written by the instrument). The pilot ran a copy of r14c.py under another file name,
and the instrument's code SHA-256 hashes its own file name, so the pilot headers carry d729b195... instead of controls.json's
697c7790...; the value was reproduced from the file name alone, and the registered runs use r14c.py itself (697c7790...).
A second pilot (04:07 to 05:01Z) ran three credited Q3 sets that Q3 found ALL_REFUTED (s = 34, 35 and 36; Q3 enumerated 1,
34 and 1 patterns) and two that Q3 found UNSAT (s = 35 and 36, median CPU of their strata) through the same instrument at
budget 137. All five agree with Q3 (agree exit 0): the ALL_REFUTED sets stay ALL_REFUTED with 1, 5 and 1 patterns (the
core no-goods cut 34 to 5), each closed with cores and re-solved UNSAT by the second solver. CPU against Q3: 1.0 and 1.2
for the UNSAT sets (1.3 for the two small sets of the first pilot), 3.1, 3.1 and 5.5 for the ALL_REFUTED sets, whose
second-solver re-solve of the cores (r14c.py's xcore step, limit 3,600 s, absent from Q3's instrument) dominates. In Q3's
rows of the test snapshot, ALL_REFUTED rows hold 6.5 per cent of the CPU of T-type sets and 17 per cent of the others', so
the expected ratio is about 1.4 for T and 1.7 for the strata. The time after the cegar step of the three ALL_REFUTED sets
(mostly the second solver's re-solve of the cores) was 712, 1,224 and 2,548 s against the limit of 3,600 s, which is an
instrument constant (r14c.py's XCORE_TIMEOUT); a time-out gives an UNDECIDED row (reason second_solver_timeout), the closure
passes keep the limit, and such a set leaves its stratum without a statement in this phase. Time-outs are therefore likely
in the strata of s >= 36; the strata report counts the undecided sets of each stratum by reason. The pilot
folders are campaign/phase16_r6/pilot, pilot2 and pilot3; none is under phase14_cores, where the driver refuses E16_ folders before
its first start.

The removed support s of a freed sextuple F is the sum of the supports in R of the six products in F; R's product supports
are 7 (ten products), 6 (six), 5 (four) and 4 (three), so s runs from 27 to 42. The six new products of a solution may have
total support at most s - 1. Q3's mean CPU per set rises with s (CPU-s: 30 at s = 30, 118 at 33, 302 at 35, 433 at 36, 625
at 37, 1,238 at 39, 3,612 at 42); a full orbit-reduced k = 6 question on R costs about 8,150 CPU-h at these means (Q3's instrument; the Phase 14
instrument of this phase needs about 1.4 to 1.7 times Q3's CPU, from the pilots below).

Known transitions: the 15 library patterns that share at least 18 products with an image of R's pattern (ledger 608)
differ from R in seven distinct sets of R's products up to the automorphism ({1, 2}, {1, 2, 4}, {1, 2, 4, 6, 17},
{1, 2, 6, 15}, {1, 2, 11, 13}, {1, 9, 11}, {6, 15}), all of products of support 4 to 6. This is weak evidence (upward
neighbours only, from a flip-built library capped at 145, about seven independent cases). The order of this phase rests on
coverage per CPU-hour: the strata s <= 36 hold 57.5 per cent of R's sextuples for about 1,800 CPU-h at Q3's means, the
strata s >= 39 hold 13.9 per cent for about 2,400 (both at Q3's means).

## 2. Questions, in run order

All on R (phase10_search/rebuild/R.txt, the scheme of Phase 13), k = 6, budget 137, pattern cap 1,000, except TC, PC and X.
At its first start, and only after Q3's folder has a DONE file, the driver takes the Q3 snapshot (snapshot16.py: the final
rows of Q3 by summarize14's rule, with Q3's header and whether DONE exists; it refuses a Q3 folder that is not clean or not
R, k = 6, budget 137, cap 1,000) and writes the set files (make_sets16.py, seed 160 for the samples; it refuses a snapshot
taken before DONE); their digests go into started16 and the ledger. A Q3 row is credited (not rerun) only if it is UNSAT or
ALL_REFUTED with no cap_reason. The driver asserts the figures that do not depend on the snapshot (50,601 representatives,
11,806 in T_all, the seven replaced sets, the seven positive controls) before any question runs. Counts below are from the
test build of 23 November, 03:50Z (Q3 at 9,571 rows and 1,571 of its 2,500 CPU-h). Q3 will end at its cap with roughly
15,000 rows, so the counts of T and the strata will fall by about a sixth.

| question | sets | content | seed | CPU cap (h) |
|---|---|---|---|---|
| G0 | 143 | agreement: 10 credited Q3 representatives per stratum 28 to 37, the 20 credited Q3 sets with the most CPU, and 3 images under the involution of credited Q3 representatives per stratum 30 to 39 | 161 | 200 |
| TC | 12 | threshold control: R at budget 138 on G0's sets, one per stratum 30 to 37, and the images of four of them; each must be SOLVED with a valid support-138 scheme on R's pattern | 164 | 50 |
| PC (7) | 1 each | positive controls, budget 138: for each of the seven replaced sets, the first library pattern (in library order) whose transition replaces it (L000, L003, L012, L014, L015, L034, L035), freeing its products outside R's pattern plus products to make six; each must be SOLVED with a valid support-138 scheme on R's pattern | 165 to 171 | 50 each |
| T | 9,564 (of 11,806) | every orbit representative whose orbit contains a sextuple containing one of the seven replaced sets (all have s <= 37), not credited to Q3; starts only if used + 1.2 x its projection is within the phase cap and 1.2 x its projection within 1,500 | 163 | 1,500 |
| XT | the undecided sets of T | closure of T with pattern cap 5,000: every set of E16_T.json whose final row is NOT_EXHAUSTED, UNDECIDED, ERROR or INTERRUPTED or has a cap_reason, and every set with no final row; if it ends at its cap, its unrun sets go to X | 209 | 150 |
| S27 to S37 | 0, 0, 0, 16, 123, 475, 1,253, 2,631, 4,362, 5,614, 6,039 | the remaining representatives of each stratum, in ascending s; a stratum starts only if summarize16.py project finds used + 1.2 x its projected CPU within the cap | 170 + s | the remaining cap |
| X | the undecided sets of the strata folders run (as for XT) and the sets of XT with no row or an ERROR or INTERRUPTED row (XT's other undecided rows would not change at the same limits) | one closure pass with pattern cap 5,000 | 208 | the remaining cap |

The CPU cap of the phase is 3,600 CPU-h over all E16_ folders (raised from 3,000 in draft 4 after the pilot's CPU ratios, so
that the committed strata 30 to 36 fit at the expected ratios). "The remaining cap" of a question is 3,600 minus the CPU
of the other E16_ folders; run_q14.sh's monitor checks the question's own cumulative CPU every 10 minutes, so a question may
overrun by the sets in progress at the last check (at most 64 sets). The projection of a question is its number of
undecided sets (all its sets before it starts; after a restart only those without a deciding row) times Q3's mean CPU per
set in their stratum, from Q3's T-type sets for T and from Q3's other sets for a stratum (T's sets are a selected subset
with their own means), times the ratio of measured to Q3 CPU of the question's group: for T, G0's T-type sets paired with
their own Q3 rows and T's deciding rows against Q3's T-type means; for a stratum, G0's other sets paired with their own Q3
rows and the strata's deciding rows against Q3's means of the other sets (ALL_REFUTED rows, which cost three to five times
Q3's CPU here, are a larger share outside T). G0's 20 costliest sets (selected for cost, so their ratio is a tail
estimate) are not used; a group without data uses the pooled ratio of both groups. The closure passes do not raise the decision limits, so
they mainly decide NOT_EXHAUSTED rows (pattern cap 1,000) and sets left by an error or a cap; an UNDECIDED row (decision
limit) will usually stay undecided. At Q3's means of the test build (ratio 1)
G0 needs about 44 CPU-h (37 of them in its 20 costliest sets), T about 630, S30 to S36 about 1,220 and S37 about 1,070.
With the final snapshot (about a sixth fewer sets) and the pilot's ratios (about 1.4 for T, 1.7 for the strata, 3 or more
for G0's costliest sets) the expectation is: G0 about 120 CPU-h, TC and PC a few, T about 740 (gate value about 900
against 1,500; the T cap was raised from 1,200 in draft 5 so that a T-group ratio up to about 2.3 still passes), XT a few
tens, S30 to S35 about 800 and S36 about 970, together about 2,650; S37 (about 1,550) is not expected to fit. G0's 20 costliest sets may end
UNDECIDED (cegar wall limit 7,200 s, second-solver limit 3,600 s); they are compared when decided but do not count toward
G0's 95 per cent.

The controls at budget 138 test that the pipeline (set files, encoding, freeing, instrument, reports) finds R's pattern
when a scheme with the kept supports exists; they cannot test the budget-137 answers themselves, for which G0's agreement
with the independent random-order Q3 is the check.

## 3. Instrument

The Phase 14 instrument unchanged (r14c.py with core no-goods on r14x.py; run_q14.sh; controls.json of the Phase 15 tree,
all_ok, code SHA-256 697c7790...; r14x.py is byte-identical in the Phase 13 and Phase 15 trees, which the driver checks, so
Q3 and this phase use the same encoding, in which the freed products may vanish and the rank is at most 23), W = 64 shards, the decision limits of Phase 13 (900 s per decision step, 14,400 s of
decisions per set), every set closed with cores and exhausted re-solved by glucose4, a 1-in-100 sample of UNSAT sets
checked by glucose4. Run tree: /data/ruchita-v2/runs/P15_lib_20261122 (the Phase 15 tree), folders phase14_cores/E16_*;
driver and reports in campaign/phase16_r6.

## 4. Driver

p16_driver.sh, started at the pin; it waits while Phase 15's driver runs and starts only if driver15.log ends with
'driver end'. Worker bound (at most 96 shard processes of ours), yield to Phase 14's C2_Q3 and C2_Q4, watcher, resume pass
and STOP handling are the function text of p15_driver.sh (alert renamed; its listing no longer depends on every folder
having a HIT file). It waits for Q3's DONE before the first start. It halts as listed in its header, in particular on: E16_
folders before the first start; a pinned file, the snapshot or a set file whose digest differs; r14x.py differing between
the trees; a manifest figure that differs from the registered one; G0 disagreeing with Q3, unclean, or with fewer than 95
per cent of the sets of its set file outside the 20 costliest compared (a set without a row is not compared); a failed TC or PC (a support-138 scheme off R's pattern is alerted first); T's projection
not fitting; T ending at the CPU cap or with missing sets; T or XT unclean for a reason other than HIT files (inconsistent
headers, a missing shard, a conflicting duplicate, a refuted row with cores without the second solver's UNSAT; HIT files are
alerted and the run goes on); Q3's header code SHA-256 differing from r14x.code_sha() of the Phase 13 run tree (it was
feadfa51... = Q3's header on 23 November); a second-solver disagreement; an error of summarize16.py (exit 9; a control
report that fails this way writes no new-pattern alert) or of a CPU sum (non-numeric CPU) or set count. The checks of the
pin, the controls and r14x.py are repeated after the wait for Q3's DONE; after 48 h of waiting the driver writes an alert
file and keeps waiting. The driver unsets P16_CONTROLS, summarize16.py's test-only override. G0 agrees with Q3 when every compared set has the same final status in
both (SOLVED, UNSAT or ALL_REFUTED; Q3 ALL_REFUTED against UNSAT here, or the reverse, is a disagreement, because the core
no-goods are learned within a set and each corresponds to an enumerated pattern) and, where Q3's row has no cap_reason, the
new row has no more enumerated patterns than Q3's. T's projection gate is 1.2 x its projection within 1,500 CPU-h and
within the phase cap. Tests: t16_yield.sh (12 checks: the scenarios of t15_yield.sh on this
driver's function block, with a HIT file in XT, YIELD16_OK), t16_dry.sh (D1 to D22 of the main body in scratch trees
with stubbed instrument and reports: order, caps, halts, alerts, restart, the Q3 wait, T's gate and closure, the code-SHA
check; DRY16_OK), t16_synth.py (checks of summarize16.py with stub modules; SYNTH16_OK); the counts are in the test
outputs.

## 5. Reporting and statements

summarize16.py: `agree` for G0, `control` for TC and each PC, `strata` after T, each stratum and X, `project` before each
stratum and T, `leftover` for XT and X, `cleanq` after T and XT. A folder is used only if it is clean: consistent
headers, every shard, no conflicting duplicate, every UNSAT or ALL_REFUTED row with cores re-solved UNSAT by the second
solver (a second-solver time-out gives an UNDECIDED row, which decides nothing), no HIT file in a
budget-137 folder (a set with no row is undecided and may be closed by a later folder), and a header matching the registration (scheme, k, budget, pattern cap, set-file name, the set-file digest
from the manifest except for XT and X, whose set files are written at run time and whose digests are logged, and the code
SHA-256 of controls.json). A row decides its set only if it is UNSAT, ALL_REFUTED or SOLVED with no cap_reason. A stratum s
(and T) is complete when every one of its orbit representatives has an UNSAT or ALL_REFUTED deciding row in a used folder
(E16_T, E16_XT, E16_S<s>, E16_X) or a credited Q3 row, no representative has a SOLVED row or rows that conflict across folders, and every
folder used is clean. Statement for a complete stratum: "no scheme of rank at most 23 (freed products may vanish) and support
at most 137 over F keeps exactly the supports of the 17 products of R outside any freed sextuple whose supports in R sum to
s", and for T "... outside any freed sextuple whose orbit contains a sextuple containing one of the seven replaced sets",
each with F the field class of summarize13 over the ALL_REFUTED rows used, the number of representatives resting on Q3's
rows, and the note that the statement rests on uncertified UNSAT answers of one solver (with the second-solver checks of
Section 3; a set closed without cores has no second-solver check of the exhaustion of its enumeration), on the R17
certificates behind the cores, on the core identification of Phase 14, and for the credited sets on the Phase 13 instrument
(G0 checks agreement on a sample; it can detect any mismatch of the final status, SOLVED, UNSAT or ALL_REFUTED, and more
enumerated patterns here than in Q3, not a false UNSAT shared by both instruments). Pattern maps: row and column permutations of the three factors, the cyclic shift of
the factors and the transpose map; products unordered. A stratum that does not complete gets no statement; its decided sets
are reported and carried to a later phase.

Hits: a valid scheme of support at most 137 anywhere is a hit. In T, XT, the strata or X (SOLVED rows, HIT files) the driver
writes results/ALERT_E16_HITS_* or ALERT_E16_SOLVED_* and goes on; in G0, TC or PC it writes an alert and halts. The lead
verifies the scheme with the campaign's exact verifier and the hill's scoring before any claim and reports it at once. A
support-138 scheme off R's pattern in TC or PC is alerted (ALERT_E16_PC_NEW_*) and reported.

The ledger gets entries for the controls (G0, TC, PC), for T (with XT) and for the strata (with X), written from these reports. The
pin entry gives the SHA-256 of this file, p16_driver.sh, summarize16.py, make_sets16.py, snapshot16.py, the three tests and
their outputs, pinned16.sha256 (which the driver checks at start) and, in the Phase 15 tree, r14c.py, r14x.py (and its
Phase 13 copy), core_nogoods.py, run_q14.sh, summarize13.py, summarize14.py, summarize15.py, R.txt, every file of the
library folder (library.json, library_index.json and the 142 pattern files) and controls.json; started16 adds the snapshot and set-file digests at the first start.

Programme rule: if every committed question (G0, TC, PC, T and the strata 30 to 36) ends with no hit, and T and every
stratum 30 to 36 complete, no further rebuild question on R is registered before version 1.3 is published, and the
remaining strata are named in the paper as the next computation. If some do not complete, the paper says which and why
(the undecided sets by reason).

Expected completion. The strata 30 to 34 are expected to complete. T (which reaches s = 37) and the strata 35 and 36 hold
many sets that Q3 found ALL_REFUTED, whose second-solver re-solve took up to 2,548 s of the instrument's 3,600 s in the
pilot; a single time-out leaves T or that stratum without a statement in this phase, and the limit cannot be raised
without changing the instrument (r14c.py's XCORE_TIMEOUT is covered by its code SHA-256). T and the strata 35 and 36 may
therefore not complete, in which case the programme rule above is not reached in this phase; the sets left at the limit
would be the subject of a separately registered closure with a higher limit.

## 6. Not in this phase

The strata 38 to 42 of R at k = 6 (about 3,800 CPU-h at Q3's means, more with this instrument); a closure with a higher
second-solver limit; k = 6 on the support-139 pattern or on library patterns; budget 138
questions at k = 5; library growth beyond support 145; a GPU question.
