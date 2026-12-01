# Searching for a Sparser Rank-23 Scheme for 3×3 Matrix Multiplication: Methods, Certificates and Negative Results

**Campaign report — version 1.0, 12 October 2026; phase 2 (§10) and merge (§11) added 18 October; phase 3 (§12) added 19 October 2026; phase 4 (§13, rank 22) added 20 October 2026**

## Abstract

We report a computational campaign to find a bilinear scheme for 3×3 matrix multiplication with rank 23 and support (number of nonzero coefficients) at most 137, one below the best scheme in hand (support 138, coefficients in ±2^k, k ∈ [−3, 3]) and two below the best published scheme (Smirnov 2013, support 139, coefficients ±1). The campaign ran entirely on one 8-core desktop and used exact SAT solving over finite fields, flip-graph local search, quality-diversity search, linear and integer programming, symmetry-restricted exact search, and a survey of every published rank-23 scheme we could obtain (17,376 from Heule, Kauers and Seidl, plus six cyclically symmetric decompositions from Ballard, Ikenmeyer, Landsberg and Ryder and five 2025–26 low-addition schemes). No scheme of support ≤ 137 was found and no rank-22 scheme was found. The main positive results are certificates: (i) no rank-23 scheme valid modulo 3 with support ≤ 137 differs from the 138 in at most 5 of its 23 products (all 33,649 five-subsets, and all 8,855 four-subsets also modulo 5); (ii) no scheme of support ≤ 138 (mod 3) differs from Smirnov's 139 in at most 5 products; (iii) the same 4-product rigidity holds for the three best non-Smirnov schemes known (142, 142, 144) and 9–12-product rigidity for the best cyclically symmetric schemes (147, 150, 153). We also measured that the only known improvement in this regime, from the 139 to the 138, changed 19 of 23 products once the two schemes are optimally aligned, which places it far outside the reach of any exact local method available to us. Two algorithmic contributions made the certificates affordable: a Kruskal-uniqueness pre-filter that settles 72–90% of rebuild instances with no solver call, and a span restriction on the SAT encoding that gives a further 2–15×; together they reduced the 5-product sweep from an estimated 208 hours to 5.7 hours. We document every instrument's calibration, including three instruments that failed their positive controls and were therefore not used as evidence, and two inherited tools whose implicit mod-3 assumptions had silently produced empty searches in earlier work.
 Phases 2 and 3 (§10–§12) add a route theorem around Smirnov's 139, a mod-5 five-product certificate, an analytic lower bound of 87 on the support of any rank-23 scheme over any field, and drat-trim-checked DRAT proofs for 102 of 103 sampled certificates.
## 1. Problem statement

### 1.1 The object

A bilinear scheme of rank r for 3×3 matrix multiplication is a set of r products m_t = (Σ_{ij} u_t[ij] a_ij)(Σ_{jk} v_t[jk] b_jk) together with coefficients w_t[ki] such that c_ki = Σ_t w_t[ki] m_t for all i, k. Equivalently, the 9×9×9 matrix multiplication tensor T is written as Σ_{t=1}^{r} u_t ⊗ v_t ⊗ w_t. Validity is 729 polynomial identities (the Brent equations), one per (i, j, k) triple. Throughout we use the coordinates u[3·row+col] of A, v[3·row+col] of B, and w[3·col+row] of C, so that T = Σ A[x,y] B[y,z] C[x,z].

The **support** of a scheme is the number of nonzero entries among the 27·r coefficients. The **rank** is r. The hill `alejandrozu/matrix-multiplication-tensor-3x3` scores lexicographically: rank first (lower is better), then support. It names Laderman's decomposition as the baseline; Laderman's scheme has rank 23 and support 153. Submissions must be exact over the rationals, with integer or small-fraction coefficients (|numerator|, denominator ≤ 10^6).

### 1.2 State of the art at the start

- **Rank.** Rank 23 has been the record since Laderman (1976). Rank ≥ 22 was proven for schemes with integer coefficients in October 2026 (Rudich et al., arXiv 2610.01639); over F_2 the bound is 20. Rank 22 is open.
- **Support.** Smirnov (2013) published a rank-23 scheme with support 139 and coefficients in {−1, 0, 1}. The Heule–Kauers–Seidl collection (2019) contains 17,376 pairwise inequivalent rank-23 schemes over {−1,0,1}, none below 139 as published. A scheme with support **138** (coefficients ±1/8, ±1/4, ±1/2, ±1, ±2, ±4, −8) was in hand at the start of this campaign; the inherited handover attributes it to a report by C. Sharma et al. (30 Sep 2026) reproduced by an earlier lane. Its provenance was not resolved during this campaign and it has not been submitted.
- **Additions.** A parallel literature minimises additions after common-subexpression sharing (60 → 59 → 58 → 56 → 55 → 52 for rank 23, 2025–26). This is a different metric; we checked (§6.8) that none of those schemes is sparse.

### 1.3 Research questions

1. Does a rank-23 scheme with support ≤ 137 exist, and can it be found with one desktop's worth of compute?
2. If not found, what can be *proven* about the neighbourhood of the best known schemes?
3. Which search instruments are informative on this problem, and how is that established?
4. (Secondary) Is a rank-22 scheme reachable by any of the same instruments?

### 1.4 Reduction law and why primes matter

If every coefficient of a rational scheme is a unit modulo a prime p (no p in any numerator or denominator), the scheme reduces modulo p to a valid scheme with the same support. Hence schemes with coefficients ±2^k are visible mod 3 (2 ≡ −1) but invisible mod 2; schemes with thirds are visible mod 5 or 7 but not mod 3. Every mod-p certificate below therefore excludes only the class of rational schemes that are p-adic units; we state this explicitly with every result. Conversely a mod-p solution must be lifted (Hensel lifting plus rational reconstruction, `gfplift.py`) and re-verified exactly before it counts.

## 2. Inherited state and verification

The campaign inherited a handover bundle and three archives from earlier worker lanes. Every scheme file in them was re-verified from first principles (fresh Brent-identity code over exact rationals) and every numerically checkable claim in their documentation was re-run (`VERIFICATION_REPORT.md`). Findings:

- All schemes are valid. The three archives contain one and the same 138, byte-identical, in three packagings; every mod-p file is that scheme reduced.
- The 138's coefficient set has 13 values (±1/8, ±1/4, ±1/2, ±1, ±2, ±4, −8; there is no +8), contrary to one table in the handover.
- The 138's mirror symmetry over Q is a *scaled* symmetry x[mirror(q)] = λ(q)·x[q] with λ = (−2)^k. Because −2 ≡ 1 (mod 3), it is a plain value symmetry only mod 3.
- Two inherited tools were valid only mod 3 and had silently produced empty searches at other primes (§6.1).
- The earlier lanes' results as recorded (and not re-run by us): mod-2 flip graphs seeded from all 17,376 published schemes converge to Smirnov's 139; exact mod-2 SAT certifies that no 4- or 5-product rebuild of Smirnov's 139 reaches 138 (DRAT-checked, 200 cases also in Lean); ~89,640 capped walk starts at cap 137 around the 138 found nothing, ~70% ending exactly one entry short of the 138; 5 of 120 symmetric 9-product exact cases UNSAT.

A retrospective (`RETROSPECTIVE.md`) noted two process issues that shaped this campaign: the inherited goal had been set as binary (137 or nothing) against the literature's 138 rather than against the hill's 153 baseline, so a 15-point improvement had been treated as failure; and rank had been frozen at 23 by inheritance rather than by decision.

### 2.1 The earlier lanes' record in full
The table below is the complete list of prior efforts as reconstructed from `HANDOVER.md`, the mm3x3 package README and the Lane B reports (`LANE_B_REPORT.md`), with our verification status for each. P13 is stated in the inherited README as earlier work "not packaged here" and could not be verified from the archives.

| # | Who | What | Result | Verified by us |
|---|---|---|---|---|
| P1 | Earlier workers (mod-2 lane) | Mod-2 flip-graph walks, annealing, parallel tempering; seeds from all 17,376 published schemes | Everything converged to Smirnov's 139; best other families 140/141 | Not re-run (reported in handover) |
| P2 | Earlier workers (mod-2 lane) | Exact SAT mod 2 around Smirnov's 139 | All 8,855 four-product and all 33,649 five-product rebuilds impossible at 138 (DRAT-certified; 200 checked in Lean) | Not re-run |
| P3 | Earlier workers | Unconstrained mod-3 walks | Floor 139 near Smirnov | Not re-run |
| P4 | Lane A | Mod-3 walk with Smirnov's 81 core entries planted + support cap (walk3) | **Found the 138** (handover: reproduced from C. Sharma et al., Sep 30 2026) | Yes: 138 exact over Q |
| P5 | Lane A | Capped walks around the 138 at cap 137 (wipe 9–21 products); one core product unplanted; Smirnov's core in 9 other bases | 0/2,400; 0/540; 0 hits (540 runs each) | Not re-run |
| P6 | Lane A | Mod-5 capped walk | Too weak from scratch; 0/800 around the 138 at cap 137 | Not re-run |
| P7 | Lane A | Exact mod-3 SAT: 5 random 4-product sets; self-mirror slots + any 1 mirrored pair | No 137; the 10 one-pair cases proven | Partly: we later did all 8,855 (row 6 below) |
| P8 | Lane A | Exact assembly from aligned parts (CP-SAT), 95-part library | Optimum 138 (proven); library too uniform | Not re-run |
| P9 | Earlier workers | Continuous deformation, real random starts, cyclic/transpose symmetry classes, CP-SAT, crossover, plain global SAT | All failed | Not re-run |
| P10 | mm3x3 package | Mode C (symmetric) 34,380 + mode D 55,260 cap-137 walk starts, ~41 h on 16 threads | 0 hits; ~70% end 1 identity short = the 138 minus one entry (identity 115) | Yes: counts and near-miss reproduced |
| P11 | mm3x3 package | Mode E: ban one mirror orbit of the 138's entries | Even cap 138 drops to 0/30, so the walk funnels only into the 138 | Yes |
| P12 | mm3x3 package | Exact symmetric SAT proof: 3 self-mirror + 3 of 10 mirrored pairs (120 cases) | 5/120 done, all UNSAT (3.3–14.8 h each); 115 open | Yes: logs agree |
| P13 | mm3x3 package (not packaged) | GL(3,3)^3 gauge-orbit scan; ~20,300 alternative cores; hypergraph/SDP relaxations; continuation from 4,812 published schemes | 138 minimal in its orbit; nothing below 139 | No: data not in archives |
| P14 | Lane B (both sessions) | Shape cap MAXSHAPE=3 | Hit rate on the 138 rises from 3/10 to 7–8/10 | Yes |
| P15 | Lane B | 565 mirror-compatible core orbits (287 scanned); 6,000 shape-capped seeds in Smirnov's basin; cyclic Z3 cores (44 orbits) | No other core reaches Smirnov's results; no 137 | Core count yes; runs not re-run |
| P16 | Lane B | Symmetric SAT k=3 backbones; GF(5) m=4 on 13 random sets | Backbone B UNSAT; backbone A 15/60 uncapped; GF(5) sets UNSAT | Partly (GF(5) spot checks reproduced) |
| P17 | Lane B | Proven structural laws: single-sided GL3(F3) sweep minimal at 138; cyclic schemes have support ≡ 0 mod 3 | Proven (exhaustive / counting) | Sweep yes |

