# Novelty audit (23 October 2026)
<!-- phase7-2026-10-23 -->

For each result of the campaign: the closest prior work we found, and what may be claimed. "Not found" means not found in
the sources searched (arXiv API and full texts of the cited papers, web search, the Sedoglavic catalogue, the HKS and Kauers
collections, the Perminov, Wang, Jason Yang and fast-matmul repositories, the hill's campaign tracker); it is not a proof of
novelty.

| result | closest prior work | status | what to claim |
|---|---|---|---|
| Support-138 rank-23 scheme (±2^k) | none found (§6 of RESULT_phase7: catalogue, collections, repositories, campaign tracker, web) | inherited; origin unresolved; not ours to claim | report as "in hand, provenance unresolved" |
| F₂ support floor: every one of the 62,239 published F₂ decompositions has orbit-minimum support ≥ 139, uniquely attained by Smirnov's class; Proposition 7.1 | Kauers–Moosbauer 2023 (components, not support); Tomar 2026 (uses the collection for upper bounds on R(S)) | not found in the literature searched | new, conditional on the collection; publishable as a short note |
| Four inequivalent integer support-139 classes over F₃ (two not in HKS) | Smirnov 2013 (one class); HKS 2021 (c235e) | two classes new as integer/F₃ classes; all four are sign lifts of Smirnov's F₂ class | claim "new integer classes", not "new schemes over F₂" |
| No decomposition of rank < 26 over F₃ has a symmetry of order 13 | Burichenko 2022 (Aut embedding; S₄×S₃), Jason Yang 2024 (F₂, ≤ 21), Ballard et al. 2019, Moosbauer–Poole 2025 | not found | new (elementary orbit-equation argument + Bläser 19) |
| Symmetric rank-22 exclusions over F₃ (Z₃-cyclic families, mirror, A₄, transvections, S₃) | Jason Yang 2024 (same idea over F₂ for rank ≤ 21); Burichenko (S₄×S₃) | F₃ versions not found | new as F₃ instances; method is Jason Yang's |
| Rigidity certificates (4/5-product rebuilds mod 3, 5; track R m=5) | HKS / Kauers–Moosbauer local search (heuristic, not certificates) | not found | new certificates; standard SAT method |
| Support ≥ 87 for every rank-23 scheme over any field | no minimum-support study found | not found | new, elementary; state as such |
| Mod-3 support-capped basin census of 318 schemes; barrier ladder; exact Z[1/2] closure at cap 144 | Kauers–Moosbauer 2023 F₂ census (precedent); Perminov 2026 (Z₃ framework) | analogue of a published method | new numbers, credited method |
| "Move set incomplete" | Kauers–Moosbauer 2023 Thm 9 (full flip graph weakly connected) | true only for capped rank-23 moves | qualified |
| Border-rank obstruction to continuous relaxations | Bini 1979; de Silva–Lim 2008; Landsberg 2012; Andreini et al. 2026 (similar numerics) | known | our measurement only |
| Smirnov ε-algorithm error tensor has full flattening rank; no rank-22 by absorbing ≤ 6 products | Bini et al. (de-degeneration theory); Solomonik–Bläser 2026 (uses the algorithm for counts) | not found | new small negative result |
| HKS duplicates (i91w197c347f-000 = -001; c367g-000 = classic/smirnov up to signs) | — | not reported that we found | data note for the maintainers |
| Cohn–Umans route cannot give rank ≤ 23 for ⟨3,3,3⟩ | Cohn–Umans 2003 framework | elementary consequence | do not claim as new |
| Kruskal pre-filter and span restriction for rebuild SAT (36× speed-up) | Kruskal 1977; HKS SAT encodings | engineering contribution | methods-paper material |
| 2-adic reduction lemma (a rational rank-22 must have even denominators) | immediate from Tomar 2026; Moran–Schwartz–Yuan 2026 on rational forms | corollary of published work | state as corollary |
