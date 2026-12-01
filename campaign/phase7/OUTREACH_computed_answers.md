# Outreach questions: what public data already answers (23 October 2026)
<!-- phase7-2026-10-23 -->

| question | asked | status | consequence |
|---|---|---|---|
| Q1 Smirnov | explicit border-rank-20 ε-algorithm; small error rank at ε = 2⁻ᵏ? | **Answered from public data.** The algorithm is in Benson & Ballard's fast-matmul (verified exact as a border decomposition). Its error tensor has full flattening rank at every tested ε; no rank-22 by absorbing ≤ 6 products (RESULT_phase7 §4). | no email needed for this; new question E2 (sparsity) |
| Q2a Kauers | Z₃ runs for 3×3; rank-22 states ever seen? | Not in the papers: Kauers–Moosbauer 2023 and HKS work over F₂ and report no rank 22; Tomar settles F₂. Z₃ collections, if any, are unpublished. | E3 (short) |
| Q2b Kauers | flip-component structure of HKS mod 2 | **Published**: Kauers–Moosbauer 2023 census of the F₂ flip graph (584 components, 64,061 vertices). | cite; no question |
| Q2c Kauers / Heule | are Lane A and class D known? | **Answered over F₂**: both reduce mod 2 to Smirnov's F₂ class, the unique class of support floor 139 in 333x23. As integer/F₃ classes they are not in HKS (phase 6). | E3 asks only about integer data |
| Q2d Kauers | 1,920 non-decomposition files in 333x23 | **Published** by Tomar (a single-factor correction for each). | cite; no question |
| new | duplicate in the HKS data | **Computed**: two exact duplicate pairs (RESULT_phase7 §3). | mention in E3 |
| Q3 Heule | benchmark home for open instances | Public process: SAT Competition benchmark calls accept submissions without prior contact. | optional E7 |
| Q4 Tomar | cost of an F₃ decision; do the capacity tables generalise? | **Partly answered** from his published counts (COST_MODEL_F3_addendum.md); his programs are public (Zenodo 10.5281/zenodo.23236154, Apache-2.0). Whether F₃ capacities prune comparably is unknown to anyone until F₃ tables exist. | optional E4 |
| Q5 Perminov | Z₃ component statistics for 3×3 | Not published; his framework is open source (supports Z₃), so the statistic can be computed by running it (HPC). | optional E6 |
| new | who found the 138? | Not answerable from public sources (RESULT_phase7 §6). | E1 (needed) |
| new | did Smirnov's search ever reach support < 139? | Not in his paper as far as the abstract and secondary sources show (paper is closed access). | E2 |
| new | F₃ port of Wang's matrix module | Code public (MIT); the matrix instance is F₂-specific. | optional E5 |

Emails for what remains: `OUTREACH_emails.md`. The phase-5 `OUTREACH_note.md` is kept as a historical record.
