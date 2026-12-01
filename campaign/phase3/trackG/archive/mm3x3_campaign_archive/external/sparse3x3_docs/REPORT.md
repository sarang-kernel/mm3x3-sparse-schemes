# Sparse 3×3 Matrix Multiplication: Full Project Chronicle (Oct 2–4, 2026)

As of Oct 4, 2026 (end of day) · Lane B record, written for the project owners. **Part II (at the end) covers the second half of Oct 4 and supersedes the summary, evidence map and next steps of Part I where they differ.** The paper-style write-up is `paper/main.pdf`. A live, commentable copy exists as an online document. The run-by-run ledger with exact commands is `experiments/EXPERIMENTS.md`.

## Executive summary

No scheme with support 137 was found. The best known 3×3 matrix-multiplication scheme with 23 products still has support 138 (coefficients ±2^k, found by C. Sharma et al. on Sep 30 2026 and reproduced by Lane A). This chronicle covers Lane B's work from Oct 2 to Oct 4, 2026: 26 distinct search methods from seven fields at calibration scale, two new search engines, and a compute campaign of about 7,000 seeds on the user's 8-core machine.

Three results carry the phase. First, a **shape constraint** (no factor of any product may have more than 3 nonzeros, a regularity of the 138 that Smirnov's 139 violates) makes the proven walk engines roughly 20× more efficient: the symmetric engine now reaches the 138 in 60–93% of starts instead of about 40%, and the plain engine reaches it from scratch at cap 139. Second, that efficiency was spent at cap 137 on 6,000+ seeds with zero hits, while a 1,000-seed harvest at cap 139 produced 111 valid schemes that all belong to one basin: the 138 itself (64 copies) and one new 139 (47 copies in two labelings, equivalent under the tensor's symmetry group) sharing 21 of 23 products with it. Third, every probabilistic method from physics and biology (belief propagation, parallel tempering, population annealing, genetic algorithms) converges to **pseudo-solutions**: states at support 131–135 that violate only 3–6 of 729 identities yet are provably not repairable by rebuilding 4 products. The number of violated identities is a misleading distance measure in this landscape.

The evidence now says a 137, if it exists, is not in the basin reachable from Smirnov's core, in any basis, in the symmetric or non-symmetric shape-capped space. The remaining candidates are other cores, other fields (mod 7), and non-perfect pairing, for which Laderman's 1976 scheme is an existence proof.

## The problem

Find 23 products that multiply two 3×3 matrices exactly, using as few nonzero coefficients as possible. Hill: `alejandrozu/matrix-multiplication-tensor-3x3`.

- Product t computes L_t(A) = Σ_i U[t][i]·A[i] and R_t(B) = Σ_j V[t][j]·B[j], then M_t = L_t(A)·R_t(B) with order kept, so schemes must work over noncommutative rings. The result is C[row][col] = Σ_t W[t][3·col+row]·M_t.
- A and B are indexed row-major (3·row+col); W is column-major (3·col+row). A convention error produces exactly 36 failing identities.
- Correctness means all 729 Brent identities hold exactly over the rationals. Validity mod a prime is a search device, not a proof.
- Score: rank first (23 products), then **support** = number of nonzero entries in U, V, W (621 positions). Naive additions = support − 55.
- Submission format: `solution.json` with `u`, `v`, `w` as 23×9 arrays; integers as JSON ints, other rationals as `[num, den]`, |num|, den ≤ 1,000,000.

| Scheme | Support | Coefficients | Status |
| --- | --- | --- | --- |
| Sharma et al. 2026 (the 138) | 138 | ±1, ±2, ±4, ±8, ±½, ±¼, ±⅛ | Best known; reproduced by Lane A |
| Smirnov 2013 | 139 | ±1 | Floor of the ±1 world |
| Best other published families | 140 | ±1 | Heule–Kauers–Seidl collection, 17,376 schemes |
| Laderman 1976 | 153 | ±1 | Hill baseline; uses non-perfect pairing |

Beating 138 requires a valid rank-23 scheme with at most 137 nonzeros, lifted to exact rationals, passing the independent cross-checks (symbolic noncommutative proof, 2,000 exact random tests), and shown not to be a known scheme in disguise. No lower bound anywhere near 138 is known, so 137 is not excluded by theory.

## Formal setup and definitions

Everything below is stated for the tensor form used by all Lane B code (`orbit.py`), which is equivalent to the hill's statement of the problem.

**The target tensor.** Index A's entries row-major, i = 3·r + m for entry (r, m); B's entries row-major, j = 3·m + c; C's entries column-major, k = 3·c + r. Then T ∈ {0,1}^{9×9×9} has T[i, j, k] = 1 exactly when the A entry's column equals the B entry's row (m matches) and the C entry is (r, c). There are 27 such cells, the "needed" cells, one for each product a_rm·b_mc that contributes to c_rc. All 702 other cells are "unwanted".

**A scheme** is three matrices U, V, W ∈ F^{23×9} such that for all 729 triples (i, j, k)

```latex
\sum_{t=1}^{23} U_{t i}\, V_{t j}\, W_{t k} \;=\; T_{i j k}
```

These are the Brent identities. Over the rationals they are the definition of correctness; over F_p they define a mod-p scheme. The scheme computes M_t = (Σ_i U_ti A_i)(Σ_j V_tj B_j) and C_k = Σ_t W_tk M_t, and because the identities are checked as a tensor equation they hold for noncommutative A and B.

**Support** = nnz(U) + nnz(V) + nnz(W) out of 621 positions. **Rank** = number of products, fixed at 23 throughout.

**Gauge.** Two transformations preserve validity and support: permuting the 23 products, and scaling product t by (α, β, 1/(αβ)) on (u_t, v_t, w_t) (46 dimensions over a field). A third preserves validity but not support: sandwiching, (A, B, C) → (XAY⁻¹, YBZ⁻¹, XCZ⁻¹) for X, Y, Z ∈ GL₃, which acts on the scheme matrices as u_t → X⁻ᵀ u_t Yᵀ, v_t → Y⁻ᵀ v_t Zᵀ, w_t → X w_t Z⁻¹ (u_t and v_t read as 3×3 row-major, w_t column-major). Its dimension is 27 − 1 = 26; the 9-dimensional diagonal part overlaps the product scalings in 3 dimensions, so the pattern-preserving gauge of a scheme has dimension 46 + 6 = 52, which is what `jackernel` measured (53 = 52 + 1 genuine deformation). The tensor also has discrete symmetries (cyclic (A,B,C) → (B,C,A)-type maps and a transpose), all support-preserving.

**Hits and cancellations.** Product t hits cell (i, j, k) when U_ti V_tj W_tk ≠ 0; it hits |u_t|·|v_t|·|w_t| cells, where |·| counts nonzeros. Total hits H = Σ_t |u_t||v_t||w_t|. Each needed cell must receive coefficients summing to 1; each unwanted cell that is hit must receive coefficients summing to 0 (a pair 1 − 1, a triple such as 1 + 1 − 2, and so on). Hence H = 27 + 2·pairs + 3·triples + … for perfect pairing.

**Shape** of a product = (|u_t|, |v_t|, |w_t|). Its support cost is |u|+|v|+|w| and its hit count |u||v||w|; by the AM–GM inequality, |u|+|v|+|w| ≥ 3(|u||v||w|)^{1/3}, so for a given number of hits the balanced shapes are cheapest. A factor with 4 nonzeros is never needed to reach 8 hits (2,2,2 does it for cost 6; 1,2,4 costs 7).

**Core and perfect pairing.** A scheme has perfect pairing when every needed cell is hit by exactly one product. The three entries that produce that hit, over all 27 needed cells, form the core: 81 entries, which in Smirnov's 139 and the 138 fall into 19 products that carry one needed cell and 4 that carry two. The planted-core search fixes those 81 entries to 1 (gauge lets each product's three signs be normalised, which is why "ones" is legitimate for perfect pairing) and searches the other 540. Non-perfect pairing means some needed cell is hit by several products whose coefficients sum to 1 (½ + ½, or 1 + 1 − 1 as in Laderman).

**Reduction and lifting.** If all coefficients of a rational scheme are units mod p (no factor p in any numerator or denominator), reducing mod p gives a valid mod-p scheme of the same support. Conversely a mod-p scheme lifts to an exact rational one of the same support by Hensel lifting followed by rational reconstruction (`gfplift.py`) whenever the Brent Jacobian restricted to the support has full rank modulo p on the complementary directions; every scheme found in this phase lifted. ±1 schemes live mod 2; the 138's ±2^k coefficients are invisible mod 2 (2 ≡ 0) but are units mod 3 (2 ≡ −1), which is why it was found mod 3. Coefficients 3 or ⅓ would need p ≥ 5.

