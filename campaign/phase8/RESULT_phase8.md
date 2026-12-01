# RESULT — Phase 8 (28 October 2026): how many 138s there are, and how isolated the 138 is
<!-- phase8-2026-10-28 -->

Code `phase8/code/`, outputs `phase8/results/` (`phase8_summary.json`, `inventory138.json`, `isolation_series.json`,
`f3orbit_*.json`), run folders `phase8/runs/`, logs `phase8/logs/`. New scheme files: `data/schemes/s138_variantA_exact.txt`,
`s138_variantB_exact.txt` (+ hill-format `*_solution.json`), each verified against all 729 Brent identities over Q.

## 1. How many 138s we hold
A scan of every scheme-like file under `Documents/mm3x3-sweeps` (5,879 candidates, 1,533 distinct
contents) found 71 files with support ≤ 138: 25 exact rank-23 files, 22 mod-3, 16 mod-5 and 1 mod-7 files (the rest are the rank-27 schoolbook).  Nothing has support ≤ 137.

| exact 138 | origin | relation to the reference R |
|---|---|---|
| **R** (`best138_solution.json`, 21 files) | inherited | — |
| g_maxsat_m4, g_rc2_m4 | phase-5 S1 gates (re-completion of 4 products + lift) | diagonal-gauge copies of R (X, Y, Z diagonal with entries ±2^k) |
| **A** (= gate g_inc_m4) | phase-5 S1 gate | **not** equivalent to R |
| **B** (= gate g_maxsat_m3) | phase-5 S1 gate | **not** equivalent to R or A |

All mod-3/5/7 files are reductions or relabelled frames of R.  **Answer: three exact 138s (R, A, B), pairwise inequivalent under every gauge tested below, one scheme mod 3.**

> Correction (1 and 2 November 2026). A and B are not two schemes: a symmetry of the problem that pairs their products differently from their common mod-3 image, and so lies outside these tests (a slot permutation followed by permutation and diagonal changes of basis), carries A onto B product for product (kernel-checked, theorem Mm3x3.Equivalence.A_equiv_B in campaign/lean/mm3x3_lean_verification). The 138s in hand are two schemes up to symmetry, R and A, and R and A are inequivalent under the full symmetry group over the rationals and every extension field (reverification/gl_equivalence). On R's support pattern the dyadic schemes are exactly R, A and B for every bound on the exponents (reverification/dyadic). See ERRATA.md. <!-- correction p8-answer -->

> Note (3 November 2026, Phase 9). The count of two holds for coefficients in Z[1/2]. Over the rationals the schemes with R's support pattern form a one-parameter family S(v), v not 0 or 1/2, with infinitely many classes up to symmetry indexed by j(v) = v^2/(2v - 1); R is S(1) and A and B are equivalent to S(1/4) and S(-1/2), the only dyadic members. See phase9_more138/RESULT_phase9_more138.md and ERRATA.md Section 6. <!-- note p9-count -->

A and B have exactly R's support pattern, rank profile (15 × (1,1,1), 4 × (1,1,2), 4 × (2,2,2)) and reduction mod 3; after the best alignment by symmetries each differs from R by a factor 2 in 22 coefficients, and their sign invariants differ from R's.  Inequivalence was tested in two ways: (i) no signed permutation of indices with any rational diagonal gauge and any of the six slot symmetries maps R to A or B; (ii) for every slot symmetry compatible with the pattern, the linear conditions for a gauge X, Y, Z ∈ GL₃(Q) that respects the product correspondence given by their common mod-3 image have a one-dimensional solution for X and Z but **none for Y**.  A gauge inducing a different product correspondence is not excluded by this test.

**Complete enumeration on the pattern.** All exact schemes with R's support pattern whose coefficients are ±2^k, |k| ≤ S after normalisation, were enumerated by CP-SAT with the per-product scalings and the diagonal torus fixed loss-free (unimodular choice of 6 coordinates), and every solution re-verified over Q:

