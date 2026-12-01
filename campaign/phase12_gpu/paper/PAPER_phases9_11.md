# Draft sections for Phases 9, 10 and 11

Draft of 15 November 2026 for insertion after Section 12 of the paper (version 1.2). The new sections are numbered 13, 14 and 15. Cross-references to the present Sections 13 to 16 use the numbers they will carry after renumbering: Section 16 for the failures, errors and corrections, Section 17 for the discussion, Section 18 for reproducibility and Section 19 for the re-verification. References to Sections 1 to 12 are unchanged. The list of proposed edits at the end names its locations by the present section numbers.

Sources. Section 13 rests on phase9_more138/RESULT_phase9_more138.md, Section 14 on phase10_search/RESULT_phase10_search.md and Section 15 on phase11_methods/RESULT_phase11_methods.md. All three phases are recorded in the hash-chained ledger phase11_methods/ledger.jsonl, whose entry numbers are cited where an entry carries a statement that the reports do not give in full.

## 13. Phase 9: the support-138 schemes on the pattern of R form a one-parameter family

Phase 8 left two exact schemes of support 138 up to symmetry, R and A, on one support pattern (Section 12.2, as corrected in Section 19.3). The Jacobian computation of Section 12.2.3 had also shown that each of them lies on a real one-parameter family of support-138 schemes, of which only three points are dyadic. Phase 9 (3 November 2026) asked which rational points that family has, how many of them are inequivalent under the symmetries of the tensor, and whether any of them, or any limit of them, leads to a scheme of smaller support (phase9_more138/RESULT_phase9_more138.md; code and outputs in phase9_more138/). The schemes of the phase are recorded in the Phase 11 ledger, which took over the earlier records when it was opened on 4 November: entries 139 and 140 hold A and B, and entries 141 to 160 hold the twenty new schemes of Section 13.3 with their parameters (Section 15.1 describes the ledger).

A few terms recur. A cell is one of the 729 index triples $(\alpha, \beta, \gamma)$ of the Brent equations (Section 2.2); a target cell has right-hand side 1 and a zero cell has right-hand side 0. On a fixed support pattern a cell receives one term for each product whose three factors are nonzero at the three positions of the cell. A target cell with one term forces a monomial in the coefficients to equal 1, and a zero cell with two terms forces a binomial equation; we call the cells with one or two terms the binomial cells. The trivial moves are the rescalings of single products (Section 2.3) and the diagonal changes of basis, which both keep the pattern. The height of a rational scheme is the largest absolute value of a numerator or denominator among its coefficients.

### 13.1 The schemes with the support pattern of R

R has 138 nonzero coefficients. On its pattern, 27 target cells receive one term, 65 zero cells receive two terms and 4 zero cells receive three terms; every other cell receives no term. The 92 binomial cells give 92 binomial equations whose exponent vectors have rank 84. Their lattice is saturated in $\mathbb{Z}^{138}$, so the rational solutions of these equations are R multiplied position by position by the points of a torus of dimension 54. The trivial moves act on this torus through a subtorus of dimension 52, whose lattice is also saturated, and the quotient is a torus of dimension 2. Its coordinates $(u, v)$ are normalised to $(1, 1)$ at R. Each of the four three-term cells reduces on the quotient to the same equation, $u = 2v - 1$ (checked for 4 of 4 cells). The schemes with R's pattern are therefore the points of this curve, and distinct values of $v$ are not related by trivial moves (RESULT_phase9_more138.md, Section 2).

Up to trivial moves, the rank-23 schemes over Q that have exactly the support pattern of R are the schemes $S(v)$, $v$ rational with $v \neq 0$ and $v \neq 1/2$, whose coefficients are the coefficients of R multiplied by $(2v - 1)^a v^b$ with $a$ and $b$ in $\{-1, 0, 1\}$. R is $S(1)$. Table 13.1 gives the number of coefficients for each pair of exponents.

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

Table 13.1 shows that 74 of the 138 coefficients are the same in every member of the family and that every other coefficient changes with $v$ by a factor of $v$, of $2v - 1$ or of their inverses.

The result agrees with Phase 8. There the Jacobian of the Brent equations on the 138 positions had rank 85, which left one direction beyond the 52 trivial ones (Section 12.2.3). Here the binomial cells leave two dimensions beyond the trivial moves, and the three-term cells remove one of them. Phase 2 had followed the real family of R numerically (Section 6); Phase 9 gives its rational points in closed form.

### 13.2 Classification up to the symmetries of the tensor

Equivalent schemes have equal invariants, so the classification needs an invariant that separates the members of the family. Write the three factors of product $t$ as matrices $A_t[x][y] = u_t[3x+y]$, $B_t[y][z] = v_t[3y+z]$ and $C_t[z][x] = w_t[3z+x]$; the factor vectors $u_t$ and $v_t$ are unrelated to the coordinates $u$ and $v$ of Section 13.1. For two products $p$ and $q$ consider the traces $\mathrm{tr}(A_p B_{b_1} C_{c_1} A_q B_{b_2} C_{c_2})$ with $\{b_1, b_2\} = \{c_1, c_2\} = \{p, q\}$. A change of basis does not change them, because the basis-change matrices cancel around the trace, and a rescaling does not change them, because each product appears once in each slot. The cyclic shift and the transposition map the set of these traces onto itself. The multiset of their nonzero values is therefore an invariant of the equivalence class.

On $S(v)$ the traces were computed as Laurent polynomials in $u$ and $v$, 343 of them nonzero and 16 distinct, and reduced on the curve by exact polynomial identities. With $u = 2v - 1$ the nonzero values are 1 (305 times), 2 (3 times), $-1$ (2), $-u$ (2), $-1/u$ (2), $1/(2v)$ (11), $u/(2v)$ (11), $2v/u$ (2) and $2v$ (2). Three traces vanish identically on the curve, and none is left unmatched. Define $j(v) = v^2/(2v - 1)$ and $s = u + 1/u = 4j - 2$. The polynomial whose roots are these values, with their multiplicities, is

$$(X-1)^{305}\,(X-2)^{3}\,(X+1)^{2}\,(X^2+sX+1)^{2}\,\left(X^2-X+\tfrac{1}{4j}\right)^{11}\,(X^2-4jX+4j)^{2}.$$

A root other than 1 has multiplicity at least 11 only if it is a root of $X^2 - X + 1/(4j)$. The quadratic $X^2 + sX + 1$ has a double root only at $-1$ (when $s = 2$), and $X^2 - 4jX + 4j$ has one only at 2 (when $j = 1$), so the factors for 2 and $-1$ and these two quadratics give any other number a multiplicity of at most 7; and 1 is never a root of $X^2 - X + 1/(4j)$. The multiset therefore determines $X^2 - X + 1/(4j)$, and hence $j$. Equivalent members have equal $j$.

