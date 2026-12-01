# RESULT — Phase 7 (23 October 2026): answers computed from public data; citation and novelty audit
<!-- phase7-2026-10-23 -->

The outreach note of phase 5 listed questions for other researchers. Before sending anything we checked which of them the
authors' own publications, code and data already answer. Most could be answered, fully or in part, from public sources
(§2–§5, §7); the remainder are drafted as emails in `OUTREACH_emails.md`. The same pass audited every citation in the archive
(`CITATION_AUDIT.md`, bibliography `REFERENCES.md`) and placed each of our results against the closest prior work (`NOVELTY_AUDIT.md`).
Code: `phase7/code/`; outputs: `phase7/results/*.json`; logs: `phase7/logs/`.

## 1. Inputs (all public)
- Kauers' ⟨3,3,3;23⟩ collection, `333x23.tgz` (SHA-256 `bfe79080…ca1923`, the file Tomar's paper relies on): 64,159 files; 62,230 canonical `.exp` files and 9 named schemes are exact rank-23 decompositions over F₂ (62,239 in total, the count Tomar reports); 1,920 files are not decompositions — each becomes a decomposition when one factor of one product is changed, and Tomar lists those single-factor corrections; we did not use them.
- Benson & Ballard, *fast-matmul* (BSD-2-Clause, commit `132358be`): Smirnov's border-rank-20 algorithm `smirnov333-20-182-approx`, Smirnov's 139, five rank-23 schemes by G. Ballard (`grey333-23-*`). Copied unmodified to `phase7/external/fast-matmul/` with the licence.
- The 17,376 HKS schemes (phase 5 copy), Tomar's published counts (arXiv 2610.11823 Tables 1, 3, §8.4), Zenodo and GitHub metadata.

## 2. The F₂ support floor of every published F₂ decomposition
For an F₂ decomposition D let m(D) be the minimum support over its orbit under GL₃(F₂)³ ⋊ S₃ (|GL₃(F₂)|³ = 4,741,632; support is invariant under the six tensor symmetries, so the S₃ factor is free). We computed m(D) exactly for all 62,239 decompositions with a lookup table popprod[M, A, B] = nnz(A·M·B) over all 512 matrices M and all A, B (`f2_tables.py`, rebuilt and checked byte-identical), using the action U ↦ A U B, V ↦ B⁻¹ V C, W ↦ A⁻ᵀ W C⁻ᵀ; ≈0.09 s per scheme, 1.7 CPU-h on six processes (`f2_minsup3.py`). Recorded minima were re-derived by applying the recorded group element (21/21 spot checks pass).

**Result.** min m(D) = **139**, attained by exactly **1** canonical file (`canonic/20x2+49x+4y6+8y4+11y3+2z30+z29/01b5c275.exp`) and by `smirnov.txt` — Smirnov's F₂ class. **No decomposition in the collection has m(D) ≤ 138.** Lowest values: 139: 1, 140: 2, 141: 6, 142: 10, 143: 22, 144: 53; median 160, maximum 183. Named schemes: smirnov 139, heule4 140, heule6 140, heule3 144, moon 152, laderman 153, heule2 155, heule1 158, courtois 162.

Our four pairwise inequivalent integer support-139 classes (phase 6) all reduce mod 2 into that single F₂ class (648 minimum-support representatives compared as product sets):

| scheme | integer support | m(scheme mod 2) | in Smirnov's F₂ class |
|---|---|---|---|
| `smirnov.txt` | 139 | 139 | yes |
| `laneA_139.txt` | 139 | 139 | yes |
| `new139b_eq_HKS_i41w163c235e.txt` | 139 | 139 | yes |
| `new139_classD_flip_of_hks_10a4b4dj4n.txt` | 139 | 139 | yes |

**Proposition 7.1.** Let S be a rank-23 decomposition of ⟨3,3,3⟩ with coefficients in Z₍₂₎ (rationals with odd denominators; e.g. any integer scheme). (a) S mod 2 is a rank-23 decomposition over F₂ (a vanishing product would give rank ≤ 22 over F₂, contradicting Tomar). (b) supp(S) ≥ supp(S mod 2) ≥ m(S mod 2). (c) Hence if supp(S) ≤ 138, then S mod 2 lies outside the orbits of all 62,239 decompositions in Kauers' collection; and if supp(S) = 139 and S mod 2 lies in one of those orbits, it is Smirnov's F₂ class.

*Reading.* A support-≤ 138 scheme over Z₍₂₎ — in particular any ±1 or integer scheme — would have to reduce to a **new F₂ class**, outside every flip-graph component published so far. The 138 escapes because it is not 2-integral (coefficients ±1/8 … ±4, −8), consistent with the phase-4 2-adic analysis. The two phase-6 classes not found in HKS (Lane A, class D) are new as integer/F₃ classes but are sign lifts of Smirnov's F₂ class. (Script `f2_floor_analysis.py`, output `f2_floor_summary.json`.)