| S | solutions | classes | mod-3 images | time |
|---|---|---|---|---|
| 3 | 2 | 2 | 1 | 2.3 s |
| 4 | 2 | 2 | 1 | 10.2 s |
| 5 | 3 | 3 | 1 | 32.4 s |
| 6 | 3 | 3 | 1 | 76.9 s |
| 7 | 3 | 3 | 1 | 167.0 s |
| 8 | 3 | 3 | 1 | 292.5 s |

The count saturates at **3 = {R, A, B}** for S = 5…8 (coefficients 1/256 … 256).  Each of R, A, B has a one-dimensional non-trivial tangent space (Jacobian rank 85 on 138 nonzeros, trivial orbit 52), so each lies on a real one-parameter family of support-138 schemes (phase 2 traced R's); on this pattern only these three family points are dyadic.  For comparison the 139 patterns carry many dyadic points (|k| ≤ 3):

| 139 pattern | dyadic schemes (up to product scaling and diagonal gauge) | mod-3 images |
|---|---|---|
| smirnov | 1400 | 8 |
| laneA | 1624 | 8 |
| c235e | 1624 | 8 |
| classD | 824 | 8 |

## 2. The 138 is an isolated minimum everywhere we can look
**Gauge orbit over F₃ (complete).** For each scheme the support of every frame (A, B, C) ∈ PGL₃(F₃)³ (5,616³ = 1.77·10¹¹ frames) was evaluated exactly with separable lookup tables (`f3orbit.py`; table entries checked against direct transforms).  R, Smirnov, Lane A, c235e and class D all attain their own support (138 / 139) as the minimum, at exactly 13,824 frames = the signed-permutation (monomial) frames.  For R no other frame has support ≤ 146 (second run with threshold 146), for the 139s none ≤ 141.  This replaces the earlier, unpackaged claim that basis change cannot sparsify these schemes with a reproducible computation.

**Flip components of R over five fields and over Z[1/2].** Exhaustive BFS (`bfsp.c`, calibrated against the phase-6 census: 233 / 769 / 2,563 states reproduced exactly):

| ring | caps run | largest component | support-138 states |
|---|---|---|---|
| F11 | 144, 146, 148 | 55,411 at cap 148 (CLOSED) | 1 |
| F13 | 144, 146 | 21,553 at cap 146 (CLOSED) | 1 |
| F3 | 140, 142, 144, 146, 148, 150, 152, 154, 156, 158 | 968 at cap 158 (CLOSED) | 1 |
| F5 | 138, 139, 140, 141, 142, 144, 146, 148, 150, 152, 154, 156, 158 | 26,397 at cap 158 (CLOSED) | 1 |
| F7 | 138, 139, 140, 141, 142, 144, 146, 148, 150, 152, 154, 156 | 184,312 at cap 156 (CLOSED) | 1 |
| Z[1/2] (grid 1/16) | 141, 142 | 45,067 at cap 142 (CLOSED) | 1 |
| Z[1/2] (grid 1/32) | 141, 142 | 80,065 at cap 142 (CLOSED) | 1 |
| Z[1/2] (grid 1/8, |x|<=8) | 138, 139, 140, 141, 142, 143, 144 | 25,411 at cap 144 (CLOSED) | 1 |
| Z[1/2] variant A | 139, 140, 141, 142, 143 | 62,833 at cap 143 (CLOSED) | 1 |
| Z[1/2] variant B | 139, 140, 141, 142, 143 | 53,821 at cap 143 (CLOSED) | 1 |

Over F₃ the capped component grows only from 952 to 968 states between caps 156 and 158.  A and B have their own exact components (closed at cap 143: 62,833 and 53,821 states), each again with a single 138.  Rank-24 excursions (`flipbfs_exc.c`, depth 1) from R mod 3 enlarge the home set only to 1,951 states at caps 158/156 (1.66·10⁸ excursions at the top cap): still one 138, nothing ≤ 137.  The four 139 classes have identical mod-5 and mod-7 component sizes and histograms (221 / 4,805 and 409 / 14,817 at caps 143 / 147), one 139 each.

> Re-verified (3 November 2026). An independent implementation in compiled Lean (reverification/phase8_bfs in the repository) reproduces every count of the Z[1/2] table above and of the excursion ladder, counter by counter, and Smirnov's component at cap 144 of Phase 6. The runs dy138_cap138 to dy138_cap144 started from phase5/M5_dyadic/s138_exact.txt, which equals R row for row; schemes/s138_num8.txt holds eight times the coefficients of R and is rejected by the program. <!-- correction p8-bfs-reverified -->


**Sub-pattern searches (complete in their space).** No scheme with support inside the pattern of R, A or B and dyadic coefficients (|k| ≤ 4) has support ≤ 137; none inside the patterns of Smirnov, c235e or class D has support ≤ 138 (CP-SAT INFEASIBLE in < 1 s; positive controls at the schemes' own supports solved to proven optimality).  Lane A's instance was not decided in 400 s.

| start pattern | budget | status | time |
|---|---|---|---|
| 138ref | 137 | INFEASIBLE | 0.7 s |
| 138A | 137 | INFEASIBLE | 0.6 s |
| 138B | 137 | INFEASIBLE | 0.6 s |
| smirnov | 138 | INFEASIBLE | 0.6 s |
| laneA | 138 | UNKNOWN | 400.0 s |
| c235e | 138 | INFEASIBLE | 0.6 s |
| classD | 138 | INFEASIBLE | 0.7 s |
| gate138 | 138 | OPTIMAL | 2.1 s |
| gatesmirnov | 139 | OPTIMAL | 1.0 s |

**Mod-3 basins of all dyadic 139s.** The 30 distinct mod-3 images of the dyadic schemes on the four 139 patterns all have the same mod-3 component as Smirnov at cap 150 (2,563 states, floor 139): no new route to 138.

## 3. Methods that reach a 138, and what was tried this phase
Reach a 138: (1) Smirnov-core planted capped walk mod 3 + Hensel lift (inherited; R); (2) mod-3 SAT re-completion + rational lifting (phase-5 gates; A and B — recognised only now as distinct schemes); (3) complete dyadic enumeration on the pattern (this phase; R, A, B, and nothing else); (4) exact flip moves from inside R's component.  New this phase without a new 138: F₃ gauge-orbit scan, flip BFS over F₅–F₁₃, wide-grid Z[1/2] BFS, excursion ladder from R, sub-pattern searches, basins of 30 new mod-3 139 images.  A hybrid dyadic rebuild (m products free, the rest pattern-fixed with free dyadic values) was too slow for CP-SAT (UNKNOWN at 120 s even for m = 1 at budget 137) and is not used as evidence.

## 4. Reading
Everything that can be enumerated says the same thing: the support-138 schemes we know are R and its two dyadic siblings A and B, all three with the same mod-3 image, and that mod-3 scheme is an isolated minimum — in its F₃ gauge orbit, in the flip graphs over F₃, F₅, F₇, F₁₁, F₁₃ and Z[1/2], under rank-24 excursions, and inside its own support pattern.  A support-137 scheme, if it exists, is not a local modification of these objects in any of the senses tested; together with Proposition 7.1 it must either be non-2-integral with a different mod-3 image, or reduce to an F₂ class outside every published collection.

> Correction (1 and 2 November 2026): two schemes up to symmetry, R and A, with B a copy of A; see ERRATA.md. <!-- correction p8-reading -->

> Note (3 November 2026, Phase 9): over the rationals there are infinitely many classes of support 138, all on R's support pattern; see phase9_more138/RESULT_phase9_more138.md. <!-- note p9-reading -->

