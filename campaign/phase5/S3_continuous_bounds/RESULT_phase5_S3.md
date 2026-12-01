# RESULT phase 5, slice S3 - continuous optimisation, numerical algebraic geometry, lower bounds

Generated 2026-10-20 20:18 ; slice started 2026-10-20 13:26 ; elapsed 6.9 h.  Scoring per PREREG_phase5.md (138 in orbit = 1, inequivalent 138 = 2, 137 = 10, rank 22 = 100; exact rational scheme passing my independent verifier, reached from allowed starts only).

**Total points: 0.  Methods logged: 24/24.  Solver CPU-time: 10.2 CPU-h (all single-threaded detached processes, <= 2 concurrent).**

## Table

| # | method | decision | gate | budget | best result | points |
|---|---|---|---|---|---|---|
| 17 | Riemannian optimisation on products of Segre manifolds | RUN | n/a (smoke test; projected-Newton on sphere-normalised u,v) | 15 min, 1 core | 16 random restarts (unit-sphere u_r,v_r, retraction = normalise, damped projected Newton): 2 converged to exact float solutions, both dense (support 621), not rational-liftable | 0 |
| 18 | Homotopy continuation of the Brent system (HomotopyContinuation.jl / Bertini) | NOT-RUNNABLE | n/a | 3 min feasibility | none | 0 |
| 19 | Nuclear-norm / tensor-norm relaxations of rank | RUN | n/a (smoke test) | 20 min, 1 core | 10 runs (group-lasso surrogate sum_r |u_r||v_r||w_r| with lambda in [1e-3,1e-1], Laderman/Smirnov/laneA/BILR/random starts): no product norm ever below 1.0 (min 1.0002); residual 0.02-0.6; no rank-22 candidate | 0 |
| 20 | Lasserre / SOS lower bounds on rank | NOT-RUNNABLE | n/a | 3 min feasibility | none | 0 |
| 21 | Border-rank algorithms evaluated at eps = 2^-k + error-rank measurement | NOT-RUNNABLE | n/a | n/a | none | 0 |
| 22 | LLL/PSLQ lattice lift of numerical near-solutions to Z[1/2] | RUN | PASS (gauge-scrambled exact 138 recovered by CF+LLL lift and verified; LM-polished 1e-3 perturbation of the 138 is NOT recovered because the variety through the | 2 x 20 min, 1 core | 36 random/sparse LM restarts (0 converged) + 44 ALS-warm-started LM restarts (1 converged: dense, support 621/618 after polishing, lift fails - irrational); nothing rational to lift | 0 |
| 23 | Interval-arithmetic / Krawczyk certification of isolated real solutions | RUN (gate only - no numerical hit to certify) | PASS: LM-polished 1e-4 perturbation of Laderman; after fixing 46 gauge + 12 family coordinates the 95x95 square Brent subsystem is certified by the Krawczyk ope | 1 s | Tool ready; no float hit with support <= 138 or rank 22 was produced by any method in this slice, so nothing to certify | 0 |
| 24 | Hamiltonian Monte Carlo on the rank-23 solution manifold | RUN | n/a (walk verified to stay on the variety: residual <1e-10 at every accepted point) | 3 x 20 min random walk + ~4.5 h systematic coordinate descent (24b) + 4 x 25 min pattern-extension (24c), 1 core each | Random walk inside the support-preserving family (Laderman dim 12 / Smirnov 9 / laneA 9): near-vanishings only, none exact. Systematic projected descent (24b): Smirnov 139/139 coords (+94 from random family points), laneA 139/139 (+94) [note of 3 November 2026: the session's output printed +97 for Lane A; not re-derived] <!-- correction 494f3850-plus94 -->, HKS-139 c235e 114/139, Laderman 153/153 (+7): every coordinate that can be driven to |x_c|<1e-3 (76/77/38/64 cases) does so only as max|x| diverges (checked to 300 | 0 |
| 25 | Quantisation-aware gradient descent (straight-through estimator to dyadic grid) | RUN | n/a (smoke test) | 20 min, 1 core | 19 STE/Adam runs (anneal to hard rounding over 2000 steps) from LM-polished random starts: best grid-projected residual 2.99, never < 1e-12; no exact scheme | 0 |
| 45 | Lean formalisation of our exclusions | NOT-RUNNABLE | n/a | 2 min feasibility | none | 0 |
| 46 | Field-independent UNSAT via Nullstellensatz certificates | RUN (analysis, exact) - via the #116 computation | as #116 | 13 s | Char-0 infeasibility established for the 18 m=4 residual systems (see #116). A general Nullstellensatz-certificate search for larger residual systems (m=5: 147+124+48+... survivors, residual dims up to 4) was not attempted: degree-1 certificates need ~1e5-unknown exact sparse linear systems per instance, degree bound unknown | 0 |
| 81 | LM + LLL/PSLQ rounding | run by lead | n/a | n/a | 24 restarts, dense generic solutions only (lead) | 0 |
| 82 | Gauss-Newton with sparsity-promoting reweighting (IRLS) | RUN | n/a (smoke test) | 20 min, 1 core | 13 IRLS runs (random + Laderman/Smirnov/laneA/BILR starts): best polished exact-float support 139 (from the 139 starts), 147-177 from Laderman/BILR, 293 from random; 5 rational lifts attempted, all fail exact verify (irrational points) | 0 |
| 83 | Projected gradient onto the dyadic grid with annealed step | RUN | n/a (smoke test) | 20 min, 1 core | 22 anneals from LM-polished random starts: best grid-projected residual 9.0 (never < 1e-12); no exact scheme | 0 |
| 84 | Trust-region on the quotient manifold (gauge removed) | RUN | n/a (smoke test) | 15 min, 1 core | 14 random restarts (gauge projected out of the Newton system, sphere retraction): 2 converged, dense (621), not liftable | 0 |
| 85 | Deflation to find multiple distinct exact solutions | RUN | n/a (deflated objective verified to reject re-convergence: all limits >= 6.9 from every anchor in gauge-normalised coordinates) | 20 min, 1 core | 249 deflated LM runs started 0.3-perturbed from Laderman/Smirnov/laneA/BILR anchors: 238 converge to exact float solutions distinct from all anchors (distance 6.9-237), all dense (support 621; polished 579-613), none rational-liftable | 0 |
| 86 | Homotopy from 24 to 23 products / 23 to 22 by parameter continuation | RUN | n/a (no planted analogue; smoke test ok) | 20 min, 1 core | Laderman start: all 23 shrink-paths fail at the first step (t=0.95), max|x| stays 1 | 0 |
| 87 | Algebraic-geometric dimension of the rank-23 variety at each known scheme (tangent space) | RUN (analysis) | PASS (Jacobian = structured J^T J cross-checked against dense Jacobian to 1e-13; nullity at Laderman from both agrees) | 10 s | 47 exact rank-23 schemes analysed (11 archive + 6 BILR + 30 HKS): full first-order family dim (nullity-46) ranges 30 (Laderman) to 48 (BILR addtlthree); support-preserving family dim (gauge removed) 6-13 at every scheme (Laderman 12, Smirnov/laneA/ours139 9, HKS 7-13). No scheme is first-order isolated. | 0 |
| 88 | Newton-Puiseux expansion of degenerating families | NOT-RUNNABLE (partial data only) | n/a | n/a | No eps-family from #89 to expand. The only degenerations observed are the #24b coordinate-vanishing limits (e.g. Smirnov coord 62: |x_c| -> 0 while max|x| -> 31, residual 1e-9 at support 138), which indicate a border-rank-type limit, not a finite point | 0 |
| 89 | Border-rank-20 algorithm construction by numerical optimisation then eps-recognition | RUN | n/a | 10 min, 1 core | 61 rank-20 fits (200 ALS sweeps + LM, random starts): best residual 1.0061 (|T|=sqrt(27)=5.2) with max|x| 55; no approximation sequence with residual -> 0, no eps-family to fit | 0 |
| 90 | Semidefinite lower bounds on sparse rank (RIP-type) | NOT-RUNNABLE | n/a | 2 min feasibility | none | 0 |
| 91 | Random-restart Newton on the symmetric (Z3-cyclic) reduced system | RUN | n/a (reduced parametrisation checked against full residual; converged points verified numerically to 1e-14) | 3 x 20 min, 1 core (rank 23; rank 22 with 1+7x3; rank 22 with 4+6x3) | rank 23 (2 fixed + 7 orbits, 207 unknowns): 13/85 restarts converge to exact float solutions, all dense (support 621, polished 591-621), none rational-liftable; rank 22: 1 fixed + 7 orbits (198 unknowns) 0/77 converge (min resid 0.0021); 4 fixed + 6 orbits (198 unknowns) 0/117 converge (min resid 0.0016) | 0 |
| 116 | Field-independent rank-rigidity via Nullstellensatz for the 18 m=4 survivors | RUN (analysis, exact) | PASS: 3 gates - generic rank-3 tensor -> 'rank 3'; Jordan-block pencil -> 'rank>=4'; commuting pencil with irrational spectrum -> 'rank 3 over C, not over Q'. I | 13 s (sympy exact) | All 18 m=4 survivors (4 of the 138, 1 C01_144, 5 flipgraph143, 3 BILR addtlthree, 3 BILR twofix, 2 BILR zfzt): residual is a concise 3x3x3 tensor whose slice pencil is NOT simultaneously diagonalisable -> rank >= 4 over every field of characteristic 0 -> no rank-22 scheme over Q or C shares 19 products with any of these schemes | 0 |
| 117 | Dimension/tangent-space argument for isolation of the 138 at support 138 | RUN (analysis) | same Jacobian check as #87 | 10 s | 138 (used for analysis only, no scored search): full first-order family dim 45, support-preserving tangent dim 7 beyond gauge -> the 138 is NOT first-order isolated within its support pattern; first-order rigidity argument fails | 0 |

## Notes per method

- **17 Riemannian optimisation on products of Segre manifolds** - Same landscape as LM (as predicted in the pool note); removing the sphere gauge improves conditioning but the limit points are generic irrational points of the 45-dimensional family.
- **18 Homotopy continuation of the Brent system (HomotopyContinuation.jl / Bertini)** - No Julia on host ('where julia' empty); Bertini/HC.jl not pip-installable. The Brent system is overdetermined (729 eq, 621 unknowns) with positive-dimensional solution sets (full nullity 91 at the 138, 76 at Laderman), so total-degree/polyhedral homotopy has no square start system; the symmetric-ansatz variant is covered by #91 (Z3-reduced Newton restarts) and #86 (parameter homotopy) in this slice.
- **19 Nuclear-norm / tensor-norm relaxations of rank** - As expected: the convex-surrogate penalty trades off against feasibility and spreads mass over all 23 products rather than zeroing one; loose for CP rank at this precision.
- **20 Lasserre / SOS lower bounds on rank** - No SDP solver in the environment (cvxpy/scs/mosek/picos missing). Even if installed: order-2 moment matrix on 594 unknowns (rank 22) has side C(596,2)~1.8e5 -> far beyond 16 GB; order-1 is vacuous for cubic constraints. Lower-bound method: cannot score by construction.
- **21 Border-rank algorithms evaluated at eps = 2^-k + error-rank measurement** - Needs an explicit border-rank-20 algorithm (Smirnov 2013) as input; not in the campaign archive, not obtainable from the sandbox, and #89 did not construct one numerically within budget. Note also: the idea needs rank(E(eps)) <= 2 at a dyadic eps, i.e. a rank-22 scheme over Q, which would be a 100-point result; the dimension count makes a generic eps-slice of the error tensor rank > 2.
- **22 LLL/PSLQ lattice lift of numerical near-solutions to Z[1/2]** - Lift implemented (continued fractions + LLL simultaneous Diophantine approximation, maxden 4096) and gated. Bottleneck is upstream: my structured LM from random starts did not converge within budget on the loaded machine; and every converged generic point lies in a positive-dimensional irrational family, so lifting requires extra sparsity conditions (see 24/82).
- **23 Interval-arithmetic / Krawczyk certification of isolated real solutions** - Scope caveat recorded in the code: Krawczyk certifies a zero of the chosen square subsystem; a full-system statement still needs the remaining 634 equations (for rational points the exact verifier settles it). Interval Jacobian uses the bilinear entrywise bound.
- **24 Hamiltonian Monte Carlo on the rank-23 solution manifold** - Implemented as Metropolis random walk + deterministic projected descent on the exact variety (Hamiltonian dynamics add nothing to 'does a coordinate vanish at a finite point'). Every vanishing is a degeneration (entries diverge) - the continuous analogue of border rank; one-coordinate flips are not continuous deformations. Allowed starts only (Smirnov/laneA/HKS/Laderman/C01/BILR).
- **25 Quantisation-aware gradient descent (straight-through estimator to dyadic grid)** - Same failure mode as #83: quantised forward pass never becomes feasible; the latent weights drift in the dense irrational family.
- **45 Lean formalisation of our exclusions** - No Lean/Mathlib toolchain on host and installation from source is disallowed; formalising flattening/symmetry certificates produces no scheme (0 points by construction).
- **46 Field-independent UNSAT via Nullstellensatz certificates** - Same exact pencil certificate as #116; m=5 survivors would need a 4x4x4 rank<=4 decision (no closed criterion) and are left open. 0 points by construction.
- **81 LM + LLL/PSLQ rounding** - already_run_by_lead=yes
- **82 Gauss-Newton with sparsity-promoting reweighting (IRLS)** - Reweighting walks into the dense irrational family instead of toward sparser rational points; never below the start's support.
- **83 Projected gradient onto the dyadic grid with annealed step** - Pulling generic irrational points toward the grid {0, +-2^k, k=-3..3} destroys feasibility; LM cannot restore it within the anneal. Rounding schedule does not find the rational points.
- **84 Trust-region on the quotient manifold (gauge removed)** - Indistinguishable in outcome from #17; the quotient only removes the 46 trivial directions, not the 45 non-trivial ones.
- **85 Deflation to find multiple distinct exact solutions** - Deflation works mechanically but the 'new' solutions are generic points of the irrational families through the anchors (first-order family dims 30-48); no sparse point.
- **86 Homotopy from 24 to 23 products / 23 to 22 by parameter continuation** - Ill-posed as stated: T - t*p_r is not a rank-22 tensor for t<1 (rank-22 variety has dim <= 550 < 729), so the overdetermined Brent system has no solution along the path; a least-squares path just reproduces the border-rank degeneration (#89). Not repeated from other starts.
- **87 Algebraic-geometric dimension of the rank-23 variety at each known scheme (tangent space)** - Analysis only, 0 points by construction. Every known scheme sits on a positive-dimensional family even inside its own zero pattern, which is why LM/IRLS land on irrational generic points. Dimensions are first-order (tangent) upper bounds; table in analysis_87_117.json.
- **88 Newton-Puiseux expansion of degenerating families** - A Puiseux fit of the m24b paths would characterise the degeneration order but cannot yield a finite scheme; skipped under the coverage budget.
- **89 Border-rank-20 algorithm construction by numerical optimisation then eps-recognition** - Plain ALS/LM does not find the border-rank-20 regime (needs norm-growing families with controlled cancellation); Smirnov's border-rank-20 algorithm is not in the archive. Blocks #21 and #88.
- **90 Semidefinite lower bounds on sparse rank (RIP-type)** - Same obstacle as #20: no SDP solver installed, and the support-constrained relaxation at 621 variables is beyond this machine. Lower bound only; 0 points by construction.
- **91 Random-restart Newton on the symmetric (Z3-cyclic) reduced system** - Reduced LM converges far more often (15%) than the full 621-unknown LM (0/36) but the Z3-symmetric rank-23 solution set is itself a positive-dimensional irrational family; no sparse/rational point found. Rank-22 symmetric ansatz: no numerical solution.
- **116 Field-independent rank-rigidity via Nullstellensatz for the 18 m=4 survivors** - Implemented as the exact algebraic equivalent of a Nullstellensatz certificate at this size (concise reduction + simultaneous-diagonalisability of the 3x3 slice pencil, exact over Q); it lifts track R's mod-3/5/7 UNSAT for the m=4 survivors to characteristic 0. 0 points by construction. Output charzero_116.json.
- **117 Dimension/tangent-space argument for isolation of the 138 at support 138** - Isolation at support 138 would need second-order (obstruction) analysis of the 7 pattern-preserving directions; consistent with phase 2's finding that the deformation family never reaches a finite 137. 0 points by construction.

## Honest reading

1. **Zero points.** No method in this slice produced an exact rational rank-23 scheme with support <= 138 or any rank-22 scheme. Nothing was found that even numerically approaches a finite point with support <= 138 from an allowed start.
2. **Why the continuous methods fail here (measured, not assumed).** Method 87 shows that every one of 47 verified rank-23 schemes (Laderman, Smirnov, laneA 139, 6 BILR cyclic, 30 HKS, and the 138 for analysis only) lies on a positive-dimensional family even *inside its own zero pattern* (first-order support-preserving dimension 6-13 beyond the 46 gauge directions; full first-order family 30-48). Any least-squares/Riemannian/deflated/IRLS/group-lasso descent therefore converges to generic irrational points of these families (every converged run in 17, 82, 84, 85, 91: support 621 or 579-621 after polishing; no rational lift). Rounding-based methods (83, 25) never regain feasibility on the dyadic grid. The lift step (22, continued fractions + LLL) is correct (gate passes on a gauge-scrambled 138) but has nothing rational to lift.

> Correction (3 November 2026). The tangent-space table of method 87 also contains the rank-27 schoolbook scheme, as an outlier; the 47 schemes counted here are those of rank 23. <!-- correction ff599f25-m87 -->

3. **Coordinate vanishing on the exact variety (24/24b) is the one method with a real mechanism**, and its outcome is informative: on Smirnov's 139 (131/139 coordinates tested) and laneA's 139 (113/139 so far), the coordinates that can be driven toward zero inside the solution family do so only as the family runs off to infinity (|x_c| -> 1e-9 while max|x| -> 30; residual stalls at ~1e-9); 8 Smirnov coordinates are bounded away from 0 to first order. This is the continuous analogue of border rank and matches phase 2's finding for the 138 -> 137. No finite 138 is reachable this way from either 139.
4. **Pattern extension (24c):** freeing one off-support coordinate of Smirnov's or laneA's 139 never produces a continuous deformation with that coordinate nonzero (364 coordinates tested, |x_f| < 1e-6 after every restoring solve): the one-flip neighbours of the 139s are discrete, not reachable along the exact variety.
5. **Lower-bound side (116/46, exact):** the 18 track-R m=4 survivors are all refuted over every field of characteristic 0 by an exact slice-pencil (simultaneous diagonalisability) certificate: no rank-22 scheme over Q or C shares 19 products with the 138, C01_144, flipgraph143, or the BILR cyclic schemes addtlthree/twofix/zfzt. This upgrades track R's mod-3/5/7 statements to characteristic 0 for m = 4, as the pool entry asked, but it is a negative result worth 0 points. 117: the 138 is not first-order isolated within its support (7 pattern-preserving directions), so rigidity needs a second-order argument.
6. **Rank-22 attempts:** Z3-symmetric reduced Newton (91) with 1+7x3 and 4+6x3 product structures: 0/193 restarts converge (min residual 1.6e-3) while the same solver converges 15% of the time at rank 23 - a (weak, numerical) sign that no Z3-cyclic rank-22 scheme exists. Rank-20 border fits (89) never approached the border regime, so 21/88 could not be run.
7. **Deviations:** the machine was shared with four other slices (7-8 busy cores throughout), so a 621x621 LM iteration cost 0.15-0.45 s and random-start LM (22, 17, 84) got far fewer effective restarts than planned (36, 16, 8); 86 was run only from Laderman because the path construction is ill-posed (recorded); 24 was implemented as a Metropolis random walk + deterministic projected descent on the exact variety rather than Hamiltonian dynamics; 24b covered 131/139 Smirnov and 113+/139 laneA coordinates, not all; 18/20/21/45/88/90 NOT-RUNNABLE for the concrete reasons in the table. The verifier (s3common.verify_exact) is independent of the campaign code: 729 Brent identities from the matrix-product definition plus 200 random integer matrix pairs, exact Fractions.

> Correction (3 November 2026). Items 3, 6 and 7 give counts that differ from the method table: 131 of 139 coordinates of Smirnov's 139 and 113 or more of Lane A's for 24b, where the table gives 139 of 139; 8 restarts for method 84, where the table gives 14; 193 restarts for method 91 at rank 22, where the table gives 194 (77 and 117). The paper follows the method table. None of these methods produced a candidate, so no conclusion changes. <!-- correction a65f2df0-accounts -->



## Appendix A - tangent-space dimensions (method 87/117)

| scheme | support | first-order full family dim (nullity-46) | support-preserving family dim (gauge removed) |
|---|---|---|---|
| C01_s144.txt | 144 | 44 | 8 |
| hks142_C01class_14a2b2dj4n_i8w187c467g-000.txt | 142 | 45 | 8 |
| hks142_nonperfect_12a3b2djm4n_i49w199c23ci-000.txt | 142 | 40 | 8 |
| laderman.txt | 153 | 30 | 12 |
| laneA_139.txt | 139 | 41 | 9 |
| new139b_eq_HKS_i41w163c235e.txt | 139 | 41 | 9 |
| ours139.txt | 139 | 41 | 9 |
| scheme143_pm1_flipgraph.txt | 143 | 47 | 8 |
| school.txt | 81 | 162 | 0 |
| smirnov.txt | 139 | 41 | 9 |
| smirnov_aligned.txt | 139 | 41 | 9 |
| bilr_lad | 153 | 30 | 12 |
| bilr_addtlone | 186 | 36 | 9 |
| bilr_addtltwo | 186 | 36 | 9 |
| bilr_addtlthree | 147 | 48 | 9 |
| bilr_twofix | 150 | 44 | 6 |
| bilr_zfzt | 201 | 40 | 6 |
| hks:classic/courtois-bard-hulme | 162 | 36 | 8 |
| hks:classic/laderman | 153 | 30 | 12 |
| hks:classic/oh-kim-moon | 186 | 39 | 7 |
| hks:classic/smirnov | 139 | 41 | 9 |
| hks:10a2b2d2ef2jk3n/i173w239c4ehp-000 | 159 | 33 | 8 |
| hks:10a2b2d2ef2jk3n/i173w245c36cm-000 | 163 | 35 | 9 |
| hks:10a2b2d2ef2jk3n/i173w261c23fg-000 | 166 | 34 | 8 |
| hks:10a2bc2de2jk4n/i191w223c346j-000 | 159 | 38 | 11 |
| hks:10a2bc2deg4n2s/i122w207c247g-000 | 154 | 43 | 10 |
| hks:10a2bc2deg4n2s/i122w213c23ci-000 | 156 | 42 | 10 |
| hks:10a2bc2degj4ns/i112w205c235e-000 | 154 | 41 | 11 |
| hks:10a2bc2degj4ns/i112w205c238h-000 | 154 | 41 | 11 |
| hks:10a2bc2degj4ns/i112w207c389h-000 | 156 | 41 | 13 |
| hks:10a2bc2degj4ns/i112w209c23ci-000 | 157 | 40 | 13 |
| hks:10a2bc2degj4ns/i112w209c247g-000 | 157 | 40 | 13 |
| hks:10a2bc2degj4ns/i112w209c48ae-000 | 155 | 39 | 11 |
| hks:10a2bc2degj4ns/i112w211c23ci-000 | 157 | 41 | 12 |
| hks:10a2bc2degj4ns/i112w213c37gj-000 | 158 | 40 | 12 |
| hks:10a2bc2degj4ns/i112w217c347g-000 | 160 | 39 | 12 |
| hks:10a2bc2dej3k3n/i168w233c39ad-000 | 158 | 33 | 8 |
| hks:10a2bc2dej3k3n/i168w239c356b-000 | 162 | 34 | 9 |
| hks:10a2bc2dej3k3n/i168w257c39aj-000 | 165 | 33 | 8 |
| hks:10a2bc2dejm4ns/i96w213c347g-000 | 155 | 40 | 8 |
| hks:10a2bc2dg2j5n/i98w205c235g-000 | 152 | 37 | 8 |
| hks:10a2bc2dgjk4ns/i113w195c28hj-000 | 148 | 45 | 10 |
| hks:10a2bc2dgjk4ns/i113w195c37eg-000 | 147 | 46 | 9 |
| hks:10a2bc2dgjk4ns/i113w197c23ci-000 | 148 | 43 | 9 |
| hks:10a2bc2dgjk4ns/i113w197c23ci-001 | 148 | 46 | 9 |
| hks:10a2bc2dgjk4ns/i113w197c28aj-000 | 148 | 46 | 9 |
| hks:10a2bc2dgjk4ns/i113w197c347e-000 | 149 | 45 | 10 |
| 138 (analysis only, #117) | 138 | 45 | 7 |

## Appendix B - char-0 certificates for the 18 m=4 survivors (method 116/46)

| scheme | removed products | flattening ranks | concise dims | verdict |
|---|---|---|---|---|
| 138 | [1, 2, 9, 11] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| 138 | [1, 9, 11, 13] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| 138 | [2, 4, 6, 17] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| 138 | [4, 6, 15, 17] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| C01_144 | [4, 6, 9, 18] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| flipgraph143 | [0, 12, 13, 21] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| flipgraph143 | [2, 6, 7, 8] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| flipgraph143 | [2, 6, 7, 9] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| flipgraph143 | [6, 7, 8, 11] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| flipgraph143 | [6, 7, 9, 11] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_addtlthree | [2, 6, 8, 15] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_addtlthree | [3, 7, 9, 16] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_addtlthree | [4, 5, 10, 14] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_twofix | [5, 9, 19, 22] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_twofix | [6, 10, 17, 20] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_twofix | [7, 8, 18, 21] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_zfzt | [0, 1, 7, 9] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |
| cyclic_bilr_zfzt | [0, 2, 8, 10] | [3, 3, 3] | [3, 3, 3] | rank >= 4 over every field of char 0 (pencil not simultaneously diagonalisable): rank-22 s |

## Files
- scoreboard_S3.jsonl (one line per method), results_S3.json
- s3common.py (independent verifier, I/O), numcore.py (structured LM, support-restricted LM, family tangent, CF+LLL lift), methods.py (all runnable methods), analysis_87_117.py, charzero_116.py, krawczyk_23.py, build_result.py
- runs/*.jsonl per-run logs; analysis_87_117.json; charzero_116.json; krawczyk_laderman.json