## 3. Methodological conventions

Four rules were applied to every experiment and are the reason the negative results below carry weight.

1. **Pre-registration.** Before any sweep, a `PREREG_*.md` file fixed the question, the instance set, solver limits, calibration gates, stop rules and the interpretation of each outcome, and was saved as an artifact. Amendments were appended and dated before any changed run was launched (e.g. `PREREG_nbhd_6to12.md`, `PREREG_cyclic.md`).
2. **Calibration before trusting silence.** Every instrument had to reproduce a known answer before its negative results were accepted: rebuild a scheme back to its own support (gate A), return UNSAT on instances independently known to be UNSAT (gate B), and, from the 139-neighbourhood sweep onward, recover a *known improvement* (gate C: a scheme deliberately worsened by one support-raising flip must be rebuilt to a lower support). Instruments that failed gate C were not used as evidence (§6.6, §6.7, §6.9).
3. **Timeouts are unresolved, never UNSAT.** Conflict-limit and wall-limit hits were logged as LIMIT/TIMEOUT and either finished in a declared resumption launch (`LAUNCHES.md` in each run folder) or reported as incomplete.
4. **Novelty test for any candidate.** The canonical fingerprint is the multiset of rank-one product tensors (invariant to product order and per-product rescaling), compared against the known schemes' orbits under the 1,296-element monomial symmetry group; a core-class comparison under the same group is applied to new schemes (`classify_cores.py`).

All long runs executed as detached processes writing append-only JSON logs to a per-run folder on the user's disk (`Documents\mm3x3-sweeps\<run>\`), resumable from the log, pausable with a `STOP` file.

## 4. Instruments

### 4.1 Exact rebuild SAT (mod p)
Given a valid scheme mod p, fix 23−m of its products and ask whether the remaining m can be rebuilt so that all 729 identities hold mod p with total support ≤ budget. Encoding (inherited `gf3lns.py`/`gfplns.py`): one-hot ternary (p-ary) coefficients, a mod-p counter per identity over the freed products, and a sequential-counter cardinality constraint on support. Solver: CaDiCaL 1.5.3 via PySAT. We added:
- **Loss-free symmetry breaking** (`gf3lns_sb.py`): first nonzero of U and of V in each freed product is 1 (per-product rescaling gauge), and freed products are sorted by the position of their first nonzero U entry (they form an unordered set). Validated against the unmodified solver (identical results; 1.2–6× faster).
- **Scaled-mirror symmetric variant** (`gfpbbsym.py`): enforces x[mirror(q)] = λ(q)·x[q] over mirror-closed freed sets at any prime; the first exact solver in the corpus combining p ≠ 3 with the symmetry.
- **Kruskal pre-filter.** If the k-ranks of the freed products' U, V and W factor matrices satisfy k_U + k_V + k_W ≥ 2m + 2, Kruskal's theorem gives a unique rank-m decomposition of their sum, so no rebuild can change support: the instance is UNSAT at budget−1 with no solver call. Computed by exhaustive k-rank over GF(3) in microseconds. Audited empirically: every Kruskal-certified instance we also ran through the solver returned UNSAT (6/6, 6/6, 6/6, 2/2 across runs).
- **Span restriction** (`gf3lns_span.py`): if a flattening of the freed products' summed tensor has rank m, every rebuilt factor in that slot lies in its m-dimensional column space (3^m candidates instead of 3^9). Encoded as x = Σ c_q b_q (mod 3) with mod-3 counters. Sound (necessary condition). Measured gain 2.5× mean, 10–15× when two slots are restricted.
- **Conflict-budget worker** (`m4worker.py`, `span_worker.py`, `m5worker.py`): one instance per process, so solver crashes cannot take down a sweep.

Solver backends were benchmarked in isolated processes (`bench_sat.py`): glucose4 was 12% faster than cadical153; kissat 4.0.4 and CaDiCaL 3.0 crash with an access violation in this Windows PySAT build. Parallel throughput saturates at 6 workers on the 8-core machine (472 → 1,316 instances/h from 1 to 6 workers; no gain at 8).

### 4.2 Flip-graph walker over GF(3) (`flipgf3.c`)
A rank-preserving flip (two products sharing a factor up to scale exchange a multiple of their other factors), a rank-reducing merge (two products sharing two factors), and a rank-raising plus move, over GF(3), with every state an exact valid scheme. Phase A reduces rank from any start (e.g. the 27-product schoolbook scheme) to a target; phase B anneals support at fixed rank with periodic basis descent over GL_3(F_3) (11,232 matrices per side) and allows excursions to rank+1 that must return within L steps. A CHECK mode re-verifies all 729 identities after every move; it never fired. Instrument bugs found and fixed during development: Laderman's scheme has zero factor-sharing pairs mod 3 and is an isolated vertex (a walker started there never moves); random flip-partner sampling failed ~28% of steps and firing plus-moves on failure pinned the rank at the ceiling (fixed by exact enumeration of sharing pairs). A general-prime version (`flipgfp.c`) exists; at p = 5 proportional factors are too rare for rank reduction from scratch (§6.9).

### 4.3 Core classifier (`classify_cores.py`)
For a mod-3 scheme, the *core* is the set of products that compute each of the 27 needed terms a_ij b_jk c_ki. If every needed term is covered by exactly one product (perfect pairing), the assignment of needed cells to products is canonicalised under the 1,296-element monomial group and used as a class key; otherwise the cell-multiplicity profile is the key. Calibrated: Smirnov's 139, the 138 and the flip-graph 143 fall in one class; Laderman is non-perfect ({1: 23, 3: 4}).

### 4.4 MAP-Elites driver (`mapelites.py`)
An archive with one cell per core class holding its lowest-support valid scheme; parents drawn uniformly over cells; mutation = one flip-graph walk (300k annealing steps with basis descent); both the walk's best and final states are offered to the archive; any support ≤ 137 or rank < 23 stops the run.

### 4.5 Column generation (`price.c`, `recomb_mip.py`)
Exact pricing over all 9,841² ≈ 97M sign-normalised (u, v) pairs in {−1,0,1}^9, choosing w entrywise (w_k = sign(g_k) where |g_k| exceeds the per-entry cost), in 3–6 s on 3 cores; LP master in HiGHS; exact 0/1 integer programs over product pools.

### 4.6 Cyclic-subspace exact solver (`cyc3sat.py`, `symdescent.py`)
Schemes invariant under (u, v, w) → (v, w, u) (which is the cyclic symmetry of the trace form in our coordinates, with no index permutation): F cube products (u,u,u) and K = (23−F)/3 orbits; support ≡ 0 (mod 3). Same encoding as 4.1 with shared variables, gauge symmetry breaking per orbit, and planting of any subset of generators. Soundness verified by planting a known cyclic scheme (SAT in 1.5 s, exact over Z).

### 4.7 Verification pipeline (`verify_candidate.py`, `gfplift.py`, exact checkers)
mod-p validity → Hensel lift → rational reconstruction → all 729 identities over Q → coefficient bounds → hill submission format → novelty test (§3.4).

## 5. Figures

![Figure 1]({{artifact:art_b70467f9-304b-449b-87a4-50a2c2de74c8}})

**Figure 1. The support landscape.** (a) Supports of the 17,376 published rank-23 schemes as published (grey) and after the best of 10 random-restart GL_3(F_3) basis descents mod 3 (blue outline); the campaign's 138 and Smirnov's 139 are marked. No published scheme is below 139. (b) The 134 core classes discovered by the MAP-Elites archive, ranked by the best support found in each; only Smirnov's class reaches below 142. n = 17,376 schemes in (a); 134 cells in (b).

![Figure 2]({{artifact:art_47c62857-d6fe-4f40-b63e-d7ad2c0369fc}})

**Figure 2. Local-optimality certificates.** Each bar is one exhaustive sweep: every subset of the stated size of a scheme's products was rebuilt by exact SAT (after the Kruskal filter) at budget support−1 (support−3 for cyclic schemes). Dark bars: 100% UNSAT. Light bars: some instances hit the 1 h limit and are reported as unresolved. The mod-2 rows for Smirnov's 139 are the earlier lanes' results as recorded, not re-run here.

![Figure 3]({{artifact:art_1e87cf3a-2f66-41ed-9453-c76909f1794b}})

**Figure 3. Cost reduction of exact sweeps.** (a) Share of rebuild instances settled by Kruskal's uniqueness theorem without any solver call, for four sweeps. (b) Wall time of the 5-product rebuild of the 138 on 6 workers: pre-run estimate without filters versus measured time with the Kruskal filter and span restriction.

![Figure 4]({{artifact:art_ac50b339-c4be-42ec-a402-70beff6c0d4f}})

