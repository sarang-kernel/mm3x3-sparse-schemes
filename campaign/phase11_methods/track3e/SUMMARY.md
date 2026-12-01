# Phase 11 sub-method track 3e: configurations of the strict continuous/numerical algorithms T21-T30 (4 November 2026)

Fragment: phase11_methods/fragments/track3_T21_T30.jsonl (28 lines: 14 registrations, 14 results; UTF-8, no BOM).
Code: phase11_methods/track3e/ (t3lib.py shared kernel, t3run.py configurations, t3psworker.py pattern-solver worker,
t3queue.py sequential driver, t3after.py, t3smoke.py development smoke test; run records out/<id>.json and out/<id>.log).
Each configuration: registration line, then positive control (3-5 min, the configuration's own parameters), then scored run
(12-13 min), one process at a time, BLAS threads 1; total wall per configuration 17.0-17.4 min.

Main change: exact landing land2 hands the support pattern of a numerical solution to the Phase-10 exact pattern solver
(pattern_solver.solve_pattern), falling back to the slice-2 library and a zero-snap boundary walk. With it the three controls
that failed in slice 2 (T25, T27, T29) pass, and every control landing in all 13 passing controls went by the
pattern-solver route except one (T23.c1, s2lib zero-snap).

Result: no scheme of support <= 138 and no rank-22 scheme. All scored landings were support 139 (one 140) with pattern
invariants equal to an allowed start's (sorted factor-weight triples plus cell term-count histogram, invariant under
product order, slot maps and basis permutations), so none was saved; no file was written to P11/schemes.

| id | parent | control | outcome | best support (scored) | CPU s |
|---|---|---|---|---|---|
| T25.c1 | T25 | pass | timeout | - | 819.1 |
| T27.c1 | T27 | pass | best_support_139 | 139 | 841.1 |
| T29.c1 | T29 | pass | best_support_139 | 139 | 779.4 |
| T24.c1 | T24 | pass | best_support_139 | 139 | 820.2 |
| T26.c1 | T26 | pass | timeout | - | 827.5 |
| T21.c1 | T21 | pass | timeout | - | 862.1 |
| T22.c1 | T22 | pass | best_support_139 | 139 | 858.8 |
| T23.c1 | T23 | pass | timeout | - | 939.6 |
| T26.c2 | T26 | pass | timeout | - | 925.0 |
| T28.c1 | T28 | pass | timeout | - | 920.1 |
| T30.c1 | T30 | pass | timeout | - | 936.2 |
| T27.c2 | T27 | FAIL | control_failed | - | 932.5 |
| T29.c2 | T29 | pass | timeout | - | 934.9 |
| T30.c2 | T30 | pass | timeout | - | 936.4 |

Not run: T25.c2 (admissibility-aware drop sampler) was implemented and abandoned before registration, because in development
every single-coordinate drop from an allowed pattern (smirnov139 and 8 collection schemes of support 146-160) forced, through
the one-term-zero-cell closure, the loss of a target cell or of a whole factor, so the sampler produced no pattern; T27.c2
took its slot. All negatives are samples within 12-13 min budgets, not exhaustive scans.
