# Citation audit (23 October 2026)
<!-- phase7-2026-10-23 -->

Scope: every Markdown document in the archive outside the copied run folders (114 files), plus the HPC package docs. Every
arXiv identifier was resolved through the arXiv API and its title and authors compared with our text; Zenodo records and
repositories were resolved through their APIs; journal data not re-fetched are marked **S** in `REFERENCES.md`.

## Errors and omissions found, and what was done
| where | what we wrote | correct statement | action |
|---|---|---|---|
| REPORT §1.2 | "Rank ≥ 22 was proven for schemes with integer coefficients in October 2026 (Rudich et al., arXiv 2610.01639); over F_2 the bound is 20. Rank 22 is open." | Wrong even at the campaign start: ≥ 21 over F₂ was published in September (Wang 2609.06725; Yang et al. 2609.18722), ≥ 22 by Rudich & Rousseau (2610.01639, 1 Oct); during the campaign Tomar proved R_F₂ = R_Z = 23 (2610.11823, 8 Oct). Rank 22 is open over F₃, Q, C only. | corrected in place (living document) |
| REPORT §1.2, §9; PROGRESS_REPORT row 16 | "Rudich et al." | I. Rudich and L.-M. Rousseau (two authors). | corrected in REPORT; erratum header in PROGRESS_REPORT |
| REPORT §9 | "H. M. Nielsen, arXiv 2609.06588" | arXiv lists the author as Hugo Nielsen. | corrected |
| REPORT §9 | "M. Kauers, J. Moosbauer, Flip graphs for matrix multiplication (2022)" | ISSAC 2023, 381–388; arXiv 2212.01175 (posted Dec 2022). | corrected |
| REPORT §9 | eight references for a report that relies on ≈60 works | Replaced by the full bibliography (REFERENCES.md); Tomar, Wang ×2, Yang et al., Bläser, Burichenko, Jason Yang, Moosbauer–Poole, Arai et al., Perminov, de Silva–Lim, Landsberg, Dür–Vidal–Cirac, Bini et al., Cohn–Umans, AlphaTensor, AlphaEvolve, Karstadt–Schwartz, Conner–Harper–Landsberg, Andreini et al., the software and the analogies were cited in text but missing from the list, or not cited at all. | replaced |
| RESULT_phase4_trackD §1; PREREG_phase4 state of knowledge | "Yang (≥ 21)" | ≥ 21 over F₂ is due to C. Wang (arXiv 2609.06725) and, independently, Yang et al. (arXiv 2609.18722). | erratum header (historical records not rewritten) |
| REPORT §13.1 and elsewhere | "Lean-verified, ≈478,000 vCPU-h" read as the cost of the search | 478,000 vCPU-h is Lean machine time for the proof with compiled checks (530,000 vCPU-h for the kernel-only build); the compiled checks themselves are ≈10³–10⁴ CPU-h (§7 of RESULT_phase7). | clarified; COST_MODEL addendum |
| REPORT §15.4, ledger S48; RESULT_phase6; ALL_EFFORTS S48; IMAGINATION_catalogue; blog 12 | "the move set is provably incomplete" | True only for the moves we ran (rank-23 flips + reductions + bounded plus excursions under support caps). Kauers & Moosbauer (ISSAC 2023, Thm 9) prove the full flip graph, where rank may rise, is weakly connected. | qualified in REPORT; erratum headers elsewhere |
| REPORT §15.3; RESULT_phase6 §4 | mod-3 basin census presented without precedent | Kauers & Moosbauer (ISSAC 2023) censused the F₂ flip graph at rank ≤ 23 (584 components, 64,061 vertices, largest 6,630, 40 isolated); ours is its F₃, support-capped analogue. | credited |
| REPORT §15.1; CLUES §1; RESULT_phase6; blog 12 | border-rank obstruction stated without sources | Standard: Bini et al. 1979; de Silva & Lim 2008; Landsberg 2012; W-state: Dür, Vidal & Cirac 2000; border rank of ⟨3,3,3⟩ ≥ 17: Conner, Harper & Landsberg; similar numerics: Andreini et al. 2026. Our contribution is the measurement only. | credited |
| symmetric-exclusion sections (REPORT §13.2, §15.5; RESULT_phase4_trackA; RESULT_phase6 §5e) | prior symmetric-exclusion work not cited | Jason Yang (ISSAC 2024, F₂, rank ≤ 21), Burichenko (no ≤ 23 algorithm with group S₄×S₃; Aut of a ≤ 22 algorithm embeds in S_l × S₃), Ballard et al. 2019, Grochow–Moore, Moosbauer–Poole 2025. Burichenko's embedding does not imply our Z₁₃ theorem (a 13-cycle embeds in S_l for l ≥ 13). | credited |
| 100_WAYS #56 | "Chiantini–Hauenstein–Ikenmeyer–Landsberg–Ottaviani" without reference | Polynomials and the exponent of matrix multiplication, arXiv 1706.05074 (not arXiv 1610.08364, which is the 2×2 geometry paper of Chiantini–Ikenmeyer–Landsberg–Ottaviani). | reference added |
| COST_MODEL_F3_enumeration | "only its authors can estimate it properly"; projection based on 478,000 vCPU-h | Tomar's published node counts and per-node times allow a recomputation; the base for scaling is the compiled-check time, not the Lean total. | addendum |
| OUTREACH_note questions 1, 2 (part), 4 (part) | addressed to authors | Answered from public data in phase 7 (OUTREACH_computed_answers.md). | superseded note |
| REPORT §1.2 | "17,376 pairwise inequivalent rank-23 schemes" (HKS collection) | Two pairs coincide: i91w197c347f-000 = -001 up to index permutation, and i41w163c367g-000 = classic/smirnov up to signed permutation (17,375 classes up to permutation, 17,374 up to signed permutation). | corrected; RESULT_phase7 §3 |
| REPORT §15.5 heading; ALL_EFFORTS S47; OUTREACH_note addendum | "two of them new" (Lane A, class D) | New as integer / F₃ classes only; mod 2 all four support-139 classes are Smirnov's F₂ class (RESULT_phase7 §2). | qualified |
| working notes of this session (not in the archive) | Zenodo 10.5281/zenodo.20752782 taken for Wang's code | It is S. Beuchert's independent verification of Wang's certificate; Wang's code is github.com/wcgbg/tensor-rank-lower-bound. | caught before entering the archive |

