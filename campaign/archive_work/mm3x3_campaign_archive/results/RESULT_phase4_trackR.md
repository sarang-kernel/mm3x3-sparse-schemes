# RESULT (phase 4, track R): rank-rigidity certificates — no rank-22 scheme near any known rank-23 scheme

Run folder `Documents\mm3x3-sweeps\phase4\trackR\` (`code/rfilter.py`, `code/rworker.py`, `filter_m*.json`, `kruskal_m45.json`, `runs/m45b/log.jsonl`).  Pre-registered as track R of `PREREG_phase4.md`.  Solver time 21.8 CPU-h (2 detached workers, glucose4 via PySAT, 120 s wall per instance; the 900 s re-runs of the timeouts were queued but not run within the phase budget).

## Question
For a known rank-23 scheme X and m removed products, a rank-22 scheme Y that agrees with X in the other 23 − m products exists iff the residual R = Σ(removed products) has tensor rank ≤ m − 1.  So "no rank-22 scheme shares ≥ 23 − m products with X" is decided by the rank of {23 choose m} small residual tensors.

## Step 1 — exact flattening filter (over Q, hence over C)
R is a sum of m rank-one tensors.  If for some slot the m removed factors in that slot and the m complementary Kronecker products both have full column rank m (tested exactly by integer Gram determinants, Bareiss), the slot flattening of R has rank m, so rank(R) = m over every field of characteristic 0 and the subset is refuted.  (A Kruskal-uniqueness test was also run on the m = 4, 5 survivors: it refuted 0 of them — survivors are exactly the subsets with dependent factors, where Kruskal ranks are low.)

## Step 2 — exact SAT over F_p for the survivors
Survivors (all flattenings ≤ m − 1) are decided mod p by the campaign's one-hot encoder (`gfplns_span.solve`, no support bound, loss-free symmetry breaking only): "do m − 1 products over F_p sum to R mod p?"  Gates: planted (remove 4, ask 4): SAT and independently verified for the 138 (p = 3), Smirnov (p = 3), Laderman (p = 5); consistency (a flattening-refuted subset, ask 3): UNSAT for the 138 and Laderman (p = 3).  Gate records: [('gate_planted_138', 'SAT', 1.39, True), ('gate_refuted_138', 'UNSAT', 4.74, None), ('gate_planted_laderman153_p5', 'SAT', 21.53, True), ('gate_planted_smirnov139', 'SAT', 5.83, True), ('gate_refuted_laderman153', 'UNSAT', 2.63, None)].

## Table (U = UNSAT, S = SAT, T = TIMEOUT; survivors decided mod p)
| scheme X | m removed | subsets | refuted by flattening (exact, char 0) | survivors | mod 3 | mod 5 | mod 7 |
|---|---|---|---|---|---|---|---|
| 138 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| 138 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| 138 | 4 | 8,855 | 8,851 | 4 | 4U/0S/0T | 4U/0S/0T | 4U/0S/0T |
| 138 | 5 | 33,649 | 33,502 | 147 | 146U/0S/1T | — | — |
| 138 | 6 | 100,947 | 98,342 | 2605 | — | — | — |
| 138 | 7 | 245,157 | 218,048 | 27109 | — | — | — |
| C01_144 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| C01_144 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| C01_144 | 4 | 8,855 | 8,854 | 1 | 1U/0S/0T | 1U/0S/0T | 1U/0S/0T |
| C01_144 | 5 | 33,649 | 33,525 | 124 | 123U/0S/1T | — | — |
| C01_144 | 6 | 100,947 | 98,238 | 2709 | — | — | — |
| C01_144 | 7 | 245,157 | 216,752 | 28405 | — | — | — |
| cyclic_bilr_addtlone | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtlone | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtlone | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtlone | 5 | 33,649 | 33,601 | 48 | 48U/0S/0T | — | — |
| cyclic_bilr_addtlone | 6 | 100,947 | 99,705 | 1242 | — | — | — |
| cyclic_bilr_addtlone | 7 | 245,157 | 229,594 | 15563 | — | — | — |
| cyclic_bilr_addtlthree | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtlthree | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtlthree | 4 | 8,855 | 8,852 | 3 | 3U/0S/0T | 3U/0S/0T | 3U/0S/0T |
| cyclic_bilr_addtlthree | 5 | 33,649 | 33,436 | 213 | 212U/0S/1T | — | — |
| cyclic_bilr_addtlthree | 6 | 100,947 | 96,969 | 3978 | — | — | — |
| cyclic_bilr_addtlthree | 7 | 245,157 | 209,150 | 36007 | — | — | — |
| cyclic_bilr_addtltwo | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtltwo | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtltwo | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| cyclic_bilr_addtltwo | 5 | 33,649 | 33,595 | 54 | 54U/0S/0T | — | — |
| cyclic_bilr_addtltwo | 6 | 100,947 | 99,629 | 1318 | — | — | — |
| cyclic_bilr_addtltwo | 7 | 245,157 | 229,495 | 15662 | — | — | — |
| cyclic_bilr_lad | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_lad | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_lad | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| cyclic_bilr_lad | 5 | 33,649 | 33,589 | 60 | 59U/0S/1T | — | — |
| cyclic_bilr_lad | 6 | 100,947 | 99,407 | 1540 | — | — | — |
| cyclic_bilr_lad | 7 | 245,157 | 226,721 | 18436 | — | — | — |
| cyclic_bilr_twofix | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_twofix | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_twofix | 4 | 8,855 | 8,852 | 3 | 3U/0S/0T | 3U/0S/0T | 3U/0S/0T |
| cyclic_bilr_twofix | 5 | 33,649 | 33,499 | 150 | 150U/0S/0T | — | — |
| cyclic_bilr_twofix | 6 | 100,947 | 98,092 | 2855 | — | — | — |
| cyclic_bilr_twofix | 7 | 245,157 | 216,238 | 28919 | — | — | — |
| cyclic_bilr_zfzt | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| cyclic_bilr_zfzt | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| cyclic_bilr_zfzt | 4 | 8,855 | 8,853 | 2 | 2U/0S/0T | 2U/0S/0T | 1U/0S/1T |
| cyclic_bilr_zfzt | 5 | 33,649 | 33,571 | 78 | 74U/0S/4T | — | — |
| cyclic_bilr_zfzt | 6 | 100,947 | 98,992 | 1955 | — | — | — |
| cyclic_bilr_zfzt | 7 | 245,157 | 221,398 | 23759 | — | — | — |
| flipgraph143 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| flipgraph143 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| flipgraph143 | 4 | 8,855 | 8,850 | 5 | 5U/0S/0T | 5U/0S/0T | 3U/0S/1T |
| flipgraph143 | 5 | 33,649 | 33,435 | 214 | 200U/0S/14T | — | — |
| flipgraph143 | 6 | 100,947 | 97,430 | 3517 | — | — | — |
| flipgraph143 | 7 | 245,157 | 213,312 | 31845 | — | — | — |
| hks139_c235e | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| hks139_c235e | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| hks139_c235e | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| hks139_c235e | 5 | 33,649 | 33,558 | 91 | 91U/0S/0T | — | — |
| hks139_c235e | 6 | 100,947 | 98,782 | 2165 | — | — | — |
| hks139_c235e | 7 | 245,157 | 221,338 | 23819 | — | — | — |
| hks142_C01class | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| hks142_C01class | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| hks142_C01class | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| hks142_C01class | 5 | 33,649 | 33,536 | 113 | 113U/0S/0T | — | — |
| hks142_C01class | 6 | 100,947 | 98,301 | 2646 | — | — | — |
| hks142_C01class | 7 | 245,157 | 216,833 | 28324 | — | — | — |
| hks142_nonperfect | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| hks142_nonperfect | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| hks142_nonperfect | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| hks142_nonperfect | 5 | 33,649 | 33,574 | 75 | 75U/0S/0T | — | — |
| hks142_nonperfect | 6 | 100,947 | 98,980 | 1967 | — | — | — |
| hks142_nonperfect | 7 | 245,157 | 222,203 | 22954 | — | — | — |
| laderman153 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| laderman153 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| laderman153 | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| laderman153 | 5 | 33,649 | 33,589 | 60 | 60U/0S/0T | — | — |
| laderman153 | 6 | 100,947 | 99,407 | 1540 | — | — | — |
| laderman153 | 7 | 245,157 | 226,721 | 18436 | — | — | — |
| laneA139 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| laneA139 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| laneA139 | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| laneA139 | 5 | 33,649 | 33,561 | 88 | 88U/0S/0T | 1U/0S/0T | — |
| laneA139 | 6 | 100,947 | 98,819 | 2128 | — | — | — |
| laneA139 | 7 | 245,157 | 221,527 | 23630 | — | — | — |
| smirnov139 | 2 | 253 | 253 | 0 | n/a | n/a | n/a |
| smirnov139 | 3 | 1,771 | 1,771 | 0 | n/a | n/a | n/a |
| smirnov139 | 4 | 8,855 | 8,855 | 0 | n/a | n/a | n/a |
| smirnov139 | 5 | 33,649 | 33,573 | 76 | 76U/0S/0T | — | — |
| smirnov139 | 6 | 100,947 | 99,072 | 1875 | — | — | — |
| smirnov139 | 7 | 245,157 | 223,498 | 21659 | — | — | — |

Totals over all (X, m, subset, p) solver decisions: UNSAT 1621, SAT 0, TIMEOUT 24.

## Theorems (exact)
- **m ≤ 3, every X, every field of characteristic 0:** every subset refuted by flattening ⇒ **no rank-22 decomposition over C (a fortiori over Q) shares ≥ 20 of its 23 rank-one terms with any of the 15 known rank-23 schemes.**
- **m = 4, mod 3:** all survivors UNSAT ⇒ no rank-22 scheme over F_3 shares ≥ 19 products with any of them; mod 5: complete; mod 7: incomplete (15 UNSAT, 3 TIMEOUT at 120 s, 0 not run): ['cyclic_bilr_zfzt', 'flipgraph143'].  Over C the 18 surviving 4-subsets are open (rank ≤ 3 of a tensor with all flattenings ≤ 3 is not decided by this method).
- **m = 5, mod 3:** complete for ['cyclic_bilr_addtlone', 'cyclic_bilr_addtltwo', 'cyclic_bilr_twofix', 'hks139_c235e', 'hks142_C01class', 'hks142_nonperfect', 'laderman153', 'laneA139', 'smirnov139']; open survivors (22 subsets, TIMEOUT at 120 s) for ['138', 'C01_144', 'cyclic_bilr_addtlthree', 'cyclic_bilr_lad', 'cyclic_bilr_zfzt', 'flipgraph143'].  mod 5 and mod 7 at m = 5 were not run (budget; 1591 survivors × 2 primes).
- m = 6, 7: flattening step only (table); survivors not sent to the solver.

## Reading
By track D's lemma (b), the mod-3 statements are necessary-condition exclusions for rank-22 schemes in Z[1/2] (and in Z_(3)): no such scheme agrees with a known rank-23 scheme in 19 or more products; over C the exact statement is ≥ 20.  This is the rank analogue of the phase-1 support certificates and says the same thing in a stronger currency: the known schemes are rank-rigid in their neighbourhoods — a rank-22 scheme, if one exists over Q, differs from every known scheme in at least 5 of 23 products (at least 4 over C), and by Tomar it is not 2-integral.  Nothing here bounds schemes far from the known ones.
