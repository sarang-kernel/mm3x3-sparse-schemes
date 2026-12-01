# Re-verification of the sparse rank-23 scheme study in Lean 4

## Abstract

This package re-checks the computational results of the study of sparse rank-23 schemes for 3 by 3 matrix
multiplication with programs and proofs written in Lean 4 (version 4.35.0, core library only, no Mathlib).  The
validity, rank and support of all 70 scheme files used in the study, the identities between files, and the
equivalence of schemes under explicit changes of basis are theorems checked by the Lean kernel.  The flip-graph
component computations, the exhaustive orbit scans modulo 3, the tangent-space ranks and the equivalence searches were
re-implemented in Lean and run as compiled programs; all 93 component computations agree with the original C
program in every recorded quantity, and all 5 orbit scans agree with the original
scans.  The answers of the SAT rebuild experiments were certified by LRAT proofs checked with the proof checker of the
Lean standard library, whose soundness is a theorem of that library; this includes all 8,855 four-product
rebuilds of the 138 at budget 137.  The re-verification also found two errors in the
study.  The two support-138 variants A and B, counted as distinct schemes, are one scheme under the symmetry group of the
problem, so the study holds two classes of exact support-138 schemes, not three.  The file distributed as Smirnov's
support-139 scheme in the inherited material is the Lane A scheme, while the file smirnov.txt is Smirnov's published
scheme.  Both corrections are stated as kernel-checked theorems with explicit witnesses.

## 1. Introduction

The study reports three kinds of computational results: properties of explicit schemes (validity, rank, support), the
outcome of exhaustive searches (connected components of flip graphs, orbits under changes of basis, SAT rebuilds), and
comparisons between schemes (identity, equivalence, inequivalence).  All of them were obtained with Python and C programs
that were tested but not proved correct.  A second implementation in a different language guards against programming
errors of the first one, and a proof assistant can in addition turn some of the results into theorems whose checking does
not depend on the programs that found them.  Lean 4 serves both purposes: it is a functional programming language that
compiles to efficient code, and its kernel checks proofs, including proofs by evaluation of a decidable statement.

We distinguish three levels of trust, and every result in this report is labelled with one of them.  Level K means that
the statement is a theorem checked by the Lean kernel; the kernel evaluates the computation itself, so no compiled code
is trusted, and the theorems use only the three standard axioms of Lean (propext, Classical.choice, Quot.sound).  Level C
means that an untrusted program (the SAT solver) produced a certificate and a checker whose soundness is a theorem in
Lean accepted it; the checker runs as compiled code, so the Lean compiler is trusted, as it is when Lean itself checks SAT
proofs in its bv_decide procedure.  Level N means that a Lean program, written independently of the original code,
reproduced the original result; this level trusts the compiler and the correspondence between the program and the
mathematics, and its value lies in the independence of the two implementations.

## 2. Materials

The input data are the 70 scheme files of the study, copied without change into data_src/ (the file
data_src/MANIFEST.json gives the origin of each one), and one file from outside the study, the Smirnov scheme of the
fast-matmul repository of Benson and Ballard (data_src/provenance/, with its licence and commit).  By ring the files are
22 over Q, 34 modulo 3, 6 modulo 5, 6 modulo 7, 1 modulo 11, 1 modulo 13.
Rational schemes are stored in Lean as integer schemes together with a common denominator d (the values of d that occur
are 1, 4, 8).  The reference values of the original study were
taken from the Phase 8 logs and result files of the campaign archive and are stored in tools/reference_bfs_phase8.json
and tools/reference_phase8.json, each with the name of the file it came from.

The script tools/gen_data.py writes the data into Lean source (Mm3x3Verify/Data.lean).  It is the only step of data
entry outside Lean, and it is not trusted: the command `mm3x3verify transcription` reads every source file again with
parsers written in Lean (Mm3x3Verify/Parse.lean) and compares the result with the compiled data.  It reported
0 mismatches over 70 files.

## 3. Methods

### 3.1 Validity, rank and support (level K)

A scheme is a list of products, each given by three vectors u, v, w of length 9 in the indexing of the benchmark (u
indexed by 3 row + column of A, v by 3 row + column of B, w by 3 column + row of C).  Module Mm3x3Verify.Basic defines
the 729 Brent identities and proves the theorem `correct`: if a scheme with integer entries satisfies the identities
with right-hand side D (the cube of the common denominator), then evaluating the scheme on any two integer matrices gives
D times their product, entry by entry.  The theorem `correct_mod` is the same statement modulo a prime.  For every scheme
the module Certificates states well-formedness, rank, support and the identities as decidable propositions and proves
them with `decide +kernel`, so that the kernel evaluates all 729 identities; the theorem `correct` then gives the
statement about matrix products.  Building this module takes about eight minutes.

