# Outreach emails (drafts, 23 October 2026)
<!-- phase7-2026-10-23 -->

Send from your own address. Check each recipient's current address and title on their latest paper or institutional page;
no addresses are filled in here. Attach or link the archive (`mm3x3_campaign_archive.tgz`) rather than pasting data. Only
E1 is needed before any submission; E2 and E3 are high value; E4–E7 are optional. Everything that public data could
answer has been removed from these drafts (see `OUTREACH_computed_answers.md`).

## E1 — Hill maintainer (needed before submitting the 138)

> **Status 28 Oct 2026:** not needed — the user reports that the maintainer is a collaborator; the remaining emails wait until the in-house work is exhausted. <!-- phase8-2026-10-28 -->

**To:** the maintainer of `alejandrozu/matrix-multiplication-tensor-3x3` (contact channel given on the hill page)  
**Subject:** Provenance question about a support-138 rank-23 scheme

Dear maintainer,

I am preparing a submission to the matrix-multiplication-tensor-3x3 hill and have a provenance question I cannot resolve myself.

I hold an exact rank-23 decomposition with support 138 whose coefficients are ±2^k, k ∈ [−3, 3] (largest denominator 8, so within the stated limits). I did not find it: it came to me in inherited notes that attribute it to "a report by C. Sharma et al., 30 Sep 2026". I have found no public trace of that report: not on arXiv, not in the Sedoglavic catalogue, not in the Heule–Kauers–Seidl or Kauers collections, and not in the public tracker of the OPENMATH-2026 campaign, whose candidate for this slot was still Laderman's 153 on 1 October.

Could you tell me:
1. whether a scheme of support 138 (or lower) has already been submitted, and if so whether you can share who submitted it and when, so that it can be credited correctly;
2. if not, whether you would accept a submission whose original discoverer is not established, with the provenance stated as unresolved, or would prefer that I wait;
3. whether dyadic coefficients such as −1/8 are acceptable, as I read the rules (|numerator|, denominator ≤ 10⁶).

Independently of the 138, I intend to submit Smirnov's published support-139 scheme (2013), clearly credited to him, unless you consider published schemes ineligible.

I can send the file and an independent verifier that checks all 729 Brent identities over exact rationals.

With thanks,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E2 — A. V. Smirnov

**To:** the corresponding address on his most recent paper or institutional page  
**Subject:** Your support-139 scheme for ⟨3,3,3;23⟩ — a question about sparsity

Dear Dr Smirnov,

I have been studying rank-23 schemes for 3×3 matrix multiplication with few nonzero coefficients. Your 2013 scheme (Comput. Math. Math. Phys. 53, 1781–1795), with 139 nonzero coefficients, is the sparsest published one I know of. I am writing with one question and three results that may interest you.

Results:
- Among all 62,239 F₂ decompositions in M. Kauers' public collection, the minimum support over each GL₃(F₂)³-orbit is never below 139. Exactly one class attains 139, and it is your scheme reduced mod 2. Consequently any integer (or odd-denominator) rank-23 scheme with fewer than 139 nonzeros would have to reduce to an F₂ class not in that collection.
- We found four pairwise inequivalent integer support-139 schemes, all of which reduce mod 2 to the F₂ class of yours.
- Using the transcription of your border-rank-20 algorithm in Benson & Ballard's fast-matmul (which we verified), the error tensor has full flattening rank 9 at every ε we tested. So it gives no short route to an exact scheme with 22 products.

Question: in the searches behind your 2013 paper, did you ever see a rank-23 scheme with fewer than 139 nonzero coefficients, perhaps with coefficients other than ±1 (for example ±1/2)? Or was 139 the minimum you reached? We hold a support-138 scheme with coefficients ±2^k whose origin we have not been able to establish, and we would like to know whether something like it was known to you.

I would be glad to send our data and scripts.

With best regards,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E3 — M. Kauers

**To:** his JKU Linz address  
**Subject:** The 333x23 collection: support floors, two HKS duplicates, and a question about integer data

Dear Professor Kauers,

Thank you for making the ⟨3,3,3;23⟩ collections public. I used them for a census that you may find useful, and I have two short questions.