For the converse, the 1,296 maps built from the six slot permutations and a permutation matrix for each of the three bases were applied to R. Two of them preserve its support pattern: the identity, and the map $g$ that sends $(A, B, C)$ to $(B^T, A^T, C^T)$ and then permutes the three bases by (0, 2, 1), (2, 1, 0) and (0, 2, 1). For $g$ the trivial move $\tau(v)$ with $g\,S(v) = \tau(v)\,S(v/(2v-1))$ was solved exactly. Its entries are signed powers of 2 times monomials in $u$ and $v$; they were found by solving integer systems for the exponents of $u$, of $v$ and of 2, and a system over F2 for the signs. The identity holds coefficient by coefficient as an identity of monomials, and therefore for every $v$. It was also evaluated exactly at $v$ = 2, 3, $-1$, 5/7, $-11/3$, 13/4 and 1/4, and it holds in 7 of 7 cases. Since $j(v) = j(v')$ has exactly the solutions $v' = v$ and $v' = v/(2v - 1)$, the classes on the curve are in bijection with the values of $j$. These values form an infinite set, so there are infinitely many pairwise inequivalent rank-23 schemes of support 138. The only fixed point of $v \mapsto v/(2v - 1)$ is $v = 1$, so R is the only member whose class meets the curve in a single point (RESULT_phase9_more138.md, Section 3; classify138.py, results/classification.json).

The dyadic members follow from the same description. Since $u$ and $v$ are ratios of products of coefficients, a member has a representative with coefficients in Z[1/2] only if $u$ and $v$ are signed powers of 2. With $u = 2v - 1$ this leaves $v = 1$, $1/4$ and $-1/2$, that is $j = 1$ (R) and $j = -1/8$. The Phase 8 schemes A and B are equivalent to $S(1/4)$ and $S(-1/2)$. These two values are exchanged by $v \mapsto v/(2v - 1)$ and have the same $j$, so the family gives the Phase 8 count in the form in which Section 19.3 corrected it: three dyadic files, two classes, with A and B in one class (ledger entries 139 and 140, which record A with $j = -1/8$ and B as a known 138 of the same class).

### 13.3 Twenty explicit new schemes

For each class with $v = p/q$ and $|p|$ and $|q|$ at most 8, both members $v$ and $v/(2v - 1)$ were brought to small coefficients by trivial moves, with an integer program for each prime that minimises the sum of the absolute valuations, and the twenty classes of smallest height were kept. R itself reduces to height 2 in this way (R_rescaled_height2.json). Each of the twenty schemes was checked exactly: all 729 identities, rank 23, support 138 and no zero factor. They are saved as explicit schemes in the hill format (RESULT_phase9_more138.md, Section 4; results/members/).

| file | v | j | height |
|---|---|---|---|
| S138_vm1_1.json | -1 | -1/3 | 3 |
| S138_v3_2.json | 3/2 | 9/8 | 3 |
| S138_vm1_4.json | -1/4 | -1/24 | 3 |
| S138_vm3_2.json | -3/2 | -9/16 | 4 |
| S138_v2_1.json | 2 | 4/3 | 4 |
| S138_vm1_6.json | -1/6 | -1/48 | 4 |
| S138_vm2_1.json | -2 | -4/5 | 5 |
| S138_v5_2.json | 5/2 | 25/16 | 5 |
| S138_vm1_8.json | -1/8 | -1/80 | 5 |
| S138_vm3_4.json | -3/4 | -9/40 | 5 |
| S138_v5_4.json | 5/4 | 25/24 | 5 |
| S138_vm1_3.json | -1/3 | -1/15 | 5 |
| S138_vm5_2.json | -5/2 | -25/24 | 6 |
| S138_v3_1.json | 3 | 9/5 | 6 |
| S138_vm3_1.json | -3 | -9/7 | 7 |
| S138_v7_2.json | 7/2 | 49/24 | 7 |
| S138_vm5_4.json | -5/4 | -25/56 | 7 |
| S138_v7_4.json | 7/4 | 49/40 | 7 |
| S138_vm2_3.json | -2/3 | -4/21 | 7 |
| S138_vm1_5.json | -1/5 | -1/35 | 7 |

The table shows twenty values of $j$, all different from each other and from the values 1 and $-1/8$ of R and A, with heights from 3 to 7. Each scheme has rank 23, support 138 and no zero factor, and each satisfies all 729 identities exactly. The ledger lists the same twenty values of $v$ and $j$ in this order (entries 141 to 160, method R01).

The complete equivalence test of the re-verification (gl_full_test.complete_test, the test of Sections 19.3 and 19.4) was run as an independent check of the invariant. Its two controls, $S(1/4)$ against A and $S(-1/2)$ against B, both returned equivalent. On the 231 pairs among R, A and the twenty schemes it returned 231 inequivalent and 0 equivalent, as the invariant $j$ requires, at about 5.5 s per pair (results/equivalence.json).

### 13.4 Searches for other schemes of support at most 138

Three searches asked whether the family, or anything next to it, contains a scheme of support below 138 (RESULT_phase9_more138.md, Section 5).

Degeneration. A path along the family on which all coefficients stay finite and some tend to zero would end in a scheme of smaller support. Up to a positive factor the valuations of $(u, v)$ along such a path are $(0, 0)$, $(0, 1)$, $(1, 0)$ or $(-1, -1)$, for $v$ tending to an ordinary value, to 0, to 1/2 or to infinity. A linear program over rescalings and diagonal changes of basis found at most 0 vanishing coefficients in the first case and no feasible point in the other three (status 2, 2, 2: some coefficient has to grow). For the four support-139 classes (Smirnov, Lane A, c235e and class D) the schemes with the same pattern form a torus of dimension 55 in each case, with no three-term cell, 3 dimensions beyond the 52 of the trivial moves, and the same program found at most 0 vanishing coefficients for each. Neither the family nor the four 139 classes degenerate in this way to a scheme of smaller support (degenerate138.py, results/degeneration.json).

Special points. A flip needs two factors in the same slot that are proportional. On R's pattern, 0 pairs of factors in the same slot share a support of two or more entries, so no pair of factors becomes proportional at a special value of $v$. The only proportional pairs are 4 pairs of single-entry factors, which are proportional for every $v$. Every member therefore has the same proportional pairs as R, and no value of $v$ opens a flip that R lacks.

Flip components over Z[1/6]. Of the 20 new schemes, 6 have coefficients in Z[1/6]. The Phase 8 program bfsdy.exe enumerated the flip component of each of them, and of R, on the grid of denominator 24 with numerators of absolute value at most 192, that is with coefficients of absolute value at most 8 as in the Phase 8 runs over Z[1/8]. The multipliers were 1, $-1$, 2, $-2$, 1/2, $-1/2$, 3, $-3$, 1/3, $-1/3$, 4, $-4$, 1/4 and $-1/4$, and the support caps increased from 139. Table 13.2 gives the number of states at each cap; every run in the table closed.

| start | cap 139 | cap 140 | cap 141 | cap 142 |
|---|---|---|---|---|
| R_rescaled_height2 | 3 | 363 | 1040 | 49506 |
| S138_v2_1 | 3 | 363 | 992 | 35069 |
| S138_v3_2 | 3 | 363 | 1008 | 35141 |
| S138_vm1_1 | 3 | 363 | 1040 | 49378 |
| S138_vm1_4 | 3 | 363 | 1124 | 35213 |
| S138_vm1_6 | 3 | 363 | 1124 | 35165 |
| S138_vm3_2 | 3 | 363 | 1008 | 35093 |

Table 13.2 shows that every component holds 3 states at cap 139 (support histogram 138: 1, 139: 2) and 363 at cap 140 (138: 1, 139: 2, 140: 360). The sizes begin to differ between starts at cap 141; for R the histogram at cap 142 is 138: 1, 139: 2, 140: 649, 141: 1402, 142: 47452. A run from R at cap 143 stopped at the state limit of 400,000 states (138: 1, 139: 2, 140: 3432, 141: 3319, 142: 64582, 143: 328664) and is not exhaustive. In 29 of 29 runs the states reached include exactly one scheme of support 138, the start, and no run reached a support below 138 (bfs6_runner.py, bfs6/results.jsonl).

The program identifies states by a hash. Section 19.4 calls it a 64-bit hash; the Phase 9 report states that the Lean re-implementation of Phase 8 found it to be computed with 32-bit arithmetic on Windows. A collision could merge two states and lower a count, but it cannot create a scheme. These components extend the Phase 8 components of R over Z[1/2] (Section 12.3.2) to a grid that contains thirds, at caps up to 142.

### 13.5 What Phase 9 changes

The Phase 8 statement that there are three exact schemes of support 138, forming two classes up to symmetry, holds for coefficients in Z[1/2]. It is the dyadic part of the Phase 9 result, whose dyadic points are $v$ = 1, 1/4 and $-1/2$. Over Q the number of classes is infinite. All of them have R's support pattern up to the symmetries, and at the end of Phase 9 no scheme of support 138 with a different pattern was known to the campaign. None has support below 138, so the hill score of the campaign did not change (RESULT_phase9_more138.md, Section 6).

The statements of Sections 17.1 and 17.8 that count two support-138 schemes up to symmetry therefore refer to dyadic coefficients. All members of the family are derived from R by trivial moves and by the parametrisation, so they share the unresolved provenance of R (Section 12.1.6).

The programs are in phase9_more138/. family138.py derives the family from R and writes results/family.json (the exponents of every coefficient), results/members/ (the twenty schemes and R at height 2), results/verify.json and results/equivalence.json. classify138.py writes results/classification.json (saturation, closed form of the invariant, automorphism and $\tau$). degenerate138.py writes results/degeneration.json, and bfs6_runner.py writes bfs6/results.jsonl. flipq.py, a slower search over Q with cancellation multipliers, was used only for a timing test. The report is generated by make_report138.py.

## 14. Phase 10: more members of the family, and searches that can go below 138

Phase 10 (3 and 4 November 2026) had two aims (phase10_search/RESULT_phase10_search.md; code and outputs in phase10_search/). The first was to write out more members of the family $S(v)$ and to test whether every support-138 scheme the campaign had produced, over any field, lies on the pattern of R. The second was to search for schemes of support at most 138, and for schemes of rank 22, with methods most of which act on support patterns and on solution tori of the kind described in Section 13.1, not on single schemes. Thirteen methods were built and run, each with positive controls where one could be constructed. None produced a scheme of support below 138, a support-138 scheme on a new pattern, or a scheme of rank 22. Several of the negative results are proofs over every field for the configurations they cover; the others are searches whose scope is stated below (RESULT_phase10_search.md, Section 1).

Most of the proofs rest on one necessary condition. A support pattern is admissible if every target cell keeps a term and no zero cell keeps exactly one term. A scheme over any field has an admissible pattern: a target cell without a term would give 0 instead of 1, and a zero cell with exactly one term would make a product of nonzero coefficients vanish. An integer program that finds no admissible pattern in a set of patterns therefore proves that no scheme over any field has a pattern in that set. The Phase 10 records were transcribed into the Phase 11 ledger: the 40 new members are entries 161 to 200, the methods run from starts that do not derive from R are entries 201 to 210 (T01 to T10 of the strict track of Section 15), and the methods run on R and its family are entries 211 to 215 (R02 to R06).

| method | input | outcome |
|---|---|---|
| family enumeration | $S(v)$, $v = p/q$ with $p$ and $q$ of absolute value at most 12 | 40 new classes; 62 in total |
| pattern lifting of mod-p schemes | 39 mod-p files of support 138 | 33 of 33 patterns are R's |
| admissible sub-patterns and exact solving | 4414 flip-component states, 8822 collection schemes | nothing below 138; only R's pattern at 138 |
| toric degeneration with exact limits | same inputs | lowest valid limit 138 in R's components (R's pattern), 139 in the collection |
| special points (new flips) | 94 candidates in R's components, 206 in the collection | R's: 94 infeasible; collection: 206 solved, 25849 flips explored, none of support at most 138 |
| pattern rebuild over Q, two freed products, budget 138 | four 139 classes, all pairs | integer program infeasible for every pair |
| pattern rebuild over Q, three freed products, budget 138 | four 139 classes, sampled | integer program infeasible for every sample |
| iterated toric descent | 2000 collection schemes | lowest 139 |
| descent with special-point flips | 193 collection schemes | lowest 141 |
| rank 22: merges at special points | all screened tori | 0 merges |
| rank 22: a product forced to vanish | all screened tori | 0 valid |
| rank 22: pattern rebuild with one freed product vanishing | R and the four 139 classes, all pairs | integer program infeasible for every pair |
| rank 22: local rank test, exact cores | 62 classes ($K \le 5$), 4,000 collection schemes ($K \le 3$) | no reducible subset |

Table 14.1 shows the thirteen methods of Phase 10 with their inputs and outcomes. The rows that end in an infeasible integer program are statements over every field for the stated inputs; the descents are heuristics.

### 14.1 Forty further members, and the patterns of all known 138s

For $v = p/q$ with $|p|$ and $|q|$ at most 12, the 115 classes not yet distributed were brought to small coefficients by trivial moves, and the 40 of smallest height were kept (height at most 13). Every one was checked to have rank 23, support 138 and no zero factor. Together with R, A and the twenty members of Phase 9 they make 62 schemes, distributed in s138_62_classes.json. The 62 schemes have 62 distinct values of the class invariant $j$, so the classification of Section 13.2 proves them pairwise inequivalent, and each was verified exactly from the distributed file. Two examples are $v = -6$ with $j = -36/13$ and $v = -11/4$ with $j = -121/104$ (ledger entries 199 and 200). The family has infinitely many classes, so 62 is the number written out, not a limit; phase10_search/family_more.py produces more (RESULT_phase10_search.md, Section 2).

The second test concerned the mod-p schemes. The Phase 8 inventory contains 39 files of support 138 that are valid modulo a prime (22 modulo 3, 16 modulo 5 and 1 modulo 7; Section 12.2.1). Their support patterns were lifted and compared under the symmetries. The 39 files have 33 distinct patterns, and all 33 are R's pattern under the symmetries (33 of 33; results/modp_patterns.json; ledger entry 214). Every support-138 scheme that the campaign had produced, over Q or over a finite field, therefore has the support pattern of R.

### 14.2 Instruments and their controls

The pattern solver (pattern_solver.py) decides whether a support pattern carries a rational scheme. The signs come from the binomial cells over F2, the remaining freedom is a torus as in Section 13.1, and the cells with three or more terms become polynomial equations in the coordinates of the torus, which the report calls the moduli. These equations are solved by Groebner bases over Q, with an extra variable that forces every coordinate to be nonzero. The parametrisation covers every rational solution (signs over F2, absolute values on the torus), so a basis equal to $\{1\}$ for every sign choice proves that no rational scheme has the pattern. Over C the same statement would need the binomial lattice to be saturated, which is not checked for every pattern. Sign choices that the trivial moves identify are merged. The controls were three: the solver rebuilds valid schemes on the patterns of R, A and Smirnov's 139 from the pattern alone, it finds none on R's pattern minus one coefficient, and it meets a prescribed value of the moduli on R's pattern exactly. Phase 11 found one limit of the solver: it stops before it builds the equations when a pattern has more than 4,096 sign patterns, and the pattern is then undecided (ledger entry 411; Section 15.5).

Special points (pv_tools.py, special_points.py). On the solution torus of a scheme, two factors with the same support become proportional at the points where certain monomials take given values. Finding these points is an integer system for each prime and a system over F2 for the signs. A solution opens a flip that the grid searches cannot make, and proportionality in two slots at once merges two products into one, which gives rank 22. The points are re-solved on the full variety by the pattern solver and verified exactly.

Degeneration and sub-patterns (screen_states.py). A linear program finds torus directions in which coefficients tend to zero, also with a whole product forced to vanish (rank 22), and the limit is checked exactly. An integer program finds the smallest admissible sub-patterns of a pattern. The controls: the smallest admissible sub-pattern of R's pattern is R's pattern itself, nothing of 137 coefficients passes, and states of R's flip component give back R's pattern.

Pattern rebuild (qpattern_rebuild.py). $K$ products are freed, with any support or forced to vanish, the other products keep their supports, and an integer program enumerates the admissible patterns of total support at most a budget. The pattern solver then decides each of them, with the kept products free to change their values. With exactly one freed product forced to vanish, the rebuild tests rank 22. The control: from a support-139 neighbour of R, freeing the two products changed by the flip recovers valid schemes of support 138 on R's pattern.

Descent (descent.py, descent2.py) applies exact degenerations repeatedly, calls the sub-pattern solver when they stall, and in its second form also takes flips at special points. Local rank test (rank_deficiency.py). If $K$ products could be replaced by $K - 1$, their sum would have all three flattenings of rank at most $K - 1$. Every subset of $K \le 5$ products is tested in floating point, the subsets that pass are tested exactly, and a core of full multilinear rank $K - 1$ is decided exactly: it has rank $K - 1$ if and only if the slice quotients commute and are diagonalisable. The control: a scheme with one product split into two halves gives exactly that pair at $K = 2$ and the triples containing it at $K = 3$, all decided as reducible (RESULT_phase10_search.md, Section 3).