### 3.2 Identities between files (level K)

Two files hold the same scheme when their products agree after reordering and rescaling (u, v, w) to (a u, b v, w / ab).
Module Canon defines a canonical form (each product scaled so that the first nonzero entries of u and v equal 1, the
products sorted), over the rationals and modulo a prime, and module Relations proves equalities and inequalities of
canonical forms by kernel evaluation: the reductions of the 138 modulo 3, 5, 7, 11 and 13 against the stored mod-p
files, the reductions of the four support-139 classes modulo 5 and 7, the identity of the Phase 5 gate outputs with the
variant files, the two gate outputs that are diagonal changes of basis of the 138, and the identity of the hill-format
file smirnov139_solution.json with the Lane A scheme.  Module Provenance contains the three coefficient blocks of the
Benson and Ballard file verbatim, converts them to the benchmark indexing inside Lean, and proves that the result is a
valid scheme of support 139 equal to smirnov.txt and different from smirnov139_solution.json.

### 3.3 Equivalence under the symmetry group (levels N and K)

The symmetry group of the problem is generated by changes of basis (X, Y, Z) acting as u' = X^T U Y^-T, v' = Y^T V Z^-T,
W' = X^-1 W Z (with W[x][z] = w[3z+x]) and by two slot maps, (U, V, W) to (V, W^T, U^T) and (U, V, W) to (W, V^T, U).
The search `mm3x3verify monomial` (module Algebra) runs over the six slot maps and the 216 triples of permutation matrices,
pairs the products by zero pattern, and decides whether a diagonal change of basis together with a rescaling of each
product matches every coefficient; this is a linear problem in the exponents of 2 over Q and in the signs over GF(2),
because all coefficients are of the form plus or minus 2^k.  The same search was written a second time in Python
(tools/find_monomial_witness.py), which also returns the matrices.  A witness found in this way is then stated in module
Equivalence as a theorem and checked by the kernel.

### 3.4 Flip-graph components (level N)

Module Flip re-implements the breadth-first search of bfsp.c: from a scheme modulo p it applies every flip (every
ordered pair of products, both orientations, every multiplier), reduces the rank greedily when a product vanishes, counts
rank drops without adding them, and keeps states whose support is at most the cap.  States are identified by an exact
canonical key.  The command `mm3x3verify bfs` reports whether the component closed, its size, the number of edges, the
number of moves that leave the cap, the number of rank drops and the minimum support, which are the six quantities the
original program printed.  The driver tools/run_bfs.py repeats all 93 computations whose results are recorded in
the Phase 8 logs (44 modulo 3, 23 modulo 5, 21 modulo 7, 3 modulo 11, 2 modulo 13), four of them started from the
rational 138 reduced inside Lean in place of the stored mod-p file.

### 3.5 Orbit scans modulo 3 (level N)

Module F3Orbit enumerates PGL3(F3) (5,616 elements) and computes, for a scheme modulo 3, the support of its
image under every triple (X, Y, Z), that is 177,125,584,896 frames.  The support splits into a term that depends on (X, Y), one
on (Y, Z) and one on (X, Z), so three tables of 5,616 by 5,616 entries are computed first and the scan adds three table
entries per frame.  The scan records the minimum and the number of frames at every support up to a threshold, and how
many of those frames use monomial matrices only.  The first version of the inner loop was correct but slow; the final
version writes it as a tail-recursive function.  The command `mm3x3verify f3check` runs both versions on the same slice
of the orbit and compares them, and the scans were run with the second version.

### 3.6 Tangent space and linear conditions on a change of basis (level N)

Module Algebra computes, with exact rational arithmetic, the rank of the Jacobian of the Brent identities with respect to
the nonzero coefficients of a scheme, the rank of the 55 tangent vectors of the trivial symmetries (product rescalings and
diagonal changes of basis), and the number of tangent directions not explained by them.  It also computes the linear
conditions that a change of basis (X, Y, Z) must satisfy to map the products of one scheme onto those of another under a
fixed correspondence of products: every column space and row space of a factor must be carried into the corresponding
space of the image.  The Phase 8 computation imposed these conditions only for factors of rank one in both schemes; the
Lean program reports the dimensions for the full set of conditions and for the rank-one set.

