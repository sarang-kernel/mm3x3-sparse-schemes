# Three new methods tried (Oct 8 2026): column generation, recombination MIP, mod-5 rank-22 flip walks

All code is in `cg/` (price.c, recomb_mip.py) and `flipgfp.c`. Coefficient convention: T = sum_{x,y,z} A[x,y] B[y,z] C[z,x]. It reproduces Smirnov's 139 and the schoolbook scheme exactly over Z.

## 1. Column generation with exact pricing over all ternary products
**Pricer (price.c).** Enumerates every (u,v) in ({-1,0,1}^9)^2 up to sign (9841 × 9841 ≈ 97M pairs). For each pair the optimal w is set entry by entry: w_k = sign(g_k) where |g_k| exceeds the per-entry cost. This makes the pricing exact. Runtime is 3–6 s on 3 CPU cores; no GPU is needed.
Calibration passed:
- the reported reduced cost matches an independent numpy recomputation;
- the exact minimum lies below the best of 300k random samples (rank mode −131.20 vs −118.77; support mode −112.70 vs −96.49);
- a planted optimum is recovered exactly.

**LP-A (min total weight, i.e. a rank relaxation): optimum = 1.000, converged with exact pricing.**
T is exactly the average of 64 full ±1 sign products (weight 1, every column support 27, residual 7e-15). The relaxation therefore carries no information about rank.

**LP-B (min weighted support).** Without a weight cap, the master reached 27 after 10 iterations and was still improving, so the optimum is ≤ 27. With weight ≤ 23, the LP-A solution above is feasible (weight 1) and has support 27, so the optimum is again ≤ 27. A direct solve from Smirnov's columns stalled at 139 by primal degeneracy, with pricing still at −825.
**Conclusion: the LP relaxations are vacuous** (rank bound 1 vs 23; support bound ≤ 27 vs 138). Column generation cannot prove anything here, and its duals give almost no guidance.

**Price-and-branch.** An exact 0/1 MIP over the 1,523 generated columns (which include Smirnov's) returns support 139, using Smirnov's own 23 columns. The generated pool contains no other scheme.

## 2. Recombination MIP over symmetry orbits (calibration FAILED)
- Pool: all images of Smirnov's 23 products under the 1296-element group (P,Q,R permutations, cyclic shift, transpose). That gives 17,496 distinct columns; all 1296 images of the full scheme were checked to be exact.
- Larger pools were built but not run: Smirnov + 143 + C01's 144 (40,851 columns); all 23 exact ternary schemes (237,465 columns).
- **Gate (support ≤ 139 must be found): HiGHS found no feasible solution in 900 s**, although the pool contains many copies of Smirnov's scheme.
- The instrument is not usable at this scale, so no ≤ 138 run was attempted.

## 3. Rank-22 flip walks over GF(5) (flipgfp.c, prime is a runtime argument)
Why mod 5: published flip-graph searches work over Z2, Z3 or {−1,0,1}. Each prime cannot see denominators divisible by that prime. GF(5) sees denominators 2 and 3.
- **Calibration from the schoolbook scheme FAILED at p=5.** Rank stayed at 27 on 3/3 seeds (3M flips each). Only ~55 reductions occurred per seed and each was undone by the plateau plus-move. The same code at p=3 reached 24.
  Cause: two random vectors over GF(5) are proportional far less often, so reductions are rare. This is plausibly why flip graphs are run over small fields.
- **Rank-24 → 23 recovery calibration (start: Smirnov mod 5, one plus-move, then 200 flips).** The scramble itself often restored rank 23 (seeds 2 and 3 started at 23). On the seeds that started at 24, mod 5 recovered on seed 1 (324k steps, non-trivial) and seed 4 (14 steps, trivial). Mod 3 failed its only 24 start in 2M steps. The pass is weak but real.
- **Rank-22 run:** 3 jobs × 15 seeds × 10M steps, target 22. Two jobs start from Smirnov mod 5 (seeds 100–114, 200–214) and one from the 138 mod 5 (seeds 300–314). Status: complete; see addendum.

## Status of the parallel exhaustive C01 rebuild
See PREREG_m4_C01.md. Complete; see addendum.

## Addendum (final results)
**Exhaustive m=4 rebuild of C01 (144, non-Smirnov core), mod 3: 8855/8855 UNSAT.** It covers all 8855 of the C(23,4)=8855 subsets at budget 143, with 0 LIMIT/TIMEOUT. The calibration gate passed (5/5 SAT at 144). Solver time 33.4 CPU-h; wall 7.0 h on 5 workers; slowest instance 46.0 s.
C01's 144 is optimal under every 4-product rebuild mod 3. This is the same picture as the 138 (mod 3 and mod 5). A non-Smirnov core at 144 does not descend locally, so the population's 144 stall is not a search-power artefact.

**Rank-22 flip walks over GF(5): 0 hits.** 45 seeds × 10M steps = 450M steps: 30 seeds from Smirnov mod 5, 15 from the 138 mod 5. Every seed ended at best rank 23. Given the weak calibration (rank 24→23 recovered on 1 non-trivial seed of 2 that started at 24), this is weak evidence. It means only that this walker, at this budget, finds no rank-22 neighbour of the known rank-23 schemes mod 5.

## Overall verdict on the three ideas
- Column generation: exact CPU pricing is cheap (3–6 s for all 97M pairs), but the LP relaxations are vacuous (rank LP = 1, support LP ≤ 27). Price-and-branch only re-finds Smirnov.
- Recombination MIP over symmetry orbits: failed calibration; HiGHS cannot find even 139 in a 17.5k-column pool in 15 min.
- Mod-5 flip graph: proportional factors are too rare over GF(5) for rank reduction from the schoolbook start (calibration fail). From rank-23 starts the walker runs, but finds no rank 22.
- No result improves on 138 (or on rank 23).