Historical records (pre-registrations, phase reports written at the time) carry a dated erratum block at the top and are otherwise unchanged; the living documents (REPORT, README, blog index, ALL_EFFORTS_SUMMARY ledger) are corrected in place and this table is their change log.

## Every reference, with verification status and where it is used
| key | status | used in | note |
|---|---|---|---|
| Strassen1969 | S | REPORT §1 (context) |  |
| HopcroftKerr1971 | S | 100_WAYS #82 |  |
| Winograd1971 | S | 100_WAYS #54 |  |
| Brent1970 | S | Brent equations (throughout) |  |
| Laderman1976 | S | REPORT §1, §9 |  |
| Kruskal1977 | S | REPORT §9, Kruskal pre-filter |  |
| Bini1979 | S | 100_WAYS #43, CLUES §1 |  |
| Schoenhage1981 | S | RESULT_phase7 (Schönhage ⟨3,3,3;21⟩ approximate algorithm file) |  |
| Blaeser2003 | S | REPORT §15.5 Z13 theorem, RESULT_phase6 §5e |  |
| Smirnov2013 | W | REPORT §1, §9, CLUES, RESULT_phase6 |  |
| CourtoisBardHulme2011 | A | HKS census, schemes inventory |  |
| deSilvaLim2008 | A | CLUES §1, REPORT §15.1 (was uncited) |  |
| DurVidalCirac2000 | A | CLUES §1, REPORT §15.1 (was uncited) |  |
| Landsberg2012 | S | CLUES §1 (was uncited) |  |
| CohnUmans2003 | A | RESULT_phase5_S4 #97 (was uncited) |  |
| Wang2026a | A | PREREG_phase4, CLUES, COST_MODEL |  |
| Wang2026b | A | RESULT_phase4_trackD, PREREG_phase4 (cited there only as "Yang (≥ 21)") |  |
| Yang2026 | A | RESULT_phase4_trackD, PREREG_phase4 ("Yang (≥ 21)") |  |
| RudichRousseau2026 | A | REPORT §1.2, §9 (cited as "Rudich et al.") |  |
| Tomar2026 | A | REPORT §13.1 and throughout (missing from §9) |  |
| Beuchert2026 | Z | RESULT_phase7 (context) |  |
| DAmbrosio2026 | Z | context |  |
| Burichenko2014 | A | 100_WAYS #51 (author cited without reference) |  |
| Burichenko2015 | A | symmetric sections |  |
| Burichenko2016 | A | GL3(F3)^3 ⋊ S3 action |  |
| Burichenko2022a | A | symmetric exclusions (Track A, phase 6) |  |
| Burichenko2022b | A | symmetric exclusions |  |
| Burichenko2022c | A | Z13 theorem context, 100_WAYS #51 |  |
| BallardEtAl2019 | A | REPORT §9, RESULT_cyclic |  |
| ChiantiniEtAl2019 | A | context |  |
| ChiantiniHauensteinEtAl2018 | A | 100_WAYS #56, #61 |  |
| GrochowMoore2016 | A | symmetric sections (was uncited) |  |
| ConnerHarperLandsberg2019 | A | 100_WAYS #57 ("border rank ≥ 17", was uncited) |  |
| JasonYang2024 | A | symmetric rank-22 exclusions (was uncited) |  |
| MoosbauerPoole2025 | A | RESULT_phase4_trackB |  |
| HKS2019 | A | context |  |
| HKS2021 | A | REPORT §6.12, §9 |  |
| KauersMoosbauer2023 | A | REPORT §9 (listed as 2022, no venue), RESULT_phase4_trackB; precedent for our mod-3 census (was not credited) |  |
| KauersMoosbauer2022 | S | RESULT_phase7 (Kauers collection) |  |
| Kauers333x23 | W | RESULT_phase7 |  |
| AraiEtAl2024 | S | RESULT_phase4_trackB, PREREG_phase4 |  |
| KauersWood2025a | A | context |  |
| KauersWood2025b | A | context |  |
| Perminov2026a | A | RESULT_phase4_trackB, 100_WAYS #111 |  |
| Perminov2026b | A | RESULT_phase4_trackB |  |
| Perminov2025b | A | context |  |
| Fawzi2022 | W | 100_WAYS #86 (was uncited) |  |
| Novikov2025 | A | 100_WAYS #87, S5 #112 (was uncited) |  |
| Andreini2026 | A | CLUES §1 (similar numerics, was uncited) |  |
| BensonBallard2015 | A | RESULT_phase7 (new) |  |
| SolomonikBlaeser2026 | A | RESULT_phase7 (new) |  |
| MoranSchwartzYuan2026 | A | related to the 138 / 2-adic discussion (new) |  |
| Stapleton2025 | A | REPORT §6.13, §9 |  |
| Martensson2025 | A | RESULT_addition_papers (cited by ID only) |  |
| Perminov2025a | A | REPORT §6.13, §9 |  |
| Sun2026 | A | REPORT §6.13, §9 |  |
| Karunaratne2026 | A | REPORT §6.13, §9 |  |
| Nielsen2026 | A | REPORT §6.13, §9 (author given as "H. M. Nielsen"; arXiv lists Hugo Nielsen) |  |
| KarstadtSchwartz2020 | S | REPORT §6.13 (was uncited) |  |
| Sedoglavic | W | RESULT_phase5_S5 #49, this phase |  |
| WangCode | G | COST_MODEL addendum (new) |  |
| PySAT | S | code/, phase4–6, hpc/ |  |
| CaDiCaL | S | code/, hpc/ |  |
| Glucose | S | code/, hpc/ |  |
| DRATtrim | S | phase3 track P, hpc/ |  |
| CubeConquer | S | phase3 track P, hpc/J7 |  |
| ORTools | S | phase5 M1, inherited assemble.py |  |
| SCIP | S | phase5 m59 |  |
| Z3 | S | phase5 m01 |  |
| clingo | S | phase5 m58 |  |
| NumPy | S | throughout |  |
| SciPy | S | inherited code, phase 2–6 |  |
| SymPy | S | inherited crosscheck, phase5 m66 |  |
| Matplotlib | S | figures |  |
| AppelHaken1977 | S | IMAGINATION_catalogue |  |
| Gonthier2008 | S | IMAGINATION_catalogue |  |
| BayerDiaconis1992 | S | IMAGINATION_catalogue |  |
| Reidemeister1927 | S | IMAGINATION_catalogue, REPORT §15.4 |  |

Full entries: `REFERENCES.md`.