### 3.7 SAT rebuild certificates (level C)

The rebuild experiments keep 19 products of a scheme modulo 3 and ask whether the other four can be replaced so that all
identities hold with total support at most a budget.  The instances were produced by the original encoder
(code/gf3lns_sb.py of the archive, copied unchanged into tools/original/) with its solver call replaced by a recorder
that writes the clauses to a DIMACS file (tools/make_cnf.py).  The CaDiCaL solver distributed with Lean answered each
instance and wrote an LRAT proof for every UNSAT answer.  The command `mm3x3verify lrat` checks a proof with
Std.Tactic.BVDecide.LRAT.check, for which the Lean standard library proves that acceptance implies unsatisfiability
(LRAT.check_sound).  A SAT answer is checked by evaluating every clause under the model and by decoding the four new
products and checking all identities modulo 3.  Three negative controls test that the checker rejects proofs that do not
fit the formula.  The encoder itself is not verified; the positive controls (instances whose budget equals the support of
the scheme, which must be satisfiable) test it.

## 4. Results

### 4.1 Kernel-checked statements

Table 1 lists the Lean modules.  The library contains 405 theorems, of which 319 are proved by kernel
evaluation; it contains 0 uses of sorry and 0 uses of native_decide.  The axioms used by the main theorems
are listed in results/axioms.txt; each depends on propext, Classical.choice and Quot.sound only.  The build checks every
one of these theorems, so the success of `lake build` is the verification of level K.

Table 1. Lean modules, lines and theorems.

| module | lines | theorems | kernel evaluations |
|---|---|---|---|
| Algebra.lean | 368 | 0 | 0 |
| Basic.lean | 223 | 15 | 0 |
| Canon.lean | 145 | 0 | 0 |
| Certificates.lean | 542 | 350 | 280 |
| Data.lean | 1985 | 0 | 0 |
| Equivalence.lean | 86 | 5 | 5 |
| F3Orbit.lean | 207 | 0 | 0 |
| Flip.lean | 204 | 0 | 0 |
| Lrat.lean | 66 | 0 | 0 |
| Parse.lean | 92 | 0 | 0 |
| Provenance.lean | 80 | 8 | 7 |
| Relations.lean | 68 | 27 | 27 |

All 70 schemes are valid in their rings at run time as well (70 of 70), and the ranks and supports
computed by Lean agree with an independent count in Python for every file.  The provenance check read the Benson and
Ballard file with the Lean parser: the three blocks are identical to the embedded matrices, and the scheme they define has
rank 23 and support 139, satisfies the identities, equals smirnov.txt and differs from
smirnov139_solution.json and from the Lane A scheme.

### 4.2 Equivalence of the two support-138 variants

The monomial search gave the results of Table 2.  For R and A, and for R and B, two combinations of slot map and
permutations match the zero patterns, and in both the exponent equations have no solution, so R is not related to A or
to B by any signed permutation and diagonal change of basis under any slot map.  For A and B the search found a solution.
The Python search returned the same two pattern matches and the explicit element: the slot map tr.cyc2 (the
transposition after two cyclic maps), the permutation matrices with rows (0, 2, 1), (2, 1, 0) and (0, 2, 1),
and the diagonal matrices X = diag(1/8, 1/8, 1/8), Y = diag(1/8, 1/8, 1/32) and
Z = diag(1/4, 1/16, 1).  The theorem Equivalence.A_equiv_B states that this element carries A onto B product for
product, and the kernel accepts it; Equivalence.A_ne_B_as_sets states that the two files are nevertheless different
sets of products.  The same slot map and permutations, followed by X = diag(4, 1, 4),
Y = diag(4, 4, 4) and Z = diag(4, 4, 1), carry R onto itself
(theorem R_fixed_by_same_symmetry).  The three files lie on the same zero pattern, and this symmetry of the pattern fixes R
and exchanges A and B, so the three exact points form two orbits.  The controls behave as expected: the two gate outputs
known to be diagonal changes of basis of R are found, and every scheme is found equivalent to itself.

Table 2. Monomial equivalence search (6 slot maps times 216 permutation triples).

| from | to | combinations | pattern matches | solvable |
|---|---|---|---|---|
| R | A | 1296 | 2 | 0 |
| R | B | 1296 | 2 | 0 |
| A | B | 1296 | 2 | 1 |
| B | A | 1296 | 2 | 1 |
| R | R | 1296 | 2 | 2 |
| A | A | 1296 | 2 | 1 |
| R | G_maxsat_m4 | 1296 | 2 | 2 |
| R | G_rc2_m4 | 1296 | 2 | 2 |