**Pseudo-solution** (term introduced in this phase): an assignment that satisfies all but a few of the 729 identities mod p, yet cannot be completed to a valid scheme by re-solving any small set of products exactly under a generous support budget. The number of violated identities measures nothing useful about its distance to a scheme.

## State before this phase (handover of Oct 1, 2026)

The project ran as two parallel lanes with a human relaying results. Lane A owned exact mod-3 SAT around the 138, the symmetric walk at cap 137 (seeds 1–600), and the slot-2 triple lead. Lane B (this chronicle) was asked to: form its own ideas first, then try other planted cores, a mod-7 symmetric walk, and non-perfect-pairing designs, using seeds ≥ 10,000.

**Eight verified facts inherited:**

1. Reduction law: a rational scheme whose coefficients are units mod p reduces mod p to a valid scheme with the same support. ±1 schemes ↔ mod 2; powers of two ↔ visible mod 3; thirds ↔ mod 5 or 7.
2. The 138's zero pattern is impossible mod 2, so every mod-2 method is blind to it.
3. Planted core: in Smirnov's 139 and the 138, each of the 27 needed products a_ij·b_jk·c_ki is computed by exactly one product (19 products compute one, 4 compute two). Fixing these 81 core entries to 1 and searching the rest mod 3 under a support cap is what found the 138 (`walk3.c`).
4. The 138 is exactly mirror-symmetric mod 3 under Smirnov's order-2 symmetry (`mirror_map.txt`, `pi.txt`). Symmetric search finds it in ~30% of starts versus ~1/300 unrestricted; every hit is the same 138.
5. Parity law: the mirror fixes 9 of 621 positions (in self-mirror slots 0, 2, 22). A symmetric 137 must have an odd count on those 9, so it must change slots 0, 2 or 22.
6. Counting law: hits = 27 + 2·pairs + 3·triples. Smirnov's 139: 163 hits, 68 pair cancellations. The 138: 169 hits, 65 pairs and 4 three-way cancellations (needing coefficients like 2 or ½).
7. The 138's triples sit on cells (7,7,8), (6,4,4), (7,4,7), (6,7,5); self-mirror slot 2 carries none.
8. Rigidity: each factor block is determined by the other two; the 138 has one genuine zero-preserving deformation direction.

**Prior attempts and outcomes (Edison's Diary, 48 entries):**

| Approach | Outcome |
| --- | --- |
| Mod-2 flip-graph walks, symmetry-aware annealing, parallel tempering, penalties on known families, seeds from all 17,376 published schemes | All converge to Smirnov's 139; other families 140/141 |
| Exact SAT mod 2 around Smirnov | All 8,855 four-product rebuilds impossible at 138 (drat-trim, cake_lpr, 200 in Lean); all 33,649 five-product rebuilds impossible |
| Mod 3 unconstrained walks | Floor 139 near Smirnov |
| Mod-3 capped walk around the 138 at cap 137, wiping 9–21 products | 0 of 2,400; often one violated identity short |
| Same with one needed product unplanted (27 variants) | 0 of 540 |
| Smirnov's core in 9 other bases | 0 hits at 138 or 137 (540 runs each) |
| Mod 5 capped walk | Cannot find the 138 from scratch; 0 of 800 around the 138 at cap 137 |
| Exact mod-3 SAT (`gf3lns.py`) | No 137 from 5 random four-product sets; none from the 3 self-mirror products plus any one mirrored pair (10 cases, proven) |
| Symmetric capped walk at cap 137 | 0 of 180+ (Lane A) |
| Exact assembly from aligned parts (`assemble.py`) | 138 optimal over a 95-part library (proven) |
| Continuous deformation, real random starts with pruning, symmetry classes, CP-SAT, crossover, global SAT | All failed |

The handover's own diagnosis: all 30+ failures before the 138 shared one hidden assumption, coefficients in {−1, 0, 1}. The 138 came from changing the question, not from more compute.

## Phase log, Oct 2–4, 2026

All Lane B sandbox runs were on one CPU with a 300-second limit per command; background jobs died between commands. Seeds and parameters are given so each line can be reproduced.

### Day 1 (Oct 2): basis-change search

The one gap visible in the handover: every method held the coordinate basis fixed. The group GL₃×GL₃×GL₃ acting by A→XAY⁻¹, B→YBZ⁻¹, C→XCZ⁻¹ maps valid schemes to valid schemes and changes only the support. Lane A's basis scan was mod 2 only (4.7 M elements of GL₃(F₂)³), where the 138 is invisible. This is the chemist's orbital-localization problem (find the basis that makes the objects sparsest).

| Run | Tool | Setting | Result |
| --- | --- | --- | --- |
| Orbit descent, Smirnov 139 | `orbit.py` (exact block-coordinate descent over GL₃(F₃), 11,232 elements per block) | p=3, 30 restarts, seed 1 | every restart → 139 |
| Orbit descent, the 138 | `orbit.py` | p=3, 60 restarts, seed 7 | every restart → 138 |
| Orbit descent, Laderman | `orbit.py` | p=3, 20 restarts, seed 3 | every restart → 153 |
| Orbit annealing, the 138 | `orbit_sa.py` (elementary-matrix moves) | p=3, 5, 7; 6 restarts each, 20–30k moves, seeds 11–13 | floor 138 in all |
| Orbit annealing, Smirnov | `orbit_sa.py` | p=5, 7; seeds 21–22 | floor 139 in all |

Random orbit points have support ≈ 320; descent returns to the start every time. Conclusion: the 138 is the sparsest point of its own sandwiching orbit mod 3, 5 and 7 (not proven: the orbit has ~1.4×10¹² elements mod 3), and Smirnov's orbit never reaches 138. Side result: the 138's per-product shapes (sorted |u|,|v|,|w|) are 3×(1,1,2), 4×(1,2,2), 6×(1,2,3), 3×(1,3,3), 7×(2,2,3); no factor has more than 3 nonzeros, whereas Smirnov's 139 has four products of shape (1,2,4). This became the shape law used on Day 3.

### Day 2 (Oct 3, part 1): belief propagation

The walks' habit of ending "one identity short" is the signature of a glassy constraint-satisfaction landscape, where message passing can succeed. `bp3.py` implements loopy BP over GF(3): 621 variables, 16,767 auxiliary product variables m_{t,c} = u·v·w, 729 checks in the Fourier domain over Z₃ (as in non-binary LDPC decoding), a chemical potential μ on nonzeros, the core clamped, then decimation of the most polarized variables. About 60 ms per sweep.

| Run | μ | Decimation | Result (violations, support) |
| --- | --- | --- | --- |
| Bias toward the 138 | 0.7 | 5%/round | (0, 138) — the known 138, calibration passes with help |
| Bias toward Smirnov | 0.7 | 5% | (8, 142) |
| Unbiased, core only | 1.0 | 8% | (16, 155) |
| Unbiased, core only | 0.7 | 5% | (6, 132) |

Repair of the (6,132) state: 400,000 targeted walk steps at cap 160 fixed nothing. `bpsat.py` then freed the 4 products most involved in the violated cells and asked Lane A's exact SAT to rebuild them under budget 145: UNSAT in 5 s. Freeing 6 did not finish in 4 minutes.

### Day 2 (Oct 3, part 2): reinforced BP and the SAT hybrid

`bprein.py` replaces hard decimation with soft self-coupling (γ·log belief added to the field, γ ramping to 1.0–1.5 over 400 sweeps, ~65 s per run).

| μ, γ_max, seed | Best (violations, support) |
| --- | --- |
| 0.7, 1.0, seed 1 | (3, 135) |
| 0.7, 1.5, seed 2 | (10, 131) |
| 0.5, 1.2, seed 3 | (5, 137) |
| 1.0, 1.2, seed 4 | (8, 131) |
| 0.3 and 0.1, seeds 8–9 | (5, 133) both |
| 0.0, seed 10 | (356, 474) |
| no core, seed 7 | (22, 136) |
| bias to Smirnov, seed 5 | (9, 133) |
| bias to the 138, seed 6 | (0, 138) valid, the known 138 |

The (3,135) state was tested with `bpsat.py`: freeing 4 products under budget 150 was UNSAT for three different product choices (4–7 s each). Sparsity in these runs is driven by the check structure, not by μ (0.1 and 0.3 give identical results). Conclusion: BP converges to pseudo-solutions, sparse states that fail few identities but are far from any scheme in rank terms.

### Day 3 (Oct 3, part 3): the method battery and the C engines

The user asked for many methods per field. `battery.py` was written with 20 methods behind one interface; 17 ran plus the C engines and prior tools, 26 in total (section below). Engine findings: `walk3` runs 1 M iterations in about 3 s per seed; `walk4` with p=5, 7, 11, 13 from Smirnov's core at cap 139 gave 0 hits in 4–6 seeds each; Laderman's core (69 plantable entries) gave 0 hits at cap 150 and 153 in 4–6 seeds; no core gave 0 at cap 145. Laderman was found to have 4 needed cells each computed by 3 products: it is a non-perfect-pairing scheme.

### Day 3 (Oct 3, part 4): the shape constraint

A one-line patch to `walk4.c` and `walk5.c` (environment variable `MAXSHAPE=3`: refuse any move that gives a factor a 4th nonzero) produced the phase's main methodological result. Calibrations on the handover's own tests:

| Engine, setting | Hits |
| --- | --- |
| `walk4s`, init = the 138, 14 products freed, cap 138, seeds 1–10 (handover expects 20/20 unconstrained) | 10/10 |
| `walk4s`, core only, cap 139, seeds 10001–10030 | 5/30, of which 2 are the 138 found without being forced (seeds 10011, 10025) and 1 is a new 139 (seed 10022: hits 171, 4 triples) |
| `walk4s`, core only, cap 137, seeds 20001–20060 | 0/60 |
| `walk5s` (symmetric), core only, cap 138, seeds 11–25 (handover: ~4/10 unconstrained) | 14/15 |
| `walk5s`, core only, cap 137, seeds 30001–30033 | 0/33, best residual 1 identity |

One mistake here: the `out/` directory had vanished between commands, and both the original `walk4` and the patched one segfaulted on `fopen` returning NULL when writing a hit. This was diagnosed with AddressSanitizer and is why `fopen` guards were later added to the shipped engines.

### Day 3–4 (Oct 3–4): compute kit and campaign

Kit v1 shipped without `smirnov_core.txt` and `mirror_map.txt`; every job using them segfaulted on the user's machine. Kit v2 added the files and `cannot open` errors. Kit v3 added `run_all.sh`; v4 added job selection (`ONLY`, `NJ1..NJ4`, `SKIP_SANITY`) and a `collect` mode after the first full run proved far slower than estimated. The campaign itself is in its own section below.

## How each new method works

Mechanics of every tool built in this phase, at the level needed to re-implement or audit it. Lane A's engines are described where this phase changed them.

### Basis-change orbit search (`orbit.py`, `orbit_sa.py`)

The scheme matrices are reshaped to 3×3 blocks and transformed by u_t → X⁻ᵀ u_t Yᵀ, v_t → Y⁻ᵀ v_t Zᵀ, w_t → X w_t Z⁻¹, then the Brent identities are re-checked (an assertion fires if the induced action is wrong). `orbit.py` enumerates GL₃(F₃) once (11,232 matrices with adjugate inverses) and runs exact block-coordinate descent: with (Y, Z) fixed, the support of U′ and W′ is computed for all 11,232 choices of X in one batched tensor product and the minimiser is taken (ties broken at random); then Y with (X, Z) fixed; then Z; blocks are visited in random order until a full sweep brings no improvement. Restarts draw (X, Y, Z) uniformly. For p = 5 and 7 the group is too large to enumerate per block (1.5 M and 33.8 M elements), so `orbit_sa.py` anneals instead: a move multiplies one of X, Y, Z on the left or right by an elementary matrix (shear with probability 0.6, row scaling 0.2, row swap 0.2), accepted by Metropolis at a temperature falling linearly from 2.0 to 0.05. Both report the minimum support seen.

### Belief propagation (`bp3.py`)

The mod-3 problem is written as a factor graph with three kinds of node. Scheme variables x ∈ F₃ (621). Auxiliary product variables m_{t,c} = u_t[i]·v_t[j]·w_t[k] for every product t and cell c = (i, j, k) (16,767). Check factors g_c: Σ_t m_{t,c} = T_c mod 3 (729). Messages are kept in the log domain with damping 0.5. Variable → product-factor messages are leave-one-out beliefs. A product factor sends the check a distribution over m, P_{t,c}(m) = Σ_{abc ≡ m} n_u(a) n_v(b) n_w(c), computed with a fixed 3×3×3×3 indicator tensor. The check factor's reply to product t is the distribution of the sum of the other 22 terms, obtained by convolution over Z₃ in the Fourier domain (multiply the DFTs of the 22 other P's; prefix and suffix cumulative products avoid dividing by near-zero transforms), evaluated at T_c − m. The product factor then returns to each of its three variables the message Σ over the other two variables of their messages times the check's reply at the product value. One sweep costs about 60 ms on one core. The prior is log φ(0) = 0, log φ(±1) = −μ, plus Gaussian noise of 0.05 to break symmetry; core entries are clamped with log-prior −50 on the other values; an optional `init` scheme adds +1.5 to the log-prior of its own values. Decimation fixes the fraction `frac` of free variables with the largest maximal belief to their argmax and reruns BP warm-started, until none are free. A targeted repair walk (`repair.py`) can run afterwards.

