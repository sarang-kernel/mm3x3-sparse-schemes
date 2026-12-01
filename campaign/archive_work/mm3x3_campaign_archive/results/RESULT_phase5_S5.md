# RESULT phase 5 -- slice S5 (machine learning, reformulations, process)

> **Citation erratum (23 Oct 2026, phase 7).** #49: the Sedoglavic catalogue, Perminov's repository and Benson–Ballard's fast-matmul were consulted in phase 7; no 3×3 rank-23 scheme of support < 139 is in any of them. Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Run folder: `Documents\mm3x3-sweeps\phase5\S5_ml_reformulations_process\`.  Scoring protocol: PREREG_phase5.md (a point requires an exact rational rank-23 scheme with support <= 138, or rank <= 22, passing the independent verifier `verify_s5.py`, reached from allowed starts).

Wall time of the slice: 7.3 h (start to report).  Logged method compute: 6.65 CPU-h (single core at a time, as instructed).

## Scoreboard (30 rows, 0 points total)

| method | decision | gate | budget | best result | points | seconds |
|---|---|---|---|---|---|---|
| #52 cluster/cloud F_3 enumeration | NOT-RUNNABLE | n/a | doc | none | 0 | 0 |
| #51 contact the field | NOT-RUNNABLE | n/a | doc | none | 0 | 0 |
| #53 open problem page | NOT-RUNNABLE | n/a | doc | none | 0 | 0 |
| #54 SAT benchmark submission | NOT-RUNNABLE | n/a | doc | none | 0 | 0 |
| #121 public rank-22 F_3 benchmark set | NOT-RUNNABLE | n/a | doc | none | 0 | 0 |
| #122 cost model F_3 enumeration | run by lead | n/a | doc | none | 0 | 0 |
| #119 rank-24/25 waypoints (attempt 1: school->24) | RUNNABLE | n/a | 20 min | rank-24 best support 276/304 from schoolbook; no waypoint <=200, stage 2 not reached | 0 | 386 |
| #39 learned flip-move selection (v1: label=future-min<current, high-T data) | RUNNABLE | FAILED planted-138 gate: policy 0/3 vs random 3/3 (500 steps from 138's flip-139) | 20 min | best 139 (smirnov, laneA139), 153 (laderman: no flip moves mod 3); 63 guided walks x 20k steps; 0 hits | 0 | 1185 |
| #48 restriction from larger formats <3,3,4>/<3,4,3>/<4,4,4> | NOT-RUNNABLE | n/a | 0 | none | 0 | 0 |
| #50 approximate-algorithm catalogue -> exact 22 at special eps | NOT-RUNNABLE | n/a | 0 | none | 0 | 0 |
| #113 imitation learning of the 139->138 step | NOT-RUNNABLE | n/a | 0 | none | 0 | 0 |
| #114 contrastive embedding for flip-component membership | NOT-RUNNABLE | n/a | 0 | none | 0 | 0 |
| #39 learned flip-move selection (v2: label=new low vs pre-move support, T 1.0->0.3 data) | RUNNABLE | planted-138 gate PASSED: policy 3/3 = random 3/3 | 20 min | best 139 (smirnov, laneA139), 153 (laderman); 41 guided walks x 20k steps; 0 hits | 0 | 1185 |
| #41 generative model over HKS + SAT repair (v1) | RUNNABLE | drop-4-and-repair gate SAT (scheme 12485, support 165) | 20 min | no feasible sample completed: sampled 18-product partials have support ~124 (HKS products average 7 nonzeros), leaving < 15 for 5 products; the few feasible attempts ran 150k-conflict LIMITs and the wall was hit before any log line | 0 | 1260 |
| #43 Bayesian optimisation of flipgf3 streamliners (T0,T1,pplus,L) | RUNNABLE | n/a (objective signal check: default config 157.0 vs BO best 153.5 on cbh/150k steps) | 20 min | BO best config T0=1.39 T1=0.69 pplus=0.0178 L=177 (objective 153.5 vs default 157.0, 2 seeds); scored 5-min runs from Smirnov and cbh with that config saved no state <= 138 (flipgf3 prints its best only on completion, killed at wall -> best unknown, no file) | 0 | 1190 |
| #47 matrix-pencil / Jennrich-seeded ALS + dyadic rounding | RUNNABLE | n/a (no planted gate; ALS residual monitored) | 20 min | 1079 ALS attempts (half Jennrich-seeded, half random), 0 converged below 1e-6 (best residual 0.024), 0 rounded candidates, 0 exact schemes | 0 | 1180 |
| #40 surrogate SAT/UNSAT classifier for cube ordering | NOT-RUNNABLE | n/a | 0 | none | 0 | 24 |
| #115 active learning over cube ordering (v1: 3M-conflict cap) | RUNNABLE | holdout R2 0.82 / Spearman 0.83 for log(solve time) ridge model on 9,375 Smirnov m=4/5 cubes | 20 min | scored stage mis-budgeted: the first Smirnov m=6 cube at budget 138 did not finish within the 20-min wall under a 3M-conflict cap; 0 cubes closed | 0 | 1260 |
| #42 latent interpolation between known schemes (product-set interpolation + SAT repair) | RUNNABLE | n/a (repair kit gated in #41: drop-4 recovery SAT) | 15 min | 11 interpolations (Smirnov x laneA139 and Smirnov x 3 random HKS; lam 0.25/0.5/0.75; m=4/5 rebuilt at budget 138): 6 UNSAT, 3 LIMIT (250k conflicts), 2 skipped (budget infeasible), 0 SAT | 0 | 949 |
| #44 program synthesis of index-pattern rules (index-shift-invariant schemes via exact mod-3 SAT, idxsat.py) | RUNNABLE | PASSED: rank-27 schoolbook recovered (F=0,K=9,budget 81, SAT in 105 s, verified exactly) | 20 min (5 min / F) | F=11,K=4 at support <= 137: UNSAT (proof, 153 s); F=2,5,8: open (5-min timeouts); no scheme | 0 | 1056 |
| #119 rank-24 waypoints (attempt 2: split-based waypoints from Smirnov/Laderman/laneA139) | RUNNABLE | n/a | 20 min | rank-24 split states (support 147/147/162) annealed at rank 24 and descended to rank 23: no state <= 138 saved; flipgf3 step budgets exceeded the per-stage walls so best supports were not reported | 0 | 1180 |
| #115 active learning over cube ordering (v2: 150k-conflict cap, predicted-fast vs random arms) | RUNNABLE | holdout R2 0.82 / Spearman 0.83 on logged m=4/5 cube times | 20 min | Smirnov m=6 cubes at budget 138: 7 cubes run, all LIMIT at 150k conflicts (~160-175 s each) in both arms; 0 SAT; the surrogate's ordering could not be tested at m=6 because no cube closes within the cap | 0 | 1197 |
| #43 BO streamliners -- scored re-run with finishing step budgets | RUNNABLE | as above | 12 min | BO-best config, 1.2M steps x 2 seeds: Smirnov -> 139, 139; cbh -> 154, 157; no state <= 138 | 0 | 346 |
| #119 rank-24 waypoints (v3: finishing step budgets) | RUNNABLE | n/a | 20 min | rank-24 split waypoints (147/147/162) -> flipgf3 to rank 23 (1M + 1.5M steps): 139, 139, 153 (Smirnov-class floor and Laderman floor again); no state <= 138 | 0 | 718 |
| #41 generative model over HKS + SAT repair (v2: sparse-biased sampling, 20k/40k conflict caps) | RUNNABLE | drop-4-and-repair gate SAT (HKS scheme 12485, support 165, 58 s) | 20 min | 124 sampled partial schemes (18-19 products from the co-occurrence model), rebuilt at total support <= 137: 31 UNSAT, 41 LIMIT, 52 budget-infeasible, 0 SAT | 0 | 1221 |
| #112 generator-guided program search over move-scoring heuristics (proposal generator) | RUNNABLE | fitness-signal check FAILED: baseline, uniform and all 24 generator proposals tie at 157.0 (cbh, 2x2500 steps) and 186 (oh-kim-moon) | 26 generator calls + 15 min scored | best heuristic = baseline (-d); scored pywalk run: Smirnov 139, laneA139 139, cbh 157 over 37 walks x 30k steps; 0 hits | 0 | 1416 |
| #49 census of coefficient rings in public catalogues | RUNNABLE (partial: local catalogues only) | n/a | 5 min | no non-2-integral scheme besides the 138 among 17,406 locally available schemes | 0 | 90 |
| #118 census of non-2-integral schemes in public catalogues | RUNNABLE (partial: local catalogues only; same computation as #49) | n/a | 0 (shared) | same as #49: the 138 is the only dyadic scheme available to deform | 0 | 0 |
| #120 transposition/cyclic-image canonicalisation of the 17,376 HKS schemes | RUNNABLE | symmetry self-test: all images of HKS scheme 0/1 remain valid schemes | 15 min | 17,375 classes of 17,376 under the 1,296-element group (6 slot symmetries x row/col permutations x product signs/order; diagonal sign changes not included); only one duplicate pair: [['8a4b3dj4m3n/i91w197c347f-000', '8a4b3dj4m3n/i91w197c347f-001']] | 0 | 891 |
| #44 extended: index-shift-invariant exact search, F=2,5,8 at 40 min each (cadical153) | RUNNABLE | as #44 | 120 min | F=2 (K=7), F=5 (K=6), F=8 (K=5) at support <= 137: all still open after 40 min each (no SAT, no UNSAT) | 0 | 7200 |