### 4.3 Flip-graph components

All 93 component computations agree with the values printed by bfsp.c in all six quantities.  Together the
components contain 794,061 states and 42,561,120 edges; the largest is the component of the 138 modulo
7 under cap 156, with 184,312 states and 12,626,448 edges, which took
2456 s.  The total running time of the Lean program was 3.6 hours on one core per
computation.  Appendix A gives every row.

### 4.4 Orbit scans modulo 3

Table 3 gives the five scans.  For the 138 every frame of support at most 146 has support 138, and these frames are
exactly the monomial frames; for each support-139 class every frame of support at most 141 has support 139 and is
monomial.  The scans agree with the Phase 8 scans in the minimum and in the full histogram (5 of 5).

Table 3. Exhaustive PGL3(F3)^3 orbit scans.

| scheme | frames | threshold | minimum | frames by support up to threshold | monomial frames among them | seconds | agrees with Phase 8 |
|---|---|---|---|---|---|---|---|
| R | 177,125,584,896 | 146 | 138 | 138: 13,824 | 13,824 | 524 | yes |
| Smirnov | 177,125,584,896 | 141 | 139 | 139: 13,824 | 13,824 | 481 | yes |
| LaneA139 | 177,125,584,896 | 141 | 139 | 139: 13,824 | 13,824 | 436 | yes |
| C235e | 177,125,584,896 | 141 | 139 | 139: 13,824 | 13,824 | 504 | yes |
| ClassD | 177,125,584,896 | 141 | 139 | 139: 13,824 | 13,824 | 527 | yes |

### 4.5 Tangent space and linear conditions

Table 4 gives the Jacobian ranks; they agree with Phase 8 for all four schemes.  Table 5 gives the linear conditions on a
change of basis under the correspondence of products defined by the common reduction modulo 3.  With the rank-one
conditions the Lean program reproduces the Phase 8 dimensions exactly.  With the full conditions all three dimensions
are 0 for every pair of the 138 files, so no change of basis, invertible or not, respects this correspondence.  Both
versions give dimension 0 for Y, which was the Phase 8 argument, and both give dimension 1 in each matrix for the two
controls, which are diagonal changes of basis of R.  The test covers only the identity slot map and this one
correspondence, which is why it could not detect the equivalence of A and B found in Section 4.2.

Table 4. Jacobian of the Brent identities at the scheme.

| scheme | nonzeros | Jacobian rank | rank of trivial directions | nontrivial directions | Phase 8 (rank, trivial, nontrivial) |
|---|---|---|---|---|---|
| R | 138 | 85 | 52 | 1 | 85, 52, 1 |
| A | 138 | 85 | 52 | 1 | 85, 52, 1 |
| B | 138 | 85 | 52 | 1 | 85, 52, 1 |
| Smirnov | 139 | 84 | 52 | 3 | 84, 52, 3 |

Table 5. Dimensions of the solution spaces for (X, Y, Z).

| from | to | full conditions | rank-one conditions | Phase 8 |
|---|---|---|---|---|
| R | A | 0, 0, 0 | 1, 0, 1 | 1, 0, 1 |
| R | B | 0, 0, 0 | 1, 0, 1 | 1, 0, 1 |
| A | B | 0, 0, 0 | 1, 0, 1 | 1, 0, 1 |
| R | G_maxsat_m4 | 1, 1, 1 | 1, 1, 1 | 1, 1, 1 |
| R | G_rc2_m4 | 1, 1, 1 | 1, 1, 1 | 1, 1, 1 |

### 4.6 SAT certificates

Table 6 gives the sample of rebuild instances drawn with seed 2026: for each scheme, 12 random choices of four freed
products at the budget of the study's claim and two positive controls at the scheme's own support.  Every UNSAT answer
came with an LRAT proof that the Lean checker accepted, and every positive control was satisfiable with a model that
satisfies all clauses and decodes to a valid scheme within the budget.  The three negative controls of Table 7 were
rejected.  The CaDiCaL proofs have between 138,360 and 234,493 steps; solving took
445 s and checking 84 s in total.

Table 6. Certified rebuild instances (four freed products, modulo 3).

