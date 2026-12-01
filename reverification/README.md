# Re-verification of 2 November 2026

The Lean 4 project of 1 November (campaign/lean/mm3x3_lean_verification, report VERIFICATION_REPORT.md) re-derived the main computational claims of the study and found two errors. This folder holds the checks made on 2 November for the claims that the Lean pass did not cover, and the material for the corrections; ERRATA.md at the top of the repository summarises the outcome. Each check is a program that writes its results to a results folder next to it, so that every number quoted in ERRATA.md and in Section 16 of the paper can be traced to a file.

The trust level of each statement is marked as in the Lean report. K means a theorem checked by the Lean kernel. C means an answer of an untrusted solver certified by a verified checker, here the LRAT checker of the Lean standard library, whose soundness is a theorem of that library, run as compiled code. N means a computation by compiled Lean code written for the re-verification, independent of the study's programs. P means an independent Python program written for the re-verification. H means an argument checked by hand. A certificate of level C shows that a CNF formula is unsatisfiable; that the formula expresses the claim rests on the encoder, which is the study's own code, used unchanged and checked by positive controls.

## rebuild_lrat: the three rebuild sweeps without proofs (level C)

The study proved, with solver answers only, that no rank-23 scheme of support at most 137 lies within five products of the 138 modulo 3, within four products modulo 5, and within five products modulo 5. After the Kruskal filter and the mirror reduction these sweeps sent 3,066, 4,465 and 3,066 instances to the solver. rebuild_cert.py regenerates the CNF of every instance with the original encoder (byte-identical copies under original/, with the call to the solver replaced by a recorder of the clauses), proves it unsatisfiable with CaDiCaL and checks the binary LRAT proof with `mm3x3verify lrat`. Before each sweep three random representatives are solved at budget 138, where the 138 itself is a solution, and must return a valid scheme of support at most 138. run_queue.py runs the three sweeps in turn and can be stopped and resumed. The results are appended to results/m5mod3.jsonl, results/m4mod5.jsonl and results/m5mod5.jsonl, one line per instance with the SHA-256 of its CNF and proof; proofs are deleted after checking. All 10,597 instances are certified, with no failure; the last was certified on 13 November 2026, and results/final_summary.json gives the totals (304.3 GB of proofs checked, 414.3 hours of instance time).

## Symmetry.lean and Kruskal.lean: the reductions before the solver (levels K and N)

Two reductions decide which subsets reach the solver. The mirror reduction sends one subset of each orbit of the product permutation pi.txt. Its soundness needs a symmetry of the problem that fixes the 138 and induces pi, and that preserves validity and support for every scheme. Mm3x3Verify/Symmetry.lean in the Lean project proves this for every scheme and every modulus (theorems valid_transport and support_transport), and checks in the kernel that the unsigned mirror fixes the mod-3 file of the 138, that the signed mirror fixes the mod-5 file, and that pi is an involution (level K).

The Kruskal filter certifies a subset of five products when the Kruskal ranks of its three factor families add up to at least 12, so that the residual tensor has a unique decomposition of rank 5 and no rebuild can change the support. The theorem of Kruskal holds over every field; it is cited, not formalised. The ranks of all 33,649 five-subsets were recomputed modulo 3 and modulo 5 by compiled Lean code (`mm3x3verify kruskal`, level N) and by kruskal_orbits/check_kruskal_orbits.py (level P). Both give 27,538 certified subsets at each prime, equal to the stored set with the same ranks, and contain all 13,831 stored mod-5 representatives. `mm3x3verify orbits` and the same Python program check that every list of representatives holds exactly one subset of each orbit of its universe. The results are in campaign/lean/mm3x3_lean_verification/results/kruskal_orbits.jsonl and kruskal_orbits/results/kruskal_orbits.json.

The span restriction of the five-product encoders adds the condition that each new factor in slot s lies in the column space of the slot-s flattening of the residual tensor whenever that flattening has rank 5. The argument (level H): the rebuilt products must sum to the same residual, since the kept products and the target are fixed; for any five rank-one terms summing to the residual, the column space of the flattening lies in the span of their slot-s factors, which has dimension at most 5; if the flattening has rank 5 the two spaces coincide and every factor lies in the column space.

## subpattern: no scheme on a proper sub-pattern, over any field (level C)

subpattern_lrat.py encodes the conditions that a scheme whose nonzero coefficients form a proper subset of the support pattern of R, A, B or one of the four support-139 classes must satisfy cell by cell, and certifies all seven formulas unsatisfiable with LRAT proofs checked by the Lean checker. The encoding is valid because in all seven patterns every target cell receives exactly one term, which the script checks.

## dyadic: the dyadic schemes of each pattern, for every bound on the exponents (level P)

dyadic_lattice.py solves the exponent equations over Z and the sign equations over GF(2) for every choice of the large term in the three-term cells. It first checks that the normalisation of Phase 8 loses no solution (the Smith invariants of the action on the 52 fixed coordinates are all 1). R's pattern carries exactly three dyadic schemes, which are diagonal-gauge copies of R, A and B; the support-139 patterns carry three-dimensional lattices whose counts at exponent bound 3 equal those of Phase 8.

## gl_equivalence: equivalence under the full symmetry group (level P)

gl_full_test.py decides equivalence under the six slot permutations and all changes of basis in GL3 x GL3 x GL3, over the rationals and every extension field, by enumerating the correspondences of the products of the small rank types and solving the linear conditions they impose; a refinement handles the cases that leave one of the three matrices undetermined. It finds the known equivalence of A and B, shows that R is not equivalent to A or B, and decides the support-139 classes (results/gl_full_test.json).

## smirnov_label: what the mislabelled Smirnov file touched (level P)

label_audit.py identifies every Smirnov-named scheme file, lists the programs that open smirnov139_solution.json, identifies the folders of the submission archive, and shows that the reductions modulo 2 of Smirnov's and the Lane A scheme are related by a slot permutation and permutation matrices.

## rectify: the corrections

apply_corrections.py applies the corrections to the paper, its chapters, the blog and the release README, and inserts dated notes into the campaign records; corrections_log.json lists every change with SHA-256 digests before and after. section16.md is the new Section 16 of the paper. submission/ holds the corrected submission archive with its own README and verification record.

## phase8_bfs: flip-graph searches over Z[1/2] and the excursion ladder (level N)

The flip components of R, A and B over Z[1/2] from Phase 8, Smirnov's component at cap 144 from Phase 6 and the six rungs of the excursion ladder were recomputed by two new modules of the Lean project, FlipDy.lean and ExcBfs.lean, written from the documented move sets of the original programs. All 28 runs agree with the records in every counter and in the complete histograms of support, and a re-execution of the original binaries for the 27 runs of Phase 8 reproduced the final result lines of the logs (every counter and the support histogram), apart from the reported times (phase8_bfs/rerun_original/comparison.json). phase8_bfs/README.md describes the method and the deliberate differences (exact canonical forms instead of 64-bit hashes, exact arithmetic), and comparison.tsv lists every run.

## rectify/annotate_code.py: comments and docstrings of the campaign programs

Corrects, with dated notes, the comments and docstrings that the reviews found to misdescribe their programs (ERRATA.md, Section 5), in the working copies and in the release, and fixes the one defect in code, a transposed matrix in a branch of drv_47.py that no logged run reached. code_corrections_log.json lists every edit with SHA-256 digests before and after.

## What has not been re-verified

The complete equivalence test and the dyadic enumeration rest on independent Python programs (level P) and were not ported to Lean. The lower bound of 87 was checked by hand but not formalised. Heuristic searches, which report only what they found, are not open to certification.