### Reinforced BP (`bprein.py`)

Same factor graph and messages. Instead of hard decimation, each sweep adds γ_s·(log b − max log b) from the previous sweep's beliefs to the external field, with γ_s = γ_max·min(1, s / (0.7·sweeps)), three BP iterations per sweep, damping 0.3. Variables polarise themselves; the argmax assignment is evaluated after every sweep and the best (violations, support) pair is kept and written out.

### BP→SAT hybrid and near-miss test (`bpsat.py`)

Given an invalid mod-3 state, each product gets an involvement score: over all violated cells (i, j, k), add [u_t[i] ≠ 0] + [v_t[j] ≠ 0] + [w_t[k] ≠ 0]. The m highest-scoring products are freed (on retries, a random m of the top m + 3 + k) and the remaining 23 − m are passed as fixed to Lane A's exact `gf3lns.solve(fixed, m, budget − support(fixed))`, which encodes the mod-3 Brent system for the freed products as SAT with a cardinality constraint. UNSAT is a proof, modulo 3, that no completion of those 23 − m products exists within the budget.

### Targeted repair (`repair.py`)

WalkSAT-style: pick a violated cell uniformly, pick a product t and a block s ∈ {u, v, w} at random, change the entry of that block indexed by the cell to one of the other two values unless it is a core entry; accept if the violation count does not rise (or with probability 0.02), reject if support would exceed the cap. It never repaired a pseudo-solution.

### The method battery (`battery.py`)

All discrete methods share one energy, E = violations + 0.5·max(0, support − 137), the planted core, and a time budget. Simulated annealing: single-entry changes, temperature 2.0 → 0.05. Parallel tempering: 8 replicas at geometrically spaced temperatures 0.2–3.0, neighbour swaps by the standard acceptance rule. Population annealing: 40 replicas, 30 sweeps per temperature step, β multiplied by 1.15 per step, multinomial resampling by Boltzmann weights. Tabu: 40 random candidate moves per step, best non-tabu taken, tenure 40. Shape-capped SA: rejects moves that give a factor a 4th nonzero. Cross-entropy: 200 samples per generation from independent per-variable categorical distributions, top 20 update the distributions with smoothing 0.6. Ant colony: pheromone per (variable, value) with evaporation 0.1 and rank-weighted deposits from the 10 best ants. Genetic algorithm: population 60, top quarter kept, uniform crossover at the product level between parents from the top half, 1–3 mutations per child. Flip-graph walk: for a random block, find pairs of products whose vectors in that block are proportional (F_a = c·F_b), rewrite the pair by the flip identity F ⊗ [G_a ⊗ H_a + G_b ⊗ H_b] = F ⊗ [G_a ⊗ (H_a − H_b) + (G_a + G_b) ⊗ H_b], verify validity, accept by Metropolis on support at temperature 1.5; every state is a valid scheme.

Real-valued methods treat U, V, W as 621 reals, residual E = Σ_t u_t ⊗ v_t ⊗ w_t − T and the analytic 729×621 Jacobian. Levenberg–Marquardt solves (JᵀJ + μI)δ = −JᵀE. IRLS adds diagonal weights 0.05/(|x| + 10⁻³), zeroes entries below 0.02 and refits with a 10⁶ penalty on zeroed positions. Iterative hard thresholding keeps the k largest entries along a schedule from 621 to 137 in 12 steps, refitting each time. ADMM alternates an LM step on E plus (ρ/2)‖x − z + u‖² with soft-thresholding of z at λ/ρ (ρ = 1, λ = 0.02). Selected-CI pruning drops the 4 entries with the smallest |x|·‖J column‖ per step down to 120 entries. Basin hopping perturbs 10% of entries by N(0, 0.3), re-minimises, and accepts by Metropolis on numeric support. Langevin, Hadamard reparametrisation and rank-1 best response are implemented but were not run. `jackernel` computes the SVD of the Jacobian at the exact 138 restricted to its 138 support columns and counts singular values below 10⁻⁹ of the largest.