| scheme | budget | UNSAT instances | proofs accepted | SAT controls | controls verified | proof steps |
|---|---|---|---|---|---|---|
| R138 | 137 | 12 | 12 | 2 | 2 | 147,012 to 234,493 |
| LaneA139 | 138 | 12 | 12 | 2 | 2 | 142,477 to 217,428 |
| C235e139 | 138 | 12 | 12 | 2 | 2 | 147,535 to 201,003 |
| ClassD139 | 138 | 12 | 12 | 2 | 2 | 138,360 to 220,818 |

Table 7. Negative controls of the LRAT checker.

| control | accepted by the checker |
|---|---|
| proof of R138_m4_b137_3-10-16-20 checked against CNF of R138_m4_b137_3-7-17-19 | no |
| proof of R138_m4_b137_3-10-16-20 checked against the same CNF without its last clause | no |
| first half of the proof of R138_m4_b137_3-10-16-20 | no |

The full set of 8,855 four-product rebuilds of the 138 at budget 137, which the study reported as UNSAT in Phase 1, was then certified by the same pipeline (tools/run_lrat.py all-R138). Every one of the 8,855 instances (all choices of four products out of 23) was answered UNSAT by CaDiCaL, and every proof was accepted by the Lean checker.  The proofs have between 28,358 and 261,976 steps and 62.9 GB in total; they were deleted after checking and their SHA-256 digests are kept in results/lrat_all-R138.jsonl together with the digests of the formulas.  Solving took 37.5 CPU hours and checking 7.6 CPU hours.  The twelve instances of the sample that belong to this set produced formulas with the same digests in both runs.  The Phase 1 statement, that no rebuild of at most four products of the 138 modulo 3 reaches support 137, therefore rests on certificates checked by a verified checker, under the assumption that the encoder is correct.

### 4.7 A second type checker

The theorems of level K were accepted by the Lean kernel during the build.  To make them independent of that kernel,
the main theorems were exported with leanexport together with every declaration they depend on and checked from scratch
by nanoda, a separate implementation of the Lean type theory written in Rust (tools/second_kernel.py).  The checker was
allowed the axioms propext, Classical.choice and Quot.sound only, so a proof that relied on compiled code or on sorry
would have been rejected.  Table 8 gives the outcome.  In addition, leanchecker replayed every declaration of the modules
Mm3x3Verify.Basic, Mm3x3Verify.Certificates, Mm3x3Verify.Relations, Mm3x3Verify.Provenance, Mm3x3Verify.Equivalence from the compiled files through the same Lean kernel and reported success in 1073 s.
This replay is not an independent check of the proofs; it shows that the compiled files contain what the kernel accepts.

Table 8. Theorems checked by nanoda.

| theorem | result | declarations checked | seconds |
|---|---|---|---|
| Mm3x3.Equivalence.A_equiv_B | accepted | 2017 | 113.3 |
| Mm3x3.correct | accepted | 2157 | 2.9 |
| Mm3x3.Equivalence.R_fixed_by_same_symmetry | accepted | 2016 | 64.0 |
| Mm3x3.Relations.smirnov_json_is_laneA | accepted | 1996 | 2.7 |
| Mm3x3.Provenance.benson_is_smirnov_txt | accepted | 2007 | 6.7 |
| Mm3x3.Relations.gate_maxsat_m4_is_gauge_of_R | accepted | 2012 | 24.8 |
| Mm3x3.Certificates.R_correct | accepted | 2162 | 14.0 |
| Mm3x3.Certificates.A_correct | accepted | 2162 | 13.5 |
| Mm3x3.Certificates.B_correct | accepted | 2162 | 13.5 |
| Mm3x3.Certificates.Smirnov_correct | accepted | 2162 | 15.3 |

## 5. Differences from the original study

The first difference concerns the two variants A and B of the 138.  The paper of the research release (PAPER.md) states in Section 12.2.1 that R, A and B
are three exact support-138 schemes, pairwise inequivalent under every gauge tested, and Section 14 repeats that three
exact schemes of support 138 are known.  The kernel-checked witness of Section 4.2 shows that A and B are one scheme under
the symmetry group, so the correct statement is that there are three exact files on one zero pattern, forming two classes,
R and A (equal to B up to symmetry).  The Phase 8 monomial test with slot maps was run between R and each variant but not
between A and B, and the test between A and B used only the identity slot map.  R remains inequivalent to A under the
monomial group with all slot maps, and the three files still coincide modulo 3.