### 14.3 Screens of the flip components and of the integer collection

The screens took dumped flip components of R and of the four 139 classes, and the integer collection of Heule, Kauers and Seidl in order of support (RESULT_phase10_search.md, Section 4).

| input | states | support | moduli | merges | product vanishing | special candidates | admissible sub-patterns of at most 138 | valid limits (lowest support) |
|---|---|---|---|---|---|---|---|---|
| R_component_Z[1/2]_cap142 | 2546 | 138 to 142 | 2 to 5 | 0 | 94 directions, 0 valid | 94 | 2375 states (all of size 138) | 92 (138) |
| R_component_Z[1/24]_cap141 | 872 | 138 to 141 | 2 to 4 | 0 | 0 directions, 0 valid | 0 | 858 states (all of size 138) | 72 (138) |
| 139_components_Z[1/2]_cap141 | 996 | 139 to 141 | 3 to 5 | 0 | 0 directions, 0 valid | 0 | 0 states | 0 |
| HKS_sparsest_4000 | 4000 | 139 to 155 | 0 to 11 | 0 | 0 directions, 0 valid | 206 | 0 states | 3055 (139) |
| HKS_remaining | 4822 | 155 to 163 | 1 to 13 | 0 | 0 directions, 0 valid | 372 | 0 states | 3771 (141) |

Table 14.2 shows that admissible sub-patterns of at most 138 coefficients occur only in R's components, and only with 138 coefficients. In R's components the 4 distinct admissible sub-patterns of at most 138 coefficients are R's pattern under the symmetries (4 of 4). The report labels the patterns of the valid limits there as R neighbour [0, 1] and R pattern. The 94 directions in which a product vanishes give 5 distinct candidate patterns for rank 22, and all 5 were decided infeasible.

In the support-139 components and in the screened part of the integer collection no state has an admissible sub-pattern of at most 138 coefficients. Hence no scheme over any field with support at most 138 has a pattern contained in the pattern of any of the 996 states of the support-139 components or of the 8822 screened collection schemes. For the four 139 classes themselves the question had been asked twice before: by the dyadic sub-pattern search of Section 12.3.4, which left Lane A undecided at 400 s, and by the certificate over every field of Section 19.4, which settled it. Phase 10 extends the statement to every state of their flip components over Z[1/2] at cap 141. No merge exists on any screened torus.

Special points. In R's components 94 candidates were solved on the full variety, and all 94 are infeasible. In the integer collection 206 candidates were solved, and the flips opened at the solved points, 25849 schemes explored, reached no scheme of support at most 138 (0). The 372 candidates found in the denser part of the collection were not solved.

Descent. Iterated toric descent ran on 2000 of the 4,000 sparsest schemes of the collection, every other one in order of support. It lowered the support by up to 16; the number of schemes lowered by 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 and 16 was 189, 124, 222, 227, 206, 262, 187, 185, 138, 143, 45, 46, 13, 12 and 1. The lowest support reached is 139. The 15 support-139 schemes reached by descent or degeneration lie on the pattern shared by Smirnov's scheme, Lane A, c235e and class D (15 of 15). The four known support-139 classes have one support pattern under the symmetries and differ only in their values. The combined descent with special-point flips ran on 193 schemes and reached 141 at lowest.

Two comparisons with earlier sections are not resolved by the files. First, Section 12.2.3 enumerated the dyadic schemes on each of the four 139 patterns separately and found different counts, 1400, 1624, 1624 and 824 with $k$ from $-3$ to 3; the Phase 10 report states that the four classes share one pattern under the symmetries and does not relate it to these counts. Second, Table 13.2 gives 1040 states for R's rescaled representative at cap 141 on the grid of denominator 24, while Table 14.2 screens a component of R labelled Z[1/24] at cap 141 with 872 states. Neither report states whether these are the same computation.

### 14.4 Pattern rebuilds over Q

The pattern rebuild freed two products of each 139 class, all 253 pairs, at budget 138, and two products of R and of each 139 class with one of them forced to vanish, all 253 pairs, as a test of rank 22. Three freed products were run on a sample of 20 triples for each 139 class at budget 138 (RESULT_phase10_search.md, Section 4).

| start | freed products | budget or target | subsets | integer program |
|---|---|---|---|---|
| Smirnov, Lane A, c235e, class D | 2 | support 138 | 253 each | infeasible, 253 of 253 each |
| R, Smirnov, Lane A, c235e, class D | 2, one vanishing | rank 22 | 253 each | infeasible, 253 of 253 each |
| Smirnov, Lane A, c235e, class D | 3 | support 138 | 20 each, sampled | infeasible, 20 of 20 each |

Table 14.3 shows that no rebuild reached the pattern solver: every integer program was infeasible, so no admissible pattern existed to be decided. For the four 139 classes, freeing any two products and allowing any supports for them leaves no admissible pattern of support at most 138, and for R and the four 139 classes no admissible pattern of rank 22 exists with two freed products. These statements hold over every field. The three-product rows are samples. The neighbourhood here differs from that of the rebuild certificates of Table 1: the kept products keep their supports but not their values, and the freed products are arbitrary. The hybrid dyadic rebuild of Section 12.3.5, which ended UNKNOWN at 120 s with one freed product at budget 137, asked a related question with dyadic values on the kept pattern.

### 14.5 Rank 22

Four of the methods addressed rank 22 directly. No merge of two products at a special point exists on any screened torus (0 merges). Forcing a product to vanish gave 94 directions in R's component over Z[1/2] and none elsewhere, and none of them has a valid limit (0 valid). The pattern rebuild with one freed product forced to vanish is infeasible for all 253 pairs of R and of each 139 class (Table 14.3; ledger entry 215 for R).

The local rank test asks whether some $K$ products of a scheme have a sum of rank at most $K - 1$, which would turn the scheme into one of rank 22. Table 14.4 gives the counts.

| input | K | subsets | pass the floating test | pass the exact test | decided |
|---|---|---|---|---|---|
| 62 classes | 2 | 15686 | 0 | 0 | |
| 62 classes | 3 | 109802 | 0 | 0 | |
| 62 classes | 4 | 549010 | 248 | 248 | rank at least K: 248 |
| 62 classes | 5 | 2086238 | 9114 | 9114 | rank at least K: 9114 |
| 4000 collection schemes | 2 | 1012000 | 0 | 0 | |
| 4000 collection schemes | 3 | 7084000 | 0 | 0 | |

Table 14.4 shows that every subset that passed the floating-point test was decided exactly to have rank at least $K$. No subset of at most 5 products of the 62 classes, and no subset of at most 3 products of the 4,000 sparsest collection schemes, was found reducible; the first stage of the test is in floating point (ledger entries 213 and 210).

### 14.6 What is not covered, and what Phase 10 changes

The integer collection has 17,376 schemes. The screen covered the 4,000 sparsest and 4822 of the remaining 13,376 when the run was stopped. Patterns of rank-22 rebuilds with three freed products have dozens of moduli and are not decided by the solver; only the two-product case is settled. The descents are heuristics: they show what these moves reach, not what exists. The flip components were screened up to the caps stated, Z[1/2] at cap 142 and Z[1/24] at cap 141 for R, and Z[1/2] at cap 141 for the 139 classes (RESULT_phase10_search.md, Section 5).

Phase 10 changed three things. The family of Section 13 is now written out as 62 explicit, pairwise inequivalent classes. Every support-138 scheme that the campaign had produced, over any field, has R's pattern. Several questions that earlier phases had answered only for dyadic values or modulo a prime now have answers over every field for the inputs stated: sub-patterns of the states of the 139-class flip components (for the four classes themselves the re-verification of Section 19.4 had already given this answer), two-product pattern rebuilds of the 139 classes at support 138, and two-product rank-22 rebuilds of R and the 139 classes. No result of Phase 10 changes the hill score.

The programs are in phase10_search/: family_more.py and s138_62_classes.json for the 62 classes; pattern_solver.py, pattern_job.py, pattern_canon.py and pv_tools.py for the instruments; screen_states.py and screen/, special_points.py and special/, descent.py, descent2.py and descent/, qpattern_rebuild.py and rebuild/, and rank_deficiency.py with rank_deficiency_*.json for the runs; states/ for the dumps of the flip components and of the collection; and results/modp_patterns.json. summarize10.py writes results/summary10.json, from which make_report10.py generates the report.

## 15. Phase 11: fifty algorithms on independent starts, their configurations, and methods that start from R

Phase 11 (4 November 2026) asked two questions (phase11_methods/RESULT_phase11_methods.md, generated by make_report11.py from the ledger, from the structured outputs of the workers in agent_results/ and from the audit files in audit/). The first was whether any of a large set of algorithms not yet run in the campaign reaches support 138 or less, or rank 22, from starts that do not derive from R. The second was what further support-138 schemes can be reached from R by routes other than the parametrisation of Section 13. The phase ran on three tracks. The strict track ran 50 different algorithms, T01 to T50, from starts outside the flip component of R. The sub-method track ran 90 configurations of these 50 algorithms. The R-allowed track ran 11 ways, R07 to R17, that may use R, its family $S(v)$ and the instruments of Phases 9 and 10. No support-137 scheme and no rank-22 scheme was found on any track. The lowest support on the strict and sub-method tracks is 139, and the R-allowed track produced 27 classes of support 138 not known before, so that 89 pairwise inequivalent support-138 classes were known at the end of the phase, all on the support pattern of R (RESULT_phase11_methods.md, Section 1).

### 15.1 Design: tracks, registration and the ledger