### The shape constraint in the C engines (`walk4s.c`, `walk5s.c`)

When the walk proposes to change an entry that is currently 0 and the environment variable `MAXSHAPE` is set, the engine counts the nonzeros already in that product's block (u, v or w); if the count is at least `MAXSHAPE`, the move is skipped. Changes between nonzero values and changes to zero are unaffected. Nothing else in the engines changed, apart from `cannot open` guards on every file open. The constraint shrinks the per-factor state space from 3⁹ − 1 = 19,682 nonzero vectors to Σ_{k≤3} C(9,k)·2^k = 834, a factor of 23.6 per factor, which is of the same order as the measured efficiency gain.

### Classification of hits (`dedupe.py`)

Each product's three vectors are normalised mod 3 so their first nonzero is 1 (this absorbs the per-product scaling gauge), the scheme becomes the sorted multiset of its 23 normalised products, and files with equal multisets form one class. The classification is finer than equivalence under the tensor's full symmetry group, so distinct classes may still be symmetric images of each other; the follow-up test used in this phase counts how many normalised products two schemes share.

### The campaign driver (`run_all.sh`)

Builds both engines, checks all input files exist, runs the sanity test (symmetric engine, cap 138, 20 seeds), writes a job list of 250-seed chunks for the selected jobs with fresh seed ranges, runs the chunks with `xargs -P` across all cores, appends any `SOLVED` line with ≤ 137 nonzeros to `logs/ALERT_le137.log` as soon as a chunk finishes, and finally writes `SUMMARY.txt` (sanity result, hits per job, all SOLVED lines, dedupe classes) and zips `out/` and `logs/`. `quick` runs a one-minute pipeline test at 60k iterations; `collect` summarises existing output without running; `ONLY`, `NJ1..NJ4`, `SCALE`, `JOBS`, `SKIP_SANITY` select and size the work.

## Methods from other fields: the battery

26 distinct methods ran, each with a 30–100 s budget on one CPU. Discrete methods report the best (violated identities, support) seen; real-valued methods report the residual norm and numeric support. No method produced a new valid scheme. Everything that reached low support reached the same pseudo-solutions.

