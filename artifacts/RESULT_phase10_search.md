# Phase 10: more support-138 schemes, and searches that are not bounded at 138 (3 and 4 November 2026)

## 1. Result

The campaign now holds 62 pairwise inequivalent rank-23 schemes of support 138, distributed in `s138_62_classes.json`: R, A, the 20 further members of Phase 9 and 40 new members of the family S(v). They have 62 distinct values of the class invariant j, so the classification of Phase 9 proves them inequivalent, and each was verified exactly from the distributed file. All of them have the support pattern of R, and so does every support-138 scheme the campaign has produced over any field: the 33 distinct patterns of the 39 mod-p schemes of support 138 in the Phase 8 inventory are R's pattern under the symmetries (33 of 33).

13 methods were built and run, each with positive controls where one could be constructed (Section 3). None produced a scheme of support below 138, a support-138 scheme on a new pattern, or a scheme of rank 22. Several of the negative results are proofs over every field for the configurations they cover; the others are searches whose scope is stated in Sections 4 and 5.

| method | input | outcome |
|---|---|---|
| family enumeration | S(v), v = p/q with p and q of absolute value at most 12 | 40 new classes; 62 in total |
| pattern lifting of mod-p schemes | 39 mod-p files of support 138 | 33 of 33 patterns are R's |
| admissible sub-patterns and exact solving | 4414 flip-component states, 8822 collection schemes | nothing below 138; only R's pattern at 138 |
| toric degeneration with exact limits | same inputs | lowest valid limit 138 in R's components (R's pattern), 139 in the collection |
| special points (new flips) | 94 candidates in R's components, 206 in the collection | R's: {'infeasible': 94}; collection: {'solved': 206}, 25849 flips explored, none of support at most 138 |
| pattern rebuild over Q, two freed products, budget 138 | four 139 classes, all pairs | integer program infeasible for every pair |
| pattern rebuild over Q, three freed products, budget 138 | four 139 classes, sampled | integer program infeasible for every sample |
| iterated toric descent | 2000 collection schemes | lowest 139 |
| descent with special-point flips | 193 collection schemes | lowest 141 |
| rank 22: merges at special points | all screened tori | 0 merges |
| rank 22: a product forced to vanish | all screened tori | 0 valid |
| rank 22: pattern rebuild with one freed product vanishing | R and the four 139 classes, all pairs | integer program infeasible for every pair |
| rank 22: local rank test, exact cores | 62 classes (K <= 5), 4,000 collection schemes (K <= 3) | no reducible subset |

## 2. The family enumeration

For v = p/q with |p| and |q| at most 12, 115 classes not yet distributed were rescaled to small coefficients and the 40 of smallest height kept (height at most 13); every one was checked to have rank 23, support 138 and no zero factor. The family has infinitely many classes, so the count of 62 is a choice of how many to write out, not a limit; `phase10_search/family_more.py NEW PQ` produces more.

## 3. Methods and controls

The pattern solver (`pattern_solver.py`) decides whether a support pattern carries a rational scheme. Signs come from the binomial cells over F_2, the remaining freedom is a torus, and the cells with three or more terms become polynomial equations in the moduli. These are solved by Groebner bases over Q, with an extra variable forcing every coordinate to be nonzero, and the parametrisation covers every rational solution (signs over F_2, absolute values on the torus), so a basis equal to {1} for every sign choice proves that no rational scheme has the pattern; over C the statement would need the binomial lattice to be saturated, which is not checked for every pattern. Sign choices that the trivial moves identify are merged. Controls: it rebuilds valid schemes on the patterns of R, A and Smirnov's 139 from the pattern alone, finds none on R minus one coefficient, and meets a prescribed moduli value on R's pattern exactly.

Special points (`pv_tools.py`, `special_points.py`): on the solution torus of a scheme, two factors with the same support become proportional at the points where certain monomials take given values, an integer system for each prime and a system over F_2 for the signs. A solution opens a flip that the grid searches cannot make; proportionality in two slots at once merges two products (rank 22). Points are re-solved on the full variety by the pattern solver and verified exactly.

Degeneration and sub-patterns (`screen_states.py`): a linear program finds torus directions in which coefficients tend to zero, also with a whole product forced to vanish (rank 22), and the limit is checked exactly; an integer program finds the smallest sub-patterns on which every target cell keeps a term and no zero cell keeps exactly one, which is necessary for any scheme over any field. Controls: R's smallest admissible sub-pattern is R itself and nothing of 137 passes; states of R's flip component give back R's pattern.

Pattern rebuild (`qpattern_rebuild.py`): K products are freed (any support, or vanishing), the others keep their support, an integer program enumerates admissible patterns of total support at most a budget, and the pattern solver decides each, with the kept products free to change their values. With exactly one freed product forced to vanish it tests rank 22. Control: from a support-139 neighbour of R, freeing the two products changed by the flip recovers valid schemes of support 138 on R's pattern.

Descent (`descent.py`, `descent2.py`): repeated exact degenerations, the sub-pattern solver when they stall, and in the second form flips taken at special points. Local rank test (`rank_deficiency.py`): if K products could be replaced by K - 1, their sum would have all three flattenings of rank at most K - 1; every subset of K at most 5 is tested in floating point, passing subsets exactly, and a core of full multilinear rank K - 1 is decided exactly (rank K - 1 iff the slice quotients commute and are diagonalisable). Control: a scheme with one product split into two halves gives exactly that pair at K = 2 and the triples containing it at K = 3, all decided as reducible.

## 4. Results

