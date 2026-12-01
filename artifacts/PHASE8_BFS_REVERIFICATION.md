# Flip-graph searches over Z[1/2] and the excursion ladder: independent re-implementation

Written 3 November 2026.  Trust level N (compiled Lean code written for the re-verification, independent of the study's
programs), with a re-execution of the original programs alongside.

## What was checked

Phase 8 (RESULT_phase8.md, Section 2) and Phase 6 (RESULT_phase6.md) reported exhaustive breadth-first searches of flip
components that the Lean pass of 1 November did not re-implement:

1. the flip component of the 138 R over Z[1/2] on the grid 1/8 with numerators bounded by 64 (|x| <= 8), caps 138 to 144;
2. the same on the grids 1/16 (numerators bounded by 512) and 1/32 (bounded by 2048), caps 141 and 142;
3. the components of the 138s A and B on the grid 1/8, caps 139 to 143;
4. the component of Smirnov's 139 on the grid 1/8, cap 144 (Phase 6);
5. the excursion ladder modulo 3: the rank-23 home set of R reachable by flips and by rank-24 excursions of depth 1, for
   the six pairs of caps 146/144, 148/146, 150/148, 153/151, 156/154 and 158/156.

## How

Two Lean modules of the verification project implement the move sets from the documented semantics of the original
C programs, not by translating their code:

* `Mm3x3Verify/FlipDy.lean` (command `bfsdy FILE DEN CAPN CAP`) for the original phase8/code/bfsdy.c and its parent,
  phase5 flipbfs_dy.c, used for Smirnov's run;
* `Mm3x3Verify/ExcBfs.lean` (command `excbfs NAME CAP CAP24 DEPTH TS THREADS`) for phase6/flipbfs_exc.c.

Over Z[1/2] the grid is a condition on the stored numerators, so the move set depends on which representative of a
state was stored.  The definition of the component is therefore procedural.  The Lean program keeps the representative
enqueued first and expands states in the original order (products, slot, orientation, multiplier), as the original
does.  Two differences are deliberate.

* States are identified by an exact canonical form (each product in primitive integer form, the products sorted)
  stored in full; the originals stored 64-bit hashes.
* All arithmetic is exact; the originals use C `long`, which is 32 bits on Windows.  In the 1/32 grid with
  numerators up to 2048, the original state hash multiplies three numerators and can exceed 32 bits.

Modulo 3 every rescaling of a product is itself a move, so the excursion search does not depend on representatives.
Its counters are sums over home states, so home states of a layer are expanded in parallel and merged in queue order.

## Result

All 28 runs agree with the original records in every reported counter: closure, number of states, edges, over-cap
moves, grid rejections or excursions tested and returned, rank drops, least support of a new state, and the full
support histogram (`comparison.tsv`, `comparison.json`).  In particular:

* every component of R, A and B contains exactly one state of support 138, its start, and no state below 138; the
  largest are 80,065 states (grid 1/32, cap 142), 45,067 (grid 1/16, cap 142), 25,411 (grid 1/8, cap 144),
  62,833 (A, cap 143) and 53,821 (B, cap 143), all closed;
* Smirnov's component at cap 144 is closed with 900,515 states and 12,334,474 edges, its least support is 139 (the
  start) and no state has support 138 or less;
* the excursion ladder closes at 281, 716, 1,226, 1,719, 1,917 and 1,951 home states, with 165,896,694 excursions
  tested at the top pair of caps, one state of support 138 and none of support 137 or less.

The possible 32-bit overflow of the original hash did not change any count.

## Findings on the records

* `campaign/phase8/schemes/s138_num8.txt` holds the coefficients of R multiplied by 8; the original program rejects it
  as a start ("bad start").  The Phase 8 runs dy138_cap138 to dy138_cap144 match the start
  `campaign/phase5/M5_dyadic/s138_exact.txt`, whose rows equal those of the kernel-checked scheme R in the same order,
  so that file is the start of record.

## Re-execution of the original programs

`rerun_original.py` ran the original binaries again on the same inputs for the 27 runs of Phase 8
(`rerun_original/results.jsonl`); Smirnov's run of Phase 6 was not re-executed.  `rerun_original/comparison.json` compares
the final result lines of each run (the line with every counter and the support histogram) with the record: all 27 are
identical apart from the reported time.  The progress lines of the logs were not kept by the re-execution and were not
compared.

## Files

* `runs.json`: the runs, start files and parameters.
* `run_lean.py`: runs the Lean commands (binary copy `reverification/bin/mm3x3verify_bfs.exe`, built from the Lean
  project); results in `lean_results/`.
* `rerun_original.py`: re-executes the original binaries; results in `rerun_original/`.
* `comparison.json`, `comparison.tsv`: the Lean result of every run beside the original record.