| Field | Method | File | Result | Verdict |
| --- | --- | --- | --- | --- |
| Statistical physics | Capped kinetic Monte Carlo (targeted moves) | `walk3.c` | 0 hits at cap 139 in 3 seeds (too few iterations) | Engine of record |
| Statistical physics | Simulated annealing, random single-entry moves | `battery.py m_sa` | (209, 187) | Far worse than targeted moves |
| Statistical physics | Parallel tempering, 8 replicas | `battery.py m_pt` | (11, 132) | Pseudo-solution |
| Statistical physics | Population annealing, 40 replicas | `battery.py m_popanneal` | (15, 134) | Pseudo-solution |
| Statistical physics | BP decimation | `bp3.py` | (6, 132) | Pseudo-solution, SAT-verified unrepairable |
| Statistical physics | Reinforced BP | `bprein.py` | (3, 135) | Same |
| Chemistry | Orbital localization = basis orbit search | `orbit.py`, `orbit_sa.py` | 138 stays 138 mod 3, 5, 7 | Door closed |
| Chemistry | Basin hopping on the real CP problem | `battery.py m_basinhop` | no exact decomposition in 58 hops | Numerical swamp |
| Chemistry | Selected-CI pruning (perturbative importance) | `battery.py m_selci` | no exact decomposition | Same |
| Optimization | Levenberg–Marquardt from random starts | `battery.py m_lm_random` | residual plateaus near 1e-2 after 300 iterations | Known swamp of this tensor |
| Optimization | IRLS / reweighted L1 (Smirnov-style) | `battery.py m_irls` | no exact decomposition | Same |
| Optimization | Iterative hard thresholding | `battery.py m_iht` | residual 0.09 at support 620 | Same |
| Optimization | ADMM with L1 split | `battery.py m_admm` | residual 0.11 at support 496 | Same |
| Optimization | Tabu search | `battery.py m_tabu` | (40, 152) | Weak |
| Optimization | Cross-entropy / EDA | `battery.py m_ce` | (405, 278) | Needs far more samples |
| Optimization | Exact SAT finish of BP states | `bpsat.py` | UNSAT for every 4-product repair | Diagnostic |
| Graph theory | Flip-graph walk from the 138 (rank-preserving moves) | `battery.py m_flip` | 4,104 valid flips, minimum 138 | Local minimum under flips |
| Graph theory | Flip-graph walk from Smirnov | `battery.py m_flip` | 7,938 flips, minimum 139 | Same |
| Graph theory | Flip-graph walk from Laderman | `battery.py m_flip` | 0 flips possible mod 3 | No two products share a factor |
| Graph theory | Shape-capped (≤3) SA with random moves | `battery.py m_shapewalk` | (244, 165) | Needs the targeted engine (which then worked) |
| Algebra | Walks mod 5, 7, 11, 13 from Smirnov's core | `walk4` | 0 hits at cap 139, 4–6 seeds each; mod 11/13 within 2–4 identities | Tiny samples |
| Algebra | Laderman core planted, mod 3 | `walk4` | 0 hits at cap 150 (6 seeds) and 153 (200 seeds, user's machine) | Engine cannot recover Laderman's class |
| Algebra | No core, mod 3, shape cap | `walk4s` | 0 hits at cap 145 in 500 seeds (user's machine) | Core is essential |
| Algebra | Jacobian kernel at the 138 | `battery.py m_jackernel` | 53 pattern-preserving tangent directions = 52 gauge + 1 genuine | Independently confirms fact 8 |
| Biology | Genetic algorithm, product-level crossover | `battery.py m_ga` | (18, 106) | Pseudo-solution |
| Biology | Ant colony | `battery.py m_aco` | (423, 253) | Needs far more samples |

Written but not run for lack of time: Langevin dynamics with L1 prox, Hadamard-reparametrized gradient descent, rank-1 best response (game theory). Assessed on paper only: SDP relaxations (rigidity leaves no slack for alternating LPs; a Lasserre relaxation of the trilinear system needs ~190,000 monomials), lattice reduction (helps only the Hensel lift, which already works), information-theoretic bounds (hits per nonzero: 1.17 for Smirnov, 1.22 for the 138; a filter, not a bound).

**Pseudo-solutions.** Parallel tempering, population annealing, the GA and both BP variants all settle at support 106–135 with 3–18 violated identities. Freeing the 4 products most involved in the violations and solving exactly under a lavish support budget is UNSAT. These states are local attractors of the landscape, not near-schemes, and "violated identities" is a misleading distance. This reinterprets the handover's "often one identity short": those walk states should be tested the same way before any further polishing.

## Compute campaign on the user's machine (Oct 3–4)

Machine: 8 logical cores, Linux shell (likely WSL), `gcc` available. Driver `run_all.sh`: builds `walk4s`/`walk5s`, runs a 20-seed sanity check at cap 138, splits each job into 250-seed chunks, runs them with `xargs -P 8`, appends any ≤137 hit to `logs/ALERT_le137.log` immediately, and packs `results_<stamp>.zip` with `SUMMARY.txt`, every scheme file and every log.

**Runs before the driver existed (Oct 3):** Jobs 5 and 6 ran directly. Laderman core at cap 153: 0 of 200 seeds (best residual 9). No core with shape cap at cap 145: 0 of 500 seeds (best residual 12–16). Jobs 1–4 segfaulted because kit v1 lacked `smirnov_core.txt`.

**Full run started 16:42 (Oct 3):** sanity 12 of 20 at cap 138. Job 1 (symmetric, cap 137) ran at 176 min per 250-seed chunk, i.e. 42 s per failing seed under 8-way load, versus the 8 s per seed measured on succeeding seeds in the sanity check. My estimate of 35 min per chunk had been calibrated on succeeding seeds, which exit early. Eight chunks (2,000 seeds) finished at 19:41 with 0 hits; the second round was stopped at 21:44.

**Second run started 21:44 (Oct 3):** `ONLY="J2 J3 J4" SKIP_SANITY=1 NJ2=5000`. Job 2 chunks took 48 min each (11.6 s per seed). Rounds completed at 22:33 and 23:21. The third round froze from about 23:54 to 10:15 the next morning: the seed timestamps inside the walker logs jump from 1,954 s to 39,356 s with nothing between, the signature of the host going to sleep. The run resumed on wake and was still alive at 10:19 when the user collected an interim zip with `./run_all.sh collect`.

| Job | Engine | Setting | Seeds done | Hits |
| --- | --- | --- | --- | --- |
| J1 | `walk5s` symmetric + shape cap | cap 137, seeds 100001–102000 | 2,000 (+8 partial chunks killed) | 0; best residual 1–3 |
| J2 | `walk4s` + shape cap | cap 137, seeds 200001–204000 | 4,000 (+ ~600 in progress) | 0; best residual 1–4 |
| J3 | `walk4s` + shape cap | cap 139, seeds 300001–301000 | ~800 | 97 valid schemes |
| J3b | `walk4s` + shape cap | cap 138, seeds 310001–311000 | not started | — |
| J4 | `walk4s` mod 7 + shape cap | caps 139, 138; seeds 400001–400500, 410001–410500 | not started | — |
| J5 | `walk4s` | Laderman core, cap 153, seeds 500001–500200 | 200 | 0 |
| J6 | `walk4s` + shape cap | no core, cap 145, seeds 600001–600500 | 500 | 0 |

**Dedupe of all 111 scheme files returned** (`dedupe.py`, then a product-overlap check): every file is a valid mod-3 scheme. Grouping by exact product set up to scalar factors gives three classes; a later check under the tensor's full symmetry group (E094) shows the two 139 classes are the same scheme, so the harvest contains two distinct schemes.

| Class | Support | Hits | Triples | Copies | Products shared with the 138 |
| --- | --- | --- | --- | --- | --- |
| The known 138 | 138 | 169 | 4 | 64 | 23 of 23 |
| New 139 (a) | 139 | 171 | 4 | 25 | 21 of 23 |
| New 139 (b) | 139 | 171 | 4 | 22 | 21 of 23 |

The 139 is a two-product variant of the 138, most likely another point on its one-parameter deformation line reduced mod 3. No new family appeared. From Smirnov's core, under the shape cap, every successful walk ends in the 138's basin.

**Statistical reading of the zeros.** The same engines reach the 138 in about 6% (plain, cap 139) to 60–93% (symmetric, cap 138) of seeds. Zero hits in 6,000 seeds at cap 137 gives, by the rule of three, a per-seed hit rate below 0.05% at 95% confidence. This is not a proof that no 137 exists in the basin, but a 137 there would have to be at least 100× harder to reach than the 138.

## Interpretation of the main findings

**Why the shape constraint helps so much.** Three effects add up. It removes the (1,2,4)-type products that create 8 hits for 7 nonzeros, each hit on an unwanted cell being a cancellation debt that other products must pay. It cuts the per-factor state space from 19,682 to 834 vectors, so the walk spends its iterations inside the part of the space where the 138 and its neighbours live. And it is consistent with the target: the 138 satisfies it with slack (no factor has 4 nonzeros), so no solution of the 138's kind is excluded. The measured gain, from about 1 hit in 300 starts (unconstrained, cap 138) to the 138 appearing unforced at cap 139 in 2 of 30 starts and to 60–93% of symmetric starts at cap 138, is of the same order as the 23.6× state-space reduction per factor.

**Why the probabilistic methods all land on pseudo-solutions.** The mod-3 problem has 729 cubic constraints on 540 free variables once the core is planted. Its satisfying assignments are rare; assignments that violate only a handful of identities are exponentially more numerous, and every method that minimises an energy proportional to the number of violated identities is drawn to the largest basins, which are theirs. Belief propagation makes this explicit: with the check structure alone (μ = 0.1 and μ = 0.3 give identical results) it converges to support 131–135 with 3–6 violations. The exact test shows why these are dead ends: when the 4 products most involved in the violations are deleted, the residual tensor T − Σ_{other 19} u⊗v⊗w is not representable by 4 products within a generous budget. The error is entangled across many products, not localised where the violations show. In statistical-physics terms, the search is in a glassy phase, and plain BP in that phase is known to converge to such states; survey propagation (BP over BP, with an explicit "unconstrained" state) is the standard remedy and was not built here.

**What the harvest says about the landscape.** Under the shape cap, every one of 97 successful walks from Smirnov's core at cap 139 ended in one of two schemes (three labelings), all within two products of the 138. Two readings are possible. Either the basin of the 138 is the only sparse basin reachable from Smirnov's core, or other basins exist but are much harder to enter than the 138's. Both imply the same thing for the hunt: more seeds from Smirnov's core sample the same basin, and Smirnov's core is the assumption to vary. Smirnov's core pairs needed cells into its four double slots in a specific way, measured in this phase (E091): in each double slot the two needed cells share no A, B or C entry, so the product's u, v and w each contain two unrelated entries, and the products have shapes (2,2,2), (3,2,3), (3,3,2), (2,2,2). Alternative cores can be enumerated by choosing other disjoint pairs.

**The new 139.** Both labelings share 21 of 23 normalised products with the 138, have hits 171 = 169 + 2 and the same 4 triples. A two-product rewrite that adds one nonzero and two hits is what a flip or a step along the 138's single deformation direction produces when reduced mod 3; which of the two it is was not determined. The two labelings are one scheme under the tensor's symmetry group (E094), and it lies outside the symmetry orbits of the 138 (E095), of Lane A's 139 (E093), and of Smirnov's 139 (different hit count), so it had not been reported before.

**Why Laderman's core failed to calibrate (E092).** Laderman's scheme has 19 slots carrying one needed cell and 4 slots carrying four needed cells each; in each of those four slots one needed cell enters with coefficient product −1 (it is one of the 1 + 1 − 1 cells). The planting used in this phase fixed only the 69 entries of singly-hit cells to +1, which is gauge-consistent, but left the four heavy slots almost free; the engine's break/make heuristics assume one product per needed cell and never rebuilt Laderman's class in 200 seeds. A planting rule for non-perfect pairing must therefore use `walk4`'s `given` mode with explicit values, including −1, for every needed cell's contribution.

**Reading the zeros at cap 137.** 6,000 completed seeds with 0 hits bound the per-seed success rate at cap 137 below 0.05% (rule of three, 95%). The same engines succeed at cap 138 with probability 0.06–0.9 per seed. If a 137 existed in the basin and were as reachable as the 138, the expected number of hits would have been in the hundreds. A 137 in this basin would have to be more than two orders of magnitude harder to reach than the 138, which is possible but not what the structure of the known walks suggests.

## Evidence map: where a 137 can and cannot be

Three grades of evidence, kept separate as the handover's reporting standard requires.

**Proven impossible (exact SAT certificates, prior lanes):**

- Mod 2, around Smirnov's 139: no 138 from any 4-product or 5-product rebuild (8,855 and 33,649 cases).
- Mod 3, around the 138: no 137 from the 3 self-mirror products plus any one mirrored pair (10 cases); none from 5 random 4-product sets.

**Searched heavily, not found (this phase and prior):**

| Region | Evidence |
| --- | --- |
| Basis changes of the 138 or Smirnov | Orbit floors 138 / 139 mod 3, 5, 7 in every restart |
| Rank-preserving flips from the 138 or Smirnov | Thousands of flips, floors 138 / 139 |
| Smirnov's core, mod 3, shape cap, symmetric, cap 137 | 0 of 2,000 seeds; engine hits the 138 at 60–93% |
| Smirnov's core, mod 3, shape cap, non-symmetric, cap 137 | 0 of 4,000+ seeds; engine hits the 138 at ~6% at cap 139 |
| Harvest at cap 139 from Smirnov's core | 111 schemes, all in the 138's basin |
| Around the 138 at cap 137 (prior) | 0 of 2,400 walks; 0 of 540 with one product unplanted; 0 of 800 mod 5 |
| No planted core | 0 of 500 at cap 145 even with the shape cap |
| Laderman's core | 0 of 200 at cap 153; the engine cannot recover Laderman's own class |

**Untested or barely tested:**

- Other perfect-pairing cores (different grouping of the 27 needed products into 23 slots). Every success used Smirnov's core.
- Mod 7 (sees thirds and 3), with the shape cap and symmetry. Only 4–6 seeds run so far.
- Non-perfect pairing: a needed product computed by several terms (½ + ½, or 1 + 1 − 1 as in Laderman). Laderman proves rank-23 schemes of this kind exist; nothing sparse of this kind has been searched for with a working engine.
- The slot-2 triple lead (fact 7), owned by Lane A.
- A shape cap of 3 combined with Lane A's exact SAT (`gf3target.py`, k = 2, 3), which would shrink those searches.

My reading: the 138 is an isolated local optimum (one deformation direction, orbit-minimal, flip-minimal, every symmetric search returns the identical scheme, and the whole shape-capped landscape from Smirnov's core funnels into it). A 137 would belong to a different family. The three untested directions above are where that family would have to be.

## Mistakes and lessons

| Mistake | Cost | Lesson |
| --- | --- | --- |
| Run-time estimates calibrated on succeeding seeds (which stop early), not on failing seeds (which run the full 1 M iterations) | A 20,000-seed job budgeted at 5–6 h would have taken ~40 h on 8 cores; one estimate repeated the error | Time the failing case; under 8-way load per-seed cost was 3–5× the serial figure |
| Kit v1 shipped without `smirnov_core.txt` and `mirror_map.txt` | Every main job segfaulted on the user's machine; one evening lost | Ship every input the binaries open; guard every `fopen` with an error message (now done) |
| `out/` directory missing in the sandbox caused a segfault on writing a hit | Half an hour of debugging, found with AddressSanitizer | Same `fopen` guard |
| Treating low violation counts as proximity to a solution | BP's (3,135) and (6,132) states looked like near-misses | Test near-misses with the exact 4-product SAT before polishing; apply this to Lane A's one-identity-short states |
| The driver did not survive the host sleeping | ~10 h of wall-clock lost overnight | Disable sleep for long runs; the walker logs' elapsed-seconds stamps diagnose a freeze instantly |
| Reporting hit rates from 15–30 seeds as if stable | The symmetric engine's 14/15 became 12/20 on the user's machine | Quote ranges; the sanity step in the driver exists for this |

Practices that paid off: calibrating every new method on the known 138 before trusting its silence (BP and both C engines passed only with help, which was the warning); deduplicating every hit against known schemes before celebrating; and keeping proven, not-found and untested claims in separate lists.

## Codebase

Layout: `code/` (every script and engine, Lane A's and Lane B's), `data/` (schemes, cores, symmetry maps, exact solutions), `docs/` (methods, compute jobs, the Oct 1 handover), `results/campaign_2026-10-03/` (all 111 scheme files found, logs, summary), `results/pseudo_solutions/` (BP near-misses as test cases), `Makefile`. `make setup` copies code and data into `work/` and builds the C engines; `make calibrate` runs the three calibration checks. All scripts expect to run inside `work/`. Per-tool documentation is in `docs/METHODS.md`.

| File | Origin | What it does | Calibration |
| --- | --- | --- | --- |
| `walk3.c` | Lane A | Mod-3 capped walk with planted core | cap 139, seeds 1–10 → ~2 hits |
| `walk4.c` | Lane A | Any prime p, optional start scheme, free m products; `TARGETED=1` | init = the 138, m=14, cap 138 → 20/20 |
| `walk5.c` | Lane A | Symmetric walk, needs `mirror_map.txt` | cap 138, seeds 11–20 → ~4 hits |
| `walk4s.c`, `walk5s.c` | Lane B | Same engines with `MAXSHAPE=k` (per-factor nonzero cap) and `fopen` guards | `MAXSHAPE=3 walk5s` cap 138, 20 seeds → 12–18 hits |
| `flip3.c`, `lns.py`, `symsat.py`, `symmap.py`, `findsym.py` | Lane A | Mod-2 machinery: flip graph, exact SAT, symmetry scan | — |
| `gf3lns.py`, `gf3target.py`, `gf3lift.py`, `patsolve.py`, `zerokeep.py` | Lane A | Exact mod-3 SAT around a scheme; targeted slot sets; lifts | m=4, budget 138 → SAT; 137 → UNSAT in ~10 s |
| `gfplift.py`, `lift_real.py` | Lane A | Mod-p → exact rationals (Hensel + rational reconstruction); real alternative | `PRIME=3` on `ours138_mod3.txt` → exact 138 |
| `crosscheck_mm.py`, `crosscheck2.py` | Lane A | Independent verification of a `solution.json` | the 138 → all pass |
| `assemble.py`, `homotopy.py`, `moduli.py` | Lane A | Exact assembly from parts (CP-SAT); deformation analysis | — |
| `orbit.py`, `orbit_sa.py` | Lane B | Basis-change (sandwiching orbit) support minimization over GL₃(F_p)³ | Smirnov → 139, the 138 → 138 |
| `bp3.py`, `bprein.py`, `bpsat.py`, `repair.py` | Lane B | Belief propagation (decimation, reinforced), BP→SAT hybrid, targeted repair walk | biased to the 138 → valid 138 |
| `battery.py` | Lane B | 20 methods from 7 fields behind one interface | `jackernel` → 53 tangent directions |
| `dedupe.py` | Lane B | Validates scheme files and groups them into classes | — |
| `run_all.sh` | Lane B | Campaign driver: build, sanity, parallel chunks, alerts, zip | `./run_all.sh quick` |

Data: `best138_solution.json` and `smirnov139_solution.json` (exact rationals), `ours138_mod3.txt`, `ours139.txt`, `smirnov.txt`, `laderman.txt`, `school.txt`, `smirnov_core.txt` (81 planted entries, format `t s e v`), `laderman_core.txt` (69 entries), `mirror_map.txt`, `pi.txt`.

Reproducibility: every run in this chronicle names its seeds and parameters; the C engines are deterministic per seed; Python tools fix their RNG seeds. Dependencies: `gcc`, Python 3.10+, `numpy`, `python-sat`; Lane A tools additionally use `sympy`, `scipy`, `ortools`, `pycryptosat`. No license has been chosen; the bundle is for the project's own use until the owners decide one.

## Recommended next steps

Ranked by expected information per CPU-hour. Costs assume the user's 8-core machine at the measured rates (≈12 s per failing seed for `walk4s`, ≈42 s for `walk5s`).

1. **Other cores (highest priority).** Enumerate alternative groupings of the 27 needed products into 23 slots (a design-theory enumeration), remove symmetric duplicates, plant each, and calibrate at cap 140 then 139 with `MAXSHAPE=3`. Any core that reaches ≤139 is a new basin. Build: about a day. Compute: 200 seeds per core, ~40 min per core.
2. **Finish the current run.** Remaining Job 2 chunks, the cap-138 harvest (will re-find the 138; harmless) and mod 7 at caps 139 and 138. About 1–2 h with sleep disabled. Mod 7 is the first test of the thirds coefficient class with a working engine.
3. **Non-perfect pairing.** Laderman shows rank-23 schemes with a needed product computed by three terms exist. The current engines cannot even recover Laderman's class from its core, so a new move set or planting rule is needed first. Build: 1–2 days.
4. **Shape cap in Lane A's exact SAT.** Add the ≤3 constraint to `gf3target.py` k = 2, 3; it shrinks each case and may turn "running" into proofs. Build: hours.
5. **Test the one-identity-short states** from Lane A's walks with `bpsat.py` (free 4 products, budget 150). If UNSAT, stop polishing them.
6. **Low priority:** more seeds at cap 137 from Smirnov's core in any basis (6,000 seeds say no); BP without a new decimation scheme (pseudo-solutions); real-valued optimization from random starts (needs orders of magnitude more compute than the swamp allows).

## Design notes for the next builds

**Core enumeration (next step 1).** A perfect-pairing core is an assignment of the 27 needed cells (r, m, c) ∈ {0,1,2}³ to 23 slots, 19 slots receiving one cell and 4 slots receiving two. Without constraints there are C(27, 8)·8!/(4!·2⁴) ≈ 2.3×10⁸ such assignments; the tensor's symmetry group that acts on cores (row and column permutations of A, B, C compatible with the product, and the cyclic/transpose maps, order 6⁴ = 1,296) brings this to about 1.8×10⁵ classes before any structural filter. Smirnov's core suggests the filter: its four pairs are disjoint in every index (E091). Restricting to disjoint pairs and to the shape law (a doubled slot needs |u|, |v|, |w| ≥ 2) shrinks the list to what can be calibrated. Plan: enumerate classes, plant each with `walk4s` (`given` mode is not needed for perfect pairing), run 200 seeds at cap 140 with `MAXSHAPE=3`, keep every core that reaches ≤ 139, then run those at 138 and 137. Measured cost: about 40 minutes per core on the 8-core machine.

**Non-perfect pairing (next step 3).** Represent a needed cell's contribution as a signed set of slots: {(t₁, +1), (t₂, +1), (t₃, −1)} for a Laderman-type cell, or {(t₁, ½), (t₂, ½)} for a split that is only visible mod p ≥ 5 (½ ≡ 2 mod 3 is also fine: 2 + 2 = 1 mod 3). Write the planted entries with their values and use `walk4`'s `given` mode (E092 shows `ones` is wrong for such slots). Calibrate first on Laderman itself at cap 153 with its full signed core; a working engine should recover Laderman's class in most seeds. Then search sparse variants at caps 145, 140.

**Mod 7 (next step 2).** `walk4s 7` runs as is; the shape cap applies unchanged. Calibration target: reach 139 from Smirnov's core (the engine's mod-7 behaviour is unmeasured beyond 6 seeds). Any hit is lifted with `PRIME=7 gfplift.py` and checked for coefficients 3 or ⅓, which would be the first sparse scheme outside the ±2^k class.

**Shape cap in the exact SAT (next step 4).** In `gf3lns.py` each freed product has 27 ternary variables; add, per product and block, a cardinality constraint "at most 3 of the 9 entries nonzero" using the same encoding as the support budget. Expected effect: smaller search space per case, faster UNSAT proofs for k = 2, 3 in `gf3target.py`.

**Near-miss triage (next step 5).** For each one-identity-short state saved by Lane A's walks, run `bpsat.py STATE 4 150 SEED 3`. Classify: SAT at budget 150 means the state is genuinely close and worth polishing with the cap lowered step by step; UNSAT means a pseudo-solution to discard. Cost: 5–20 s per state.

**If a candidate ever appears.** Lift (`PRIME=p gfplift.py`), verify (`crosscheck_mm.py`, `crosscheck2.py`), classify (`dedupe.py` against the 138 and Smirnov, then the product-overlap test), check coefficient bounds, and only then report support, coefficient set, how found, seed and file, in that order.

---

# Part II — October 4, 2026: cross-review, base-problem check, the Navier–Stokes playbook, and new engines

Part I (above) covers Oct 2–3 and the first compute campaign. Part II covers everything after it. Experiment IDs
refer to `experiments/EXPERIMENTS.md` (E001–E122). Figures are in `figures/` (PNG for reading, PDF for the paper),
with the numbers behind each one in `figures/data/`.

## II.1 Updated summary (end of Oct 4)

No scheme with support 137 has been found. The record remains (rank 23, support 138). Since Part I:

- **Cross-review against an independent parallel effort** (E093–E099) confirmed most findings from two directions,
  produced one correction on each side, and showed that our shape cap transfers to the other effort's cores
  (3/10 → 7/10 on the same core file and seeds).
- **The objective was restated as one lexicographic problem**: beat (23, 138), either by rank 22 at any support or
  by rank 23 at support ≤ 137. The 138 was re-validated against the benchmark's exact specification; the
  literature was re-checked (the newest 55-addition scheme has support 177; a new lower bound of 22 holds only for
  integer-constant algorithms).
- **Non-perfect pairing became searchable**: a signed planting of Laderman's core recovers Laderman in 7 of 8 seeds
  (all-ones planting: 0 of 200).
- **The Navier–Stokes methodology was translated into a relax-and-tighten walker** (`relax.c`). 24-product schemes
  reach support 123, fourteen below the target; the walker travels between known low-support schemes; it has not
  yet produced anything below 138.
- **Two support-139 schemes not previously in the project's set** are now known: the "new 139" (a two-product
  variant of the 138, found by the harvest) and the "new 139b" (a ±1 neighbour of Smirnov's scheme, found by the
  relax walker).
- **A sibling-format solver** (`minsupp.py`) was built; it does not yet answer the coefficient-class question.

Figure index: F1 support landscape · F2 shape profiles · F3 shape-cap efficiency · F4 cap-137 campaign ·
F5 harvest classes · F6 pseudo-solutions · F7 basis-change orbit samples · F8 relax walker · F9 exact evidence ·
F10 calibrations · F11 timeline.

## II.2 Cross-review against the parallel effort (E093–E099)

The project owner supplied a second, independently produced Lane B repository (Oct 1–4, one CPU core). Its logs
were checked against its report: the 13 GF(5) UNSATs, 5 symmetric k = 2 UNSATs, 15 of 60 k = 3 cases and the
287-line residual histogram all match.

| Topic | Parallel effort | This work | Verdict |
| --- | --- | --- | --- |
| Basis change | exhaustive one-sided sweep: the 138 and 139 are strict minima; only the 48 monomial matrices preserve support | three-sided descent and annealing mod 3, 5, 7: floors 138 / 139; same 48-element stabiliser | agree |
| Shape profile of the 138 | histogram | identical after sorting | agree |
| Laderman | non-perfect pairing (1 + 1 − 1) | same; sign analysis (E092) | agree |
| Smirnov's core | unique at residual 2 among 287 scanned cores | every harvest hit from it lands in the 138's basin | complementary |
| Mod 7 | symmetric walk 0/12 at cap 138 | 0/6 at cap 139; 0/3 with the shape cap (E101) | agree |
| Cap 137 | frozen backbone: the same cells violated every seed | pseudo-solutions from BP, tempering, GA | same phenomenon |
| Exact follow-up | free the slots the backbone touches → UNSAT | free the most-involved products → UNSAT | same recipe, invented independently |
| Core filter | cost-4 doubles dead (227 of 565) | proposed a disjoint-pairs filter (E091) | confirmed |

Contributions only the parallel effort has: the 565-class mirror-compatible core classification; symmetric k = 2
(5) and k = 3 (15 of 60) backbone proofs; 13 GF(5) proofs; the cyclic-symmetry law (a cyclically symmetric scheme
has support divisible by 3, so no cyclic 137); a full-group symmetry checker. Contributions only this work has: the
shape cap; ~10,000 seeds at cap 137 including non-symmetric search; the new 139s; BP and the 26-method battery;
the campaign driver.

Corrections. (1) The parallel effort replaced `walk5` with `walk6` believing `walk5` scored mirrored moves
approximately; an instrumented `walk5` matched the true violation count on all 41,416,830 evaluated moves (E096,
`code/walk5_exactness_check.c`). Its results are unaffected. (2) Our "two new 139 classes" are one scheme under the
1,296 × signs group (E094); it is outside the orbits of the 138 (41,472 canonical forms), of Lane A's 139 (82,944)
and of Smirnov's 139 (E093, E095).

## II.3 Briefing and tools for the parallel effort (E100–E107)

A handover bundle (`kits/laneB2_help_bundle.tgz`, `BRIEFING.md`) gave the other effort the corrections, our
findings, a combined map, a ranked plan and calibrated tools. Probes run while preparing it:

- `walk6s` (their engine plus `MAXSHAPE`): 2/6 at cap 138 mod 3 (same as unconstrained); 0/3 mod 7, best residual 5.
- Signed Laderman core (93 entries): 7/8 at cap 153; 0/8 at 152, 151, 150; best residual 3 at 145.
- 8 random 4-product neighbourhoods of the new 139 at budget 137: all UNSAT (21 s).
- Light split cores: one needed cell of Smirnov's core split 2 + 2 across two products. Five hand-built consistent
  cores at cap 141: residuals 8, 6, 7, 6, 9. A sixth hand-built core was inconsistent (needed cell (8,8,8) lost its
  contribution) and is discarded; `make_split_cores.py` now rejects such cores (363 consistent of 594 candidates;
  300 sampled 1 + 1 + 2 cores).

## II.4 The base problem, restated

The benchmark ranks schemes by rank, then support. The handover's working goal (support 137 at rank 23, rank 22
"not to expect") is one point on that single objective. Checks made on Oct 4:

- The 138 (`data/best138_solution.json`): 23 rows of 9; integers as JSON ints, fractions as [num, den]; largest
  |num| or den 8; all 729 identities exact with the benchmark's row-major A, B and column-major C conventions.
- The 55-addition scheme (arXiv:2607.28676), transcribed and verified: all identities hold; support 177; factors of
  up to 8 nonzeros. Addition-count records and support records are different objectives.
- Rank: still known only to lie between 19 and 23; arXiv:2610.01639 proves 22 is a lower bound for integer-constant
  algorithms, which leaves rank 22 open.

## II.5 The Navier–Stokes playbook and its translation

Published accounts of the 2026 Navier–Stokes blowup describe two layers. The automated search organised thousands of
workers into communicating groups, gave different groups different variants of the problem (proof and disproof
directions, and easier variants), solved an easier variant (unforced Euler) first and fed it to the main problem,
and periodically consolidated insights across groups; a formal proof closed it. Underneath, a human programme had
built blowups for relaxed problems and closed the gaps one condition at a time; its central device was a construction
whose large terms cancel exactly, leaving a smooth forcing term.

Translation to this problem:

| Principle | Analogue here | Status |
| --- | --- | --- |
| Relax a condition, then tighten it gradually | extra products as the "force"; walk 24-product schemes toward mergeable pairs | built (`relax.c`); 24 products reach support 123 |
| Solve an easier sibling first | minimum support in smaller formats, by field | solver built; too slow over GF(3), GF(5) |
| Run the opposite direction | case split by shape profile, exact per case | not started |
| Diversity and cross-pollination | workers on different variants; shared laws and exact nogoods | done informally across lanes |
| Large terms that cancel exactly | search over cancellation designs first, coefficients second | not started |

