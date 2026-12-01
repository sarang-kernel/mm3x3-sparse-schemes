# Errata

This file lists the corrections made to the study on 1 and 2 November 2026, after its release of 30 October. Two errors changed results as stated: the number of exact support-138 schemes, and the identity of the file distributed as Smirnov's support-139 scheme. Both were found by the re-verification in Lean 4 of 1 November (campaign/lean/mm3x3_lean_verification). The re-verification of 2 November traced their consequences, re-checked the remaining claims and corrected a few smaller statements. The corrected documents are version 1.1 of the release; the earlier versions remain in the git history and in artifacts/.

## 1. The exact support-138 schemes are two up to symmetry, not three

Phase 8 reported three exact schemes of support 138, R and the dyadic schemes A and B, pairwise inequivalent under every change of basis tested. The statement appears in the abstract, Sections 1, 12, 13 and 14 of the paper, the chapters, the blog, the release README, REPORT §17 and its ledger, RESULT_phase8.md and the campaign README.

A and B are one scheme. A slot permutation (the transposition after two cyclic maps) followed by permutation matrices and diagonal matrices carries A onto B product for product. The witness is written out in Mm3x3Verify/Equivalence.lean, and the theorem A_equiv_B is checked by the Lean kernel. Phase 8 had run its monomial test with slot permutations only against R, and had compared A with B only under changes of basis that keep their common mod-3 pairing of products. The symmetry that carries A onto B pairs the products differently, which is the case that the caveat of RESULT_phase8.md left open.

R and A are not equivalent. A complete test under the full symmetry group, the six slot permutations together with all changes of basis in GL3 x GL3 x GL3, over the rationals and every extension field, excludes every case: four slot permutations by the counts of the rank types of the products, and all 96 correspondences of the small rank types for the other two, where the linear conditions on X, Y or Z admit only the zero matrix (reverification/gl_equivalence). The same test finds the known witness for A and B and the identity for each scheme with itself. On R's support pattern the dyadic schemes are exactly R, A and B for every bound on the exponents, not only for exponents up to 8 (reverification/dyadic). The corrected count is therefore two exact support-138 schemes up to symmetry, R and A, both with the same reduction modulo 3.

## 2. The file smirnov139_solution.json holds the Lane A scheme

The inherited handover lists data/smirnov139_solution.json as Smirnov's scheme of 2013, and the paper repeated the label in its table of the handover, in Section 3.1.2 and in the check of the submission files. The file holds the Lane A scheme, a different support-139 class (Lean theorem smirnov_json_is_laneA); the file smirnov.txt is Smirnov's published scheme, identical to the scheme smirnov333-23-139 of the Benson and Ballard repository (Provenance.lean).

The consequences were traced in reverification/smirnov_label. No computed result of the campaign used the mislabelled file: the five-product certificates around Smirnov's 139, the route theorem and the census read smirnov.txt or its aligned copy, and the only program that opens the JSON file checks that it is a valid scheme. The certificates of the inherited lanes modulo 2 around "Smirnov's 139" were computed from a file that the archives do not record; they hold for Smirnov's scheme in any case, because the reductions modulo 2 of the two schemes are related by a slot permutation and permutation matrices, which carry rebuild neighbourhoods to rebuild neighbourhoods and keep the support. Two things did depend on the label. The submission archive mm3x3_ready_to_submit.tar.gz placed the Lane A file in a folder named mm3x3-submission-139-smirnov, and REPORT §7.6 recommended submitting Smirnov's 139 from that archive. The corrected archive keeps the file under mm3x3-submission-139-laneA and adds Smirnov's scheme, converted from smirnov.txt and checked exactly, under mm3x3-submission-139-smirnov.

## 3. Smaller corrections in the paper

The table of shape-capped engines gave the walk5s runs at cap 137 as seeds 30001 to 30033. The experiment log shows seeds 30001 to 30021 (E072) and a second run of seeds 30001 to 30012 (E073), 33 runs in all with no hit. The appendix gave 31 neighbourhoods for method 63 at m = 4 where its run log records 32. The account of the guided walks of method 39 said that each walk had 20,000 steps; the walks from Laderman's scheme ended at step 0, since that scheme admits no flip, so the correct statement is at most 20,000 steps.

## 4. Statements that are unchanged but now hold in a stronger or clearer form

The rebuild certificates of the 138 rest on three steps besides the solver: Kruskal's criterion, which settles most subsets before any solver call; the mirror symmetry, which reduces the remaining subsets to one per orbit; and the span restriction of the encoding. The mirror is now a theorem: Mm3x3Verify/Symmetry.lean proves that the two mirrors of the study carry every scheme valid modulo p to a scheme valid modulo p with the same support, and checks in the kernel that they fix the mod-3 and mod-5 files of the 138 with the product permutation of pi.txt. The Kruskal ranks of all 33,649 five-subsets were recomputed twice, by compiled Lean code and by an independent Python program, and agree with the stored sets; every list of representatives contains exactly one subset of each orbit. The span restriction rests on an elementary argument, restated in reverification/README.md.

The answers of the solver for the three sweeps that had no checkable proof (five products modulo 3, four products modulo 5, five products modulo 5; 10,597 instances) are being certified with LRAT proofs checked by the verified checker of the Lean standard library. {LRAT_STATUS}

The search of Phase 8 for schemes on a proper sub-pattern of each low-support scheme used dyadic coefficients with exponents up to 4. The statement now holds over every field: for R, A, B and the four support-139 classes, the cell conditions that any scheme on a proper sub-pattern must satisfy are unsatisfiable, with LRAT proofs accepted by the Lean checker (reverification/subpattern).

{GL139}

The rebuild certificates concern schemes with 23 nonzero products whose coefficients are units modulo the prime used, as the paper states; a rebuild in which one product vanishes would be a scheme of rank 22 and is outside their scope. RESULT_phase2_m5_mod5.md says that a support-137 scheme within five products of the 138 would need coefficients whose numerators or denominators are divisible by both 3 and 5. The precise statement is that such a scheme needs a coefficient that is not a unit modulo 3 and a coefficient, possibly a different one, that is not a unit modulo 5.

The lower bound of 87 on the support of any rank-23 scheme (Section 7 and RESULT_phase3_trackT.md) was re-checked by hand and is correct. It has not been formalised, because the Lean project of the re-verification does not include a library of matrix ranks.

## 5. Discrepancies in campaign records reported by reviews of earlier sessions

Reviews of the analysis sessions reported the discrepancies below between programs, records and logs. None changes a conclusion of the paper. Programs and working records are kept as they were run and written, so that each log still matches its code; a discrepancy that reached the paper was corrected there.

{TABLE}
