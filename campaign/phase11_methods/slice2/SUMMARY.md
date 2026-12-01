# Phase 11 strict track, slice 2 (continuous and numerical, T21 to T30), 4 November 2026

Fragment: phase11_methods/fragments/slice2.jsonl (37 lines: 10 registrations, 10 results, 8 amendments, 9 corrections). Code: phase11_methods/slice2/
(s2lib.py shared kernel and exact landing; one script per method; run records in slice2/out/). Every saved scheme (P11/schemes/T2x_n.json, T30_n.json; 22 files)
was re-checked with the P11/verify.py command line: all valid, rank 23, support 139, and all are re-finds of known classes (21 product-for-product equal to a start
139 class, T24_1 a gauge image of smirnov139). No scheme of support <=138 and no rank-22 scheme was found by any method; points 0.

| id | algorithm | control | outcome | best support (scored) | CPU s |
|---|---|---|---|---|---|
| T21 | Iterative hard thresholding ALS (IHT-ALS) | pass | timeout | - | 414.4 |
| T22 | ADMM on the l1-penalised Brent least-squares problem (x = z splitting; | pass | timeout | - | 381.4 |
| T23 | Group-lasso FISTA on whole products (rank-22 attempt) | pass | timeout | - | 314.6 |
| T24 | CMA-ES over GL3(R)^3 gauge parameters (27 reals, X=I+A, Y=I+B, Z=I+C)  | pass | timeout | - | 699.2 |
| T25 | Random-pattern Levenberg-Marquardt | FAIL | control_failed | - | 521.4 |
| T26 | Path tracking on pattern varieties towards coordinate vanishing | pass | timeout | - | 793.0 |
| T27 | Augmented Lagrangian on an MPCC (complementarity) formulation of the s | FAIL | control_failed | - | 850.0 |
| T28 | Difference-of-convex programming (DCA) for the l0 constraint via the t | pass | timeout | - | 853.5 |
| T29 | Log-barrier interior-point method on reweighted l1 | FAIL | control_failed | - | 627.5 |
| T30 | Frank-Wolfe (fully corrective conditional gradient) over sparse ternar | pass | best_support_139 | 139 | 758.6 |

Common observations. The sparse-optimisation methods T21, T22, T27, T28 and T29 all reached residual zero at the 139 rung from perturbed starts, and their best
residual at the 138 rung was 3e-7 to 1.1e-6, never zero; the 137 rung was never reached numerically. T23 found no exact rank-22 scheme (best rank-22 refit residual
2.1e-5 with growing coefficients). T25 solved 124 of 31,371 sampled 137-coordinate patterns by LM without reaching zero. T24 and T26 did not reduce the support of
any allowed input in their scored runs (T26 reached only unraised starts; a schedule weakness). Controls failed for T25, T27 and T29 in the exact-landing stage:
those methods reach residual zero on the 139 pattern at points displaced along its non-toric modulus, which the rounding heuristics could not recognise. The machine
was fully loaded throughout (roughly a third of one core per process), so all sample sizes are small; the negatives are provisional, not exhaustive.
Input not used: nothing from R or its derivatives was read (s2lib.allowed() restricts reads to P11/starts and hks_all.npy).