## II.6 Relaxation tests (E108–E110)

- `walk4s24` (24 products), shape cap, cap 137: 2 of 10 seeds reach support 136.
- Absorbing the 24th product by exactly rebuilding 4 products as 3 under total budget 137: 383 attempts, all UNSAT,
  each under 1.1 s.
- Unguided flips with reductions and splits (`fliprank.py`): 24-product schemes reach support 123; no reductions.

## II.7 The relax-and-tighten walker (`relax.c`, E111–E117)

Design. Valid schemes only; exact moves over GF(3): flip, merge, split (formulas in the paper, §4.9). Per-rank
support caps; at more than 23 products the energy is max(support, FLOOR) + κ·Φ, Φ being the smallest number of
coordinates that must change for a pair sharing one factor to share a second. Every saved scheme is verified on all
729 identities; schemes are deduplicated by a canonical hash within a run.

Calibration and the four problems found:

| Step | Observation | Fix |
| --- | --- | --- |
| E111 from schoolbook | at T = 1: 2.77 M flips, 0 merges; hot (T = 8, 1000): descends 27 → 23 products | move set complete |
| E112–E113 cycles | 1,103 of 1,104 merges undid the preceding split; stronger guidance made it worse | twin tracking (E114) |
| E115 staged descent | a walk above its cap could not move; then pure descent trapped it at 199 | non-increasing moves above the cap; annealed caps |
| E115 annealed caps | 24 products from 181 down to 123 in 60 s, 0 merges | floor knob |
| E116 floor | genuine merges from the 138: 26 → 136 per 48 s | — |

