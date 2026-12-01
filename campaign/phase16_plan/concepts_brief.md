# Phase 16 options (draft 5, settled after three review rounds; not registered)

* **Author:** sarang
* **Date:** 2026-11-22

## Overview

Phases 13 to 15 ask, for known support patterns P (R's pattern, the support-139 pattern and the 142 library patterns of
support 139 to 145), whether a scheme of rank at most 23 and support at most 137 keeps the supports of 23 - k products of
P. Every completed question is negative: k = 3 and 4 for all 142 library patterns (Phase 14 L3 and L4, ledger 604 and
605), k = 5 for R and the support-139 pattern (Phase 13 with Phase 14 C1 and C2), and so far k = 5 for L000 to L004
(Phase 15 L5, running). This brief lists what Phase 16 could ask once Phase 15 ends, with costs from measured rates, so
that the choice can be reviewed before the node is free.

## Measured rates (node k999, the Phase 14 instrument, 64 workers)

* k = 3, budget 138: 0.47 CPU-h per pattern (1,771 sets; B3, 142 patterns, 65.2 CPU-h).
* k = 4, budget 137: 2.9 CPU-h per pattern (8,855 sets; L4, 413.5 CPU-h).
* k = 5, budget 137: 69 to 106 CPU-h per pattern, mean 88 (33,649 sets; L5, L000 to L003: 101.0, 69.4, 76.2, 105.9).
* k = 6, budget 137, on R: 546 CPU-s per set (Phase 13 Q3: 944 CPU-h for 6,227 of about 100,947 sets), so a full k = 6
  question on one pattern would take about 15,000 CPU-h.
* Library supports: {139: 1, 140: 8, 141: 18, 142: 12, 143: 13, 144: 35, 145: 55}.
* Overlap with R's pattern (ledger 608): most library patterns share 2 to 6 products with any image of R's pattern; 15
  share 18 or more.

## Options

A. **L5 on the 25 library patterns of support 142 and 143** (k = 5, budget 137): about 25 x 88 = 2,200 CPU-h, about
   35 hours at 64 workers. Direct continuation of L5 to the next supports; a statement for each completed pattern.

B. **Library growth, then k = 3 and 4** on patterns of support 146 to 150 from the same exact sources (Phase 10 flip
   components, the Heule-Kauers-Seidl collection) and the GPU walks: L3 and L4 cost about 3.4 CPU-h per pattern, so even
   500 new patterns cost about 1,700 CPU-h. Needs a new library build (collect_candidates.py with a higher cap) and a
   count of available patterns first; a support-137 scheme would have to drop 9 to 13 nonzeros while keeping 19 or 20
   products, which is less likely than near the low-support patterns.

C. **B5: k = 5, budget 138, on the 27 patterns of support 139 to 141**: about 2,400 CPU-h plus the cost of SOLVED sets.
   Finds every support-138 scheme that keeps 18 products of these patterns; a scheme off R's pattern would be a new
   support-138 class and a new start for later neighbourhood questions. The overlap computation predicts R-pattern
   solutions exactly at the 15 patterns with overlap at least 18 (a positive control).

D. **k = 6 sample**: a random sample of 2,000 freed sextuples of L000 at budget 137, about 300 CPU-h. A rate estimate
   only (SAT at the admissibility level, refuted, undecided), not a statement; it would tell whether k = 6 questions are
   worth any larger effort.

## Analysis (first pass, to be challenged)

* Weakest point of A: the evidence so far is uniformly negative near known patterns, and A moves to patterns further from
  137 at the same k; its main value is the extension of a uniform statement, not a high chance of a hit.
* Weakest point of B: patterns of support 146 to 150 are further still; its value is breadth at low cost, and it depends
  on how many such patterns the sources hold.
* Weakest point of C: it targets 138, not 137; its value depends on whether new 138 classes would open new neighbourhoods,
  which Phases 13 to 15 have not seen so far.
* Weakest point of D: a sample gives no statement; it is a planning step.
* The node allowance (96 worker processes) and Phase 13 Q3 and Q4 (32 workers until about 24 November) bound all options;
  Phase 14's C2_Q3 and C2_Q4 take precedence when they start.

## Goals vs. Non-Goals

* **In-Scope Goals:** one registered question (or two small ones) for the 64 worker slots after Phase 15, with a cap and a
  statement rule in the form of Phases 14 and 15.