The second difference concerns the Smirnov scheme.  Section 3.1.2 of the paper describes smirnov139_solution.json and
smirnov.txt as two copies of Smirnov's 139.  They are different schemes: their product sets share no product, and the
original equivalence program gl3equiv.py, run on the two files over all six slot maps, found no change of basis in
GL3(F3)^3 relating them even modulo 3.  The theorem Relations.smirnov_json_is_laneA shows that the JSON file is product
for product the Lane A scheme (laneA_139.txt, identical to ours139.txt), and Provenance.benson_is_smirnov_txt shows that
smirnov.txt is the scheme published as Smirnov's in the fast-matmul repository.  The four classes of support-139 schemes
and their names in Phase 6 and Phase 8 are therefore correct, and the statement that the Lane A class differs from
Smirnov's published scheme stands.  What is wrong is the label of the JSON file, which the inherited material and the
unsubmitted package mm3x3-submission-139-smirnov carry.  The handover does not record where the file came from.

The third difference is a matter of definition.  The Phase 8 linear conditions on a change of basis used only factors of
rank one; the full conditions give smaller dimensions (Table 5) and lead to the same conclusion.

## 6. What this re-verification does not cover

The exhaustive enumeration of dyadic points on a zero pattern (CP-SAT, Phase 8), the exact flip-graph search over Z[1/2]
(bfsdy.c), the rank-24 excursion ladder, and the five-product rebuilds were not re-implemented.  The analytic arguments
of the study (for example the lower bound on the support of any rank-23 scheme) are not formalised.  For the SAT
experiments, the correctness of the encoding (that the CNF expresses the rebuild question, including its symmetry
breaking) is not proved; it is supported by the positive controls only.  The level N results trust the Lean compiler and
the agreement between each program and its mathematical description.  General changes of basis between R and A were
excluded only under the identity slot map and the correspondence by reduction modulo 3; a complete test over GL3(Q)^3
with all slot maps and all correspondences was not made.

## 7. Reproduction

Install Lean 4.35.0 (the file lean-toolchain fixes the version), then run `lake build` in the project root, which checks
every theorem, and `python tools/run_all.py`, which runs all checks of levels N and C and writes results/summary.json.
The full sweep of Section 4.6 is started with `python tools/run_all.py --full-lrat` or `python tools/run_lrat.py all-R138
W` with W workers.  The documents are rebuilt with `python tools/build_report.py`.  The Python scripts need python-sat
(for the original encoder), numpy and sympy.

## Appendix A. Flip-graph components