**Figure 4. Step size versus reach.** Products changed in a single move: the only known improvement in this regime (Smirnov's 139 → the 138, optimally aligned over 663,552 signed-monomial symmetries) changed 19 of 23 products. Exhaustive certificates cover 5; unconstrained exact SAT finds a known improvement up to 7 freed products; the cyclic-subspace solver reaches 12.

![Figure 5]({{artifact:art_0ec1b1f1-6005-460e-8ea2-b7257313fa30}})

**Figure 5. Per-instance solver time** (log scale; one point per instance, bar = median) for five exhaustive sweeps. Mod 5 costs about 5× mod 3; with the span restriction, 5-product instances cost about as much as unrestricted 4-product ones.

![Figure 6]({{artifact:art_2662d74c-2891-4e05-9f6e-7758cdf4a756}})

**Figure 6. All efforts by best support reached**, including the earlier worker lanes (light blue) and reference schemes (grey). The dotted line is the target. The red row marks the exhaustive certificates: within 5 product changes of the 138 nothing better exists (mod 3).

## 6. Experiments

Each subsection gives: question, method, pre-registration, calibration, result, interpretation, and what the result does not exclude. Cost figures are solver CPU-hours unless stated.

### 6.1 Tool audit and the mod-3 trap (inherited tools)
**Question.** Are the inherited negative results at primes other than 3 trustworthy?
**Method.** Re-derive the two assumptions baked into the walkers: all-ones core planting and the naive value mirror.
**Result.** Both are valid only mod 3. At the 81 core positions the 138's values are all 1 mod 3 but only 49/81 at p = 5, 7, 11, 13; the mirror multiplier λ = (−2)^k is 1 only at p = 3. A 2×2 experiment (`MOD7_CORRECTION.md`) separated instrument from result: with the naive encoding at p = 7, a repair task that wipes 14 of 23 products of the 138 succeeds 0/20; with the corrected encoding 20/20. The recorded "mod-7 walk negative, dropped" rests on a search space that provably excluded its target.
**Interpretation.** Two silent empty-search-space failures with one cause. Rule adopted: unit-test every inherited tool on a new prime before trusting it.

### 6.2 Scaled-mirror exact SAT at p = 5 and p = 7 (`ATTEMPT_137_pNE3.md`)
**Question.** Does a mirror-symmetric 137 exist that is invisible mod 3 (coefficients involving 3 or 1/3)?
**Calibration.** At p = 3 reproduces the inherited symmetric solver exactly (SAT 138 / UNSAT 137 on pair (18,21)); recovers the 138 at p = 5 (2 s) and p = 7 (33 s).
**Result.** k = 1 (self-mirror products plus any one mirrored pair, uncapped): 20/20 UNSAT at budget 137 across p = 5 and p = 7, 299 s total. k = 2 at p = 5: 3 UNSAT, 42 timeouts at a 7-minute bound (unresolved).
**Interpretation.** The first exact 137-exclusions outside mod 3; they close the k = 1 symmetric neighbourhood at those primes. Caveat (gauge): these exclude schemes symmetric under the specific involution and λ inherited from the 138; on the W factor of self-mirror products λ is gauge-invariant, so a 137 symmetric under a different multiplier there is not excluded. The clean fix (λ as variables on those positions) was identified but not implemented.

### 6.3 Exhaustive 4-product rebuilds of the 138, mod 3 and mod 5 (`RESULT_m4_exhaustive.md`, `RESULT_m4_p5_exhaustive.md`)
**Question.** Is there a 137 that agrees with the 138 on at least 19 of its 23 rank-one terms?
**Method.** All C(23,4) = 8,855 four-subsets, reduced to 4,465 orbit representatives under the (scaled) mirror, which was verified to be a tensor symmetry fixing the 138 at each prime; independent coverage check 8,855/8,855. Symmetry-broken exact SAT at budget 137. Phase ordering put the 780 representatives containing the near-miss slot 2 first.
**Calibration.** 5/5 random four-sets SAT at budget 138 at every launch; 6/6 SAT at 138 and 16/16 UNSAT at 137 before the mod-3 sweep.
**Result.** Mod 3: 4,465/4,465 UNSAT; median 18.3 s, max 46.4 s; 23.7 CPU-h. Mod 5: 4,465/4,465 UNSAT; median 68.9 s, max 659 s; 112 CPU-h (estimate had been 79); launch 1 hit its 16 h deadline at 4,431 and a declared resumption finished the last 34.
**Interpretation.** No rational 137 whose coefficients are 3-adic units (this includes all ±2^k schemes) agrees with the 138 on 19 terms mod 3; likewise for 5-adic units (which include thirds) mod 5. A 137 within 4 terms of the 138 would need coefficients non-unit at both 3 and 5 (e.g. 1/15).

### 6.4 Core-free flip-graph search (`FLIPGRAPH_RESULTS.md`)
**Question.** Does an unbiased search, without Smirnov's planted core or any imposed symmetry, find sparse schemes elsewhere?
**Calibration.** Basis descent reproduces the project's own sweep (313 → 250 → 204 → 169); basis hopping recovers scrambled Smirnov (320 → 139) and the scrambled 138 (315 → 138) in 400/400 restarts. **The walker could not reach 139 or 138 from a cold start**: its best local minima (143, 144) survived 30M-step annealing, 400 basis restarts and ~100 exact 4-product rebuilds. This is a failed calibration for the purpose "find the known optimum", and we treat its negative results as weak.
**Result.** From the schoolbook scheme, 16/28 seeds reached rank 23 unaided; best supports 143, 144, 147, 148, …; 10/16 beat Laderman's 153. The 143 is exact over Q with ±1 coefficients (`scheme143_pm1_flipgraph.txt`), and its core is Smirnov's core up to the 1,296 group. Planting it in a capped walk gave 13 schemes at 139, all with Smirnov's fingerprint.
**Interpretation.** Unbiased walks gravitate to Smirnov's structure; the earlier lanes' anchoring on it was natural, not an artefact.

### 6.5 Population of walks, core classification, planting (`RESULT_population.md`, `PREREG_population.md`)
**Method.** 70 walks from the schoolbook scheme (4M rank-reduction steps, 2M annealing steps, basis descent every 20k); classify every rank-23 result's core; plant each non-Smirnov perfect-pairing core in the capped walker.
**Result.** 47/70 reached rank 23; supports 143–177. 25 have perfect-pairing cores in 8 classes under the 1,296 group, all with the block profile {1: 19, 2: 4} (19 single-term products, 4 pair products), the same shape as Smirnov's core. Seven classes (C01–C07) are new, starting at 144, 151, 156, 157, 160, 160, 162; none improved under planting or under 50 minutes of random exact 4-product rebuilds (213–281 sets each).
**Instrument finding.** The inherited capped planting walker works only on Smirnov's core: for C02/C05/C07 it fails even at caps of 170–180 although completions at 151/160/162 exist (only C02 received a 10× longer run, also 0 hits). Consequence: every earlier "planting core X reaches 139" result tested only Smirnov-shaped cores.
**Overlap.** C01–C07 are not among Lane B's 565 enumerated mirror-compatible core types (checked by canonical form; C00 = Lane B's A_419 = Smirnov's core). Whether they were among an unshipped screen of ~20,300 cores cannot be checked.

### 6.6 Exhaustive 4-product rebuild of the C01 144 (`PREREG_m4_C01.md`)
**Result.** All 8,855 four-subsets UNSAT at budget 143 (symmetry-broken SAT, no orbit reduction), 33.4 CPU-h, 7 h on 5 workers; gate 5/5 SAT at 144. A non-Smirnov core does not descend locally either.

### 6.7 Three "different" formulations from the user's suggestion list (`RESULT_new_methods.md`)
- **Column generation.** Exact pricing works (reduced costs match independent recomputation; exact minimum below the best of 300k samples; planted optimum recovered). The LP relaxations are vacuous: the rank LP has value exactly 1 because T is the average of 64 full ±1 sign products, and the support LP is ≤ 27. Price-and-branch over 1,523 generated columns returns Smirnov's 139 using his own 23 columns.
- **Recombination MIP** over the 17,496 images of Smirnov's products under the 1,296 group: HiGHS found no feasible solution at budget 139 in 900 s although the pool contains the 139 — **failed calibration; not used.** (Overlap audit: this repeats an earlier lane's exact-assembly result, "138 optimal over a 95-part library".)
- **Rank-22 flip walks mod 5.** From the schoolbook scheme the walker cannot reduce rank at p = 5 (proportional factors are too rare) — failed calibration. From rank-23 starts it works weakly (rank 24 → 23 recovered on one non-trivial seed). 45 seeds × 10M steps from Smirnov mod 5 and the 138 mod 5: no rank 22.

### 6.8 Speed-ups and the 5-product rebuild of the 138 (`OPTIMIZATION.md`, `RESULT_m5_138.md`)
**Profiling.** In the C01 sweep, 85–95% of each instance was SAT search; process start-up 4.3%; a reused incremental solver gained 6%; backend choice ≤ 12%; parallel throughput saturates at 6 workers.
**Kruskal pre-filter.** Certifies 7,974/8,855 four-subsets of the 138 (90.1%), 7,423/8,855 of C01 (83.8%, which had consumed 29.2 of the 33.4 CPU-h), 27,538/33,649 five-subsets of the 138 (81.8%), 25,516/33,649 of Smirnov's 139 (75.8%). Uncertified subsets are dominated by k-rank profile (1, m, m): two freed products share a factor up to scale — exactly where flips act.
**Span restriction.** 7/7 SAT at current support with valid schemes; 4/4 agreement with the unrestricted solver on known UNSAT; on 6 five-product instances at budget 137: 53 s mean versus 133 s.
**Result (5-product rebuild of the 138, mod 3, budget 137).** 27,538 subsets UNSAT by Kruskal; the remaining 6,111 are closed under the mirror and reduce to 3,066 representatives, all UNSAT by SAT; 0 limits. Gates: 5/5 valid 138 at budget 138; 6/6 Kruskal-certified subsets UNSAT at 137 by the solver. 33.4 CPU-h; 5.72 h wall on 6 workers (median 16 s, max 791 s per instance) against a pre-run estimate of ~208 h without filters.
**Interpretation.** No rank-23 scheme valid mod 3 with support ≤ 137 differs from the 138 in at most 5 products. Together with 6.3 the 138 is locally optimal to radius 5 mod 3 and radius 4 mod 5.