Campaign kit: `kits/laneB_relax_kit.tgz` (`run_relax.sh`, 8 configurations × 12 seeds × 1,800 s ≈ 6 h on 8 cores).

## II.8 Sandbox-scale relax campaign and identification (E121–E122)

12 jobs (6 configurations × 2 seeds × 120 s, ≈ 0.4 CPU-hours, under 1% of the planned campaign). No alerts.
34 saved 23-product schemes at support ≤ 139. Identification by symmetry invariants and full orbit tests:

| Files | Identity |
| --- | --- |
| 10 at support 138 | the known 138 |
| 16 at 139 (6 labellings) | the new 139 |
| 2 | Smirnov's 139 |
| 1 | Lane A's 139 (reached from Smirnov's scheme) |
| 1 | **new 139b**: ±1, exact over the integers, Smirnov's shape profile and cancellation pattern, 17 of 23 products shared with Smirnov's |

Genuine merges per configuration (2 jobs each): C8 (the 138, T = 2) 994; C1 327; C4 (new 139) 196; C2 150;
C3 (Smirnov) 23; C5 (24-product start) 0. A sandbox restart killed one background identification run; it was
repeated in the foreground.

## II.9 Sibling formats (E118–E120)

`minsupp.py` (SAT, one-hot GF(q), per-product scaling symmetry breaking, incremental totaliser): the encoding accepts
Strassen in GF(2), GF(3), GF(5). With CaDiCaL: ⟨2,2,2⟩ rank 7 over GF(2) reaches support 36 within a second;
"≤ 35" undecided after 138 s. ⟨2,2,3⟩ rank 11 over GF(2) reaches 48 (= 36 + 12) in 12 s; "≤ 47" undecided; over GF(3)
and GF(5) no first solution within 85 s. Glucose with a time limit found nothing; CaDiCaL's binding cannot be
interrupted, so runs were bounded externally.

## II.10 Updated evidence map

Proven impossible (exact, local): mod-2 4- and 5-product rebuilds of Smirnov (8,855; 33,649); mod-3 targeted and
random rebuilds of the 138 (15); symmetric k = 2 (5) and 15 of 60 k = 3 cases (parallel effort); 13 mod-5 random
4-sets (parallel effort); 4 BP pseudo-solution repairs; 8 neighbourhoods of the new 139; 383 absorptions of a 24th
product; cyclic symmetry (proof, parallel effort).

Saturated: basis changes; flips around the 138 and Smirnov; Smirnov's core basin at cap 137 (~10,000 seeds);
mod-7 walks; probabilistic methods (pseudo-solutions); real-valued optimisation from random starts.

Open: other cores (112 unscanned mirror-compatible (8,8) cores; all non-symmetric cores); light non-perfect cores
(363 + 300 generated, unscreened); 24-product schemes and a guided route back to 23 (campaign kit ready); thirds
and other coefficient classes; the remaining k = 3 cases and backbone B (merged kit ready); case split by shape
profile (not started).

## II.11 Kits handed to the 8-core machine

| Kit | What | Size |
| --- | --- | --- |
| `laneB_merged_kit.tgz` | the parallel effort's 338 (8,8) cores through the shape-capped symmetric engine, 3 automatic stages; 105 symmetric k = 3 SAT cases | ~5–7 h |
| `laneB_relax_kit.tgz` | relax walker, 8 configurations × 12 seeds × 1,800 s | ~6 h |
| `laneB2_help_bundle.tgz` | briefing and tools for the parallel effort | — |

## II.12 Additional lessons from Part II

- A run-time estimate must time the failing case and the loaded machine; our first estimates were 5× optimistic.
- Hosts sleep; long runs need sleep disabled and logs with elapsed-time stamps.
- "Distinct" within one tool can mean "different labelling"; classify under the full symmetry group before
  reporting anything as new (E094, E121).
- Hand-built inputs need the same consistency checks as generated ones (E106).
- A guidance signal that rewards the easiest instance of the goal (re-merging a split) defeats itself (E112–E114).

## II.13 Ideas from ancient mathematics (E123–E127)

Asked to look further afield, including ancient knowledge, we mapped ancient ideas to techniques this project had not used.

| Ancient idea | Modern counterpart | Result |
| --- | --- | --- |
| Diophantus: rational points on curves | the 138 lies on a one-parameter family with a fixed zero pattern; can any point of it lose a coefficient? | exact SAT restricted to the pattern with one coefficient forced to zero: 138 of 138 UNSAT over GF(3), GF(5), GF(7) |
| Sunzi's remainder theorem: combine moduli | a rational scheme keeps its pattern modulo every prime that does not divide its coefficients | the same pattern tests across GF(3), GF(5), GF(7) agree: no smaller scheme |
| Babylonian regular numbers (2^a 3^b 5^c) | the next coefficient class beyond powers of two | covered on these patterns by GF(5) and GF(7) |
| Egyptian fractions (1 = 1/2 + 1/3 + 1/6) | one needed product split across three products | 10 consistent cores built (mod 5: 3 + 2 + 1); the mod-5 engine failed calibration, so the null screen is uninformative |

On every known 139 (Smirnov's, Lane A's, the new 139, the new 139b), forcing any two coefficients to zero is UNSAT over GF(3): 38,364 instances. Together: **over GF(3) no scheme with support below 138 has its nonzeros inside the pattern of any known record or near-record scheme; for the 138 the same holds over GF(5) and GF(7).** A 137 must use a zero pattern that is not contained in any of them. The tests take seconds, so they are the cheapest available filter for any future candidate pattern.

## II.14 Rank 22 (E128–E131)

A 22-product scheme at any support would beat the record outright. The minimum is known only to lie between 19 and 23,
and large searches modulo 2 have found nothing. We tried three routes modulo 3, where coefficients like 2 and 1/2 are
visible, each with an explicit calibration.

| Route | What it tests | Calibration | Result |
| --- | --- | --- | --- |
| Guided walker in rank mode (`BASE=22`) | flips, splits and merges between valid schemes, steering toward a mergeable pair at 23 products | the walker descends from 27 to 23 products (E111) | no 22 from five starts in 45 s each; 24 products reach support 121 |
| Exact local rank reduction | can 4 products of a known scheme be rewritten as 3 (no support limit)? | the solver is the one used for every exact result in the project | 216 of 216 UNSAT across six schemes |
| 22-slot planted cores | 27 needed products in 22 slots: two of Smirnov's single slots merged (131 consistent cores) | at loose caps the engine fails even with 23 slots, so those runs are discarded; with the shape cap at cap 145 it finds a 139 in 1 of 6 seeds | 0 of 15 at 22 slots; two cores stop at exactly the same residual in every seed (8 and 9) |

Nothing here is a proof that rank 22 is impossible: the exact tests are local, and the walks are short. The
22-slot cores freezing at fixed residuals suggests that merging two perfect-pairing slots is not how a 22 would be
built, if one exists; non-perfect pairing (several products sharing a needed product) is the more natural place to
look, and is now searchable with signed planting (E102).