| run | start | p | cap | states | edges | over cap | minimum support | agrees |
|---|---|---|---|---|---|---|---|---|
| bnew139b_eq_HKS_i41w163c235e_p5_cap143 | C235e_mod5 | 5 | 143 | 221 | 3,888 | 15,856 | 139 | yes |
| bnew139b_eq_HKS_i41w163c235e_p5_cap147 | C235e_mod5 | 5 | 147 | 4,805 | 137,296 | 266,128 | 139 | yes |
| bnew139b_eq_HKS_i41w163c235e_p7_cap143 | C235e_mod7 | 7 | 143 | 409 | 9,784 | 45,752 | 139 | yes |
| bnew139b_eq_HKS_i41w163c235e_p7_cap147 | C235e_mod7 | 7 | 147 | 14,817 | 588,864 | 1,289,424 | 139 | yes |
| bnew139_classD_flip_of_hks_10a4b4dj4n_p5_cap143 | ClassD_mod5 | 5 | 143 | 221 | 3,888 | 15,856 | 139 | yes |
| bnew139_classD_flip_of_hks_10a4b4dj4n_p5_cap147 | ClassD_mod5 | 5 | 147 | 4,805 | 137,296 | 266,128 | 139 | yes |
| bnew139_classD_flip_of_hks_10a4b4dj4n_p7_cap143 | ClassD_mod7 | 7 | 143 | 409 | 9,784 | 45,752 | 139 | yes |
| bnew139_classD_flip_of_hks_10a4b4dj4n_p7_cap147 | ClassD_mod7 | 7 | 147 | 14,817 | 588,864 | 1,289,424 | 139 | yes |
| img139_00_cap150 | Img139_00 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_01_cap150 | Img139_01 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_02_cap150 | Img139_02 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_03_cap150 | Img139_03 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_04_cap150 | Img139_04 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_05_cap150 | Img139_05 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_06_cap150 | Img139_06 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_07_cap150 | Img139_07 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_08_cap150 | Img139_08 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_09_cap150 | Img139_09 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_10_cap150 | Img139_10 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_11_cap150 | Img139_11 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_12_cap150 | Img139_12 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_13_cap150 | Img139_13 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_14_cap150 | Img139_14 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_15_cap150 | Img139_15 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_16_cap150 | Img139_16 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_17_cap150 | Img139_17 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_18_cap150 | Img139_18 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_19_cap150 | Img139_19 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_20_cap150 | Img139_20 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_21_cap150 | Img139_21 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_22_cap150 | Img139_22 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_23_cap150 | Img139_23 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_24_cap150 | Img139_24 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_25_cap150 | Img139_25 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_26_cap150 | Img139_26 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_27_cap150 | Img139_27 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_28_cap150 | Img139_28 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| img139_29_cap150 | Img139_29 | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| blaneA_139_p5_cap143 | LaneA139_mod5 | 5 | 143 | 221 | 3,888 | 15,856 | 139 | yes |
| blaneA_139_p5_cap147 | LaneA139_mod5 | 5 | 147 | 4,805 | 137,296 | 266,128 | 139 | yes |
| blaneA_139_p7_cap143 | LaneA139_mod7 | 7 | 143 | 409 | 9,784 | 45,752 | 139 | yes |
| blaneA_139_p7_cap147 | LaneA139_mod7 | 7 | 147 | 14,817 | 588,864 | 1,289,424 | 139 | yes |
| b138_p11_cap144 | Ours138_mod11 | 11 | 144 | 1,991 | 83,000 | 205,560 | 138 | yes |
| b138_p11_cap146 | Ours138_mod11 | 11 | 146 | 13,161 | 780,800 | 1,119,760 | 138 | yes |
| b138_p11_cap148 | Ours138_mod11 | 11 | 148 | 55,411 | 3,758,680 | 4,041,080 | 138 | yes |
| b138_p13_cap144 | Ours138_mod13 | 13 | 144 | 2,845 | 138,960 | 356,016 | 138 | yes |
| b138_p13_cap146 | Ours138_mod13 | 13 | 146 | 21,553 | 1,518,624 | 2,222,688 | 138 | yes |
| b138_p3_cap140 | Ours138_mod3 | 3 | 140 | 7 | 40 | 168 | 138 | yes |
| b138_p3_cap142 | Ours138_mod3 | 3 | 142 | 31 | 288 | 656 | 138 | yes |
| b138_p3_cap144 | Ours138_mod3 | 3 | 144 | 95 | 1,240 | 1,496 | 138 | yes |
| gate_138_p3_cap146 | Ours138_mod3 | 3 | 146 | 233 | 3,904 | 2,768 | 138 | yes |
| b138_p3_cap148 | Ours138_mod3 | 3 | 148 | 411 | 8,152 | 3,320 | 138 | yes |
| b138_p3_cap150 | Ours138_mod3 | 3 | 150 | 645 | 14,576 | 3,104 | 138 | yes |
| b138_p3_cap152 | Ours138_mod3 | 3 | 152 | 794 | 19,320 | 2,168 | 138 | yes |
| b138_p3_cap154 | Ours138_mod3 | 3 | 154 | 912 | 23,448 | 1,000 | 138 | yes |
| b138_p3_cap156 | Ours138_mod3 | 3 | 156 | 952 | 25,056 | 384 | 138 | yes |
| b138_p3_cap158 | Ours138_mod3 | 3 | 158 | 968 | 25,728 | 96 | 138 | yes |
| b138_p5_cap138 | Ours138_mod5 | 5 | 138 | 1 | 0 | 64 | 138 | yes |
| b138_p5_cap139 | Ours138_mod5 | 5 | 139 | 3 | 8 | 184 | 138 | yes |
| b138_p5_cap140 | Ours138_mod5 | 5 | 140 | 11 | 96 | 576 | 138 | yes |
| b138_p5_cap141 | Ours138_mod5 | 5 | 141 | 28 | 296 | 1,368 | 138 | yes |
| b138_p5_cap142 | Ours138_mod5 | 5 | 142 | 71 | 1,048 | 3,272 | 138 | yes |
| b138_p5_cap144 | Ours138_mod5 | 5 | 144 | 341 | 6,896 | 12,816 | 138 | yes |
| b138_p5_cap146 | Ours138_mod5 | 5 | 146 | 1,233 | 33,248 | 37,408 | 138 | yes |
| b138_p5_cap148 | Ours138_mod5 | 5 | 148 | 3,229 | 102,784 | 76,928 | 138 | yes |
| b138_p5_cap150 | Ours138_mod5 | 5 | 150 | 7,249 | 269,952 | 124,416 | 138 | yes |
| b138_p5_cap152 | Ours138_mod5 | 5 | 152 | 12,405 | 511,296 | 150,336 | 138 | yes |
| b138_p5_cap154 | Ours138_mod5 | 5 | 154 | 18,549 | 836,928 | 134,208 | 138 | yes |
| b138_p5_cap156 | Ours138_mod5 | 5 | 156 | 23,589 | 1,135,008 | 87,264 | 138 | yes |
| b138_p5_cap158 | Ours138_mod5 | 5 | 158 | 26,397 | 1,315,584 | 41,472 | 138 | yes |
| b138_p7_cap138 | Ours138_mod7 | 7 | 138 | 1 | 0 | 96 | 138 | yes |
| b138_p7_cap139 | Ours138_mod7 | 7 | 139 | 3 | 8 | 280 | 138 | yes |
| b138_p7_cap140 | Ours138_mod7 | 7 | 140 | 15 | 184 | 1,208 | 138 | yes |
| b138_p7_cap141 | Ours138_mod7 | 7 | 141 | 42 | 592 | 3,152 | 138 | yes |
| b138_p7_cap142 | Ours138_mod7 | 7 | 142 | 119 | 2,448 | 8,448 | 138 | yes |
| b138_p7_cap144 | Ours138_mod7 | 7 | 144 | 739 | 20,232 | 43,944 | 138 | yes |
| b138_p7_cap146 | Ours138_mod7 | 7 | 146 | 3,433 | 128,736 | 167,280 | 138 | yes |
| b138_p7_cap148 | Ours138_mod7 | 7 | 148 | 11,191 | 488,184 | 448,920 | 138 | yes |
| b138_p7_cap150 | Ours138_mod7 | 7 | 150 | 31,765 | 1,638,000 | 952,224 | 138 | yes |
| b138_p7_cap152 | Ours138_mod7 | 7 | 152 | 66,922 | 3,826,008 | 1,521,240 | 138 | yes |
| b138_p7_cap154 | Ours138_mod7 | 7 | 154 | 121,312 | 7,671,048 | 1,791,000 | 138 | yes |
| b138_p7_cap156 | Ours138_mod7 | 7 | 156 | 184,312 | 12,626,448 | 1,566,000 | 138 | yes |
| R_direct_p3_cap146 | R | 3 | 146 | 233 | 3,904 | 2,768 | 138 | yes |
| R_direct_p3_cap158 | R | 3 | 158 | 968 | 25,728 | 96 | 138 | yes |
| R_direct_p5_cap150 | R | 5 | 150 | 7,249 | 269,952 | 124,416 | 138 | yes |
| R_direct_p7_cap148 | R | 7 | 148 | 11,191 | 488,184 | 448,920 | 138 | yes |
| gate_smirnov_p3_cap147 | Smirnov | 3 | 147 | 769 | 13,888 | 18,288 | 139 | yes |
| gate_smirnov_p3_cap150 | Smirnov | 3 | 150 | 2,563 | 57,400 | 46,872 | 139 | yes |
| bsmirnov_p5_cap143 | Smirnov_mod5 | 5 | 143 | 221 | 3,888 | 15,856 | 139 | yes |
| s139_p5_cap143_dump | Smirnov_mod5 | 5 | 143 | 221 | 3,888 | 15,856 | 139 | yes |
| bsmirnov_p5_cap147 | Smirnov_mod5 | 5 | 147 | 4,805 | 137,296 | 266,128 | 139 | yes |
| bsmirnov_p7_cap143 | Smirnov_mod7 | 7 | 143 | 409 | 9,784 | 45,752 | 139 | yes |
| bsmirnov_p7_cap147 | Smirnov_mod7 | 7 | 147 | 14,817 | 588,864 | 1,289,424 | 139 | yes |

## Appendix B. Axioms of the main theorems

```
'Mm3x3.correct' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.correct_mod' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Certificates.R_correct' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Certificates.R_brent' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Certificates.A_correct' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Certificates.B_correct' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Equivalence.A_equiv_B' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Equivalence.R_fixed_by_same_symmetry' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Provenance.benson_is_smirnov_txt' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Relations.smirnov_json_is_laneA' depends on axioms: [propext, Classical.choice, Quot.sound]
'Mm3x3.Relations.gate_maxsat_m4_is_gauge_of_R' depends on axioms: [propext, Classical.choice, Quot.sound]
'Std.Tactic.BVDecide.LRAT.check_sound' depends on axioms: [propext, Classical.choice, Quot.sound]
```
