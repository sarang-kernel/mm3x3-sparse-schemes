# Cross-field clues for the 3×3 problem — what transfers, what cannot, and one new experiment

> **Citation erratum (23 Oct 2026, phase 7).** The border-rank obstruction of §1 is standard: Bini et al. 1979; de Silva & Lim 2008; Landsberg 2012; W-state: Dür, Vidal & Cirac 2000; border rank of ⟨3,3,3⟩ ≥ 17: Conner, Harper & Landsberg (arXiv 1911.07981); similar numerics: Andreini et al. (arXiv 2602.21797). Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Prompted by: "solving shortest vector via SDP — could a reformulation from physics, quantum physics, biology or chemistry give us the clue?"  Written 20 Oct 2026.

## 1. The SDP analogy, taken seriously — and why it hits a wall here
Shortest-vector and MaxCut-type problems relax to SDPs because the objective is quadratic and the integrality constraint x_i² = 1 lifts to a PSD matrix X = xxᵀ with X_ii = 1; the relaxation is tight up to a bounded factor and a rounding step recovers a good integer point.  The same move for tensor rank — lift the bilinear Brent system to moment matrices (Shor/Lasserre), or replace rank by a convex surrogate (nuclear norm) — has a structural obstruction that no amount of hierarchy depth removes:

**Any relaxation that is continuous in the tensor sees the border rank, not the rank.**  The convex/continuous closure of "rank ≤ r" is "border rank ≤ r" (the Zariski/Euclidean closure of the set of rank-≤r tensors).  For ⟨3,3,3⟩ the border rank is ≤ 20 (Smirnov 2013) while the rank is 23 (Tomar 2026 over F₂/Z; ≤ 23 over Q).  So every SDP, every Lasserre level, every nuclear-norm or ALS or gradient method answers a question about rank ≤ 20-type objects and *cannot distinguish rank 22 from rank 23* — the gap lives entirely in the non-closed part.  The quantum-information mirror of this is the W-state: rank 3, border rank 2 — the textbook example of the rank/border-rank discontinuity.

Measured here (ALS, 1,500 sweeps, best of 3 random starts): at rank 22 the residual keeps falling (0.210 → 0.107) while the largest coefficient keeps growing (25 → 53) — the degeneration signature; at rank 23 the residual falls (1.000 → 0.029) with bounded coefficients (9 → 11) — a genuine solution.  Phase-5 slice S3 showed the complementary fact: every exact real rank-23 solution found numerically lies on a 30–48-dimensional family and is dense (support 579–621), so even where continuous methods converge they never land on sparse rational points.

**The clue the analogy yields is negative but sharp:** the question is invisible to the relaxation toolbox; only methods that are discontinuous in the data — exact finite-field search, the substitution method (Bläser, Wang, Rudich–Rousseau, Tomar), flattening/rigidity certificates — have ever decided a case, and that is where any further effort belongs.

## 2. Physics
- *Statistical mechanics / percolation:* the flip graph is a landscape; phase 5 measured it exactly mod 3 — Smirnov's basin is closed with 26,244 states and a single 139; the 138's basin has 972 states.  The open physics question is the **barrier height** between the two basins: the minimum over paths of the maximum support, allowing rank-24 excursions (transition states).  That is the experiment run below (plus-augmented BFS).
- *Spin glasses / annealing / replica exchange:* tried (phases 1, 5, parallel lanes); they explore a closed basin faster but cannot leave it.
- *Phase transitions in SAT:* track G calibrated the global support-bounded instance — infeasible already at B = 80.

## 3. Quantum physics
- Tensor rank = minimal number of product states; entanglement monotones and Schmidt/flattening ranks give lower bounds (used: track R, Koszul-type bounds in the literature) but stop at border-rank-type numbers (≥ 17).
- Tensor networks (MPS/PEPS bond dimension) relax rank in the same continuous way as §1; stabilizer/magic-state rank is an F₂ symmetric-rank notion and the F₂ case is closed.  Nothing transfers beyond the W-state intuition.