## Notes per method

- **#52 cluster/cloud F_3 enumeration** -- needs 1e5-1e6 CPU-h; slice has 9 CPU-h; doc docs/52_cluster_compute_F3_enumeration.md; cost model is lead's #122
- **#51 contact the field** -- process item, no algorithm; doc docs/51_contact_the_field.md (ask list)
- **#53 open problem page** -- process item; doc docs/53_open_problem_page.md
- **#54 SAT benchmark submission** -- process item; doc docs/54_sat_benchmark_submission.md
- **#121 public rank-22 F_3 benchmark set** -- document written docs/121_public_benchmark_set.md; release cannot score
- **#122 cost model F_3 enumeration** -- phase5/COST_MODEL_F3_enumeration.md exists (already_run_by_lead=yes)
- **#119 rank-24/25 waypoints (attempt 1: school->24)** -- flipgf3 target 24 from school.txt: phase B at rank 24 stays >=276; attempt 2 (split-based waypoints from allowed rank-23 schemes) follows
- **#39 learned flip-move selection (v1: label=future-min<current, high-T data)** -- logistic policy on 12 move features, 77k samples, train AUC 0.97 but label trivially predicted by uphill moves (pos rate 0.90); policy is anti-useful; v2 with pre-move-relative label follows
- **#48 restriction from larger formats <3,3,4>/<3,4,3>/<4,4,4>** -- no larger-format schemes in the archive and the FMM catalogue is outside the sandbox allowlist; also rank-29 <3,3,4> restricts to rank <=29 generically, so no route to rank 23 without external data
- **#50 approximate-algorithm catalogue -> exact 22 at special eps** -- no border-rank / approximate 3x3 algorithms (Schonhage, Smirnov border-rank 20) are available locally; reconstructing them is a research task > 10 min; external catalogue not reachable
- **#113 imitation learning of the 139->138 step** -- exactly one aligned pair exists and it IS the 138's flip component, which scored runs may not read; nothing to learn from allowed data
- **#114 contrastive embedding for flip-component membership** -- component labels exist for only 5 schemes / 3 components (RESULT_components.md); producing more labels = running the component walks themselves (hours each); no training set
- **#39 learned flip-move selection (v2: label=new low vs pre-move support, T 1.0->0.3 data)** -- logistic policy, 30164 samples, train AUC 1.00; no improvement over plain SA; mod-3 states only (a hit would still need lifting to Q)
- **#41 generative model over HKS + SAT repair (v1)** -- token unigram + pairwise co-occurrence model (vocab 118,923 products, 2.74M pairs); v2 with sparse-biased sampling and 20k/40k conflict caps follows
- **#43 Bayesian optimisation of flipgf3 streamliners (T0,T1,pplus,L)** -- GP-EI over 4 params, 4 init + 14 BO evals; engineering gain of ~3 support units on a 150k-step budget from a 162 start; no 138
- **#47 matrix-pencil / Jennrich-seeded ALS + dyadic rounding** -- Jennrich generalised-eigenvector seeding gives 9 of 23 directions; plain ALS at rank 23 swamps/stalls; LM (lead's M2) is the stronger continuous engine; no scheme produced
- **#40 surrogate SAT/UNSAT classifier for cube ordering** -- no positive class exists: all 9,375 logged Smirnov cubes at budget 138 and all 7,531 logged 138-cubes at budget 137 are UNSAT (1 TIMEOUT); a SAT/UNSAT surrogate cannot be trained; collapses to the runtime model of #115
- **#115 active learning over cube ordering (v1: 3M-conflict cap)** -- v2 with a 150k-conflict cap and a random-cube control arm follows (queue 2)
- **#42 latent interpolation between known schemes (product-set interpolation + SAT repair)** -- no learned latent space available (no VAE library); interpolation done in product-set space; mixed partial sets are almost always UNSAT at 138 (components are disconnected at low support, as the slice note predicted)
- **#44 program synthesis of index-pattern rules (index-shift-invariant schemes via exact mod-3 SAT, idxsat.py)** -- rule family = products generated by the simultaneous cyclic index shift (r,c)->(r+1,c+1) on A,B,X (not previously searched; the 138 has only a mirror symmetry so this family cannot contain it); the schoolbook gate also validates the encoding
- **#119 rank-24 waypoints (attempt 2: split-based waypoints from Smirnov/Laderman/laneA139)** -- v3 with finishing step budgets queued
- **#115 active learning over cube ordering (v2: 150k-conflict cap, predicted-fast vs random arms)** -- the runtime model is accurate on m=4/5 (R2 0.82) but m=6 unrestricted cubes need >> 150k conflicts (lead's logs: 1-30 min each); 0 points
- **#43 BO streamliners -- scored re-run with finishing step budgets** -- re-run because flipgf3 writes its best state only on completion and the first scored stage was wall-killed; confirms 0 points
- **#119 rank-24 waypoints (v3: finishing step budgets)** -- the rank-24 annealing stage (flipgf3 target 24, phase B only) never completed within 170 s even at 600k steps, so waypoints were the raw split states; the descent reproduces the known floors; 0 points
- **#41 generative model over HKS + SAT repair (v2: sparse-biased sampling, 20k/40k conflict caps)** -- unigram + pairwise co-occurrence model over 118,923 canonical HKS products; all HKS products are +-1 so any hit would be mod-2-visible and could not be a rank 22 (Tomar); 0 points
- **#112 generator-guided program search over move-scoring heuristics (proposal generator)** -- the pure-Python flip-only walker (no plus moves) cannot descend from HKS starts, so the evaluation landscape gives the generator no gradient; a C-level evaluation with plus moves would be needed; 0 points
- **#49 census of coefficient rings in public catalogues** -- local-only census (FMM Lille / Perminov catalogues are outside the sandbox allowlist -> partial, declared): 17,376 HKS schemes are all +-1 (2-integral, mod-2-visible); the archive's 30 other text schemes (Smirnov, Laderman, Lane A, cyclic BILR, addition-paper schemes, C01 144, flip 143) are all +-1 over Z; the only non-2-integral 3x3 rank-23 scheme known locally is the 138 itself (best138_solution.json, coefficients +-2^k, k in [-3,3]); ours138_mod5/mod7 and ctrl_flip_mod5 are modular images, not rational schemes
- **#118 census of non-2-integral schemes in public catalogues** -- duplicate of #49 in the slice CSV; no external catalogue reachable
- **#120 transposition/cyclic-image canonicalisation of the 17,376 HKS schemes** -- the collection is already essentially deduplicated at this level, so 'reduce redundant starts' removes 1 start of 17,376; no scored walk launched (the lead's M7 portfolio covers HKS starts); upper bound on classes under the full signed-monomial group
- **#44 extended: index-shift-invariant exact search, F=2,5,8 at 40 min each (cadical153)** -- closes nothing new; F=11 remains the only proven case; these three instances are candidates for the #121 benchmark set

