# Phase 9: more schemes of support 138 (3 November 2026)

## 1. Result

The rank-23 schemes over Q that have exactly the support pattern of R form one rational curve. Up to rescaling of the products and diagonal changes of basis they are the schemes S(v), v rational, v not 0 or 1/2, whose coefficients are R's coefficients times (2v - 1)^a v^b with a and b in {-1, 0, 1}. R is S(1), and the two Phase 8 siblings A and B are equivalent to S(1/4) and S(-1/2). Two members S(v) and S(v') are equivalent under the symmetries of the tensor if and only if j(v) = j(v'), where j(v) = v^2 / (2v - 1), which happens exactly when v' = v or v' = v / (2v - 1). The set of values of j is infinite, so there are infinitely many pairwise inequivalent schemes of rank 23 and support 138. Since u and v are ratios of products of coefficients, a member has a representative with coefficients in Z[1/2] only if u and v are signed powers of 2, and u = 2v - 1 then leaves v = 1, 1/4, -1/2, that is j = 1 and -1/8 (R, and the class of A and B), the Phase 8 count.

Twenty new classes with small coefficients (height at most 7) are saved as explicit schemes in the hill format. Each was checked exactly: all 729 coefficient identities, rank 23, support 138 and no zero factor. The complete equivalence test, run on all 231 pairs among R, A and the twenty, returned 231 inequivalent and 0 equivalent, in agreement with the invariant j. Neither the family nor the four support-139 classes degenerate to a scheme of smaller support, and the flip components of R and of six new members over Z[1/6], up to support cap 142, contain no scheme of support 138 other than their start.

## 2. The support pattern of R

R has 138 nonzero coefficients. On its pattern the 729 cells of the tensor receive 27 target cells with one term, 65 zero cells with two terms and 4 zero cells with three terms; every other cell receives no term. The one-term and two-term cells give 92 binomial equations of rank 84. Their lattice is saturated in Z^138, so the rational solutions are R times the points of a torus of dimension 54. The rescalings of the products and the diagonal changes of basis act on this torus through a subtorus of dimension 52, whose lattice is also saturated, so the quotient is a torus of dimension 2 with coordinates (u, v), normalised to (1, 1) at R. Each of the four three-term cells reduces on this quotient to the same equation u = 2v - 1 (checked for 4 of 4 cells). The schemes with R's pattern are therefore the points of this curve, and distinct values of v are not related by rescaling and diagonal changes of basis.

The exponents of the 138 coefficients are distributed as follows (coefficient = R's coefficient times u^a v^b).

| a | b | coefficients |
|---|---|---|
| -1 | -1 | 1 |
| -1 | 0 | 5 |
| -1 | 1 | 12 |
| 0 | -1 | 11 |
| 0 | 0 | 74 |
| 0 | 1 | 20 |
| 1 | -1 | 10 |
| 1 | 0 | 5 |

## 3. Classification up to the symmetries of the tensor

Write the three factors of product t as matrices A_t[x][y] = u[3x+y], B_t[y][z] = v[3y+z], C_t[z][x] = w[3z+x]. For two products p and q, the traces tr(A_p B_b1 C_c1 A_q B_b2 C_c2) with {b1, b2} = {c1, c2} = {p, q} do not change under a change of basis, because the basis-change matrices cancel around the trace, and do not change under rescaling, because each product appears once in each slot. The cyclic shift and the transposition map this set of traces onto itself. The multiset of their nonzero values is therefore an invariant of the equivalence class.

On S(v) these traces were computed as Laurent polynomials in u and v (343 nonzero, 16 distinct) and reduced on the curve by exact polynomial identities. With u = 2v - 1, the nonzero values are 1 (305 times), 2 (3), -1 (2), -u (2), -1/u (2), 1/(2v) (11), u/(2v) (11), 2v/u (2) and 2v (2); 3 traces vanish identically on the curve and none is left unmatched (0). Writing s = u + 1/u = 4j - 2, the polynomial with these roots is (X - 1)^305 (X - 2)^3 (X + 1)^2 (X^2 + sX + 1)^2 (X^2 - X + 1/(4j))^11 (X^2 - 4jX + 4j)^2. A root other than 1 has multiplicity at least 11 only if it is a root of X^2 - X + 1/(4j): the quadratic X^2 + sX + 1 has a double root only at -1 (s = 2) and X^2 - 4jX + 4j only at 2 (j = 1), so the factors for 2 and -1 together with the two quadratics give any other number multiplicity at most 7, and 1 is never a root of X^2 - X + 1/(4j). The multiset therefore determines X^2 - X + 1/(4j) and hence j. Equivalent members have equal j.

For the converse, the 1,296 maps built from the six slot permutations and three permutation matrices were applied to R; 2 of them preserve its support pattern, the identity and the map g that sends (A, B, C) to (B^T, A^T, C^T) and then permutes the three bases by (0, 2, 1), (2, 1, 0), (0, 2, 1). For g the element tau(v) of rescalings and diagonal changes of basis with g S(v) = tau(v) S(v / (2v - 1)) was solved exactly: its entries are signed powers of 2 times monomials in u and v, found by solving the integer systems for the exponents of u, of v and of 2 and the system for the signs over F_2. The identity holds coefficient by coefficient as an identity of monomials, so for every v; it was also evaluated exactly at v = 2, 3, -1, 5/7, -11/3, 13/4, 1/4, where it holds in 7 of 7 cases. Since j(v) = j(v') has exactly the solutions v' = v and v' = v / (2v - 1), the classes on the curve are in bijection with the values of j. The only fixed point of v -> v / (2v - 1) is v = 1, so R is the only member whose class meets the curve once.

## 4. Explicit new schemes

For each class with v = p/q, |p| and |q| at most 8, both members v and v/(2v - 1) were brought to small coefficients by rescaling and diagonal changes of basis (an integer program for each prime that minimises the sum of the absolute valuations), and the twenty classes with the smallest height were kept. The height is the largest absolute numerator or denominator. R itself reduces to height 2 in this way (`R_rescaled_height2.json`).

| file | v | j | height | support | rank | valid | no zero factor |
|---|---|---|---|---|---|---|---|
| `S138_vm1_1.json` | -1 | -1/3 | 3 | 138 | 23 | True | True |
| `S138_v3_2.json` | 3/2 | 9/8 | 3 | 138 | 23 | True | True |
| `S138_vm1_4.json` | -1/4 | -1/24 | 3 | 138 | 23 | True | True |
| `S138_vm3_2.json` | -3/2 | -9/16 | 4 | 138 | 23 | True | True |
| `S138_v2_1.json` | 2 | 4/3 | 4 | 138 | 23 | True | True |
| `S138_vm1_6.json` | -1/6 | -1/48 | 4 | 138 | 23 | True | True |
| `S138_vm2_1.json` | -2 | -4/5 | 5 | 138 | 23 | True | True |
| `S138_v5_2.json` | 5/2 | 25/16 | 5 | 138 | 23 | True | True |
| `S138_vm1_8.json` | -1/8 | -1/80 | 5 | 138 | 23 | True | True |
| `S138_vm3_4.json` | -3/4 | -9/40 | 5 | 138 | 23 | True | True |
| `S138_v5_4.json` | 5/4 | 25/24 | 5 | 138 | 23 | True | True |
| `S138_vm1_3.json` | -1/3 | -1/15 | 5 | 138 | 23 | True | True |
| `S138_vm5_2.json` | -5/2 | -25/24 | 6 | 138 | 23 | True | True |
| `S138_v3_1.json` | 3 | 9/5 | 6 | 138 | 23 | True | True |
| `S138_vm3_1.json` | -3 | -9/7 | 7 | 138 | 23 | True | True |
| `S138_v7_2.json` | 7/2 | 49/24 | 7 | 138 | 23 | True | True |
| `S138_vm5_4.json` | -5/4 | -25/56 | 7 | 138 | 23 | True | True |
| `S138_v7_4.json` | 7/4 | 49/40 | 7 | 138 | 23 | True | True |
| `S138_vm2_3.json` | -2/3 | -4/21 | 7 | 138 | 23 | True | True |
| `S138_vm1_5.json` | -1/5 | -1/35 | 7 | 138 | 23 | True | True |

The complete equivalence test of the re-verification (gl_full_test.complete_test) was run as an independent check. Its two controls, S(1/4) against A and S(-1/2) against B, both returned equivalent. On the 231 pairs among R, A and the twenty schemes it returned 231 inequivalent, as the invariant j requires, at about 5.5 s per pair.

## 5. Searches for other schemes of support at most 138

Degeneration. A path along the family with all coefficients finite and some tending to zero would end in a scheme of smaller support. Up to a positive factor the valuations of (u, v) along such a path are (0, 0), (0, 1), (1, 0) or (-1, -1), for v tending to an ordinary value, to 0, to 1/2 or to infinity. The linear program over rescalings and diagonal changes of basis found at most 0 vanishing coefficients in the first case and no feasible point in the other three (status 2, 2, 2: some coefficient has to grow). For the four classes of support 139 (Smirnov, LaneA, C235e, ClassD) the schemes with the same pattern form a torus of dimension 55, 55, 55, 55 with no three-term cell, 3 dimensions beyond the 52, 52, 52, 52 of the trivial moves, and the same program found at most 0 vanishing coefficients in each.

Special points. On R's pattern, 0 pairs of factors in the same slot share a support of two or more entries, so no factor pair becomes proportional at a special value of v. The only proportional pairs are 4 pairs of single-entry factors, proportional for every v. Every member therefore has the same proportional factor pairs as R, and no value of v opens a flip that R lacks.

Flip components over Z[1/6]. Of the 20 new schemes, 6 have coefficients in Z[1/6]. The Phase 8 program bfsdy.exe enumerated the flip component of each, and of R, on the grid with denominator 24 and numerators of absolute value at most 192 (coefficients of absolute value at most 8, as in the Phase 8 runs over Z[1/8]), with the multipliers 1, -1, 2, -2, 1/2, -1/2, 3, -3, 1/3, -1/3, 4, -4, 1/4 and -1/4, at increasing support caps.

| start | cap | states | closed | support histogram |
|---|---|---|---|---|
| R_rescaled_height2 | 139 | 3 | yes | 138:1 139:2 |
| R_rescaled_height2 | 140 | 363 | yes | 138:1 139:2 140:360 |
| R_rescaled_height2 | 141 | 1040 | yes | 138:1 139:2 140:360 141:677 |
| R_rescaled_height2 | 142 | 49506 | yes | 138:1 139:2 140:649 141:1402 142:47452 |
| R_rescaled_height2 | 143 | 400000 | no (state limit) | 138:1 139:2 140:3432 141:3319 142:64582 143:328664 |
| S138_v2_1 | 139 | 3 | yes | 138:1 139:2 |
| S138_v2_1 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_v2_1 | 141 | 992 | yes | 138:1 139:2 140:360 141:629 |
| S138_v2_1 | 142 | 35069 | yes | 138:1 139:2 140:424 141:866 142:33776 |
| S138_v3_2 | 139 | 3 | yes | 138:1 139:2 |
| S138_v3_2 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_v3_2 | 141 | 1008 | yes | 138:1 139:2 140:360 141:645 |
| S138_v3_2 | 142 | 35141 | yes | 138:1 139:2 140:424 141:886 142:33828 |
| S138_vm1_1 | 139 | 3 | yes | 138:1 139:2 |
| S138_vm1_1 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_vm1_1 | 141 | 1040 | yes | 138:1 139:2 140:360 141:677 |
| S138_vm1_1 | 142 | 49378 | yes | 138:1 139:2 140:649 141:1402 142:47324 |
| S138_vm1_4 | 139 | 3 | yes | 138:1 139:2 |
| S138_vm1_4 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_vm1_4 | 141 | 1124 | yes | 138:1 139:2 140:360 141:761 |
| S138_vm1_4 | 142 | 35213 | yes | 138:1 139:2 140:424 141:986 142:33800 |
| S138_vm1_6 | 139 | 3 | yes | 138:1 139:2 |
| S138_vm1_6 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_vm1_6 | 141 | 1124 | yes | 138:1 139:2 140:360 141:761 |
| S138_vm1_6 | 142 | 35165 | yes | 138:1 139:2 140:424 141:986 142:33752 |
| S138_vm3_2 | 139 | 3 | yes | 138:1 139:2 |
| S138_vm3_2 | 140 | 363 | yes | 138:1 139:2 140:360 |
| S138_vm3_2 | 141 | 1008 | yes | 138:1 139:2 140:360 141:645 |
| S138_vm3_2 | 142 | 35093 | yes | 138:1 139:2 140:424 141:886 142:33780 |

In 29 of 29 runs the states reached include exactly one scheme of support 138, the start, and no run reached a support below 138. The program identifies states by a hash, which the Lean re-implementation of Phase 8 found is computed with 32-bit arithmetic on Windows; a collision could merge two states and lower a count, but cannot create a scheme. A run marked as not closed stopped at the state limit of 400,000 and is not exhaustive.

## 6. What this changes

The Phase 8 statement that there are three exact schemes of support 138, forming two classes up to symmetry, holds for coefficients in Z[1/2] and is the dyadic part of this result: the dyadic points of the curve are v = 1, 1/4 and -1/2. Over Q the count of classes is infinite. All of them have R's support pattern up to the symmetries, and no scheme of support 138 with a different pattern is known to the campaign. None has support below 138, so the hill score of the campaign is unchanged.

## 7. Files

`family138.py` derives the family from R and writes `results/family.json` (exponents of every coefficient), `results/members/*.json` (the twenty schemes and R at height 2), `results/verify.json` and `results/equivalence.json`. `classify138.py` writes `results/classification.json` (saturation, closed form of the invariant, automorphism and tau). `degenerate138.py` writes `results/degeneration.json`. `bfs6_runner.py` writes `bfs6/results.jsonl`. `flipq.py` is a slower search over Q with cancellation multipliers, used only for a timing test. This report is generated by `make_report138.py`.

## Correction (28 December 2026)

The dyadic statement in the first paragraph is correct, but its reason was not: "u and v are ratios of products of
coefficients" does not imply that they are signed powers of 2, because Z[1/2] is not closed under division (3 and 5 lie
in it, 3/5 does not). The repaired argument: if any scheme equivalent to S(v), with any support, has all coefficients in
D = Z[1/2], then all its traces lie in D. The multiset of traces is an invariant (Step 2) and contains 2v, 1/(2v), u/(2v)
and 2v/u, so x = 2v and u/x are units of D, hence u = x - 1 is a unit too. Clearing powers of 2 from x - (x - 1) = 1
leaves a signed relation among three powers of 2, one of them 1, which forces magnitudes 1, 1 and 2; so x is 2, 1/2 or -1,
and v is 1, 1/4 or -1/2. The text above is kept as generated on its date; `make_report138.py` now prints the repaired
argument. Found by the referee of the paper (December 2026).