* **Out-of-Scope Non-Goals:** new solver code; GPU walks (stopped under the futility rule, ledger 595); the strata of
  removed support 38 to 42 of R at k = 6 (a later phase).

## Alternatives Weighed

* Full k = 6 on any pattern: rejected by author, about 15,000 CPU-h per pattern at the measured rate.
* More GPU walks: rejected by author, the registered futility rule stopped them (ledger 595).

## Key Decisions & Staging for Next Steps

* Choose among A to D (or a combination within about 3,000 CPU-h) after review; register it in the form of
  PREREG_phase15.md; reuse the Phase 14 instrument and the Phase 15 driver unchanged where possible.

## Revision after council round 1 (22 November 2026)

Round 1 (three reviewers; scores 6, 5 and 5 out of 10; process/REVIEW_phase16.md) agreed on four points, which change the
recommendation:

1. **Budget 138 dominates 137 for any new k = 5 question.** A freed set with no admissible scheme at budget 138 has none at
   137, and a SOLVED set at 138 is checked for 137 at once; C therefore adds nothing towards 137 once L5 ends, and A should
   be registered at budget 138 (cost to be piloted: admissible patterns are more numerous at 138).
2. **No hit model; Q3's data was not used.** Phase 13 Q3 (R, k = 6, budget 137, random order) has decided 8,478 sextuples
   (22 November, 21:10Z): median 286 CPU-s, mean 570, 90th percentile 1,261, maximum 8,951; by removed support s (the
   support of the six freed products): s = 42: 25 sets, mean 3,612 CPU-s; s = 41: 128, mean 1,948 (11 NOT_EXHAUSTED);
   s = 40: 334, mean 1,655; s = 39: 706, mean 1,214; s = 38: 1,094, mean 911; s <= 35: mean 296 or less, almost all UNSAT.
   Q3 covers about 8 per cent of each stratum. The sets with the most removed support are where the six new products
   have the most room (their total support may reach s - 1) and where the refutations get hard, so they are the natural
   place to look nearest the 138.
3. **Missing option E: k = 6 on R, restricted to a registered stratum.** R's products have supports 7 (ten products), 6 (six),
   5 (four) and 4 (three). Sextuples with removed support at least 40 number 5,880 (s = 42: 210; 41: 1,512; 40: 4,158),
   2,960 orbit representatives under the automorphism group of R's pattern (order 2; 2,094 of removed support 40, 756 of 41,
   110 of 42, computed on the desktop); at Q3's measured means this costs about 1,500 CPU-h
   less the sets Q3 has already decided, and yields a complete statement for the stratum (with the core no-goods of Phase
   14 for the sets Q3 left NOT_EXHAUSTED). Removed support at least 39 would give 7,064 representatives (4,104 more, about 1,400 CPU-h more; corrected in draft 3).
4. **D is superseded by Q3's data**, which already gives the k = 6 rates on R; B needs a count of available patterns and of
   freed sets that pass the counting bound (removed support at least s(P) - 137) before it can be weighed.

Other points to settle before registration: statements are over every field and "keeps the supports" means the kept
products keep exactly their supports (as in Phases 13 to 15); a programme-level stopping rule for rebuild questions; the
schedule (Phase 15 L5 has about 20 patterns left, about 30 hours; Phase 13 Q3 ends at its cap; Phase 14's C2_Q3 and C2_Q4
take precedence); de-duplication against the sets already decided in Q3; and the overlap matrix of library patterns, so that
library questions are not counted as independent evidence.

**Current recommendation (to be reviewed in round 2):** E (R, k = 6, removed support >= 40, budget 137, Phase 14 instrument),
then, if CPU remains within about 3,000 CPU-h, A at budget 138 after a two-pattern pilot.

## Revision after council round 2 (23 November 2026)

Round 2: A GO E (7/10), B GO E gated on a closure pilot (7/10), C GO E with amendments (6.5/10). Agreed changes:

1. **Nested strata, highest removed support first.** E is registered as strata s = 42, 41, 40, 39 of R's freed sextuples,
   run in that order, each with its own statement when complete, until the CPU cap. Cost at Q3's measured means, for the
   representatives Q3 has not decided (22 November, 8,967 Q3 rows):

   | s | representatives | decided by Q3 | open in Q3 | to run | CPU-h | cumulative |
   |---|---|---|---|---|---|---|
   | 42 | 110 | 22 | 3 | 88 | 88 | 88 |
   | 41 | 756 | 119 | 15 | 637 | 361 | 450 |
   | 40 | 2,094 | 351 | 9 | 1,743 | 821 | 1,271 |
   | 39 | 4,104 | 736 | 7 | 3,368 | 1,158 | 2,429 |

   Q3's means by stratum (CPU-s): 42: 3,612 (90th percentile 7,195); 41: 2,042 (4,421); 40: 1,696 (4,014); 39: 1,238
   (2,251). Q3 has 34 NOT_EXHAUSTED or UNDECIDED sets in these strata (cap of 1,000 patterns per set, or the decision
   budget); they are rerun with the core no-goods of Phase 14 and are included in 'to run'.
2. **Orbit reduction checked at no cost.** All 8,967 freed sets of Q3 are the lexicographically smallest member of their
   orbit under the automorphism of R's pattern computed on the desktop (8,967 of 8,967), and no set and its mirror image
   were both decided (about 400 such pairs would be expected without the reduction). The reduction and its convention
   therefore agree between Q3 and E's set list.
3. **Agreement with Q3.** Sets Q3 decided are credited to Q3 and not rerun, except a registered stratified random sample
   of 100 of them (25 per stratum), run first; any verdict that disagrees with Q3 halts the question. This also measures
   the cost of the Phase 14 instrument against Q3's rates before the main run.
4. **Corrected arithmetic and leftovers.** The s >= 39 total is about 2,430 CPU-h for the sets to run, plus about 50 CPU-h
   for the sample; the full orbit-reduced k = 6 question on R would be about 8,000 CPU-h (not 15,000), so E is its
   first stage. D is dropped; C is out (it adds nothing at 137); A at budget 138 needs the summarize14 change for SOLVED
   rows at budget 138 and is not proposed for Phase 16.
5. **What E does not establish.** Removed support measures the room the six new products have (their total support may
   reach s - 1); it is not shown to locate solutions, and a negative result covers 14,076 of 100,947 sextuples (13.9 per
   cent) at s >= 39. Its value is that the sextuples with the most room are closed for R over every field.