## Honest reading

- **0 points from 23 methods** (30 scoreboard rows including re-runs). No run produced any exact rational scheme of support <= 138 or rank <= 22; no mod-3 state below the known floors (139 from the Smirnov class, 153 from Laderman, 154-157 from the HKS cbh start) was ever reached, so the independent verifier `verify_s5.py` was exercised only on known schemes (Smirnov/Laderman/Lane A/HKS/schoolbook all pass; a corrupted control fails) and on the idxsat gate output.
- **Runnable (11 distinct methods, several re-run):** #39, #41, #42, #43, #44, #47, #49/#118 (local census), #112, #115, #119, #120. **NOT-RUNNABLE (10):** #40 (no positive class in 16,906 logged cubes), #48 and #50 (external data), #51/#52/#53/#54/#121 (process items; documents written under `docs/`), #113 (one example, inside the forbidden component), #114 (no component labels). **Run by lead:** #122.
- **The one new exact fact:** rank-23 schemes invariant under the simultaneous cyclic index shift (r,c)->(r+1,c+1) on A, B, X with 11 shift-fixed products and 4 orbits cannot have support <= 137 mod 3 (`idxsat.py`, UNSAT in 153 s). The F=2,5,8 cases are open after 40 min each; the encoding passed the schoolbook gate (rank 27 recovered and verified exactly).
- **HKS collection structure:** under the 1,296-element group (6 slot symmetries x row/col permutations x product signs/order) the 17,376 schemes form 17,375 classes (one duplicate pair: 8a4b3dj4m3n/i91w197c347f-000/-001). Deduplication cannot reduce starts; all HKS schemes are +-1, hence mod-2-visible (no rank 22 can hide there, Tomar 2026).
- **Why the ML items failed on their own terms:** the pure-Python flip-only walker built for learned/generated move policies has no plus moves and cannot descend from HKS starts (oh-kim-moon stays at 186 for 4,000 steps under any policy), so fitness has no gradient; the learned logistic policy at best matched plain annealing on the planted-138 gate (v2) and was worse in v1. Surrogate runtime prediction for cubes is accurate on m=4/5 (holdout R2 0.82) but moot at m=6, where no cube closes in 150k conflicts. BO of flipgf3 parameters gains ~3 support units on a 150k-step budget from a 162 start and nothing at the 139 floor.
- **Mis-budgeted first attempts (re-run, declared):** #41 v1 (150k-conflict LIMITs consumed the wall before any log line), #115 v1 (3M-conflict cap: 0 cubes closed), #119 v1/v2 and the #43 scored stage (flipgf3 writes its best state only on completion, so wall-killed seeds report nothing; re-run with finishing step budgets).

