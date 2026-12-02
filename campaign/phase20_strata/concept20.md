# Phase 20 concept note: finishing the k = 6 rebuild of R (strata 37 to 42)

Date: 1 December 2026. Project: sparse rank-23 schemes for 3x3 matrix multiplication (support = number of non-zero
coefficients over the three factor matrices). Best known support 138 (scheme R and about 62 classes on R's support
pattern); goal: a scheme of support at most 137. Rank 22 over the integers is impossible (published result), so only
rank 23 matters.

## What exists

- Phases 13 (Q3), 16 and 17 ran the "k = 6 rebuild" of R: keep the supports of 17 of R's 23 products exactly, free the other
  six (they may take any support or vanish), ask a SAT-based instrument (r14c.py over r14x.py, the Phase 14 instrument) for a
  scheme of rank at most 23 and total support at most 137 over every field. Each freed sextuple is one "set"; sets are
  taken up to R's symmetry group (50,601 orbit representatives). A set's answer is UNSAT (no support pattern works),
  ALL_REFUTED (every candidate pattern enumerated and refuted by cores, re-solved by a second solver), SOLVED (a hit), or
  UNDECIDED / NOT_EXHAUSTED at a limit.
- Sets are grouped by s = the sum of R's supports of the six freed products (strata 27 to 42). The new six products must
  then have total support at most s - 1. Larger s = more slack but larger, slower instances.
- Status (Phase 17 report of 28 Nov 2026, files in the repository folder campaign/phase17_closure/results/ and
  campaign/phase16_r6/): block T and strata 27 to 36 complete, no hit. Strata 37 to 42 incomplete; sets with no row:
  S37 5,265 (of 7,962), S38 4,623 (of 6,475), S39 2,904 (of 4,104), S40 1,522 (of 2,094), S41 570 (of 756),
  S42 80 (of 110); total 14,964. The decided ones came from Phase 13's sample or block T.
- Measured CPU per set in Phase 16 (64 shards, decision limits 900 s per step, 14,400 s per set, pattern cap 1,000):
  S33 0.054 h, S34 0.096 h, S35 0.125 h, S36 0.189 h; time-outs (UNDECIDED): S35 2 of 3,811, S36 37 of 4,927.
  ALL_REFUTED sets cost 3 to 5 times an UNSAT set (second-solver re-solve). Phase 17 reran 120 time-out sets at raised
  limits (12 h); all became ALL_REFUTED at 1.2 to 2.5 CPU-h each.
- Node: one 208-CPU machine shared with other work; our standing bound is 96 processes at nice 19. Phase 18's census and
  other jobs may be running.

## Proposed Phase 20

Run the 14,964 remaining representatives of strata 37 to 42 with the pinned instrument at Phase 16's limits (one folder per
stratum, as Phase 16), then a closure pass at pattern cap 5,000 for NOT_EXHAUSTED rows, then a Phase 17-style rerun of the
time-out rows at the raised limits. Report per stratum as Phase 16/17 do. Outcome A: a hit (support <= 137), verified
exactly. Outcome B: all strata complete, giving "no scheme of rank <= 23 and support <= 137 over any field keeps 17
product supports of R's pattern" (the full k = 6 statement around R's pattern, which covers all classes on that pattern).

Rough cost: per-set cost grew by a factor of about 1.3 to 1.8 per stratum from S33 to S36. At 1.55 per stratum:
S37 about 1,500 CPU-h, S38 2,100, S39 2,000, S40 1,700, S41 1,000, S42 200; total about 8,500 CPU-h (range perhaps
5,000 to 15,000), i.e. 4 to 6 days of wall time at 64 to 90 processes.

## Open choices

1. Order: ascending s (Phase 16's order, cheapest first, completes strata one by one) or descending s (S42 and S41 are
   small and have the most slack, so a hit, if one exists, might be likelier per set there) or a mixed order.
2. Cap and stopping: one phase cap (for example 10,000 CPU-h) with per-stratum gates, versus a smaller first cap with a
   registered continuation.
3. Whether to also try to complete Phase 17's unmet programme rule (V1 checked only 4 of 7 second-solver-class sets) by
   rerunning the three undecided V1 sets at higher limits, so that the closures of the second-solver class count.
4. Whether the time is better spent on something else entirely (for example rebuilds around other near-best schemes, or
   split moves for the Phase 19 theorem).