### 6.9 Idea 0: product distance and the neighbourhood of Smirnov's 139 (`RESULT_idea0_smirnov_neighbourhood.md`)
**Question.** How large was the only known improving step, and does any 138 lie near the 139?
**Distance.** Over all 663,552 signed-monomial alignments (signed permutations in each slot, cyclic shifts, transposition), the 139 and the 138 share at most 4 of 23 products as rank-one tensors mod 3: product distance 19. Controls: Smirnov aligned with itself scores 23/23; transformed copies remain valid. Caveat: monomial alignments only, not all of GL_3(F_3)^3.
**Sweeps (mod 3, budget 138).** All 8,855 four-subsets UNSAT (7,613 Kruskal + 1,242 SAT, 0.9 CPU-h); all 33,649 five-subsets UNSAT (25,516 Kruskal + 8,133 SAT, 77.3 CPU-h; one 1800 s timeout resolved UNSAT in a declared resumption, 899 s). Gate C (positive control): the 138 with one support-raising flip (support 142) was rebuilt to 141 at budget 141 and to 138 at budget 138. 13.3 h wall.
**Interpretation.** The last known improvement reworked ~19 products. Exhaustive 4–5-product neighbourhoods certify local optimality but are structurally the wrong size to *find* improvements; both best-known schemes are locally optimal to radius 5 mod 3.

### 6.10 Idea 2: structured 6–12-product neighbourhoods (`RESULT_idea2_neighbourhoods.md`)
**Method.** 28 neighbourhoods of the 138 built from its structure (products touching one coordinate of A, B or C; flip clusters; unions of its four three-way-cancellation triples; mirror closures), sizes 6–12, mirror-orbit reduced; 5 Kruskal-UNSAT; none coincides with the earlier lanes' 120 symmetric cases.
**Instrument limit (measured with the flip positive control at budget 141).** Unconstrained exact SAT finds the known improvement at 6 freed products (338 s) and 7 (421 s) but not at 8, 9, 10 (30 min) or 12 (3 h). Launch 1 stopped on its pre-registered gate-C failure; amendment 1 restricted launch 2 to the 10 neighbourhoods of size 6–7 with a size-matched control (passed).
**Result.** All 10 hit the 3 h limit: inconclusive (no 137 found, none excluded). The 13 neighbourhoods of size 8–12 were not run because the instrument fails its control there.

### 6.11 Idea 5: MAP-Elites over core classes (`RESULT_idea5_mapelites.md`, `PREREG_mapelites.md`)
**Launch 1 (8 h, 17,962 mutations).** Seeds: the 47 population schemes, the 138, Smirnov's 139. Final archive 115 cells: 21 perfect-pairing classes (8 seeded, 13 new; 19 of 21 not in Lane B's 565 — matches computed as A_419 for Smirnov's class and A_538 for one other) and 94 non-perfect cells. Within-class improvements 156 → 147, 169 → 151, 163 → 153, 178 → 163, 160 → 155. Best non-Smirnov: 144 (C01, never improved).
**Launch 2 (8 h, 17,004 mutations).** Archive merged with the best scheme of each of the 28 census classes (§6.12); gate: both 142s present as elites. 16 within-cell improvements, 16 new cells (134 total); the top of the archive (138; 142; 142; 144) did not move.
**Interpretation.** Diversity preservation keeps weak classes alive and improves them, but every class's floor coincides with a scheme that exact search proves 4-product (138/139: 5-product) optimal.

### 6.12 Census of the Heule–Kauers–Seidl collection (`RESULT_hks_census.md`)
**Method.** All 17,376 `.exp` files downloaded (saved as `hks_3x3_rank23_collection.tgz`); each parsed, verified exactly over Z, given 10 random-restart basis descents mod 3, and core-classified.
**Result.** All exact; the basis change lowers support for 7,044 (mean 159.3 → 158.2); support histogram ≤ 146: 139 ×3, 140 ×3, 141 ×5, 142 ×11, 143 ×15, 144 ×39, 145 ×70, 146 ×109. 28 core cells (15 perfect-pairing, holding 14,133 schemes); Smirnov's class holds 9,531 schemes, best 139. **Best outside Smirnov's class: 142, twice** (a non-perfect cell, `12a3b2djm4n/i49w199c23ci-000`; the C01 class, `14a2b2dj4n/i8w187c467g-000`). Exhaustive 4-product rebuilds of both 142s at budget 141: all 8,855 UNSAT each (655 and 1,438 SAT instances after Kruskal; gates A/B/C passed; 27 min each on 3 workers).

### 6.13 The 2025–26 low-addition schemes (`RESULT_addition_papers.md`)
Parsed from the papers' own listings or verification code (the 52-addition scheme composed with its three Karstadt–Schwartz basis-change matrices). All five exact over Z with coefficients in {−1,0,1}. Supports 149 (52 additions, Nielsen), 152 (60, Stapleton), 175 (56, Sun), 175 (58, Perminov), 177 (55, Karunaratne & Idamekorala); after basis change 148, 147, 153, 153, 155. All fall in known core classes with better representatives. Low addition count comes from sharing, not sparsity.

### 6.14 Cyclic-subspace exact search (`RESULT_cyclic.md`, `PREREG_cyclic.md`)
**Instrument checks.** Encoder sound (planted BILR 147 → SAT 1.5 s, exact over Z). Fully global solve fails its control (cannot find the known 147/150/153/201 in 30 min at any shape F = 2, 5, 8, 11) and is not used. Partial rebuilds: 3 orbits (9 products) of the 147 → SAT 30 s; 2 cubes + 3 orbits (11 products) → SAT 66 s; 5 orbits → TIMEOUT; negative control 3 orbits at budget 144 → UNSAT 401 s.
**Positive data.** Six exact cyclic schemes from BILR (arXiv 1801.00843): supports 147, 150, 153, 186, 186, 201, all ±1. None of the 17,376 HKS schemes is cyclic as written.
**Result (every k-generator subset at budget support − 3).** 147: k = 3, 84/84 UNSAT; k = 4, 118/126 UNSAT, 8 timeouts (1 h). 150: k = 3, 84/84 UNSAT; k = 4, 93+ UNSAT, 13+ timeouts at the time of writing. 153: k = 3, 163/165 UNSAT, 2 timeouts. No improvement; the chain for the remaining levels (153 k = 4, 186, 201) continues on disk.
**Interpretation.** Exact methods reach 12-product changes in this subspace (versus 7 unconstrained), and the best cyclic schemes are rigid at that scale. Any cyclic scheme ≤ 138 would be new; none appeared.

## 7. Synthesis

### 7.1 What is proven
Let "mod-p certificate" mean: no rank-23 scheme valid modulo p with the stated support bound exists in the stated neighbourhood; by the reduction law this excludes every rational scheme with p-adic-unit coefficients there.

| Scheme | Neighbourhood | Bound | Modulus | Status |
|---|---|---|---|---|
| the 138 | ≤ 4 products rebuilt | ≤ 137 | 3 and 5 | proven (all 8,855 subsets via 4,465 mirror-orbit representatives, each prime) |
| the 138 | ≤ 5 products rebuilt | ≤ 137 | 3 **and 5** | proven (33,649/33,649 at each prime; mod 5 in phase 2) |
| Smirnov 139 ↔ the 138 | any scheme keeping ≥ 20 Smirnov products + 1 product of the 138 | any support | 3 | proven impossible (21,660/21,660; phase 2) |
| the 138 | 4 structured 6-product neighbourhoods | ≤ 137 | 3 | proven (phase 2) |
| the 138 | self-mirror + 1 mirrored pair, symmetric | ≤ 137 | 5 and 7 | proven (20/20), gauge caveat |
| Smirnov 139 | ≤ 5 products rebuilt | ≤ 138 | 3 | proven (33,649/33,649); mod 2 by earlier lanes |
| C01 144; published 142 ×2 | ≤ 4 products rebuilt | support − 1 | 3 | proven |
| cyclic 147 | any 3 generators (9+ products) | 144 | 3 | proven (84/84); 4 generators 118/126 |
| cyclic 150, 153 | any 3 generators | support − 3 | 3 | 84/84; 163/165 (2 timeouts) |
| cyclic 150 | any 4 generators | 147 | 3 | in progress: 94 UNSAT, 16 timeouts of 126 at archive time |