## 4. Biology
- *Neutral networks / directed evolution:* drift along equal-fitness states until a rare exit appears.  The exact BFS shows the mod-3 neutral networks of Smirnov's 139 are finite and closed under flips; exits need rank-24 excursions — again the experiment below.
- *Evolutionary and immune algorithms:* run by the parallel lanes (GA, population annealing) and phase 5 (EDA, path relinking); pseudo-solutions or 139.
- *Phylogenetics:* the component census is the analogue; it found Laderman isolated and the three 139s likely one scheme up to basis change.

## 5. Chemistry
- *Crystallography:* space groups ↔ symmetry ansätze (phases 1–5: cyclic, mirror, S3, A4, transvections, extension fields — many exact exclusions, no scheme); Wyckoff positions ↔ orbit types (S4).
- *Retrosynthesis:* backward search from the target = the exact rebuild certificates (phases 1–2, track R).
- *Reaction-path / transition-state search (nudged elastic band):* the lowest-barrier path between two minima — exactly the Smirnov ↔ 138 barrier question.  This is the one chemistry concept that becomes a new, decidable computation here.

## 6. The experiment: barrier height between Smirnov's basin and the 138's (plus-augmented BFS, mod 3)
States: valid rank-23 schemes (home) and rank-24 schemes (excursions); moves: all flips + reductions, and from home states all plus transitions (ordered pairs × 6 role assignments × scalars); caps on support at rank 23 and at rank 24.  Gate: from the 138's one-flip 139 with caps 139/141 the search reaches the 138 (23/23 products matched) in 191 s.  Results from Smirnov are appended below as the cap ladder completes.

### Results from Smirnov's 139 (mod 3)
| cap (rank 23) | cap (rank 24) | excursion depth | home set | states | edges | excursions tested | returned to rank 23 | states ≤138 | max products shared with the 138 | time (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 142 | 140 | 1 | CLOSED | 39 | 368 | 252 | 0 | 0 | 0 | 1 |
| 143 | 141 | 1 | CLOSED | 81 | 984 | 1902 | 16 | 0 | 0 | 1 |
| 143 | 142 | 2 | CLOSED | 81 | 3336 | 287918 | 2368 | 0 | 0 | 5 |
| 145 | 143 | 1 | CLOSED | 282 | 5768 | 34108 | 1544 | 0 | 0 | 3 |
| 147 | 145 | 1 | CLOSED | 769 | 38044 | 292488 | 24156 | 0 | 0 | 13 |
| 150 | 148 | 1 | CLOSED | 2563 | 444740 | 3670358 | 387340 | 0 | 0 | 88 |
| 153 | 151 | 1 | CLOSED | 6231 | 3093172 | 26565112 | 2928460 | 0 | 0 | 381 |

Reading: at every cap up to 153 the home set reached with rank-24 excursions is **closed and has exactly the size of the pure-flip component at that cap** (2,563 at cap 150, as in the phase-5 BFS), i.e. millions of excursions were tested and every one that returned to rank 23 landed back inside Smirnov's own basin; no reached state shares even one product with the 138.  So the **barrier between Smirnov's basin and the 138's, for single-flip excursions through rank 24, is above support 153** (depth-2 excursions are exhaustive to cap 143 and open at cap 150).  In the chemistry picture: the transition state, if one exists, lies more than 14 support units above the two minima — far above anything an annealer at useful temperature will cross, which is why every walker in phases 1–5 stayed at 139.  Caps 155 and 158 were still running when this note was written (results in `runs/`).

### What this means for the "clue" question
Three independent facts now point the same way: (i) continuous relaxations are blind to the rank-22/23 gap (border rank ≤ 20); (ii) the discrete landscape mod 3 consists of closed basins with high barriers; (iii) the only route that produced the 138 was a large multi-seed campaign that happened to start in its basin.  The actionable clue is therefore not a new relaxation but a **basin census**: enumerate the closed mod-3 basins of all 17,375 HKS classes and the BILR schemes (each BFS is seconds to minutes at cap ≤ 150), record each basin's minimum support, and look for basins other than the 138's whose minimum falls below 139 — a complete, cheap, and so far unperformed survey of where low support can live at all.