## Deviations

1. One CPU core was the rule; brief in-kernel gates (idxsat schoolbook gate 105 s, two ~30-s repair tests, the #112 fitness evaluations ~8 min) overlapped with a detached run, i.e. up to 2 cores for roughly 15 minutes in total.
2. #49/#118 census covers only locally available catalogues (HKS, archive schemes, addition-paper schemes); FMM Lille / Perminov were not fetched (outside the sandbox allowlist) -> "only the 138 is non-2-integral" is provisional.
3. #112 used 26 generator calls (14 + 12 after fixing a response-truncation bug) instead of the planned <= 16.
4. #44 received an extra 120 min beyond the default 20-min budget (declared before launch) because it is the only exact decision procedure in the slice; it closed nothing further.
5. Walker/SAT hits would have been mod-3 schemes needing a lift to Q before scoring; no hit occurred, so no lift was run.
6. CPU-h in the table counts logged method seconds (6.65 h); the slice's wall time was ~7.7 h. [note of 3 November 2026: the measured wall time is 7.3 h, as stated at the top of this report; the paper uses 7.3 h] <!-- correction d04d44e6-wall -->

## Files
`scoreboard_S5.jsonl` (all rows), `verify_s5.py` (independent verifier), `s5lib.py`, `pywalk.py`, `repair.py`, `hksparse.py`, `idxsat.py`, `canon_fast.py`, drivers `drv_*.py`, `m112.py`, `queue.py`, `docs/` (process items), `runs_*/` (logs, summaries) -- bundled in `S5_code_and_logs.tgz`.