### 7.2 What is observed but not proven
- Every objective-driven search (flip graphs mod 2 and mod 3, capped walks, MAP-Elites) ends in Smirnov's core class, whose floor is the 138; every other core class floors at ≥ 142 (134 classes seen; 19 of our 21 perfect classes are absent from the earlier 565-class enumeration).
- The 139 → 138 step changed 19 of 23 products. Improving steps in this regime appear to be large; exact local methods reach 5–12.
- 6–7-product structured neighbourhoods of the 138 are unresolved (10/10 timeouts at 3 h).
- No rank-22 scheme was found by 450M mod-5 flip steps from rank-23 starts (weak evidence: the instrument's calibration was marginal).

### 7.3 What was not covered
- Schemes whose coefficients involve 3 (or 1/3) beyond 4 product changes of the 138 (a mod-5 five-product sweep was estimated at 1–2 days and not run).
- Coefficients non-unit at both 3 and 5 (e.g. 1/15) within 4 products (would need mod 7; a p = 7 instance ran ~16× slower than p = 5).
- Changes of 6 or more products outside the structured families; a 137 far from every known scheme.
- The 115 open symmetric 9-product cases and the 42 open k = 2 p = 5 cases from earlier work.
- Idea 7 of the user's list (evolving search operators): judged to need far more compute than one desktop.

### 7.4 Instrument scorecard
| Instrument | Calibration outcome | Used as evidence? |
|---|---|---|
| Exact rebuild SAT (≤ 5 products; ≤ 7 with a known target) | passed (gates A, B, C) | yes |
| Exact rebuild SAT, 8–12 products unconstrained | **failed** gate C | no |
| Scaled-mirror SAT at p = 5, 7 | passed (recovers the 138) | yes, with gauge caveat |
| Kruskal pre-filter | theorem; audited empirically | yes |
| Span restriction | passed (7/7 SAT, 4/4 UNSAT agreement) | yes |
| Flip-graph walker (mod 3) | validity perfect; **cannot reach 139/138 from a cold start** | weak |
| Flip-graph walker (mod 5), rank reduction | **failed** from schoolbook; marginal from rank 23 | weak |
| Capped planting walker (inherited) | works only on Smirnov's core | not for other cores |
| Column-generation LP | pricing passed; relaxation vacuous | no (vacuous) |
| Recombination MIP | **failed** gate (cannot find the known 139) | no |
| Cyclic global solve | **failed** control | no |
| Cyclic partial rebuilds (≤ 4 generators) | passed | yes |
| Core classifier | passed on 4 reference schemes | yes |

### 7.5 Failures and corrections made during the campaign
- Two inherited tools were valid only mod 3 (silent empty searches); corrected and documented (`MOD7_CORRECTION.md`).
- Two of this campaign's experiments repeated ideas the handover had already recorded as failed (recombination ≈ earlier exact assembly; column-generation LP ≈ earlier convex relaxations); recorded in `OVERLAP_AUDIT.md` with the rule "check the handover's tried-list before every new experiment".
- Reporting errors caught by review and corrected in the artifacts: a claim that three cores had received 10× longer runs when only one had; a Lane B core filename written from memory rather than computed (the computed match agreed); a missing author attribution on one paper.
- Process: the first launch of the MAP-Elites watcher and the first mod-5 rank-22 walkers died with their launching shell and had to be relaunched detached; a watcher stop condition matched calibration files rather than real hits and was fixed.

### 7.6 Recommendations
1. **Submit to the hill.** Smirnov's 139 (+14 over the 153 baseline) is public, citable and validated (`mm3x3_ready_to_submit.tar.gz`); submit it now. Submit the 138 (+15) once its attribution to the C. Sharma et al. report is settled.
2. **If more compute becomes available**, the informative next steps are, in order: the mod-5 five-product sweep of the 138 (1–2 days on 8 cores); the 6–7-product structured neighbourhoods with 24 h limits; a mod-7 four-product sweep; finishing the earlier lanes' 115 symmetric cases with the Kruskal filter and span restriction applied.
3. **Methodologically**, the two cheap filters (Kruskal uniqueness, span restriction) apply to any exact neighbourhood search over tensor decompositions and should be used by default; so should flip-based positive controls for every neighbourhood instrument.

### 7.7 Disposition of the eight-idea programme
Midway through the campaign the user supplied an eight-point programme (ideas 0–7) with the suggested order 0 → 4 → 3 → 1 → 2 → 5 → 6 → 7. Under the standing overlap rule each idea was first checked against the inherited record; the disposition was:

| Idea | Content | Disposition |
|---|---|---|
| 0 | Product distance 139↔138; 5-product sweep around the 139 mod 3 at budget 138 as the missing positive control | **Run** (§6.9). Distance 19; sweep all UNSAT; gate C passed on a flip-worsened 138. |
| 1 | Min-conflicts / MaxSAT search with the support cap as a hard constraint, minimising violated Brent identities | **Already in the record**: the inherited walk3/walk5/mode-C/mode-D walkers are exactly WalkSAT over GF(3) with a hard cap; ~89,640 cap-137 starts (~41 h) ended 70% of the time one identity short, at the 138 minus one entry (P5, P10, P11). Not repeated. |
| 2 | Structured ("relatedness") neighbourhoods of 6–12 products | **Run** (§6.10). 28 neighbourhoods designed, 5 removed by Kruskal, 10 of size 6–7 run (all timeouts); the 8–12 set not run because the instrument fails gate C at that size. |
| 3 | Jacobian rank of the 729 identities at the 138 and 139 (local rigidity), then Gröbner-basis support minimisation along any remaining family | **Already in the record**: handover fact 8 reports the zero-preserving deformation space (1 direction at the 138, 3 at Smirnov's), and the inherited continuation/deformation experiments (P9) failed; the single-sided GL3(F3) basis sweep (P17) proves the 138 basis-minimal. Not repeated. |
| 4 | Symmetry parity laws (support mod |G| determined by self-mapped products) to choose targets; add parity constraints to symmetric SAT | **Already in the record**: handover fact 5 (a mirror-symmetric 137 needs an odd count on the 9 fixed positions, hence must change slots 0, 2 or 22, which P7/P12 already free) and the cyclic law support ≡ 0 mod 3 (P17; used in §6.14 to set cyclic budgets at support − 3). Not repeated as a separate experiment. |
| 5 | Quality-diversity (MAP-Elites) over core classes | **Run** (§6.11), two launches, 134 classes, no improvement at the top. |
| 6 | Exact assembly from a library built from all 17,376 published schemes | **Run in modified form** (§6.12): the collection was downloaded and censused mod 3; its class-best schemes were merged into the MAP-Elites archive and the two 142s were certified 4-product rigid. The full million-part exact-cover assembly was not attempted after the recombination MIP (§6.7) failed its gate on a 17,496-part library (and the earlier P8 assembly had already proven 138 optimal over its library). |
| 7 | Evolving the search programs themselves (operators, cap schedules, neighbourhood choice), scored by reproducing the 138 | **Not run**: judged to require far more compute than one desktop; left as the first item for any future funded effort. |

## 8. Reproducibility

- `code/`: every program written in the campaign (C sources compile with `gcc -O3 -march=native`; Python needs `python-sat`, `numpy`, `scipy`).
- `prereg/`: the pre-registration of every sweep, including amendments.
- `results/`: the result document of every experiment, plus the verification report, retrospective, overlap audit and progress summaries.
- `logs/`: one JSON line per solver instance for every exhaustive sweep (set, budget, status, seconds).
- `data/`: schemes (the 138 mod 3, Smirnov's 139, the C01 144, both published 142s, the six cyclic schemes, the MAP-Elites archive with all elites, the HKS census), the mirror involution `pi.txt`, and the cyclic-subspace run folder.
- `inputs/`: the inherited handover bundle and archives, the hill specification as provided, the exact 138 (`best138_solution.json`).
- `figures/`: Figures 1–6 at 300 dpi.
- Conventions: scheme text files are `n` followed by `n` lines of 27 integers (u[0..8] v[0..8] w[0..8]); values 2 in mod-3 files mean −1.
- Hardware: Windows, 8 logical cores, 16 GiB RAM; no GPU; no remote compute.

## 9. References

- J. D. Laderman, *A noncommutative algorithm for multiplying 3×3 matrices using 23 multiplications*, Bull. AMS 82 (1976).
- A. V. Smirnov, *The bilinear complexity and practical algorithms for matrix multiplication*, Comput. Math. Math. Phys. 53 (2013).
- M. J. H. Heule, M. Kauers, M. Seidl, *New ways to multiply 3×3-matrices*, J. Symbolic Computation (2021); scheme collection at www.algebra.uni-linz.ac.at/research/matrix-multiplication.
- G. Ballard, C. Ikenmeyer, J. M. Landsberg, N. Ryder, *The geometry of rank decompositions of matrix multiplication II: 3×3 matrices*, JPAA 223 (2019); arXiv 1801.00843.
- M. Kauers, J. Moosbauer, *Flip graphs for matrix multiplication* (2022).
- Rudich et al., *Lower bound of 22 for 3×3 matrix multiplication over the integers*, arXiv 2610.01639 (2026).
- H. M. Nielsen, arXiv 2609.06588; S. Karunaratne & A. Idamekorala, arXiv 2607.28676; Y. Sun, arXiv 2604.27645; A. I. Perminov, arXiv 2512.21980; J. Stapleton, arXiv 2508.03857 (2025–26 low-addition schemes).
- J. B. Kruskal, *Three-way arrays: rank and uniqueness of trilinear decompositions*, Linear Algebra Appl. 18 (1977).

## 10. Phase 2 (13–18 October 2026): "pursue everything"

After the archive was first built the user asked for every remaining item to be run.  Phase 2 was pre-registered as a whole (`PREREG_phase2.md`), executed through a sequential job queue on the same 8-core machine (852 logged CPU-hours, about 5.5 days of wall time), and produced no scheme below 138.  Each job has its own result document (`results/RESULT_phase2_*.md`); the figure below summarises the exact instances.

![Figure 7 — phase-2 exact instances, proven vs open]({{artifact:art_e1929e81-dc09-4600-a780-a1c526b10c9b}})

### 10.1 The route from the 139 to the 138 (`RESULT_phase2_route.md`)
Alignment recomputed over all 663,552 signed-monomial symmetries: 4 shared products, distance 19.  **Exact theorem (mod 3):** no valid rank-23 scheme of any support keeps 20 or more of Smirnov's 23 products and contains any of the 138's 19 missing products (21,660 instances, all UNSAT, median 0.3 s).  Sampled extension: 18,504 instances with 2–4 Smirnov products changed (3–5 freed) and support allowed up to 155, all UNSAT; with 6–8 products freed, 53 UNSAT and 140 timeouts (20 min) in both directions, 0 SAT.  A target-directed flip walk (annealing on support − 4·shared) never raised the shared count above 4 in 8 M steps, though it solves the flip controls in ≤ 23 moves.  The barrier between the two best schemes is a validity barrier, not a support barrier: the 19-product step cannot be taken piecewise.

### 10.2 Idea 3 — deformations (`RESULT_phase2_idea3_deformation.md`)
Exact Jacobian ranks: the 138 has 21 nontrivial deformation directions in the full coefficient space and exactly 1 zero-preserving one; Smirnov's 139 has 17 and 3 (trivial tangent space of dimension 70, of which 52 preserve the support pattern).  Following the 138's one-dimensional family with a gauge-fixed predictor–corrector, the smallest coefficient decays roughly exponentially while the norm grows linearly — also after minimising the norm over the full pattern-preserving gauge group (11.4 → 80.2 while min |c| falls 0.50 → 2·10^−6).  The vanishing is asymptotic: there is no finite support-137 point on the family (and no bifurcation: the second singular value stays at 10^−14).  A descent on the smallest coefficient inside Smirnov's 3-dimensional family degenerates in the same way (one trajectory).

### 10.3 Mod-5 five-product certificate for the 138 (`RESULT_phase2_m5_mod5.md`)
New general-prime encoder with loss-free symmetry breaking and span restriction (`gfplns_span.py`; a Kruskal-certified test instance: 3 s vs 825 s with the plain mod-5 encoder).  Gates A/B/C passed (5/5 rebuilt to 138; 6/6 Kruskal audits UNSAT; 3/3 flip-worsened 141 repaired to 138).  13,831 mirror-orbit representatives by Kruskal, 3,066 by the solver (3,060 in the 35 h sweep, 6 in a 6 h follow-up), **0 open**: no support-137 scheme with 5-adic-unit coefficients within five products of the 138.  196 CPU-h.

### 10.4 Cyclic subspace, completed (`RESULT_cyclic.md`)
With the chain's deferred levels and a 3 h cleanup of timeouts:

| scheme | generators freed | instances | UNSAT | open |
|---|---|---|---|---|
| addtlone 186 | 3 | 165 | 164 | 1 |
| addtlthree 147 | 3 | 84 | 84 | 0 |
| addtlthree 147 | 4 | 126 | 122 | 4 |
| lad 153 | 3 | 165 | 165 | 0 |
| lad 153 | 4 | 330 | 317 | 13 |
| twofix 150 | 3 | 84 | 84 | 0 |
| twofix 150 | 4 | 126 | 95 | 31 |
| zfzt 201 | 3 | 455 | 455 | 0 |

Every 3-generator level is complete (147, 150, 153, 201; 186 has one open case); the 4-generator levels of the 150 and 153 keep hard instances open at 3 h.

### 10.5 Mirror-symmetric cases at p = 5 (`RESULT_phase2_sym_k2.md`, `RESULT_phase2_sym9_pilot.md`)
The 42 open two-pair cases, 2 h each, no shape cap: 18 more UNSAT (21 of 45 proven), 24 open; the gauge-free variant (multiplier free on the W factors of the self-mirror products, a superset of every admissible scaled mirror) proved 10 of the 23 it reached.  For the earlier lanes' 120 symmetric 9-product cases, Kruskal's criterion settles 20 without solving; a 6-case solver pilot at 4 h resolved none, so the projected ≥ 63 h full run was not launched (95 open).

### 10.6 Structured neighbourhoods at 24 h (`RESULT_phase2_nbhd_24h.md`)
All four 6-product neighbourhoods proven empty at 137 (7–14 h each); the six 7-product ones open after 24 h each.

### 10.7 Symmetry census (`RESULT_phase2_symcensus.md`)
Stabilisers of all 17,376 published schemes in the signed monomial group (order 663,552), mod 3: only four schemes have any — the 138 (mirror), Laderman (order 2) and the two cyclic BILR decompositions (150, 153).  No new symmetric seed exists in the published frames; conjugate (basis-changed) symmetries are not detected by this census.

### 10.8 Process notes
Two jobs initially failed their gates with an "ERR" rather than a solver verdict; both traced to a conflict limit above 2^31 overflowing PySAT's budget argument (the worker crashed silently).  Both were rerun with a 2·10^9 limit and passed.  A kernel restart once killed a batch of running solver processes (recorded as ERR, retried).  Resumption launches were declared in `LAUNCHES.md` before being run.

### 10.9 What phase 2 changes in the synthesis
- §7.1 gains: the 138 is 5-product rigid at 137 mod 5 (complete); the route theorem; four 6-product neighbourhoods; 21/45 symmetric two-pair cases; cyclic 3-generator levels complete for all six BILR schemes.
- §7.2 gains the strongest structural statement of the campaign: the 139 and the 138 are mutually unreachable by any change of ≤ 3 products (proven, any support) and of ≤ 5 (sampled, support ≤ 155).
- §7.3 shrinks: the mod-5 five-product gap is closed; the 115 symmetric cases are now 95; idea 7 remains the only untried item of the user's programme.
- The recommendation is unchanged: submit the 139 now, the 138 once attributed; a 137, if it exists, is a non-local object.

## 11. Merged external archives (18 October 2026)

Two further research archives from parallel lanes were supplied by the user after phase 2 and merged verbatim into `external/` (`sparse3x3_research_archive.zip`, 1,127 entries, the 2–4 October "B2" phase with the shape law and the 6,000-seed campaign; `laneB1-sparse3x3-research-archive.zip`, 2,318 entries, the "B1" archive with addenda to 18 October including symmetric rank-22 SAT over GF(2)).  `external/MERGE_REPORT.md` records the checks.  In brief: all 238 scheme-like files were re-verified (every file claimed valid is valid; every invalid one is a map, a smaller-format scheme or a declared pseudo-solution; nothing below 138); the "new 139" of the B2 harvest is the 138 after one flip; B2's "new 139b" is the published HKS scheme `11a3b3d2j4n/i41w163c235e-000` up to the signed monomial group; Lane A's `ours139` is a third 139, inequivalent to both under that group (GL3^3-equivalence untested); laneB1's exact symmetric results were spot-checked (4/4 reproduced UNSAT) and its deformation findings agree with §10.2; its GF(5) and random 5-product results are subsumed by §6.3/§10.3; its rank-22 and ⟨2,2,2⟩ results were not re-run and are carried as claimed.  Two naming hazards ("139b" denotes different objects in the two archives; B2's figure F1 lists two "new" 139s that are not new) are documented in the merge report.

## 12. Phase 3 (18–19 October 2026): structurally different attacks and checkable proofs

Direction from the user: the campaign had not strayed far from Smirnov's 139 and the 138; try something unconventional, and run the two computational-mathematics methods proposed (cube-and-conquer, proof logging).  Pre-registration: `prereg/PREREG_phase3.md` (written before any instance ran).  Three tracks ran on the same machine with ≤3 solver workers each; total ≈34 CPU-h.  Code is in `phase3/code/`, logs in `phase3/logs/`, documents in `results/RESULT_phase3_*.md` and `results/RESULT_components.md`.  Figure 8 (`figures/fig8_phase3.png`) summarises the two positive outputs of the phase.

### 12.1 Prelude — connectivity of the low-support flip graph (`RESULT_components.md`)
Prompted by the topological-dance analogy (which schemes can be reached from which without leaving low support?), five schemes were aligned pairwise over the 663,552 signed-monomial symmetries and joined by support-capped (≤ 150) flip walks in both directions (20 runs).  Proven connections: the 138 ↔ its one-flip 139 (control) and HKS `c235e` → Smirnov's 139 (the walk's endpoint is term-for-term Smirnov's scheme in the c235e frame).  No walk from the 138 to any ±1 139 ever shared more than 4 of 23 products with its target, and Lane A's 139 stalled at 17–18 shared with Smirnov's and c235e.  With the phase-2 route theorem, the reading is that the 138 lies in a different low-support component from Smirnov's family, and Lane A's 139 possibly in a third.  Single-seed runs: failures are evidence, not proof.

### 12.2 Track T — a lower bound on support (`RESULT_phase3_trackT.md`)
**Theorem.** For any rank-r bilinear scheme for 3×3 multiplication over any field, each factor slot has at least 36 − ⌊r/3⌋ nonzeros, so the support is at least 108 − 3⌊r/3⌋; for r = 23, **each slot ≥ 29 and support ≥ 87**.  The proof is two lemmas: the slice of T at any A-entry has rank 3, so at least three products touch every entry (giving 27 per slot); and if exactly three do, their B- and C-factors are confined to one row each, so two such entries cannot share a product, giving 3z ≤ r for the number z of entries at the minimum.  The known schemes have per-slot counts 44–51 (Figure 8a), only 2–4 entries per slot at the minimum, and 0 violations of the structural lemma.  This is the first non-trivial support lower bound in the project's record (the trivial one is 69), and it is 50 below the target: the slack is cancellation structure, which slice arguments do not see.

### 12.3 Track G — global, unplanted, support-bounded SAT (`RESULT_phase3_trackG.md`)
"Search from below": ask the solver, with no scheme planted, whether a rank-23 scheme mod p with support ≤ B exists, climbing B = 69, 80, 90, … with cube-and-conquer.  Both pre-registered find-gates timed out at 2 h (Laderman at B = 153 mod 2; a 138 at B = 138 mod 3 with its shape multiset given), so the instrument is "unable to find" and only UNSAT verdicts count; the soundness gate was not reached.  B = 69 is UNSAT at both primes in seconds (trivially); B = 80 fragmented into cubes that time out at 300 s (6 UNSAT / 120 timeouts of 123 cube records mod 2) and remains open after 16 CPU-h.  Since 80 < 87, the ladder added nothing beyond the theorem; it calibrates how far global support-bounded SAT is from B ≈ 137 on this hardware.  The worker running the track lost its solver workers three times to kernel terminations and finally blocked for three hours on a source build of an alternative solver; the parent stopped it and wrote the result from the log.

### 12.4 Track P — DRAT proofs and cube-and-conquer (`RESULT_phase3_trackP.md`)
*Proof checking.*  A seeded stratified sample of 103 archived UNSAT instances (20 each from the mod-3 4-product, mod-3 5-product, mod-5 5-product, route-exact and cyclic families; 3 symmetric k=2) was re-solved with CaDiCaL 1.5.3 emitting binary DRAT and every proof checked with drat-trim built from source (two Windows port edits: `getc_unlocked`→`getc`, binary file mode).  **102 of 103 proofs VERIFIED, 1 symmetric instance timed out (not verified), 0 proofs rejected.**  Gates: the known-SAT instance gives SAT and its trace is not accepted as a proof; deleting one core lemma makes drat-trim reject the proof on all 5 instances with a non-trivial core (the sixth, a route instance, is refuted by unit propagation alone and so cannot show corruption).  Figure 8b: checking costs 0.3–1,100 s and is of the same order as solving.  A PySAT-on-Windows defect was found and worked around (the proof file is never flushed; `pworker.py` flushes `ucrtbase` after deleting the solver).  The sample is 103 of 32,352 archived certificates: a spot check of the solver/encoder pipeline, not a re-proof of everything.
*Cube-and-conquer.*  Split on the 511 nonzero patterns of the first freed product's A-factor, 1,200 s per cube, 3 workers.  Gate passed: the flip-worsened 138 with 7 products freed at budget 141 is recovered as SAT by cube `111000000` in 380 s (support 141, verified).  On the six open 7-product neighbourhoods of the 138 at budget 137 (mod 3), a round-robin pass managed 74 of 3,066 cubes in 3.5 h (44 UNSAT, 30 timeouts, 0 SAT) at ≈21 cubes/h, i.e. ≈143 h for one full pass; the parent stopped the run and **all six neighbourhoods remain open**.  The symmetric k=2 cases were prepared (the track enumerated 23 open specs where §10.5 reports 24 — a one-case discrepancy left unresolved) but not run.

### 12.5 The unconventional prompts, assessed
Karl Schaffer's topological-dance ideas → the component analysis of §12.1 (done; informative).  Magic-state cultivation / TODD compilers → no transfer: T-count optimisation is symmetric tensor rank over GF(2) of a different tensor; the analogy stops at "both are tensor-rank problems".  Historical mathematics → the Hurwitz-style question "prove it cannot exist" became Track T; Newton polygons ↔ tropical geometry was already in laneB1's `tropical.py` (pseudo-solutions only); Vedic arithmetic shortcuts are schoolbook-equivalent.  Computational mathematics → Track P (proof logging adds independent verification; cube-and-conquer is correct but 40× too slow here).  Neural networks → a scheme is a two-layer bilinear network; the continuous methods already tried (§6.6, §10.2) stall in pseudo-solutions and degenerations, and learned move selection would need compute this project does not have.

### 12.6 What phase 3 changes in the synthesis
Proven: support ≥ 87 for every rank-23 scheme over every field (new); 102 sampled certificates now carry checkable proofs (new).  Observed: the 138 and Smirnov's family are in different low-support flip components; global unplanted SAT cannot reach useful budgets on one desktop.  Unchanged: no scheme at or below 137 exists in any searched neighbourhood; the six 7-product neighbourhoods, the symmetric k=2 and 9-product cases and the cyclic 4-generator cases stay open; the submission recommendation of §7.6 stands.

## 13. Phase 4 (19–20 October 2026): rank 22

Direction from the user: "if we can achieve rank 22 try something in that direction; conduct elaborate experiments."  Pre-registration `prereg/PREREG_phase4.md`; four tracks, ≈70 CPU-h; documents `results/RESULT_phase4_track{A,B,D,R}.md`; code and logs under `phase4/`.  No rank-22 scheme was found; the phase produced one reframing and several exact exclusions.

### 13.1 The external fact and its consequences (`RESULT_phase4_trackD.md`)
Tomar (arXiv 2610.11823, 8 Oct 2026; Lean-verified, ≈478,000 vCPU-h) proved R_F2(⟨3,3,3⟩) = 23, hence R_Z = 23: no rank-22 scheme with integer (or odd-denominator) coefficients exists.  Open: F_3, Q, C.  Reduction lemma (track D): a rational rank-22 scheme has an even denominator in every gauge (it is 2-adically singular); for every odd prime p not dividing its denominators it reduces to a rank-22 scheme over F_p; its leading 2-adic level is a non-trivial F_2-syzygy of rank-one tensors; its support is still ≥ 87.  The 138 is the one known scheme with this structure: pole orders 3/2/1/0 on 5/10/3/5 products, leading level {3, 5, 6, 11, 19} forming two mod-2 collision groups.  Consequence: every ±1/ternary/mod-2 rank-22 search ever run was searching an empty set; the live questions are mod 3, 5, 7 and Z[1/2].

### 13.2 Track A — symmetric rank-22 exact search over F_3, F_5 (`RESULT_phase4_trackA.md`)
New general encoder (`symsat.py`: any rank, prime and orbit structure; solver-chosen stabiliser scalars; identities on orbit representatives; loss-free symmetry breaking only).  Gates: planted BILR cyclic schemes and the planted 138 accepted and reproduced; unplanted rank-23 finds (cyclic f = 2; mirror class 4) timed out at 2 h, so the instrument is "unable to find"; the literal soundness gate (flipped bit, unplanted, rank 23) was undecided at 2 h — soundness rests on the planted-plus-flip test (UNSAT in 3 s) and eight planted/partially-freed S3 checks.  Rank-22 instances: 75 plain runs (38 distinct (p, class) UNSAT, 35 open) plus one complete 511-cube cube-and-conquer; 23.3 worker-hours.  **Theorems over F_3:** no Z3-cyclic rank-22 scheme with f = 19 or 22 fixed products; no S3-symmetric rank-22 scheme with f = 16 fixed products (all 18 orbit-type/involution-class pairs); plus the individual UNSAT types listed there.  Over F_5 only f = 22 (trivially; a sum of cubes is symmetric).  Open: cyclic f ∈ {1,4,7,10,13,16}, every mirror class (all timed out at 30 min with s = 8; smaller s not run), p = 5 almost entirely.  Hensel-lift pipeline validated on the 138 (mod 3 and mod 5 → exact Z[1/2] scheme) but never needed.

### 13.3 Track B — flip-graph rank reduction over F_3, F_5, F_7 (`RESULT_phase4_trackB.md`)
Walker `flipgfp2.c` (flips, reductions after every move, bounded plus-excursions to rank 24).  Gates: schoolbook → 23 in 7/10 seeds at 4 M moves (0/10 at 200 k: the per-start budget is 2–16× shorter than a full descent); planted split recovered 50/50; 0 validity failures in all end states.  Main run: all 17,376 HKS schemes mod 3 at 200,000 moves each, 14 other schemes × 10 seeds at p = 3, 5, 7; depth launches at 4 M moves (140 non-HKS walks, 303 one-per-HKS-class walks).  **Grand total 18,239 walks, 5,331,200,000 moves, 25.2 CPU-h: minimum rank 23 in every walk**; 1.6 M reductions fired, every one a 24→23 return.  Structural finding: mod 3 the published schemes split into large flip components (Smirnov, Lane A, c235e, C01, both 142s, two BILR: 0.5–1.7 M distinct rank-23 schemes in 4 M moves) and tiny ones — Laderman is an isolated vertex, the 138's component has ≈1,100 states at 200 k moves (median 5 k at 4 M).  Near-reduction pairs (≈2.4 per state) are ubiquitous and not predictive.  Reachability within a budget, not exhaustiveness.

### 13.4 Track R — rank-rigidity certificates (`RESULT_phase4_trackR.md`)
For each of 15 known schemes and each m-subset of products, the residual's flattening ranks (exact, Gram determinants over Z) decide whether a rank-22 scheme can share the other 23 − m products; survivors go to exact SAT mod p.  Gates passed (planted SAT verified; refuted subsets UNSAT).  **Exact over C: no rank-22 decomposition shares ≥ 20 rank-one terms with any of the 15 schemes (m ≤ 3: all C(23,m) subsets refuted by flattening).  Mod 3 (hence for Z[1/2] and Z_(3) schemes): none shares ≥ 19 (18 surviving 4-subsets, all UNSAT mod 3 and mod 5; 15/18 mod 7).**  m = 5 mod 3: complete for 9 of 15 schemes; 22 subsets open (TIMEOUT at 120 s; re-runs not executed) for the 138, C01 144, flip-graph 143 and three BILR schemes.  Mod 7 at m = 4: 15 of 18 UNSAT, 3 TIMEOUT, 0 not run.  Solver decisions: 1621 UNSAT, 0 SAT, 24 TIMEOUT; 21.8 CPU-h.  m = 6, 7 flattening counts tabulated; survivors not solved.

### 13.5 What phase 4 changes in the synthesis
Proven: rank 22 is impossible over F_2 and Z (external); over F_3 it is impossible with the symmetric structures listed in 13.2; over C it is impossible within 3 products of any known scheme, over F_3 within 4.  Observed: no rank reduction in 5.3 × 10^9 flip moves mod 3/5/7; the mod-3 flip graph of the known schemes is fragmented, with Laderman isolated.  Redirected: any future rank-22 search must target 2-adically singular schemes over Q, i.e. work mod odd primes and lift into Z[1/2]; track D §4 sketches a shadow-first streamliner.  Unchanged: the hill's rank-23 support race, the submission recommendation, and the open items of §12.

## Appendix A. Run ledger
CPU-hours are summed from the per-instance logs where a log exists (`logs/`), otherwise taken from the result document; log sums include calibration and resumption-launch instances and so exceed the figures quoted in the result documents by up to 5 % (e.g. 25.0 vs 23.7 CPU-h for S6). Wall times differ (6 solver workers). Timeouts are listed as open.

| # | Experiment | Cost | Outcome | Files |
|---|---|---|---|---|
| S1 | Verification of bundle + 3 archives from first principles | — | all valid; one byte-identical 138 | VERIFICATION_REPORT.md |
| S2 | Spec review, retrospective, submission package | — | 139 and 138 pass all rules; packaged, not submitted | RETROSPECTIVE.md, mm3x3_ready_to_submit.tar.gz |
| S3 | Tool audit (mod-3 trap) | — | two inherited tools valid only mod 3 | MOD7_CORRECTION.md |
| S4 | Scaled-mirror symmetric SAT k=1, budget 137, p=5 and 7 | not logged per instance | 20/20 UNSAT | ATTEMPT_137_pNE3.md |
| S5 | Same, k=2, p=5 | 45 × ≤1 h | 3 UNSAT, 42 timeouts (open) | k2_p5_shape3.jsonl |
| S6 | Every 4-product rebuild of the 138, mod 3 | 25.0 CPU-h (4,465 reps) | all UNSAT | RESULT_m4_exhaustive.md, m4_log.jsonl |
| S7 | Every 4-product rebuild of the 138, mod 5 | 113.0 CPU-h (4,465 reps) | all UNSAT | RESULT_m4_p5_exhaustive.md, m4p5_log.jsonl |
| S8 | Mod-3 flip graph from schoolbook | ~30 M steps × 28 seeds | rank 23 in 16/28; best 143 (Smirnov's core) | FLIPGRAPH_RESULTS.md, scheme143_pm1_flipgraph.txt |
| S9 | 70-walk population, core classification, planting | 70 walks; walk3 planting 40 seeds per class; 50 min exact 4-product LNS per class | 8 classes, 7 new, none improved; planting Smirnov-only | RESULT_population.md, population_run.tgz |
| S10 | Every 4-product rebuild of the C01 144, mod 3 | 34.9 CPU-h | 8,855/8,855 UNSAT | PREREG_m4_C01.md, m4_C01_log.jsonl |
| S11 | Column generation with exact pricing | ~1 CPU-h | LPs vacuous | RESULT_new_methods.md, price.c |
| S12 | Recombination MIP over 17,496 symmetric copies | 15 min | failed gate (cannot find the 139) | RESULT_new_methods.md, recomb_mip.py |
| S13 | Rank-22 flip walks mod 5 | 45 seeds × 10 M steps | no rank 22 (weak instrument) | RESULT_new_methods.md, flipgfp.c |
| S14 | Kruskal filter + span restriction + solver benchmark | — | 72–90 % certified free; 2.5–15× on the rest; glucose4 +12 % | OPTIMIZATION.md, bench_sat.py |
| S15 | Every 5-product rebuild of the 138, mod 3 | 33.9 CPU-h, 5.72 h wall | 33,649/33,649 UNSAT (27,538 Kruskal, 3,066 SAT reps + mirror) | RESULT_m5_138.md, m5_138_log.jsonl |
| S16 | Literature check | — | rank ≥ 22 over Z (arXiv 2610.01639) | PROGRESS_REPORT.md |
| S17 | Idea 0: product distance 139↔138; all 4- and 5-product rebuilds of the 139 mod 3 at 138 | 79.6 CPU-h (9,376 solver instances) | distance 19; all UNSAT; gate C passed | RESULT_idea0_smirnov_neighbourhood.md, m45_smirnov_log.jsonl |
| S18 | Idea 2: structured 6–12-product neighbourhoods | 30 CPU-h + calibration | 10/10 size 6–7 timeouts (open); 8–12 not run | RESULT_idea2_neighbourhoods.md, nbhd_launch2_log.jsonl |
| S19 | Idea 5: MAP-Elites launch 1 (17,962 mutations) and 2 (+28 HKS cell bests, 17,004 mutations) | 2 × 8 h × 6 workers | 115 → 134 cells; top 138/142/142/144 unchanged | RESULT_idea5_mapelites.md, mapelites_archive.tgz |
| S20 | HKS census: 17,376 schemes verified, basis-descended mod 3, core-classified | not logged per scheme (single afternoon, 6 workers) | best 139; best non-Smirnov 142 ×2; 28 classes | RESULT_hks_census.md, hks_mod3_census.tgz |
| S21 | Every 4-product rebuild of both HKS 142s, mod 3, at 141 | 1.9 CPU-h | 8,855/8,855 UNSAT each (655 + 1,438 solver instances after Kruskal) | m4_h142np_log.jsonl, m4_h142c01_log.jsonl |
| S22 | 2025–26 low-addition schemes (52, 55, 56, 58, 60 additions) rebuilt and measured | — | supports 149–177; 148–155 after basis change; all in known classes | RESULT_addition_papers.md, addition_paper_schemes.tgz |
| S23 | Cyclic-subspace exact search on the six BILR schemes | 49.9 CPU-h logged so far | 147: k3 84/84, k4 118/126 UNSAT; 150: k3 84/84, k4 94 UNSAT + 16 timeouts of 110 done; 153: k3 163/165; chain continuing | RESULT_cyclic.md, cyclic_run.tgz |
| S24 | Final archive, report, blog | — | this document | REPORT.md |
| S25 | Phase 2: route 139→138 exact first step (≤3 products) + sampled 3–5 freed + 6–8 freed both directions | ~40 CPU-h | 21,660 + 18,504 UNSAT; 53 UNSAT/140 timeouts; 0 SAT | RESULT_phase2_route.md |
| S26 | Phase 2: idea 3 deformation analysis | ~6 CPU-h | zero-preserving dims 1 (138) / 3 (139); asymptotic degeneration, no finite 137 | RESULT_phase2_idea3_deformation.md |
| S27 | Phase 2: every 5-product rebuild of the 138, mod 5 | 196 CPU-h | 3,066/3,066 solver UNSAT + 13,831 Kruskal; complete | RESULT_phase2_m5_mod5.md |
| S28 | Phase 2: cyclic cleanup + deferred levels (186 k3, 201 k3) | ~120 CPU-h | all 3-generator levels complete; 4-generator open cases 4/31/13 | RESULT_cyclic.md |
| S29 | Phase 2: 42 open mirror k=2 p=5 cases + gauge-free variant | ~110 CPU-h | 18 (+10 gauge-free) UNSAT; 24 open | RESULT_phase2_sym_k2.md |
| S30 | Phase 2: ten structured 6–7-product neighbourhoods, 24 h | ~200 CPU-h | 4 UNSAT (size 6); 6 open (size 7) | RESULT_phase2_nbhd_24h.md |
| S31 | Phase 2: symmetric 9-product cases — Kruskal + pilot | 24 CPU-h | 20/120 Kruskal UNSAT; pilot 0/6 in 4 h; full run not launched | RESULT_phase2_sym9_pilot.md |
| S32 | Phase 2: symmetry census of 17,376 schemes | ~2 CPU-h | 4 symmetric schemes only (138, Laderman, two cyclic BILR) | RESULT_phase2_symcensus.md |
| S33 | Flip-graph components between 5 schemes, support cap 150 | ≈1 CPU-h | 2 pairs connected; 138 never >4 shared with any ±1 139 | RESULT_components.md |
| S34 | Track T: support lower bound (analytic) | — | support ≥ 87, per slot ≥ 29, any field | RESULT_phase3_trackT.md |
| S35 | Track G: global unplanted SAT ladder p=2,3 | 16 CPU-h | gates timed out (unable to find); B=69 UNSAT; B=80 open | RESULT_phase3_trackG.md, phase3/logs/trackG_log.jsonl |
| S36 | Track P: DRAT proofs on 103 sampled certificates | 4.0 CPU-h | 102/103 VERIFIED, 1 timeout, 0 rejected; gates pass | RESULT_phase3_trackP.md, phase3/logs/trackP_proofs_log.jsonl |
| S37 | Track P: cube-and-conquer, six 7-product neighbourhoods | 13.2 CPU-h | gate pass; 74/3,066 cubes (44 UNSAT, 30 timeouts); all 6 open | RESULT_phase3_trackP.md, phase3/logs/trackP_cubes_cubes.jsonl |
| S38 | Phase 4 literature + reduction lemma (track D) | — | F_2/Z rank = 23 (Tomar); rational 22 must be 2-adically singular; 138's 2-adic levels | RESULT_phase4_trackD.md |
| S39 | Phase 4 track A: symmetric rank-22 SAT over F_3/F_5 | 23.3 CPU-h | 38 classes UNSAT (cyclic f=19,22; all S3 with f=16; others), 35 open; no SAT | RESULT_phase4_trackA.md, phase4/logs/trackA_log.jsonl |
| S40 | Phase 4 track B: flip-graph rank reduction mod 3/5/7 | 25.2 CPU-h | 18,239 walks, 5,331,200,000 moves, min rank 23 everywhere | RESULT_phase4_trackB.md, phase4/logs/trackB_* |
| S41 | Phase 4 track R: rank-rigidity certificates, 15 schemes | 21.8 CPU-h | no rank-22 shares ≥20 products (over C) / ≥19 (mod 3) with any known scheme; m=5 mod 3 1621 UNSAT, 24 open | RESULT_phase4_trackR.md, phase4/logs/trackR_log.jsonl |

## Appendix B. Scheme inventory (`data/schemes/`)
Each file was re-verified while building this archive by evaluating all 729 Brent identities over exact rationals (or mod 3 for mod-3 files).

| file | rank | support | nonzero coefficients | verification |
|---|---|---|---|---|
| `C01_s144.txt` | 23 | 144 | {-1, 1} | exact over Q |
| `best138_solution.json` | 23 | 138 | {-8, -4, -2, -1, 1, 2, 4, -1/2, 1/2, -1/4, 1/4, -1/8, 1/8} | exact over Q |
| `hks142_C01class_14a2b2dj4n_i8w187c467g-000.txt` | 23 | 142 | {-1, 1} | exact over Q |
| `hks142_nonperfect_12a3b2djm4n_i49w199c23ci-000.txt` | 23 | 142 | {-1, 1} | exact over Q |
| `laderman.txt` | 23 | 153 | {-1, 1} | exact over Q |
| `mirror_map.txt` | — | — | auxiliary (involution / core description) |  |
| `ours138_mod3.txt` | 23 | 138 | {-1, 1} | valid mod 3 only |
| `ours139.txt` | 23 | 139 | {-1, 1} | exact over Q |
| `pi.txt` | — | — | auxiliary (involution / core description) |  |
| `scheme143_pm1_flipgraph.txt` | 23 | 143 | {-1, 1} | exact over Q |
| `school.txt` | 27 | 81 | {1} | exact over Q |
| `smirnov.txt` | 23 | 139 | {-1, 1} | exact over Q |
| `smirnov139_solution.json` | 23 | 139 | {-1, 1} | exact over Q |
| `smirnov_core.txt` | — | — | auxiliary (involution / core description) |  |

Also in `data/`: the MAP-Elites archive (134 class-best schemes, in `mapelites_archive.tgz`), the HKS census (17,376 schemes with mod-3 descended supports and core classes, in `hks_mod3_census.tgz`), the population run (47 rank-23 schemes, in `population_run.tgz`), the five low-addition schemes (`addition_paper_schemes.tgz`) and the six cyclic schemes (`cyclic_bilr_*.txt`, as cube/orbit generator lists `cyclic_start_*.txt`).