| input | states | support | moduli | merges | product vanishing | special candidates | admissible sub-patterns of at most 138 | valid limits (lowest support) |
|---|---|---|---|---|---|---|---|---|
| R_component_Z[1/2]_cap142 | 2546 | 138 to 142 | 2 to 5 | 0 | 94 directions, 0 valid | 94 | 2375 states (sizes {'138': 2375}) | 92 (138) |
| R_component_Z[1/24]_cap141 | 872 | 138 to 141 | 2 to 4 | 0 | 0 directions, 0 valid | 0 | 858 states (sizes {'138': 858}) | 72 (138) |
| 139_components_Z[1/2]_cap141 | 996 | 139 to 141 | 3 to 5 | 0 | 0 directions, 0 valid | 0 | 0 states (sizes none) | 0 (None) |
| HKS_sparsest_4000 | 4000 | 139 to 155 | 0 to 11 | 0 | 0 directions, 0 valid | 206 | 0 states (sizes none) | 3055 (139) |
| HKS_remaining | 4822 | 155 to 163 | 1 to 13 | 0 | 0 directions, 0 valid | 372 | 0 states (sizes none) | 3771 (141) |

In R's components the 4 distinct admissible sub-patterns of at most 138 coefficients are R's pattern under the symmetries (4 of 4), the valid limits lie on R neighbour [0, 1], R pattern, and the 5 distinct rank-22 candidate patterns from product vanishing are {'infeasible': 5}. In the support-139 components and in the screened part of the integer collection no state has an admissible sub-pattern of at most 138 coefficients, so no scheme over any field with support at most 138 has a pattern contained in theirs. No merge exists on any screened torus.

Special points: in R's components 94 candidates were solved on the full variety, with status {'infeasible': 94}; in the integer collection 206 candidates gave {'solved': 206}, and the flips opened at the solved points (25849 schemes explored) reached no scheme of support at most 138 (0). The 372 candidates found in the denser part of the collection were not solved.

Descent on 2000 of the 4,000 sparsest schemes of the collection (every other one in order of support) lowered the support by up to 16 (distribution {'0': 189, '2': 124, '3': 222, '4': 227, '5': 206, '6': 262, '7': 187, '8': 185, '9': 138, '10': 143, '11': 45, '12': 46, '13': 13, '14': 12, '16': 1}); the lowest support reached is 139, and the 15 support-139 schemes reached by descent or degeneration lie on the pattern shared by Smirnov, LaneA, C235e, ClassD (15); the four known support-139 classes have one support pattern under the symmetries and differ only in their values. The combined descent with special-point flips ran on 193 schemes and reached at lowest 141. 

| rebuild | subsets | integer program | patterns solved |
|---|---|---|---|
| C235e_k2_b138 | 253 | {'infeasible': 253} | none |
| C235e_k2_rank22 | 253 | {'infeasible': 253} | none |
| C235e_k3_b138_sample | 20 | {'infeasible': 20} | none |
| ClassD_k2_b138 | 253 | {'infeasible': 253} | none |
| ClassD_k2_rank22 | 253 | {'infeasible': 253} | none |
| ClassD_k3_b138_sample | 20 | {'infeasible': 20} | none |
| LaneA_k2_b138 | 253 | {'infeasible': 253} | none |
| LaneA_k2_rank22 | 253 | {'infeasible': 253} | none |
| LaneA_k3_b138_sample | 20 | {'infeasible': 20} | none |
| R_k2_rank22 | 253 | {'infeasible': 253} | none |
| Smirnov_k2_b138 | 253 | {'infeasible': 253} | none |
| Smirnov_k2_rank22 | 253 | {'infeasible': 253} | none |
| Smirnov_k3_b138_sample | 20 | {'infeasible': 20} | none |

For the four support-139 classes, freeing any two products and allowing any supports for them leaves no admissible pattern of support at most 138, and for R and the four 139 classes no admissible pattern of rank 22; these integer programs are infeasible, so the statements hold over every field.

Local rank test on rank_deficiency_62 (62 schemes): K = 2: 15686 subsets, 0 pass the floating test, 0 the exact one, K = 3: 109802 subsets, 0 pass the floating test, 0 the exact one, K = 4: 549010 subsets, 248 pass the floating test, 248 the exact one, decided {'rank >= K': 248}, K = 5: 2086238 subsets, 9114 pass the floating test, 9114 the exact one, decided {'rank >= K': 9114}.

Local rank test on rank_deficiency_HKS4000 (4000 schemes): K = 2: 1012000 subsets, 0 pass the floating test, 0 the exact one, K = 3: 7084000 subsets, 0 pass the floating test, 0 the exact one.

## 5. What is not covered

The integer collection has 17,376 schemes; the screen covered the 4,000 sparsest and 4822 of the remaining 13,376 when the run was stopped. Patterns of rank-22 rebuilds with three freed products have dozens of moduli and are not decided by the solver; only the two-product case is settled. The descents are heuristics: they show what these moves reach, not what exists. The flip components were screened up to the caps stated (Z[1/2] cap 142 and Z[1/24] cap 141 for R, Z[1/2] cap 141 for the 139 classes).

## 6. Files

`family_more.py` and `s138_62_classes.json` (the 62 classes); `pattern_solver.py`, `pattern_job.py`, `pattern_canon.py`, `pv_tools.py` (instruments); `screen_states.py` and `screen/` (state screens); `special_points.py` and `special/`; `descent.py`, `descent2.py` and `descent/`; `qpattern_rebuild.py` and `rebuild/`; `rank_deficiency.py` and `rank_deficiency_*.json`; `states/` (dumps of the flip components and of the collection); `results/modp_patterns.json`; `summarize10.py` writes `results/summary10.json`, from which this report is generated by `make_report10.py`.