## 3. Two duplicate pairs in the HKS collection
A mod-2 orbit hash under index permutations × tensor symmetries (1,296 maps) groups the 17,376 HKS schemes into 17,372 classes; every collision group was then tested exactly over Z allowing signed permutations and product re-scalings. Exactly 2 pairs are the same scheme: `8a4b3dj4m3n/i91w197c347f-000` = `8a4b3dj4m3n/i91w197c347f-001` (already up to index permutation — a duplicate inside the generated set); `classic/smirnov` = `11a3b3d2j4n/i41w163c367g-000` (only with sign changes — the generated file is Smirnov's scheme, listed next to the classic copy). The other 3 mod-2 coincidences (`i44w165c235e-000`/`i44w165c28aj-000`, `smirnov`/`i41w163c235e-000`, `i41w163c235e-000`/`i41w163c367g-000`) are different schemes over Z. Classes: 17,375 up to index permutation and tensor symmetry (the phase-5 count), 17,374 if sign changes are also allowed (`hks_duplicates.py`, `hks_dup_summary.json`, `hks_dup_permonly.json`).

## 4. Smirnov's border-rank-20 algorithm: no short route to rank 22
The phase-5 question for Smirnov — *does the error tensor of his ε-algorithm have small exact rank at ε a power of 2?* — needs only the algorithm, which is public in Benson & Ballard's *fast-matmul* repository (the source Solomonik & Bläser, arXiv 2610.26563, use for it). We verified it exactly over Laurent polynomials: the 20 products sum to T + Σ_k ε^k E_k with no negative powers, error orders [1, 2, 3, 4, 5, 6, 7, 8, 10], coefficients |E_k| ≤ 2. At any ε ≠ 0, T = Σ_(r∉J) P_r(ε) + R_J(ε) with R_J = Σ_(r∈J) P_r(ε) − E(ε), so rank T ≤ 20 − |J| + rank R_J; rank 22 by this route needs rank R_J ≤ 2 + |J|. Flattening ranks mod p = 1,000,003 are lower bounds on rank over Q (ε = 2⁻ᵏ is a unit mod p).

| ε | j = 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 2^-1 | 9 (1) | 9 (20) | 9 (190) | 9 (1,140) | 9 (4,845) | 9 (15,504) | 9 (38,760) |
| 2^-2 | 9 (1) | 9 (20) | 9 (190) | 9 (1,140) | 9 (4,845) | 9 (15,504) | 9 (38,760) |
| 2^-3 | 9 (1) | 9 (20) | 9 (190) | 9 (1,140) | 9 (4,845) | 9 (15,504) | 9 (38,760) |
| 2^-8 | 9 (1) | 9 (20) | 9 (190) | 9 (1,140) | 9 (4,845) | 9 (15,504) | 9 (38,760) |

Entries: smallest maximum flattening rank of R_J over all subsets J of size j = |J| (number of subsets in parentheses). For |J| ≤ 3 the same holds for every ε = 2⁻ᵏ, k = 1…24; the error tensor alone has maximum flattening rank 9 at 10,006 of the 10,006 values ε ∈ F_10007^×. **Result:** no residual reaches flattening rank ≤ 2 + |J| (minimum 9); the error is "full": with rank R_J ≥ 9 the route gives at best 29 − |J| products, i.e. ≥ 26 for |J| ≤ 3 and ≥ 23 for |J| ≤ 6 — never 22. For |J| ≥ 7 the flattening test is vacuous (2 + |J| ≥ 9), so that range is not decided here. (`smirnov_eps_test.py`, `smirnov_eps_summary.json`.)

## 5. The fast-matmul rank-23 schemes
| scheme | support | m(mod 2) | in Smirnov's F₂ class |
|---|---|---|---|
| `grey333-23-142` | 142 | 142 | no |
| `grey333-23-143` | 143 | 143 | no |
| `grey333-23-144` | 144 | 140 | no |
| `grey333-23-152` | 152 | 149 | no |
| `grey333-23-221` | 221 | 156 | no |
| `smirnov333-23-139` | 139 | 139 | yes |

All exact over Z with coefficients in {−1, 0, 1} (re-indexed copies in `external/fast-matmul/converted_hill27/`). `eliminated/grey333-23-125` is a common-subexpression form of `grey333-23-152`, not a support-125 scheme.

## 6. Provenance of the 138 (unresolved)
Searched without result: web and arXiv searches for the scheme and for "C. Sharma et al."; the Sedoglavic catalogue (⟨3×3×3:23⟩ page lists Laderman and Karunaratne–Idamekorala only); the HKS and Kauers collections (the 138 is not 2-integral, so it cannot appear in an F₂ collection); fast-matmul; Perminov's repository; and the public issue tracker of the OPENMATH-2026 campaign that hosts the hill slot (github.com/grandchallenge/MATHSOLVE, 9 H6 issues read, "Sharma" 0 hits): its contest candidate as of 1 Oct 2026 is Laderman's decomposition, baseline support 153. Those issues contain instructions addressed to automated workers; they were read as data only. Status unchanged: the 138 must not be submitted as our work until its origin is known (email E1).

## 7. The F₃ cost model, recomputed from Tomar's own numbers
See `COST_MODEL_F3_addendum.md`. Summary: Tomar's compiled checks take 1–2 ms per search node, 0.004–0.03 ms per enumeration node and ≈0.02 ms per leaf; his search has 3,397,379,082 nodes and the three largest quoted enumerations 764,898,757,698 nodes, i.e. ≈2,874–9,342 CPU-h of compiled checking against 478,000 vCPU-h of total Lean machine time. Rescaling our phase-5 model B from the compiled-check base lowers its optimistic projection from ~10⁹ to ~10^7.4 CPU-h — still far beyond a desktop, within reach only of a large allocation, and only if F₃ capacity tables prune as well as F₂ ones, which nobody has computed. The concrete first step is to port the (F₂-only) matrix module of Wang's MIT-licensed framework to F₃.

## 8. What remains for people
Provenance of the 138 (hill maintainer); whether Smirnov ever saw support < 139; whether Kauers holds F₂ classes outside 333x23 or Z₃/integer collections; expert views on the F₃ transfer (Tomar, Wang); Z₃ statistics (Perminov); a benchmark home for our open instances (Heule). Drafts: `OUTREACH_emails.md`; question-by-question status: `OUTREACH_computed_answers.md`.