Items for the pre-registration: exact statement per stratum ('no scheme of rank at most 23, freed products may vanish,
and support at most 137 over F keeps exactly the supports of the 17 products of R outside a freed sextuple of removed
support s'); per-set caps as in Q3 (1,000 patterns, 14,400 s of decisions); a CPU cap of 3,000 CPU-h; halts on a
disagreement with Q3 or a second-solver disagreement; the schedule after Phase 15 (and Phase 14's C2_Q3 and C2_Q4, which
take precedence); a hit rule as in Phase 15 (verify, then report).

## Revision after the proxy test (23 November 2026)

Round 2 (A, R2-02) asked whether removed support locates solutions, using known transitions. Test, at no node cost: for
each of the 15 library patterns that share at least 18 products with an image of R's pattern (ledger 608), the products of
R that the best map does not match, their supports in R, and the percentile of their total support among all subsets of
R's products of the same size:

| pattern | shared | R's products replaced (supports) | total | percentile |
|---|---|---|---|---|
| L000 | 21 | 4, 5 | 9 | 0.012 |
| L003 | 20 | 5, 5, 6 | 16 | 0.088 |
| L004 | 21 | 4, 5 | 9 | 0.012 |
| L005 | 21 | 4, 5 | 9 | 0.012 |
| L012 | 18 | 4, 5, 5, 5, 6 | 25 | 0.006 |
| L014 | 20 | 4, 5, 5 | 14 | 0.007 |
| L015 | 21 | 4, 5 | 9 | 0.012 |
| L016 | 20 | 5, 5, 6 | 16 | 0.088 |
| L017 | 20 | 5, 5, 6 | 16 | 0.088 |
| L018 | 21 | 4, 5 | 9 | 0.012 |
| L034 | 19 | 4, 4, 5, 5 | 18 | 0.000 |
| L035 | 19 | 4, 4, 5, 5 | 18 | 0.000 |
| L036 | 21 | 4, 5 | 9 | 0.012 |
| L037 | 20 | 4, 5, 5 | 14 | 0.007 |
| L038 | 21 | 4, 5 | 9 | 0.012 |

Every known transition from R to a nearby known pattern (supports 139 to 142) replaces R's lightest products: supports 4 to
6, at the 0 to 9th percentile of total support. None replaces a product of support 7. This is evidence against putting the
high strata first (draft 3) and for the low strata: the neighbours of R that exist differ from it in its light products.

Cost by stratum, ascending (orbit representatives; 'to run' excludes the sets Q3 has decided; CPU-h at Q3's mean per
set for the stratum; the last column is the share of all 100,947 sextuples covered up to that stratum):

   | s | representatives | decided by Q3 | to run | mean CPU-s | CPU-h | cumulative CPU-h | cumulative share (%) |
   |---|---|---|---|---|---|---|---|
   | 27 | 2 | 1 | 1 | 5 | 0 | 0 | 0.0 |
   | 28 | 20 | 3 | 17 | 9 | 0 | 0 | 0.0 |
   | 29 | 98 | 24 | 74 | 19 | 0 | 0 | 0.2 |
   | 30 | 337 | 69 | 268 | 30 | 2 | 3 | 0.9 |
   | 31 | 934 | 173 | 761 | 47 | 10 | 13 | 2.7 |
   | 32 | 2,018 | 355 | 1,663 | 78 | 36 | 49 | 6.7 |
   | 33 | 3,770 | 647 | 3,123 | 118 | 103 | 152 | 14.2 |
   | 34 | 5,752 | 1,037 | 4,715 | 198 | 259 | 411 | 25.5 |
   | 35 | 7,598 | 1,359 | 6,239 | 302 | 523 | 934 | 40.6 |
   | 36 | 8,571 | 1,488 | 7,083 | 433 | 851 | 1,785 | 57.5 |
   | 37 | 7,962 | 1,382 | 6,580 | 625 | 1,142 | 2,927 | 73.3 |
   | 38 | 6,475 | 1,157 | 5,318 | 926 | 1,368 | 4,295 | 86.1 |
   | 39 | 4,104 | 736 | 3,368 | 1,238 | 1,158 | 5,453 | 94.2 |
   | 40 | 2,094 | 351 | 1,743 | 1,696 | 821 | 6,274 | 98.3 |
   | 41 | 756 | 119 | 637 | 2,042 | 361 | 6,635 | 99.8 |
   | 42 | 110 | 22 | 88 | 3,612 | 88 | 6,724 | 100.0 |

**Recommendation (draft 4, for round 3):** E-up: R, k = 6, budget 137, strata of removed support in ascending order from
27, each with a statement when complete, until a cap of 3,000 CPU-h; expected to complete s <= 37 (about 73 per cent of
R's sextuples, about 2,930 CPU-h for the sets Q3 has not decided). The strata 38 to 42 (about 3,800 CPU-h) would then
complete k = 6 on R in a later phase; the full orbit-reduced question costs about 8,150 CPU-h at Q3's means, about 6,720
for the sets not yet decided. The agreement sample (100 Q3-decided sets, stratified) and the halting rules of draft 3 stay.

## Settled plan after round 3 (23 November 2026)

Phase 16 = E-up on R at k = 6, budget 137, in this order: (0) controls: an agreement sample of Q3-decided sets over the
strata s <= 37 with mirror images of some of them (identical verdicts required), and a positive control at k = 6 (scheme
L034, budget 138, freed sextuples containing its four products outside R's pattern, {1, 2, 11, 13}; each must be SOLVED
on R's pattern); (1) block T: every orbit representative of a sextuple containing one of the seven replaced sets of the
known transitions (11,806 representatives, all with s <= 37; 2,098 decided by Q3; about 610 CPU-h); (2) the strata s = 27
to 36 in ascending order, each with a statement when every representative of the stratum is decided (by Q3, T or the
stratum run); (3) stratum 37 only if the projection from the measured rate fits the remaining cap. Cap 3,000 CPU-h.
The rationale is coverage per CPU-hour (strata s <= 36 hold 57.5 per cent of R's sextuples for about 1,785 CPU-h at Q3's
means); the proxy test is weak evidence (seven distinct replaced sets, upward neighbours only, a flip-built library capped
at 145). Programme rule: if the committed strata end with no hit and no undecided set, no further rebuild question on R
is registered before version 1.3 is published, and the strata 37 (if not run) to 42 are named in the paper as the next
computation.
