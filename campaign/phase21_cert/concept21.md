# Phase 21 concept note: the certificate route for strata 39 to 42 (k = 6 rebuild of R)

Date: 2 December 2026. Project: sparse rank-23 schemes for 3x3 matrix multiplication (support = number of non-zero
coefficients over the three factor matrices). Best known support 138 (scheme R and about 62 classes on R's support
pattern); goal: a scheme of support at most 137. Rank 22 over the integers is impossible (published result), so only
rank 23 matters.

## What exists

- The k = 6 rebuild of R keeps exactly the supports of 17 of R's 23 products and frees six (they may take any support or
  vanish). Each freed sextuple is a "set" (50,601 representatives up to R's symmetry of order 2), grouped by s, the sum of
  R's supports of the six freed products (strata 27 to 42; the six new products must have total support at most s - 1).
  Strata 27 to 36 and block T are complete with no hit (ledger 627). Phase 20 (PREREG_phase20.md, pinned in ledger 633)
  started on 2 December 09:52Z and is deciding s = 37 and 38 (9,888 sets) with the Phase 17 instrument at 64 processes; its
  threshold-control block is nearly done. 35,637 decided representatives so far, no hit.
- The instrument (r14c.py over r14x.py, code SHA-256 d173a4bf...): per set, a cegar child (CaDiCaL 1.5.3 through PySAT,
  incremental) enumerates support patterns of the freed products within the budget; each pattern is refuted by an exact
  "R17" certificate whose core becomes a clause blocking every pattern that contains it, or is kept as a residual pattern;
  the child ends EXHAUSTED (no pattern left), CAP (pattern cap) or TIME (12 h). A set with no pattern at all is UNSAT
  (one solver, uncertified). A set closed with cores is re-solved by a second solver (glucose4, 12 h limit; "the
  core-closed formula": the pattern formula, the core clauses and the residual no-goods); its residual patterns are then
  decided by the R17 and pattern-solver steps (900 s each, 4 h per set). Status ALL_REFUTED if all patterns are refuted.
- Sets left in s = 39 to 42 without a deciding row: 2,904, 1,522, 570 and 80 (5,076; of these 22, 28, 30 and 5 are known
  hard). Phase 13's Q3 sample there (Phase 13 instrument): ALL_REFUTED shares 16, 18, 35 and 29 %; undecided or
  not-exhausted shares about 2, 5, 14 and 14 %; UNSAT mean CPU 1,104, 1,468, 1,570, 2,207 s; ALL_REFUTED mean 1,927,
  2,443, 2,424, 4,831 s. With the Phase 20 instrument V1 decided only 4 of 11 hard sets of s = 39 to 42 at 12 h: the
  glucose4 re-solve times out.
- Certificate pilot of Phase 20 (ledger 634, PASS, 29.1 CPU-h): rerun the cegar child, write the core-closed formula as
  DIMACS (clause multiset equal to what second_solver passes to glucose4), solve with CaDiCaL 3.1.0 with LRAT output,
  check with lrat-check (drat-trim repository). All 7 of V1's undecided sets UNSAT with verified proofs (2.0 to 3.4 CPU-h
  each, all steps), all 10 closed controls UNSAT and verified, 3 SAT controls SAT. Per set: CaDiCaL time 0.9 to 1.2 x the
  cegar time; check 3 to 5 % of the solve; proofs 2.5 to 15 GB (about 1 GB per 450 s of solve), deleted after the check.
  Formulas are small (about 5,600 variables, 35,000 clauses, 1 to 16 cores, no residual patterns in all 17 sets).
- By Phase 20's registered rule, the pass means Phase 21 registers the certificate route for S39 to S42 and for Phase
  20's undecided sets. If S39 to S42 complete with no hit, together with strata 27 to 38 this would give the full k = 6
  statement around R's pattern (all classes on that pattern).
- Node: 208 CPUs, 1.8 TB memory, /ephemeral 5.2 TB free. Our bound: 96 compute processes at nice 19. Phase 20 holds 64
  until it ends (projected about 6,500 CPU-h in total, so several more days); 32 are free meanwhile. Phase 20's driver
  checks before each block that our processes number at most 96 - 64.

## Proposed Phase 21

A new driver, cert21, that runs each set of S39 to S42 once through the pinned instrument copy with one change: where
r14c would start the glucose4 second solver, it writes the core-closed formula and certifies it (CaDiCaL 3.1.0 with
LRAT, lrat-check), then continues exactly as r14c (residual decisions, status). Everything else (cegar child, R17
certificates, limits) is the pinned copy, unchanged. Controls: threshold sets at budget 138 that must be SOLVED, credited
Q3 sets that must agree, a calibration sample per stratum for the projection. Then Phase 20's undecided sets by the same
route when Phase 20 ends.

Rough cost (two-class model from Q3's means; UNSAT rows 1.4 x Q3; ALL_REFUTED cegar part a quarter of Phase 20's default
5 x Q3, certificate 2.15 x cegar; undecided sets at 6 to 12 h): without certifying the zero-pattern UNSAT sets about
4,900 to 6,100 CPU-h (S39 2,000 to 2,300, S40 1,600 to 2,000, S41 1,000 to 1,500, S42 190 to 260); certifying every
set's final formula about 6,800 to 8,100 CPU-h. The Phase 20 instrument on the same sets, by the same model, would cost
about 8,100 CPU-h and leave the hard tail undecided. At 32 processes for about 4 days and then up to 96, roughly 5 to 7
days of wall time.

## Open choices

1. Certify every set's final formula (the zero-pattern UNSAT sets too, about 40 % more CPU, giving the only fully
   certified strata of the campaign), or certify only where r14c uses a second solver, with an audit sample of the UNSAT
   sets certified.
2. Scheduling beside Phase 20: a fixed 32 processes until Phase 20 ends and then more, or a pool that starts a set only
   when our process count allows; how to keep Phase 20's block-start check satisfied.
3. Order and scope: descending s (S42 first: fewest sets, most slack per set) or ascending; when Phase 20's undecided
   sets are run; whether S39 to S42's known-hard sets go first (they are what the route was piloted on).
4. Cap and gates: one cap (for example 7,000 CPU-h) with a calibration-based projection gate before each stratum and an
   amendment band, or a smaller first cap with a registered continuation.
5. Limits: CaDiCaL 24 h and check 48 h as in the pilot, or a lower solve limit for throughput; the disk budget for proofs
   at up to 96 running sets.
6. Whether the time is better spent elsewhere (the k = 6 line has no hit in 35,637 sets; Phase 20's programme rule
   recommends ending the rebuild line around R after S38 unless the route for S39 to S42 is cheap).