What I computed (scripts and outputs available):
- For each of the 62,239 F₂ decompositions in 333x23, the minimum support over its GL₃(F₂)³ ⋊ S₃-orbit. The minimum is 139, attained by one class only (`01b5c275.exp`, Smirnov's scheme mod 2); none is ≤ 138; the median is 160.
- In the HKS collection, `8a4b3dj4m3n/i91w197c347f-000` and `-001` are the same scheme up to permutation of indices. `11a3b3d2j4n/i41w163c367g-000` is Smirnov's scheme (`classic/smirnov`) up to signed permutation, which is perhaps intended but is not marked as such. The other mod-2 coincidences I checked differ over Z.
- Two integer support-139 classes that, by an F₃ invariant, are not in the HKS collection. Both are sign lifts of Smirnov's F₂ class.

Questions:
1. Do you know of F₂ ⟨3,3,3;23⟩ decompositions outside 333x23, for example from later flip-graph or meta-flip-graph runs? Especially any whose orbit-minimum support is ≤ 138: that is exactly where an integer scheme sparser than Smirnov's would have to come from.
2. Do you hold integer or Z₃ collections for 3×3 that are not reductions of the F₂ ones? I would run the same census on them and send you the results.

With thanks and best regards,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E4 — T. S. Tomar (optional)

**To:** the address on arXiv 2610.11823  
**Subject:** Transferring the F₂ decision to F₃ — a question about the capacity constraints

Dear Tejasvi Singh Tomar,

Congratulations on settling R_F₂(⟨3,3,3⟩) = 23. I have read the paper and looked at the Zenodo records. From your Tables 1 and 3 and §8.4, I estimate the compiled checks at roughly 2,874–9,342 CPU-h, against 478,000 vCPU-h of total Lean time. Please correct me if that reading is wrong.

I am trying to judge whether an analogous decision over F₃ is conceivable, since rank 22 is still open there. Three questions, if you have a moment:
1. Do you expect the admissible-set constraints (Wang–Rudich–Rousseau capacities and the 27×27 flattening condition) to prune comparably over F₃, or does the larger field weaken them fundamentally?
2. Is the search code tied to F₂ (bitset arithmetic), or parametrised by the field?
3. Would F₃ bounds on R(S) for the low-dimensional subspace classes be the right first step? I plan to attempt those by porting Wang's matrix module to F₃.

Our related F₃ results (symmetric exclusions, a Z₁₃-symmetry theorem, rigidity certificates) are in the archive linked below.

With best regards,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E5 — C. Wang (optional)

**To:** the address on arXiv 2603.07280  
**Subject:** tensor-rank-lower-bound: a matrix-multiplication instance over F₃?

Dear Chengu Wang,

Your framework (github.com/wcgbg/tensor-rank-lower-bound) is parametrised by F_q, and the polynomial instances run over F₃. The matrix-multiplication instance, however, uses F₂-specific tables (`problems/matrix/f2_matrix*.h`). I would like to attempt ⟨3,3,3⟩ over F₃, where the best lower bound I know of is still Bläser's 19.

1. Is the F₂ restriction a matter of cost (orbit classification of subspaces of F₃^(3×3) under the larger group), or something more fundamental?
2. Would a generic GF(q) matrix module be welcome upstream, and are there pitfalls you would warn me about?
3. In your view, is R_F₃(⟨3,3,3⟩) ≥ 20 plausibly within reach of the method?

With thanks,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E6 — A. I. Perminov (optional)

**To:** the address on arXiv 2603.02398  
**Subject:** Z₃ flip-graph statistics for ⟨3,3,3⟩

Dear Dr Perminov,

Thank you for releasing your flip-graph framework. For 3×3 we have a mod-3 census of the flip-graph basins of 318 known schemes under support caps (all floors ≥ 139 except one basin), and we would like to compare it with your Z₃ runs. Have you recorded, for ⟨3,3,3;23⟩ over Z₃, the number of distinct schemes visited and the lowest support reached? If not, we can run your code ourselves; a pointer to the right configuration would save us time.

With best regards,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

## E7 — M. J. H. Heule (optional)

**To:** his CMU address  
**Subject:** Hard, small SAT instances from 3×3 matrix multiplication over F₃

Dear Professor Heule,

We have a family of small open SAT instances: symmetric rank-22 decompositions of ⟨3,3,3⟩ over F₃ (Z₃-cyclic families and mirror classes of about 30k variables, which time out after 30 minutes, and ten irreducible-symmetry instances that CaDiCaL does not decide in 4 hours on a desktop). Rank 22 over F₃ is open, so each instance is a genuine question. Would they be suitable for the SAT Competition benchmark track, or for your matrix-multiplication benchmark collection? We can supply CNFs, generators and the solved controls.

With best regards,
[Your name]
[Affiliation, or "independent researcher"]
[Link to the public archive]

---