Each method was registered in a fragment file before it ran, with its algorithm, principle, start, budget and positive control, and its result line was appended afterwards. No line was edited; corrections were appended as new lines. A coordinating process merged the fragments into the hash-chained ledger phase11_methods/ledger.jsonl and verified the chain after every merge. A strict method could use only the allowed starts and nothing derived from R. The allowed starts are the files in starts/ (the four support-139 classes, two support-142 schemes of the collection, Laderman's scheme and the six cyclic schemes of Ballard, Ikenmeyer, Landsberg and Ryder, called the BILR schemes below; ledger entry 320), the integer collection of 17,376 schemes, random states and the schoolbook scheme. A different prime, seed or parameter is a configuration of an algorithm, not a new algorithm, and was run on the sub-method track. Every scheme saved on any track was re-checked with classify_hits.py: the 729 identities exactly, rank, support, the canonical support pattern, the trace fingerprint and, on the pattern of R, the class invariant $j$ (RESULT_phase11_methods.md, Section 2). A points scale was fixed in advance: one point for a known 138, two for a new 138, ten for a 137 and one hundred for rank 22, from independent starts only.

The work was divided among several workers. The records call their parts slices 1 to 4 (the strict methods T11 to T20, T21 to T30, T31 to T40 and T41 to T50), configuration rounds (the sub-methods, in blocks of ten parents) and R-allowed rounds 1 to 3. The methods T01 to T10 are the Phase 10 methods of Section 14, recorded on the strict track with the Phase 10 report as their control.

The report was generated from 545 ledger entries, with the chain verified and the head hash beginning 37ca5a690559279b. Entries 1 to 138 transcribe the scored sweep of Phase 5, entries 139 and 140 the Phase 8 schemes A and B, and entries 141 to 215 Phases 9 and 10; all of them carry the time of 2026-11-04 11:18:27, when the ledger was opened. Entries 216 to 545 are the registrations, results, amendments and corrections of Phase 11. The ledger file now holds 556 entries. Entries 546 to 556 were appended from 14 November onwards for Phase 12, and the hash in the prev field of entry 546 begins with the same 16 characters as the head named in the report, so the chain links them to the 545 entries of Phase 11.

### 15.2 The strict track

Table 15.1 lists the 50 algorithms with the outcome code of the ledger, the best support reached and the ledger entry of the final result line. The algorithm names are shortened from the registered texts, which are in the ledger and in agent_results/.

| id | algorithm | control | outcome | best support | ledger result line |
|---|---|---|---|---|---|
| T01 | admissible sub-pattern integer program and exact rational pattern solver (Phase 10) | Phase 10 report | infeasible |  | 201 |
| T02 | toric degeneration with exact limits (Phase 10) | Phase 10 report | best_support_139 | 139 | 202 |
| T03 | special points of solution tori and the flips opened there (Phase 10) | Phase 10 report | best_support_none_le138 |  | 203 |
| T04 | pattern rebuild over Q, budget 138 (Phase 10) | Phase 10 report | infeasible |  | 204 |
| T05 | iterated toric descent with exact steps (Phase 10) | Phase 10 report | best_support_139 | 139 | 205 |
| T06 | descent alternating toric steps and special-point flips (Phase 10) | Phase 10 report | best_support_141 |  | 206 |
| T07 | rank 22: merge of two products at special points (Phase 10) | Phase 10 report | none |  | 207 |
| T08 | rank 22: product-vanishing degeneration (Phase 10) | Phase 10 report | none |  | 208 |
| T09 | rank 22: pattern rebuild with one freed product vanishing (Phase 10) | Phase 10 report | infeasible |  | 209 |
| T10 | local rank-reduction test with exact core decision, K at most 3 (Phase 10) | Phase 10 report | none |  | 210 |
| T11 | binomial-pattern XOR-SAT, global CNF (CaDiCaL 1.5.3) | passed | timeout |  | 229 |
| T12 | logic-based Benders decomposition over support patterns | passed | timeout |  | 230 |
| T13 | library-assembly integer program | failed | control_failed |  | 231 |
| T14 | pattern crossover: admissible sub-patterns of the union of two schemes | passed | infeasible |  | 232 |
| T15 | Z3-cyclic-invariant global pattern search | failed | control_failed |  | 233 |
| T16 | cube-and-conquer SAT with lookahead cubing, 6-product rebuilds mod 3 | failed | control_failed |  | 234 |
| T17 | XL / Macaulay-matrix linearisation mod 3 of pattern-rebuild systems | passed | infeasible |  | 235 |
| T18 | SMT over nonlinear real arithmetic (z3 nlsat) on candidate patterns | failed | control_failed |  | 236 |
| T19 | bounded model checking of k-step flip paths mod 3 (SAT) | passed | infeasible |  | 237 |
| T20 | integer gauge sparsification over GL3(Z)^3 and exact toric degeneration | passed | best_support_139 | 139 | 238 |
| T21 | iterative hard thresholding ALS | passed | timeout |  | 313 |
| T22 | ADMM on the l1-penalised Brent least-squares problem | passed | timeout |  | 315 |
| T23 | group-lasso FISTA on whole products (rank-22 attempt) | passed | timeout |  | 326 |
| T24 | CMA-ES over GL3(R)^3 gauge parameters | passed | timeout |  | 329, corrected 337 and 341 |
| T25 | random-pattern Levenberg-Marquardt on 137-coefficient patterns | failed | control_failed |  | 331 |
| T26 | path tracking on pattern varieties towards coordinate vanishing | passed | timeout |  | 333 |
| T27 | augmented Lagrangian on a complementarity (MPCC) formulation | failed | control_failed |  | 334 |
| T28 | difference-of-convex programming with the top-k norm | passed | timeout |  | 335 |
| T29 | log-barrier interior-point method on reweighted l1 | failed | control_failed |  | 336 |
| T30 | fully corrective Frank-Wolfe over sparse ternary rank-one atoms | passed | best_support_139 | 139 | 339 |
| T31 | nested Monte Carlo search, level 2, over flip sequences | passed | best_support_139 | 139 | 299 |
| T32 | variable-depth search (Kernighan-Lin, ejection chains) over flips | passed | best_support_139 | 139 | 300 |
| T33 | GRASP over flips | passed | best_support_139 | 139 | 301 |
| T34 | MAX-MIN ant system over flip moves | passed | best_support_139 | 139 | 302 |
| T35 | Wang-Landau flat-histogram walk over the flip graph | passed | best_support_139 | 139 | 303 |
| T36 | tau-extremal optimisation over flips | passed | best_support_139 | 139 | 304 |
| T37 | annealed bounded demon algorithm over flips | passed | best_support_142 | 142 | 305 |
| T38 | stochastic tunnelling over flips | failed | control_failed | 139 | 306 |
| T39 | guided local search with factor-vector feature penalties | passed | best_support_139 | 139 | 307 |
| T40 | Go With the Winners over the flip graph | passed | best_support_139 | 139 | 308 |
| T41 | REINFORCE policy gradient for flip selection | passed | best_support_139 | 139 | 270 |
| T42 | generational GA with product-level crossover and exact SAT re-completion | passed | best_support_139 | 139 | 271 |
| T43 | memetic algorithm with exact block-exchange crossover | passed | best_support_139 | 139 | 272 |
| T44 | fresh schemes from the schoolbook by exact integer flip and reduction walks | failed | control_failed | 158 | 277 |
| T45 | approximate Q-learning of a flip-move value function | passed | best_support_139 | 139 | 278 |
| T46 | simulated annealing over support patterns with an exact sign oracle | failed | control_failed |  | 279, 284 |
| T47 | pattern DPLL over sub-patterns with parity-law propagation | passed | infeasible |  | 280, 285 |
| T48 | (3, 8) evolution strategy on flip-walk hyper-parameters | passed | best_support_139 | 139 | 281 |
| T49 | clonal selection algorithm (CLONALG) | passed | best_support_139 | 139 | 282 |
| T50 | PBIL estimation of distribution over the 621 pattern bits | failed | control_failed |  | 283, 286 |

Table 15.1 shows that no strict method produced a scheme of support at most 138 or of rank 22. The lowest support on this track is 139, reached by 19 of the 50 methods (the 18 with the outcome best_support_139 and T38, whose control failed). Seven methods ended infeasible, eight in a timeout, three with no result of the kind sought (none), one with no state of support at most 138 (T03), one at 141 (T06) and one at 142 (T37). Positive controls failed for 11 methods (T13, T15, T16, T18, T25, T27, T29, T38, T44, T46 and T50), and their negative results say nothing about their power (RESULT_phase11_methods.md, Sections 1 and 3). The ledger holds more result lines than the table has rows, because some methods were run twice (T46, T47 and T50) and the T24 result line first stated a failed control and was corrected by appended lines; Section 15.9 lists the corrections.

The reasons for the failed controls are recorded in the result lines. The control of the assembly program T13 failed twice, and its scored run, with a library of 14,653 distinct products, returned UNKNOWN at 1,200 s from a single-worker solver (entry 231). Four control attempts of the symmetric pattern search T15 failed, one of them because outdated code was launched, and in its scored run the proposed patterns were degenerate, with up to 25 of 27 positions in some products, so that the exact solver left all of them undecided (entry 233). The cube-and-conquer run T16 timed out in its controls, and its scored run completed no instance in 1,230 s (entry 234). The continuous methods T25, T27 and T29 reached a numerical residual of 0 in their controls but their exact landing failed (Section 15.9). In stochastic tunnelling (T38) the rule that adapts the inverse temperature had the wrong sign and drove it to its floor of 0.05, so the walk was in effect an unbiased random walk above the record (entry 306); the corrected rule was run as T38.c1 to T38.c3. T44 built a new exact rank-23 integer scheme from the schoolbook scheme in its scored run but lowered it only to support 158 (entry 277).

### 15.3 The sub-method track

The 90 configurations ended as follows: 19 at best support 139, 4 at 141, 3 at 142, 1 each at 143, 145 and 148, 6 with a failed control, 15 infeasible, 2 not runnable and 38 in a timeout. Nothing went below 139 (RESULT_phase11_methods.md, Section 4). The configurations that ended infeasible are statements of the kind described in Section 15.4, each limited to the inputs it processed. The six configurations whose controls failed are T27.c2, T42.c1, T43.c1, T44.c2, T49.c1 and T49.c2. The two that could not run are T04.c4, because no quadruple of pairwise-interacting products exists in the 139 classes (it was replaced by T04.c5, which uses connected quadruples), and T20.c3, which was registered but not run within the 6-hour budget.

Many configurations changed the inputs rather than the algorithm: the 8,554 collection schemes not screened in Phase 10, the flip components of the four 139 classes over Z[1/3] and Z[1/24] at cap 142, the flip components of the BILR schemes and Laderman's scheme over Z[1/2], and the denser part of the collection. Others changed depths, penalties, step sizes or move sets. The configurations of the flip-based methods with the best supports were T31.c1, T32.c1, T39.c1 and T40.c1 at 141, and T33.c1, T34.c1, T35.c2, T36.c2, T37.c1, T38.c1, T38.c2, T41.c1, T41.c2, T44.c1 and T45.c1 at 139. Of the continuous methods with the exact landing of Section 15.6, T22.c1, T24.c1, T27.c1 and T29.c1 reached 139. The degeneration configurations T02.c2, T05.c1, T05.c2 and T06.c2 reached 139, and T02.c1 reached 142 on the 667 of the 8,554 unscreened schemes that it processed. The gauge searches over the dense part of the collection reached 143 (T20.c1) and 148 (T20.c2).

### 15.4 Exact statements of the strict and sub-method tracks

Several strict methods and configurations ended with a statement that holds over every field, or over a stated ring, for the inputs they processed. Table 15.2 collects them with their scope. A statement is complete when its configuration processed every instance in its declared input, and sampled otherwise; a sampled statement is provisional for the unsampled space.

| id | statement | scope | ledger |
|---|---|---|---|
| T01.c3 | no admissible sub-pattern at budget 138 in the flip components over Z[1/2] of the six BILR schemes and Laderman's scheme | complete for 6,575 states with 54 distinct patterns; the components of two BILR schemes were truncated at 3,000 states | 379 |
| T03.c2 | no non-generic special point on any state of the flip components of the 139 classes over Z[1/3] and Z[1/24] at cap 142 | complete, 12,592 states | 384 |
| T07.c1 | no merge candidate: none of the 8,554 unscreened collection schemes has a pair of products with equal supports in two slots | complete | 395 |
| T12, T12.c1, T12.c2 | no pattern within Hamming distance 6 meets the necessary cell conditions at support at most 137, for class D and for the collection centres at support-order indices 3 to 39 (37 schemes) | complete for these centres; Smirnov's 139, Lane A, c235e, hks3, hks1783 and hks1784 undecided | 230, 453, 490, 492 |
| T14 | for 33 of 34 unions of two schemes, no sub-pattern with at most 23 products and support at most 137 meets the necessary cell conditions | 1 union undecided (laneA139 with hks4658) | 232 |
| T17.c1 | the instance space of T17 (freed products restricted to the original support minus a deletion set) is empty for every subset of freed products, at every budget up to 138 for the 139 schemes and up to 141 for the 142 schemes | complete for nine starts | 462 |
| T18.c1 | 51 candidate patterns of support 120 to 135 are infeasible over the reals, for all sign classes | complete for these 51 patterns | 481 |
| T19, T19.c1 to T19.c3 | no sequence of at most 5 flips mod 3 (single flips, multiplier 1 or 2) leads from any of the four 139 classes to support at most 137 or to a product with a zero slot; for Smirnov's 139, none of at most 6 | depth 5 for the four classes, depth 6 for Smirnov's 139 only | 237, 457, 465, 484 |
| T47 | no support of a collection scheme contains a sub-pattern of size at most 137 that can carry a scheme of rank at most 23 with values $\pm 1$ | complete for 17,376 supports; $\pm 1$ values only | 285 |
| T47.c1 | no scheme of rank at most 23 and support at most 138 with entries in Z$_{(2)}$ (integers and rationals with odd denominators) has its support inside any of 17,451 supports | complete for 13 start files, 62 strict 139 schemes and 17,376 collection supports; even denominators not covered | 434 |
| T11.c2 | no valid $\pm 1$ binomial scheme agreeing with a 139 class on 17 products has support at most 137 | sampled: 13 of 4 x 100,947 six-subsets | 493 |
| T16.c1, T16.c2 | no mod-3 scheme agreeing with a 139 class on the other 19 (or 18) products has support at most 137 | sampled: 111 of 35,420 four-subsets; 5 of 4 x 33,649 five-subsets | 466, 482 |
| T13.c1, T13.c2 | no exact assembly of at most 23 products with scalars in $\{-2, -1, 1, 2\}$ and support at most 137 inside a library | sampled: 169 consecutive and 70 random libraries of 16 collection schemes with the products of the four 139 classes | 472, 491 |
| T17 | no support-137 sub-pattern in the sampled rebuild spaces | sampled: 691 of 4 x 100,947 six-subsets | 235 |

Table 15.2 shows that the complete statements concern sub-patterns, merges, special points, short flip paths and Hamming neighbourhoods of patterns, and that every statement about value rebuilds of the 139 classes on this track is a sample.

The sub-pattern statements agree with the earlier ones. The four 139 classes are all-binomial: they have 27 one-term target cells and 68 two-term zero cells, so removing a coefficient always leaves a cell with one term or none unless a partner coefficient is removed as well. T17.c1 found, for each of its nine starts, no admissible deletion set of any size (entries 235 and 462). This agrees with the sub-pattern certificate of Section 19.4 and with the screens of Section 14.3. T47.c1 widens the coefficient ring of such statements from $\pm 1$ to Z$_{(2)}$ by reduction modulo 2: the odd entries of such a scheme form an F2 scheme, so a parity-admissible sub-pattern is necessary.

The flip-path statement of T19 differs from the closed components of Sections 11 and 12.3.2. Its intermediate states may have any support, so no cap is imposed; on the other hand the depth is bounded by 5 or 6 flips, and plus transitions and reductions are not moves (entries 237 and 457).

### 15.5 Rank 22 and rank 21 candidates

The rank-22 rebuilds of the sub-method track left 8 admissible rank-22 patterns undecided: T09.c1, with three freed products of Smirnov's 139 one of which vanishes, gave patterns of supports 143, 143, 143, 144, 144 and 144, and T09.c2, with two freed products of the BILR scheme addtlone, gave two patterns of support 183 for the pair of products 1 and 2 (entries 401, 402 and 409). The pattern solver had left them undecided only because it stops before it builds the equations when a pattern has more than 4,096 sign patterns. Configuration T09.c4 decided all 8. On each pattern some cells (15, 15, 15, 17, 17, 17, 28 and 28 of them) reduce, by integer combinations of the binomial cell equations, to $D \cdot m = 0$ or $D = 0$ with $D = \pm 1$ and $m$ a monomial, which is a contradiction in every characteristic. Independently, F2 parity, CP-SAT over F3 and F5 and Groebner bases over Q with a Rabinowitsch variable, equal to $\{1\}$, gave the same answer. The binomial lattices are saturated, so one torus covers all complex solutions. The coordinating audit checked all 8 separately over F2 and F3 and found each infeasible over both fields (entry 411; RESULT_phase11_methods.md, Section 7). The 8 patterns had not been stored by T09.c1 and T09.c2 and were regenerated by re-running the same integer programs; their sizes match the recorded ones, but their identity with the originals rests on the determinism of the integer program (RESULT_phase11_methods.md, Section 9).

The R-allowed track asked the corresponding question for R at the level of patterns. A rebuild frees $k$ products of R, which may take any supports or vanish, keeps the supports of the other products and asks for an admissible pattern within a budget; the subsets are taken up to an automorphism of R's pattern of order 2 given as a product permutation in entry 258, which leaves 901 representatives of the 1,771 triples and 4,465 of the 8,855 quadruples. Way R08 decided all 901 triples at budget 137, all infeasible: no scheme over any field with support at most 137 and rank at most 23 keeps the supports of any 20 products of R (entry 258). R08 covered the triples at budget 138 only for a sample of 120 of 901 representatives. Way R14, a SAT encoding of the same admissibility question, decided all 901 triples at budget 138 with R's own freed supports excluded: with 20 products of R kept, the only admissible pattern of support at most 138 over any field is R's own (entry 417). The report records the R08 sample and does not mention this R14 result.

For four freed products at budget 137, R14 first stopped at its wall budget after 2,936 of the 4,465 representatives, with 2,933 UNSAT and 3 SAT (entries 417 and 418). Its continuation decided the remaining 1,529, with 1,528 UNSAT and 1 SAT (entry 449). The 4 SAT cases are admissible patterns in which only 2 of the 4 freed products are present, so they have rank 21, with supports 137, 137, 135 and 137. The pattern solver could not decide the first three, which have more sign patterns than its cap; a complex Levenberg-Marquardt search from 30 random starts each found no solution, which is evidence only. Way R17 refuted all four over every field by integer certificates with $D = \pm 1$ (20 of 24, 21 of 25, 24 of 26 and 23 of 27 multi-term cells give a contradiction), and for the first three also by a Groebner basis $\{1\}$ over Q with a Rabinowitsch variable (entries 448 and 450). The audit's F2 and F3 check, which alone would not decide them over Q, also finds infeasibility over both fields for each of the 4. With all 4,465 representatives decided, no scheme over any field with support at most 137 keeps the supports of any 19 of the 23 products of R (RESULT_phase11_methods.md, Section 7; entry 449).

The limits paragraph of the report for R-allowed round 2 states that the four-product statement remained partial at representative 2,936. That paragraph describes the state before the continuation; Section 7 of the report and ledger entry 449 give the completed statement.

This statement and the rebuild certificates of Table 1 cover different neighbourhoods. Table 1 keeps 19 products of the 138 with their values and frees 4, modulo 3 or modulo 5, for schemes whose coefficients are units at that prime. R14 and R17 keep only the supports of the 19 products, let every value change, and hold over every field, but they do not cover schemes in which one of the 19 kept products gains a position.

### 15.6 Heuristic, continuous and learning methods, and the strength of their controls

Most of the strict methods are heuristics, and their negative results show what their moves reach in the budget given, not what exists.

The flip-based methods T31 to T45, T48 and T49 and their configurations used exact integer flips, in some configurations over Z[1/2] or over F5 with lifting, and some added plus transitions, that is excursions to rank 24 and back. They all ended at support 139 or above. In slice 3 all search used exact integer flips with coefficients of absolute value at most 2 and multipliers $\pm 1$ only, so its results show what this move set reaches and not what richer rings or moves could reach. The Wang-Landau configuration T35.c2 made 3241 plus-transition attempts over Z[1/2], 2705 of which returned from rank 24 to rank 23, with no rank 22 and no energy below 139 (entry 543). The fresh-scheme method T44.c1 built four new rank-23 integer schemes from the schoolbook scheme and lowered them to 139, 142, 145 and 149; the support-139 scheme is equal to class D under the cyclic slot map applied twice, so a walk from the schoolbook alone reached a known 139 class (entry 435).

The positive controls of these methods were weak, and the report says so. In slice 3 the control was to recover support 139 or less from a 139 class perturbed by 200 random flips; a plain greedy baseline also passed it in 8 s, and with 30-flip perturbations all methods passed within 12 s. In slice 4 support-raised copies of a 139 fell back to 139 within a few hundred steps. The configurations of T31 to T40 used a fallback control on four collection schemes with targets 141 and 142, which the greedy baseline also reaches, because no collection scheme of support 144 to 157 reachable to 139 was found (entries 540 to 545). For the configurations of T41 to T50 a calibration run fixed a yardstick: plain Metropolis walks from 30 collection schemes of support 150 to 160 reached support 139 after 27.5 s, and the configurations that failed this control (T42.c1, T43.c1, T49.c1 and T49.c2) are slower than the yardstick (entry 445). Passing these controls confirms that an implementation works. It does not show that a method can cross the barrier below 139 (RESULT_phase11_methods.md, Section 9).

The continuous methods T21 to T30 minimised the residual of the Brent equations together with a sparsity penalty or constraint, from allowed starts perturbed by noise and from random states, and then tried to land on an exact scheme. The exact landing passed the support pattern of the numerical solution to the Phase 10 pattern solver, then to a library of rounding, factor-solving and zero-snapping steps, and finally to a walk that snaps one coordinate to zero at a time with the pattern solver after each zero. The landing library changed during slice 2: T21 to T23, and the first tries of T24 to T26, used an earlier version without the factor-solve and zero-snap stages. Frank-Wolfe (T30) made 8 exact landings with supports 139, 141, 141, 145, 146, 146, 146 and 149. Its support-139 landing came from Smirnov's 139 with 7 products removed, and a correction line records that the re-completion returned exactly the removed products, so it is a re-find of the start (entries 339 and 340). Gauge sparsification over GL3(Z)$^3$ (T20) processed 5,863 schemes; 1,010 of them have a gauge image sparser than the stored one, mostly by 1 to 3, and no image is below 139 (entry 238).

### 15.7 The R-allowed track and 27 new classes

The R-allowed track is not independent of R and is not scored. Its eleven ways are listed in Table 15.3, with the number of verified support-138 schemes each produced and the number of new classes among them (RESULT_phase11_methods.md, Section 5).

| way | algorithm | results | new classes | best support |
|---|---|---|---|---|
| R07 | p-adic Hensel lifting of random F$_p$ points of R's pattern variety ($p$ = 11, 13, 17, 19, 23, 29) with rational reconstruction | 12 | 8 | 138 |
| R08 | pattern rebuild of R with 3 and 4 freed products (CP-SAT admissibility model and the Phase 10 pattern solver) | 0 | 0 | |
| R09 | real Gauss-Newton and trust-region least squares on R's pattern, rounding and 120-digit recognition | 6 | 6 | 138 |
| R10 | CP-SAT over small integer numerators with a common denominator on R's pattern | 10 | 0 | 138 |
| R11 | rational flip-component BFS of $S(5/2)$, $S(7/2)$ and $S(11/2)$ with multipliers involving 5, 7 and 11, cap 140, and exact toric degeneration | 0 | 0 | 138 |
| R12 | numerical continuation from R along its pattern variety, 120-digit landing and rational recognition | 6 | 0 | 138 |
| R13 | multimodular reconstruction: discrete-log solution of the binomial torus modulo primes near 2000 to 4500, CRT and rational reconstruction | 6 | 5 | 138 |
| R14 | complete admissibility decisions for rebuilds of R by CDCL SAT | 0 | 0 | |
| R15 | exact rational interpolation of the family along one slice of R's pattern variety | 12 | 3 | 138 |
| R16 | prescribed class invariant from a rational parametrisation of the conic $j^2 - j = s^2$, imposed as a trace equation | 6 | 5 | 138 |
| R17 | exact decision of the admissible rank-21 patterns of R14 by integer certificates and Groebner bases | 0 | 0 | |

Table 15.3 shows that seven ways produced 58 verified support-138 schemes, 27 of them in classes not known before, and that every scheme lies on R's pattern. R14 is one way with two result lines, the registered run and its continuation. Every rational point of R's pattern is a member $S(v)$, so the novelty of these schemes is the route that produced them and their values of $j$, not their pattern (entry 241). The ways differ in which values of $j$ they reach. CP-SAT over small numerators with a common denominator (R10) reached only $j = -1/8$ and $j = 1$, that is A and R (entries 248 and 249). Real Gauss-Newton started in R's sign orthant (R09) reached values of $j$ near 1 (entry 246). Hensel lifting (R07) reached heights up to $1.9 \cdot 10^9$, because its free coordinates are arbitrary residues (entry 241). R16 prescribed $j = 1/(1 - m^2)$ through the trace $\mathrm{tr}(A_3 B_{10} C_{10} A_{10} B_3 C_3)$, whose value on R is 1/2, and in every case the recomputed $j$ equals the prescribed one (entry 416). The rational BFS of R11 stopped at its 300 s limit for each start (1446, 1275 and 913 states at cap 140), so its components are not closed; it reached no state of support at most 138 other than the start (entry 251).

Table 15.4 lists the 27 new classes. For each, $v$ and $v/(2v - 1)$ are the two family parameters with that $j$; both are rational because $j^2 - j$ is a rational square in every case. The coordinating audit computed $j$ from the traces of each saved file, and the value 49/45, which two ways reached, is counted once (RESULT_phase11_methods.md, Section 6).

| j | v | v/(2v - 1) | files |
|---|---|---|---|
| -10491121/12960 | 3239/6480 | -3239/2 | R07_6.json |
| -4826809/199755 | 2197/4439 | -2197/45 | R07_11.json |
| -1225/144 | 35/72 | -35/2 | R07_4.json |
| -1/360 | 1/20 | -1/18 | R07_2.json |
| -625/8993376 | 25/3024 | -25/2974 | R07_12.json |
| -1/8300160 | 1/2882 | -1/2880 | R07_10.json |
| 144/119 | 12/7 | 12/17 | R07_8.json |
| 3025/624 | 55/6 | 55/104 | R07_9.json |
| 1611139321/1606161960 | 40139/37908 | 40139/42370 | R09_3.json |
| 104329/103488 | 323/294 | 323/352 | R09_1.json |
| 818589321/808786160 | 28611/25480 | 28611/31742 | R09_2.json |
| 27008809/26389440 | 5197/4410 | 5197/5984 | R09_5.json |
| 68960335609/66694290000 | 262603/215000 | 262603/310206 | R09_4.json |
| 6561/6272 | 81/64 | 81/98 | R09_6.json |
| -2209/192 | 47/96 | -47/2 | R13_3.json |
| -10201/13824 | 101/256 | -101/54 | R13_5.json |
| -49/576 | 7/32 | -7/18 | R13_4.json |
| 3025/216 | 55/2 | 55/108 | R13_6.json |
| 421201/2592 | 649/2 | 649/1296 | R13_2.json |
| 49/45 | 7/5 | 7/9 | R15_11.json, R16_1.json |
| 169/144 | 13/8 | 13/18 | R15_4.json |
| 225/176 | 15/8 | 15/22 | R15_12.json |
| 64/63 | 8/7 | 8/9 | R16_6.json |
| 81/77 | 9/7 | 9/11 | R16_3.json |
| 100/91 | 10/7 | 10/13 | R16_4.json |
| 121/105 | 11/7 | 11/15 | R16_5.json |
| 64/55 | 8/5 | 8/11 | R16_2.json |

Table 15.4 shows 27 new values of $j$, of which 8 come from R07, 6 from R09, 5 from R13, 3 from R15 and 5 from R16. Together with the 62 classes of Phase 10 they make 89 pairwise inequivalent classes of support 138, all on the support pattern of R. Novelty was checked against the 62 known classes and against the classes of the track itself, not against the other fragments of Phase 11 (RESULT_phase11_methods.md, Section 9); in round 2 the check used the 62 classes, the 19 of round 1 and the 122 rows of audit/audit_rows.jsonl as of 15:50.

### 15.8 Support-139 schemes from the strict and sub-method tracks

The workers saved 198 valid support-139 schemes. All 198 lie on the support pattern shared by the four known support-139 classes and have the trace fingerprint that those four share, so none is shown to be new. The fingerprint does not separate the four known classes, and the pairwise equivalence test, at about five minutes per pair, was not run on them in Phase 11 (RESULT_phase11_methods.md, Section 8). Further support-139 states were reached but not saved: in slice 3 at most 5 support-139 states were saved per scored run, while T33 visited 78 distinct support-139 states, T40 15, T32 7 and T38 6, and the rest are archived in slice3/out without one-by-one re-verification. In slice 4 the candidate recorder of T41 and T45 had a cap of 25 files, so 15 and 24 further distinct support-139 states were counted but never written.

A later run, recorded in the ledger on 14 November 2026 as part of the Phase 12 work (entry 551), tested the 198 files for equivalence under GL3(F3)$^3$ and the slot permutations against the four known classes. It found 87 distinct schemes, up to product order and scalars, of which 17 are in the class of Lane A, 27 in class D, 21 in c235e and 22 in Smirnov's class, and no scheme outside the four known classes. That test works modulo 3, and equivalence modulo 3 does not imply equivalence over Q: R and A are one scheme modulo 3 but are inequivalent over Q (Section 19.3).

### 15.9 Limits, deviations and independence

The report lists the exceptions to the rules that the workers declared, by slice and round (RESULT_phase11_methods.md, Section 9, with the output files named there). They fall into five groups.

Coverage and budgets. The machine was fully loaded for much of the day, at about 8.4 busy cores, so one-core runs received 25 to 60% of a core. In the configurations of T01 to T10, 27 of 31 had partial coverage and hit their wall caps; for example T01.c1 covered 2,372 of the 8,554 unscreened schemes, T02.c1 667, T08.c1 189, T05.c1 66 of 2,000, T06.c1 22 of 193, T10.c1 97 of 4,000 and T10.c2 499 of 13,376. All negatives from these configurations are provisional and limited to the inputs processed. Wall caps were lowered below the registered values for 14 configurations, by 1 to 6 minutes each, and T10.c3 ran 708 s, above its registered 8 minutes, because the deadline check could not interrupt its exact core decisions at $K = 6$. Scored budgets were 12 to 13 minutes in the configurations of T21 to T30, 15 minutes in slice 2, 12 minutes in slices 3 and 4, and 9 to 15 minutes in the configurations of T41 to T50, below the 20-minute maximum. For T31 to T40 only 12 of the 21 prepared configurations were registered and run, and their scored budgets were cut from 7 or 8 minutes to 3 or 4, because waiting for run approvals took about 1 h 10 min; the total time was about 6 h 40 min, over the budget of 6 h. T20 and its configurations reached the collection only up to support-order index 15,008, leaving 2,367 schemes of support 166 to 186 unprocessed, and the integer collection was sampled, not covered, by the continuous methods. Many configurations reached only part of their declared start schedule. The R-allowed way R08 covered 48 of its 400 registered four-product samples, and R11's BFS stopped at its wall limit for each start. Only three new ways (R14 to R16) were run in round 2 of the R-allowed track; lattice-reduction recognition, p-adic Newton from other residue fields, special fibres of degenerations and the four-product search for new patterns at budget 138 were not attempted for lack of time.

Substituted inputs and platform faults. The sandboxed tools could not start for about the first 3 hours of the R-allowed track, whose runs were therefore driven from the control-plane kernel on a private working copy. Sandboxed kernels could not open the project folder for about the first 3.5 hours of slice 4 and in the configurations of T01 to T10, and slice 1 worked from a mirror of the folder. Starts were therefore rebuilt and verified from archive copies or copied by hand (one Laderman row was mistyped and then fixed), and in slice 4 the integer collection was regenerated from the public expression file (17,376 valid schemes) instead of being read from hks_all.npy; slice 1 confirmed that its rebuilt hks_all.npy is byte-identical to the host file. The R-allowed track took R from phase10_search/rebuild/R.txt and the Phase 9 and 10 tools from their archives. The first launch of T10.c2 was killed by the session outage at 16:20 and was relaunched unchanged, T20's first scored attempt crashed on a missing library path, Maple could not be used because its licence was refused in the sandbox (the Groebner computations used sympy), and the R16 run was held once by the platform's safety check and repeated unchanged. About 50 minutes of slice 2 were lost to start-up failures and an idle gap.

Registration and records. T38.c1, T38.c2 and T38.c3 were registered after their scored runs had executed and are flagged as late registrations; their controls ran afterwards, and T38.c3's scored run was cut to 143 s of 240 s by a stop file. A calibration run was launched at 17:30 without approval after a blocked launch; it was disclosed and used only for the design of controls. In the R-allowed track the fragment was kept on a private working copy and copied to the project file only at about 14:20 and at the end, so its registration lines did not reach the project file before each run in real time. Controls were changed after failures and re-run, each change recorded by an amendment line, and in slice 2 the parameters of T27 and T29 were changed during development before their recorded controls. Positive controls of T01 to T10 ran once per parent and were reused by every configuration, and several configurations of T12 to T20 reused a parent's or a sibling's control. Correction lines were appended for wrong notes in the result lines of T09.c2 and T04.c5 (entries 409 and 408) and of R10 and R12 (entries 249 and 255), for the registration line of R09.c2 (entry 259), the outcome code of the first R14 line (entry 418), the last sentence of T12.c2 (entry 492), the T24 line that wrongly stated a failed control and the T23 control text and T25 pattern count (entries 332, 337, 338 and 341), and registration lines of T22, T27, T28 and T29 that stated a control noise of 0.3 where 0.2 was used, because of a default-argument bug (entries 342 to 345). A correction line for T41 records that all 25 written candidates were later copied and verified, while the other 15 support-139 states of that run were never written (entry 288).

Substitute instruments. In slice 4, T42 used SAT re-completion over Z with entries in $\{-1, 0, 1\}$ instead of the Phase 10 rational pattern solver, which needs Phase 9 modules, and T46, T47 and T50 decide patterns for values $\pm 1$ only; the statement of T47 therefore covers $\pm 1$ schemes, and T47.c1 widens it to Z$_{(2)}$. T44 went through three versions, and T46 and T50 were re-run as second versions after an energy defect in the first. In slice 1 the 11 patterns forwarded from T15 to T18 were evaluated on a sample of 128 sign classes each, which is not a decision; T18.c1 later decided them. Novelty of support-139 landings in the configurations of T21 to T30 was judged with a cheap symmetry invariant, so their status is provisional.

Independence. The background review of the workers' transcripts raised one medium finding and three low ones. The medium one concerns slice 1, whose worker extracted the Python files of the phase10_search archive into its workspace and read the source of family_more.py, a file on the strict track's forbidden list. The worker disclosed this: the file was scanned for import names and never run, and no R data was loaded (ledger entry 239). Slice 1 produced nothing below support 139, so no Phase 11 result depends on that file, but the independence of T11 to T20 holds with this qualification. The low findings are stale docstrings in code that was run as written (slice1/common.py, slice4/s4lib.py and track3b/t12c.py); the code is kept as run and the report corrects its documentation. In the configurations of T21 to T30 the exact landing imported helper functions of family138 and classify138 through the Phase 10 pattern solver; nothing was called on R and no support-138 file was opened.

### 15.10 Points, and what Phase 11 changes

Under the pre-registered scale the strict track and the sub-method track score 0, because their lowest support is 139. The R-allowed track is not independent of R and is not scored; its 27 new classes are recorded as results of that track (RESULT_phase11_methods.md, Section 10).

Phase 11 changed four things. First, 89 pairwise inequivalent classes of support 138 are known, all on the support pattern of R and all derived from R. Second, 50 algorithms and 90 configurations run from starts that do not derive from R reached support 139 at best, within the coverage stated in Section 15.9. Third, several statements now hold over every field: no scheme of support at most 137 keeps the supports of any 19 of the 23 products of R; with 20 products kept, R's own pattern is the only admissible pattern of support at most 138; the 8 rank-22 and 4 rank-21 candidate patterns met by the rebuilds have no solution; and the complete statements of Table 15.2 hold for their inputs. Fourth, the support-139 schemes reached by the independent methods all lie on the common pattern of the four known classes. The hill score did not change.

## Proposed edits elsewhere

The edits are named by present section numbers. Current text is quoted exactly from version 1.2 of the paper; each quoted passage occurs once in the paper. Proposed text uses the new numbering, in which Sections 13 to 15 are the sections above and the present Sections 13 to 16 become Sections 16 to 19. Section references inside quoted current text are left as they stand; the renumbering of those is not listed here.

### Abstract

**Edit A1.** Abstract, second paragraph, first sentence. Replace.

Current:

> We ran eight phases of computation between 4 and 28 October 2026, 66 logged experiment series in total.

Proposed:

> We ran eight phases of computation between 4 and 28 October 2026, 66 logged experiment series in total, and three further phases on 3 and 4 November 2026.

**Edit A2.** Abstract, second paragraph, after the sentence that lists the instruments. Add after.

Anchor (current text):

> The instruments were exact satisfiability (SAT) solving of the 729 Brent equations modulo small primes with lifting of solutions to the rationals, exhaustive and heuristic walks on flip graphs over finite fields and over the dyadic rationals, integer and constraint programming, continuous optimisation, symmetry-restricted exact search, enumeration of complete basis-change orbits, and a scored sweep of 122 further methods drawn from ten fields.

Text to add:

> The three later phases added exact methods on support patterns, several of whose negative answers hold over every field, and a sweep of 50 further algorithms and 90 configurations of them, each registered in a hash-chained ledger before it ran.

**Edit A3.** Abstract, second paragraph, last sentence. Replace.

Current:

> No scheme of support 137 or less and no scheme of rank 22 was found.

Proposed:

> No scheme of support 137 or less and no scheme of rank 22 was found in any of the eleven phases.

**Edit A4.** Abstract, third paragraph. Replace.

Current:

> These two are one scheme under a symmetry of the problem that our tests had not covered, so the pattern carries two schemes up to symmetry, and these two are inequivalent under the full symmetry group (Section 16).

Proposed:

> These two are one scheme under a symmetry of the problem that our tests had not covered, so the pattern carries two dyadic schemes up to symmetry, and these two are inequivalent under the full symmetry group (Section 19). Over the rationals the schemes with this pattern form a one-parameter family with infinitely many pairwise inequivalent members, separated by an invariant computed from traces of products of the factor matrices; 89 of these classes, all derived from the 138, are distributed as exactly verified files (Sections 13 to 15).

**Edit A5.** Abstract, third paragraph, after its last sentence. Add after.

Anchor (current text):

> Two algorithmic contributions made the certificates affordable on a desktop: a pre-filter based on Kruskal's uniqueness theorem that settles 72 to 90 percent of rebuild instances without a solver call, and a span restriction of the SAT encoding, which together cut the five-product sweep from an estimated 208 hours to 5.7 hours.

Text to add:

> Phases 10 and 11 added statements that hold over every field, because they rest on conditions that any scheme must satisfy cell by cell: no scheme of support at most 137 keeps the supports of any 19 of the 23 products of the 138, no scheme of support at most 138 has its support inside that of any state of the screened support-139 flip components, and the 8 rank-22 and 4 rank-21 candidate patterns met by pattern rebuilds have no solution (Sections 14 and 15).

**Edit A6.** Abstract, fourth paragraph. Replace.

Current:

> A later re-verification in the Lean 4 proof assistant (Section 16) checked the main claims in its kernel or with verified proof checkers and corrected two errors: the three exact support-138 schemes are two up to symmetry, and the file distributed as Smirnov's 139 holds a different support-139 scheme.

Proposed:

> A later re-verification in the Lean 4 proof assistant (Section 19) checked the main claims in its kernel or with verified proof checkers and corrected two errors: the three exact dyadic support-138 files hold two schemes up to symmetry, and the file distributed as Smirnov's 139 holds a different support-139 scheme.

### Section 1.5, What we found

**Edit B1.** Section 1.5, paragraph beginning 'Further exact schemes of support 138'. Replace.

Current:

> There are three exact files but two schemes up to symmetry: scheme R, and a scheme with coefficients in Z[1/2], the ring of rational numbers whose denominators are powers of 2, that Phase 5 produced twice, as the files A and B.

Proposed:

> There are three exact dyadic files but two dyadic schemes up to symmetry: scheme R, and a scheme with coefficients in Z[1/2], the ring of rational numbers whose denominators are powers of 2, that Phase 5 produced twice, as the files A and B.

**Edit B2.** Section 1.5, new paragraph after the paragraph beginning 'Further exact schemes of support 138'. Add after.

Anchor (current text):

> Phase 8 also showed that the 138 is an isolated minimum of the support in its gauge orbit over F3 and in its flip graphs over F3, F5, F7, F11, F13 and Z[1/2] (Section 12).

Text to add:

> Phases 9 to 11 (3 and 4 November 2026) studied the support-138 schemes as a set and ran further searches below 138 (Sections 13 to 15). Phase 9 showed that the rank-23 schemes over Q with the support pattern of R form, up to rescaling and diagonal changes of basis, one rational curve $S(v)$, and that two members are equivalent under the symmetries of the tensor exactly when they have the same value of an invariant $j(v) = v^2/(2v - 1)$, which is computed from traces of products of the factor matrices. There are therefore infinitely many pairwise inequivalent schemes of support 138, and R and the class of A and B are the only dyadic ones. Phases 10 and 11 wrote out 89 of these classes as exactly verified files, all derived from R, and found that every support-138 scheme the campaign had produced, over any field, has the pattern of R. Phase 10 also screened flip components and the integer collection with exact methods on support patterns, and Phase 11 ran 50 further algorithms and 90 configurations of them from starts that do not derive from R, each registered in advance in a hash-chained ledger; their lowest support was 139. The pattern-level results of these phases hold over every field: no scheme of support at most 137 keeps the supports of any 19 of the 23 products of R, and the 8 rank-22 and 4 rank-21 candidate patterns met by the rebuilds have no solution.

**Edit B3.** Section 1.5, paragraph beginning 'Failures received the same care'. Replace.

Current:

> Failures received the same care as results (Section 13). Three instruments failed their positive controls and were therefore not used as evidence.

Proposed:

> Failures received the same care as results (Section 16). Three instruments failed their positive controls in Phases 1 to 8 and were therefore not used as evidence, and in Phase 11 the controls of 11 of the 50 strict-track algorithms failed (Section 15).

**Edit B4.** Section 1.5, Table 2, three new rows after the row for the 138. Add after.

Anchor (current text):

> | the 138 | none found | inherited, origin unresolved, not ours to claim |

Text to add:

> | the rational family $S(v)$ on the pattern of the 138, its classification by the invariant $j$, and 89 explicit classes | not audited; the Phase 9 to 11 reports name no prior work | new classes, derived from the 138, whose origin is unresolved |
> | statements over every field from support patterns: 19 kept supports of the 138 at support 137, two-product rebuilds of the four 139 classes, 8 rank-22 and 4 rank-21 candidate patterns | not audited | new; scope as stated in Sections 14 and 15 |
> | 50 algorithms and 90 configurations from starts independent of the 138, best support 139 | not audited | negative search results, many of them samples |

**Edit B5.** Section 1.5, sentence after Table 2. Replace.

Current:

> Table 2 shows that the new material of this study is a set of certificates, measurements and small theorems; it contains no new scheme.

Proposed:

> Table 2 shows that the new material of this study is a set of certificates, measurements and small theorems. Its only new schemes are further members of the family of the 138; they have support 138, not less, and they are derived from a scheme whose origin is unresolved.

### Section 1.6, Outline of the paper

**Edit C1.** Section 1.6, the three sentences that follow the sentence on Section 12. Replace.

Current:

> Section 13 collects the failures, errors and corrections. Section 14 discusses the results and draws conclusions, and Section 15 explains how to reproduce them. Section 16 reports the re-verification of the study in Lean 4 and the corrections it produced.

Proposed:

> Section 13 covers Phase 9, in which the support-138 schemes on the pattern of R were found to form a one-parameter family and were classified up to symmetry. Section 14 covers Phase 10, with more members of the family and exact searches on support patterns that can go below 138. Section 15 covers Phase 11, with 50 algorithms run from starts independent of R, 90 configurations of them and 11 methods that start from R. Section 16 collects the failures, errors and corrections. Section 17 discusses the results and draws conclusions, and Section 18 explains how to reproduce them. Section 19 reports the re-verification of the study in Lean 4 and the corrections it produced.

### Section 13, Failures, errors and corrections

**Edit D1.** Section 13.1, after the sentence on the 639 records. Add after.

Anchor (current text):

> It also contains 639 short failure records and 49 reporting errors found by an independent review of the code and reports between 18 and 28 October 2026.

Text to add:

> The failures of Phases 9 to 11 are not among these records. They are taken from the limits sections of the Phase 9 to 11 reports and from the amendment and correction lines of the Phase 11 ledger, and the last subsection of this section describes them.

**Edit D2.** Section 13, second paragraph, last sentence. Replace.

Current:

> The last two subsections count the records and state the lessons.

Proposed:

> Two subsections then count the records and state the lessons, and a final subsection describes the failures of Phases 9 to 11, which the records do not cover.

**Edit D3.** Section 13.9, after the last sentence of the first paragraph. Add after.

Anchor (current text):

> We could not separate distinct incidents reliably by automatic means, so we report record counts only.

Text to add:

> The counts cover the inherited work and Phases 1 to 8; the failures of Phases 9 to 11 are described in the last subsection without record counts.

**Edit D4.** Section 13.10, new paragraph at the end. Add after.

Anchor (current text):

> On a single shared desktop the platform itself caused many crashes, and the practical rules (conflict limits below $2^{31}$, external time limits, flushed proof files, append-only logs, detached and adoptable processes, sleep disabled) matter for anyone who repeats these computations (Section 15).

Text to add:

> The fifth lesson comes from Phases 9 to 11. A record that may only grow, with every method registered before it runs and every correction appended, kept each failure of those phases visible in the record itself, but it did not prevent them: registration lines still carried a value from a default argument, a result line still used a code outside the ledger's vocabulary, and three configurations were registered after they ran. A ledger of this kind makes a record checkable; it does not replace checking each line against the run that produced it.

**Edit D5.** Section 13, new subsection at the end of Section 13, after Section 13.10 and the paragraph of Edit D4 (to be numbered 16.11). Add the following subsection.

> #### Failures in Phases 9 to 11
> 
> The records counted in this section end with Phase 8. Phases 9 to 11 kept their own records, the limits sections of their reports and, for Phase 11, the amendment and correction lines of the hash-chained ledger; Sections 13.4, 15.2 and 15.9 give the details, and we summarise them here by the kinds used above.
> 
> Defects in instruments. The temperature rule of stochastic tunnelling (T38) had the wrong sign and drove the inverse temperature to its floor, so its control failed; the corrected rule was run as T38.c1 to T38.c3. The first versions of T46 and T50 had an energy defect and were re-run. A driver bug in the first pass of R12 skipped five registered targets, which were resumed with a fixed driver. The candidate recorder of T41 and T45 had a cap of 25 files, so 15 and 24 support-139 states were counted but never written. T03.c1 and T03.c3 set a flip cap of 141 below the supports of the schemes they ran on and explored no flip, and in T43.c1 block exchange never acted. The flip-component program used in Phase 9 identifies states by a hash computed with 32-bit arithmetic on Windows, so a collision could lower a count but not create a scheme.
> 
> Instruments too weak to give evidence. Controls failed for 11 of the 50 strict-track algorithms and 6 of the 90 configurations, and the controls of the flip-based methods were passed by a plain greedy walk as well (Section 15.6). The Phase 10 pattern solver stops at more than 4,096 sign patterns, which left 8 rank-22 and 3 rank-21 candidate patterns undecided until integer certificates decided them (Section 15.5).
> 
> Crashes, platform and budgets. Sandboxed tools could not start or could not open the project folder for about 3 hours of the R-allowed track and about 3.5 hours of slice 4. A session outage killed one launch, one scored attempt crashed on a missing library path, and the licence of Maple was refused in the sandbox. The machine ran at about 8.4 busy cores, so 27 of the 31 configurations of T01 to T10 covered only part of their inputs, and waiting for run approvals cut the budgets of the configurations of T31 to T40.
> 
> Wrong numbers and claims later corrected. Phase 11 corrected its records only by appended lines, among them wrong notes in four result lines and one registration line, an R12 note that left one known class ($j = 81/80$) out of the count of known classes (ledger entry 255), an outcome code outside the ledger's vocabulary, a support-139 landing that was a re-find of its start (entry 340), and four registration lines that stated a control noise of 0.3 where 0.2 was used (Section 15.9).
> 
> Repeated work and process failures. Seven planned entries of slice 3 were replaced as duplicates or configurations of Phase 5 methods before they ran. Three configurations were registered after their scored runs, a calibration run was launched without approval after a blocked launch, the fragment of the R-allowed track reached the project file only twice during the day, and the worker of slice 1 read the source of a file on the strict track's forbidden list (Section 15.9).

### Section 14, Discussion and conclusions

**Edit E1.** Section 14, first paragraph, first sentence. Replace.

Current:

> This section reads the results of Sections 5 to 12 as one body of evidence and states what they establish together.

Proposed:

> This section reads the results of Sections 5 to 15 as one body of evidence and states what they establish together.

**Edit E2.** Section 14.1, second table, nine new rows after the last row. Add after.

Anchor (current text):

> | The four support-139 classes are pairwise inequivalent under $GL_3(F_3)^3 \rtimes S_3$ and, by the complete test of Section 16.4, over Q and every extension field; modulo 2 all four are Smirnov's F2 class | exact equivalence classification | 11, 12, 16 |

Text to add:

> | The rank-23 schemes over Q with the support pattern of R are, up to rescaling and diagonal changes of basis, the members $S(v)$ of one rational curve; two members are equivalent exactly when $j(v) = j(v')$, so there are infinitely many classes, and only R and the class of A and B are dyadic | exact lattice computation, trace invariant and exact automorphism | 13 |
> | No member of the family and none of the four support-139 classes degenerates by trivial moves to a scheme of smaller support | linear program | 13 |
> | The flip components of R and of six family members over Z[1/6] (grid 1/24, coefficients of absolute value at most 8) contain one support-138 state, the start, at every cap up to 142 | exhaustive breadth-first search | 13 |
> | No scheme over any field with support at most 138 has its support inside that of any state of the support-139 flip components (Z[1/2], cap 141) or of 8,822 collection schemes; in R's components the only admissible sub-pattern of at most 138 coefficients is R's pattern | integer program, infeasible | 14 |
> | Freeing any two products of a support-139 class leaves no admissible pattern of support at most 138; freeing two products of R or of a 139 class with one of them vanishing leaves no admissible rank-22 pattern | integer program, infeasible | 14 |
> | No scheme over any field with support at most 137 keeps the supports of any 19 of the 23 products of R; with 20 kept, R's pattern is the only admissible pattern of support at most 138 | SAT on the admissibility conditions over all 4,465 and 901 representatives, integer certificates for the 4 admissible rank-21 patterns | 15 |
> | The 8 admissible rank-22 patterns left by the Phase 11 rebuilds have no solution over any field | integer certificates with $D = \pm 1$, with Groebner bases over Q and solving over F3 and F5 as checks | 15 |
> | No sequence of at most 5 single flips mod 3 leads from a support-139 class to support at most 137 or to a zero slot, and none of at most 6 from Smirnov's 139 | bounded model checking, UNSAT | 15 |
> | No scheme of rank at most 23 and support at most 138 with entries in Z$_{(2)}$ has its support inside the support of any of the 17,376 collection schemes, the 13 named starts or 62 strict-track 139 schemes | exhaustive search over parity-admissible sub-patterns | 15 |

**Edit E3.** Section 14.1, paragraph beginning 'Two exact schemes of support 138', first sentence. Replace.

Current:

> Two exact schemes of support 138 are known up to symmetry: R and the dyadic scheme A.

Proposed:

> Two dyadic schemes of support 138 are known up to symmetry: R and A.

**Edit E4.** Section 14.1, same paragraph, the sentence beginning 'Each of R, A and B lies on'. Replace.

Current:

> Each of R, A and B lies on a real one-parameter family of support-138 schemes, and on this pattern only these three points of the families are dyadic, for every bound on the exponents (Section 16).

Proposed:

> R, A and B are points of one rational curve of support-138 schemes, the family $S(v)$ of Section 13. Its classes correspond to the values of the invariant $j$, so there are infinitely many, and only R and the class of A and B are dyadic, for every bound on the exponents (Sections 13 and 19). At the end of Phase 11, 89 classes were written out as exactly verified files, and every support-138 scheme the campaign had produced, over any field, had the pattern of R (Sections 14 and 15).

**Edit E5.** Section 14.2, first paragraph, after the sentence on Phase 5. Add after.

Anchor (current text):

> Phase 5 ran or decided 93 of 138 method-lines from the pool of untried methods, under a scoring rule fixed in advance, and scored 0 points (Sections 9 and 10).

Text to add:

> Phase 11 ran 50 further algorithms and 90 configurations of them from starts that do not derive from the 138, each registered before it ran; the lowest support any of them reached was 139, and the two tracks scored 0 points (Section 15).

**Edit E6.** Section 14.2, first paragraph, after its last sentence. Add after.

Anchor (current text):

> Many of them share one representation, flips and support-capped local moves, and when a whole family of methods agrees the shared representation is a possible cause (results/RETROSPECTIVE.md).

Text to add:

> The Phase 11 sweep included continuous, SAT, integer-programming and learning methods outside that representation, but the positive controls of its flip-based methods were weak, because a plain greedy walk passed them too (Section 15.6).

**Edit E7.** Section 14.3, third paragraph. Replace.

Current:

> The sub-pattern instance of Lane A was not decided in 400 s (Section 12).

Proposed:

> The sub-pattern instance of Lane A was not decided in 400 s (Section 12); the sub-pattern question was later settled over every field for R, A, B and the four support-139 classes (Section 19.4) and for every state of the support-139 flip components over Z[1/2] at cap 141 (Section 14.3).

**Edit E8.** Section 14.3, new paragraph before the paragraph beginning 'For rank 22 the uncovered space is larger'. Add before.

Anchor (current text):

> For rank 22 the uncovered space is larger.

Text to add:

> Ninth, Phases 10 and 11 left further cases open. In Phase 10 the integer collection was screened for admissible sub-patterns in 8,822 of its 17,376 schemes, and the Phase 11 configurations that continued the screen covered only part of the rest (Section 15.9). Rank-22 rebuilds with three freed products have patterns with dozens of moduli and are not decided (Section 14.6). Radius-6 pattern neighbourhoods at support 137 remain undecided for Smirnov's 139, Lane A, c235e and the collection schemes hks3, hks1783 and hks1784 (Section 15.4). The search for new support-138 patterns by rebuilds of R with four freed products was not attempted (Section 15.9). Most value rebuilds of the 139 classes in Phase 11 were samples, and most heuristic runs of Phase 11 had wall budgets of 20 minutes or less on a fully loaded machine (Section 15.9).

**Edit E9.** Section 14.4, last paragraph. Replace.

Current:

> Its support does not lie inside the pattern of R, A or B when its coefficients are dyadic with $k$ from -4 to 4.

Proposed:

> Its support does not lie inside the pattern of R, A or B, over any field (Section 19.4), and it does not keep the supports of any 19 of the 23 products of R (Section 15.5).

**Edit E10.** Section 14.5, third paragraph, after its last sentence. Add after.

Anchor (current text):

> Phase 6 showed why relaxations cannot help: the semidefinite (SDP) and continuous relaxations see border rank at most 20, so they cannot separate rank 22 from rank 23 (Section 11).

Text to add:

> Phases 10 and 11 added statements at the level of support patterns that hold over every field. No rank-22 pattern arises by freeing two products of R or of the four support-139 classes with one of them vanishing (Section 14.4). The 8 rank-22 candidate patterns left by the Phase 11 rebuilds, and the 4 rank-21 patterns met by the four-product rebuild of R, have no solution (Section 15.5). A local rank test found no subset of at most 5 products of the 62 classes, or of at most 3 products of the 4,000 sparsest collection schemes, whose sum has rank below the size of the subset (Section 14.5).

**Edit E11.** Section 14.6, first paragraph, after its last sentence. Add after.

Anchor (current text):

> Can Bläser's lower bound of 19 be raised for structured sub-families?

Text to add:

> Phases 10 and 11 added narrower questions: whether a support-138 scheme exists on a pattern other than R's, whether the rank-22 rebuilds with three freed products admit a solution, and whether the six undecided radius-6 pattern neighbourhoods at support 137 contain an admissible pattern (Sections 14 and 15).

**Edit E12.** Section 14.7, new paragraph at the end. Add after.

Anchor (current text):

> Phases 5 and 6 then tried methods outside the shared flip-and-cap representation (Sections 9 to 11), and they also found nothing below 138.

Text to add:

> A fourth lesson comes from Phase 11. Registering each method with its start, budget and positive control before it ran, and correcting records only by appending lines to a hash-chained ledger, kept every change visible: the ledger holds the amendments made after failed controls, the late registrations of three configurations and the corrected result lines (Section 15.9). Phase 11 also showed that a control can pass without measuring the strength of a method. Its flip-based methods passed controls that a plain greedy walk also passed, so their negative results are weak evidence (Section 15.6).

**Edit E13.** Section 14.8, after the second sentence. Add after.

Anchor (current text):

> We found neither.

Text to add:

> Fifty further algorithms, run in Phase 11 from starts that do not derive from the 138, reached support 139 at best.

**Edit E14.** Section 14.8, the sentence beginning 'The sparsest schemes we know'. Replace.

Current:

> The sparsest schemes we know are two exact 138s up to symmetry, R and A (the file B holds a copy of A), which are one scheme modulo 3, and that scheme is an isolated minimum in every space we could enumerate completely.

Proposed:

> The sparsest schemes we know have support 138 and all lie on the support pattern of R. Over Z[1/2] they are two schemes up to symmetry, R and A (the file B holds a copy of A), which are one scheme modulo 3, and that scheme is an isolated minimum in every space we could enumerate completely. Over Q they form a one-parameter family with infinitely many classes, of which 89 have been written out (Sections 13 to 15).

## Notes for the lead (not part of the paper text)

Ledger entries after Phase 11. Entries 546 to 556 of phase11_methods/ledger.jsonl belong to Phase 12. Three of them bear on sentences of the paper outside these sections. Entry 556 (G02) records a walk from the named public start hks142_nonperfect that reached support 138 on R's pattern, with all 257 records lifted to exact schemes in the classes of A and R; statements that independent starts reach 139 at best must therefore be dated to Phase 11, as they are above. Entry 555 records that Smirnov's flip component over Z[1/2] (grid 1/8) closed at cap 145 without a scheme of support 138 or less, which bears on the statements of Sections 12.4.2, 12.4.4 and 14.6 that cap 145 needs 10 GB or more. Entry 551 is cited in Section 15.8.

Differences between sources that the drafts report without resolving. The dyadic counts on the four support-139 patterns in Section 12.2.3 (1400, 1624, 1624, 824) against the Phase 10 statement that the four classes share one pattern under the symmetries (Section 14.3). The 1040 states of R's rescaled representative at cap 141 on the grid of denominator 24 in Phase 9 against the 872 states of the component of R labelled Z[1/24] cap 141 in Phase 10 (Section 14.3). Section 16.4 calls the state hash of the original flip programs a 64-bit hash, while the Phase 9 report says that the Lean re-implementation found it computed with 32-bit arithmetic on Windows (Section 13.4). The Phase 11 report gives the R08 sample of 120 of 901 triples at budget 138 and does not mention that R14 decided all 901 (ledger entry 417; Section 15.5). The limits paragraph of the Phase 11 report for R-allowed round 2 calls the four-product statement of R14 partial; its Section 7 and ledger entry 449 give it as complete (Section 15.5).

Other places that count phases. The version line under the title gives computations from 4 to 28 October 2026, and Section 1.4 begins its last paragraph with "The work ran in eight phases between 4 and 28 October 2026." Both will need a sentence for Phases 9 to 11 (3 and 4 November 2026), which the list above does not cover because the brief named other sections.
