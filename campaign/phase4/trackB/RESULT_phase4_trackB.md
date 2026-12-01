# RESULT — Phase 4, Track B: flip-graph rank-reduction search over F_3 (and F_5, F_7) from every known rank-23 scheme

Generated 2026-10-20 05:46:05 from the logs in `phase4/trackB/runs/`; track started 2026-10-19 20:38:06; main run launched 2026-10-19 21:04:36. Every number below is computed from the JSONL logs by `code/make_result.py`.

## 1. Verdict

**NO rank-22 state was reached.** 17,796 walks from 17,390 distinct starts (17,376 HKS schemes mod 3 plus 14 other schemes mod 3, 5 and 7), 3,559,200,000 flip-graph moves in total (18.2 CPU-h), with a reduction attempted after every move: the minimum rank over all walks is 23; min-rank histogram {23: 17796}. All 17,796 recorded end states were re-verified by independent code (0 failures). HKS coverage: 17,376/17,376 schemes walked.

Declared depth launches (sections 10a/10b): launch 2 = 140 walks × 4,000,000 moves from the 14 non-HKS starts mod 3 (560,000,000 moves, 2.41 CPU-h) and launch 3 = 303 walks × 4,000,000 moves, one per HKS class, mod 3 (1,212,000,000 moves, 4.58 CPU-h): min rank 23 in every walk, all 443 end states independently verified. Grand total: 18,239 walks, 5,331,200,000 moves, 25.2 CPU-h, no state of rank below 23.

Calibrated negative (mod 3): **17,376 HKS starts × 200,000 moves plus 140 walks from the 14 non-HKS starts never left rank 23**; the same holds mod 5 and mod 7 for the non-HKS starts (140 + 140 walks). Flip-graph reachability within a step budget is not exhaustiveness: this says nothing about rank-22 schemes outside the explored flip components (section 8).

## 2. Method

Walker `code/flipgfp2.c` (extension of the phase-1 `flipgfp.c`; MinGW gcc -O3), state = list of rank-one terms u⊗v⊗w over F_p whose sum is the 3×3 matmul tensor mod p (hill convention: u index 3·row+col of A, v of B, w index 3·col+row of C). Moves: Kauers–Moosbauer **flip** on a uniformly chosen ordered pair of products sharing a factor up to scalar (random scalar L ∈ F_p^*; a product whose factor becomes 0 is deleted); **reduction** when two products share two factors up to scalars (merged; attempted after every move, incremental over the modified products so the no-reducible-pair invariant holds at every recorded step); **plus** transition (Arai–Ichikawa–Hukushima adaptive flip graph) a⊗b⊗c + a'⊗b'⊗c' → (a−a')⊗b⊗c + a'⊗(b−b')⊗c + a'⊗b'⊗(c+c') used only at the home rank when the walk has made `plateau` = 1,000 moves without a reduction or when no flip exists (isolated vertex). Excursions are bounded: rank may rise to home+1 only (24 for rank-23 starts); if the walk does not return to ≤ home within `exc` = 10,000 moves the state is reverted to the last home-rank snapshot (a *failed excursion*). Target rank 22: any state of rank ≤ 22 is re-checked internally (729 identities), written to `hits/`, and the worker stops all workers.

Per-walk bookkeeping (JSONL record): min/end rank, moves, flips, reductions, plus moves, excursions (returned / failed), isolated-vertex events, moves at home vs above, **near-reductions** — a pair of products with one slot proportional and another slot at Hamming distance 1 after optimal rescaling (one coordinate away from a reduction) — counted per state (`near_total`, `near_steps`, `near_max`, and `near_states` = distinct visited states having ≥ 1 such pair), **distinct schemes visited** (`distinct_home` = distinct rank-23 states, `distinct_all` = all ranks) via a multiset hash of per-product-normalised terms (u, v scaled to leading coefficient 1, scalars pushed into w) in an open-addressing table of 4·S slots, internal validity check every 100,000 moves and at the end of every walk, and the full end state (27·rank digits) for independent re-verification.

Config (declared in `runs/main/config.json` before launch, identical for every start): p = 3 primary; **S = 200,000 moves per start**, plateau 1,000, exc 10,000, one seed per HKS start, seeds 0–9 per non-HKS start; secondary p = 5 and p = 7 for the non-HKS starts (the 138 in its mod-5 / mod-7 versions). S was fixed from the measured throughput (≈65–75 k moves/s per unloaded worker, ≈3 s per start) so that all 17,376 HKS starts fit in ≈6 h on 3 workers; measured per-walk wall on the shared, fully loaded machine: median 3.39 s, max 6.79 s. Starts: the 17,376 HKS `.exp` schemes parsed from `data/hks_3x3_rank23_collection.tgz` (every one re-verified exactly over Z before use: 17,376 valid, 0 rejected) and the 14 non-HKS starts ['ours138', 'smirnov139', 'laderman', 'laneA_139', 'hks_c235e_139', 'hks142_C01class', 'hks142_nonperfect', 'C01_144', 'bilr_addtlone', 'bilr_addtlthree', 'bilr_addtltwo', 'bilr_lad', 'bilr_twofix', 'bilr_zfzt'] from `data/schemes/` and `data/cyclic_bilr_*.txt` (each verified mod the prime used). Infrastructure: three detached worker processes (`code/bworker.py`) pulling jobs (100 HKS starts per job) from a file queue with exclusive-lock claims; a STOP file halts between starts.

## 3. Gates (pre-registered; all logged in `runs/gates/`)

| gate | requirement | result | verdict |
|---|---|---|---|
| (a) schoolbook → 23 | from the rank-27 schoolbook scheme mod 3 the walker must reach rank 23 within the budget | main-run move policy (plateau 1,000, exc 10,000), 10 seeds × 4,000,000 moves: **7/10 seeds reached rank 23**, at moves 399,451, 842,287, 1,068,100, 1,363,201, 1,764,789, 1,916,518, 2,327,852; the other seeds ended at rank [24]. Pure-flip policy (no forced plus) for comparison: 6/10 seeds, at moves 318,785, 393,351, 938,961, 939,783, 1,832,447, 3,191,509. At the per-start budget S = 200,000 no seed descends below rank 25 (10 seeds: min-rank {26: 4, 27: 2, 25: 4}). | **PASS** (reaches 23; the 27→23 descent needs 0.4–3.2 M moves, i.e. 2–16× the per-start budget S — see caveats) |
| (b) planted reducible instance | a rank-23 scheme with one product split u⊗v⊗w → u⊗v⊗w1 + u⊗v⊗w2 (rank 24) must return to 23 within 10^4 moves | 10 planted instances (5 base schemes × 2 random splits) × 5 seeds, target 23: scramble 0 flips: 50/50 recovered (all at move 0, by the reduction step); after 10 / 100 / 1,000 reduction-free random flips: 50/50, 50/50, 50/50 recovered, latest at move 9 (flips themselves delete products whose factor becomes zero, so most scrambled states were already back at 23: rank-24 after scrambling in 9/0/0 cases). | **PASS** |
| (b′) harder recovery control (not pre-registered; context) | plus move on a rank-23 start, then 100 / 1,000 / 10,000 reduction-free flips, 14 starts × 5 seeds, 10^4 moves to return | recovered 63/70, 62/70, 63/70; but of the walks that were *genuinely* at rank 24 after scrambling (19, 8, 7) only 12, 0, 0 returned within 10^4 moves | informative: a *generic* rank-24 state is not reduced back to 23 in 10^4 moves; returns from excursions in the main run are quick returns near the plus move (section 6) |
| (c) independent validity | every state the walker outputs must pass an independent Brent check mod p (729 identities recomputed from the definition A·B via elementary matrices, plus random-matrix products) | gates: 453 output states (all gate walks' end states + 13 schoolbook rank-23 hit files, 13 valid) → 0 failures; main run: 17,796 end states → 0 failures; internal 100k-move checks: 0 BUG records | **PASS** |

## 4. Totals

| family | p | walks | starts | moves | CPU-h | min-rank histogram | end states verified | reductions (24→23) | excursions (returned / failed) | isolated-vertex walks |
|---|---|---|---|---|---|---|---|---|---|---|
| HKS | 3 | 17,376 | 17,376 | 3,475,200,000 | 17.78 | {23: 17376} | 17,376 | 1,585,117 | 1,763,946 (1,606,435 / 149,076) | 1 |
| nonHKS | 3 | 140 | 14 | 28,000,000 | 0.13 | {23: 140} | 140 | 19,225 | 20,806 (19,350 / 1,377) | 30 |
| nonHKS | 5 | 140 | 14 | 28,000,000 | 0.13 | {23: 140} | 140 | 11,651 | 13,496 (11,750 / 1,652) | 30 |
| nonHKS | 7 | 140 | 14 | 28,000,000 | 0.13 | {23: 140} | 140 | 8,396 | 10,336 (8,477 / 1,756) | 30 |
| **all** | | **17,796** | **17,390** | **3,559,200,000** | **18.17** | {23: 17796} | 17,796 | 1,624,389 | 1,808,584 (1,646,012 / 153,861) | 91 |

Jobs: 177 done (return codes {0: 177}), 177 claimed/in progress, 0 still queued at writing time. Wall per walk (all): quantiles 0/50/95/100 % = 3, 3, 5, 7 s.

## 5. Histogram of minimum rank

Every walk: min rank {23: 17796}. No walk ever produced a state of rank < 23 (`hits/` is empty: 0 files). The reduction machinery itself fired 1,624,389 times (all 24→23 returns from excursions), so the absence of 23→22 reductions is not an absence of reductions.

![distributions](C:/Users/saran/<toolhome>/orgs/5330bd66-7c01-4afe-a32a-6ad8c1c60416/artifacts/proj_5f43adf6d0e9/eb677a18-007d-4fe7-bf9d-a621f6cf9b93/vbf64e7d2_fig_trackB_distributions.png)

## 6. Distinct rank-23 schemes visited and excursion behaviour (HKS, p = 3)

Distinct rank-23 states per start (`distinct_home`, S = 200,000 moves, about half of them at rank 23): quantiles 0/5/25/50/75/95/100 % = 2, 10,366, 46,674, 71,016, 87,851, 106,613, 140,489; total over all HKS walks 1,151,010,127 (sum of per-walk counts; states shared between walks are not de-duplicated across walks). Distribution of per-start counts: {'0-1': 0, '2-100': 11, '101-1000': 77, '1001-10000': 579, '10001-50000': 4030, '50001-max': 12679}. Fraction of moves spent at rank 23: 0.51. Excursions to rank 24: 1,763,946, of which 1,606,435 returned to 23 within 10,000 moves and 149,076 were reverted; walks that hit an isolated vertex (no flip available at rank 23): 1.

**Reading.** The per-start counts fall into clearly separated regimes: starts whose rank-23 flip component (mod 3) is tiny — down to a single scheme (Laderman's scheme has no two products sharing a factor mod 3, so it is an isolated vertex; the walk can only leave it by a plus move and, as the counts show, the excursions return to the same scheme) — and starts in large components where the walk visits a new scheme on most rank-23 moves. For the small-component starts the per-seed counts repeat the same values or exact small multiples of them (e.g. 216 / 432, 3,375 / 6,750 in section 7; 162 / 486 / 1,620 in section 8), which is what one expects when the walk saturates a component and an excursion only occasionally lands in a second component of the same structure: with ~1,000 excursions per walk and at most a handful of component changes, the plus/reduce excursions as implemented return to the component they left in the overwhelming majority of cases (for Laderman's isolated vertex: ~1,000 returns per walk, 1–2 distinct rank-23 states). They therefore provide very little inter-component mobility. This is the main structural caveat on the negative result.

![excursions](C:/Users/saran/<toolhome>/orgs/5330bd66-7c01-4afe-a32a-6ad8c1c60416/artifacts/proj_5f43adf6d0e9/98bb07f6-18e2-47e0-b767-4aa950a8ab64/v7f6b6af1_fig_trackB_excursions.png)

## 7. Non-HKS starts (10 seeds each, p = 3 / 5 / 7)

| start | p | walks | min rank | distinct rank-23 states (min / median / max over seeds) | isolated-vertex walks | excursions (returned) | near-reduction states (median) | near pairs per state |
|---|---|---|---|---|---|---|---|---|
| C01_144 | 3 | 10 | 23 | 42,323 / 81,484 / 107,638 | 0 | 1,056 (969) | 168,417 | 2.37 |
| C01_144 | 5 | 10 | 23 | 62,497 / 79,416 / 102,526 | 0 | 812 (705) | 190,572 | 2.52 |
| C01_144 | 7 | 10 | 23 | 46,931 / 64,032 / 93,035 | 0 | 658 (546) | 192,953 | 2.45 |
| bilr_addtlone | 3 | 10 | 23 | 216 / 216 / 432 | 0 | 943 (838) | 94,337 | 2.18 |
| bilr_addtlone | 5 | 10 | 23 | 3,375 / 3,375 / 6,733 | 0 | 830 (716) | 115,686 | 2.55 |
| bilr_addtlone | 7 | 10 | 23 | 20,368 / 21,038 / 28,715 | 0 | 738 (625) | 144,598 | 2.68 |
| bilr_addtlthree | 3 | 10 | 23 | 14,182 / 69,791 / 84,645 | 0 | 1,024 (933) | 161,734 | 2.51 |
| bilr_addtlthree | 5 | 10 | 23 | 41,096 / 77,707 / 95,773 | 0 | 814 (704) | 186,672 | 2.53 |
| bilr_addtlthree | 7 | 10 | 23 | 52,352 / 64,560 / 91,243 | 0 | 693 (582) | 188,048 | 2.39 |
| bilr_addtltwo | 3 | 10 | 23 | 216 / 216 / 432 | 0 | 917 (808) | 110,391 | 3.37 |
| bilr_addtltwo | 5 | 10 | 23 | 3,375 / 3,375 / 6,750 | 0 | 731 (607) | 127,643 | 3.61 |
| bilr_addtltwo | 7 | 10 | 23 | 19,923 / 20,684 / 21,426 | 0 | 663 (540) | 153,308 | 3.65 |
| bilr_lad | 3 | 10 | 23 | 1 / 1 / 2 | 10 | 1,108 (908) | 190,190 | 3.79 |
| bilr_lad | 5 | 10 | 23 | 1 / 1 / 2 | 10 | 1,139 (939) | 193,048 | 3.50 |
| bilr_lad | 7 | 10 | 23 | 1 / 1 / 2 | 10 | 865 (665) | 193,638 | 3.07 |
| bilr_twofix | 3 | 10 | 23 | 30,760 / 84,287 / 108,943 | 0 | 1,047 (962) | 163,705 | 2.32 |
| bilr_twofix | 5 | 10 | 23 | 65,401 / 76,398 / 97,386 | 0 | 812 (707) | 179,832 | 2.07 |
| bilr_twofix | 7 | 10 | 23 | 57,544 / 67,353 / 94,074 | 0 | 710 (598) | 176,956 | 1.87 |
| bilr_zfzt | 3 | 10 | 23 | 11 / 21 / 33 | 10 | 6,868 (6,775) | 123,432 | 1.30 |
| bilr_zfzt | 5 | 10 | 23 | 3 / 5 / 8 | 10 | 2,166 (2,011) | 112,398 | 0.93 |
| bilr_zfzt | 7 | 10 | 23 | 1 / 2 / 4 | 10 | 1,181 (1,006) | 111,457 | 0.96 |
| hks142_C01class | 3 | 10 | 23 | 43,760 / 66,436 / 76,869 | 0 | 968 (872) | 154,768 | 2.25 |
| hks142_C01class | 5 | 10 | 23 | 58,029 / 75,804 / 106,096 | 0 | 788 (675) | 190,267 | 2.37 |
| hks142_C01class | 7 | 10 | 23 | 52,870 / 63,124 / 80,711 | 0 | 656 (541) | 193,342 | 2.45 |
| hks142_nonperfect | 3 | 10 | 23 | 162 / 681 / 90,236 | 0 | 1,048 (959) | 94,378 | 2.32 |
| hks142_nonperfect | 5 | 10 | 23 | 1,447 / 1,875 / 3,750 | 0 | 949 (849) | 104,334 | 2.42 |
| hks142_nonperfect | 7 | 10 | 23 | 9,565 / 9,594 / 18,560 | 0 | 714 (595) | 133,668 | 2.55 |
| hks_c235e_139 | 3 | 10 | 23 | 21,135 / 34,746 / 68,669 | 0 | 1,084 (1,003) | 115,642 | 1.87 |
| hks_c235e_139 | 5 | 10 | 23 | 63,103 / 76,387 / 90,157 | 0 | 796 (685) | 187,036 | 2.21 |
| hks_c235e_139 | 7 | 10 | 23 | 48,836 / 63,000 / 73,497 | 0 | 632 (515) | 190,598 | 2.19 |
| laderman | 3 | 10 | 23 | 1 / 1 / 2 | 10 | 1,257 (1,057) | 190,108 | 3.80 |
| laderman | 5 | 10 | 23 | 1 / 1 / 1 | 10 | 1,010 (810) | 193,481 | 3.49 |
| laderman | 7 | 10 | 23 | 1 / 1 / 1 | 10 | 860 (660) | 193,814 | 3.13 |
| laneA_139 | 3 | 10 | 23 | 16,531 / 34,325 / 77,950 | 0 | 1,004 (912) | 120,926 | 2.03 |
| laneA_139 | 5 | 10 | 23 | 61,507 / 83,945 / 103,698 | 0 | 869 (764) | 186,549 | 2.20 |
| laneA_139 | 7 | 10 | 23 | 43,977 / 51,698 / 73,267 | 0 | 564 (435) | 190,948 | 2.28 |
| ours138 | 3 | 10 | 23 | 972 / 1,134 / 1,224 | 0 | 1,364 (1,317) | 55,847 | 1.77 |
| ours138 | 5 | 10 | 23 | 14,747 / 26,538 / 29,592 | 0 | 928 (833) | 122,476 | 2.20 |
| ours138 | 7 | 10 | 23 | 35,189 / 60,410 / 76,184 | 0 | 779 (668) | 179,426 | 2.37 |
| smirnov139 | 3 | 10 | 23 | 19,343 / 36,560 / 99,802 | 0 | 1,118 (1,037) | 111,105 | 1.87 |
| smirnov139 | 5 | 10 | 23 | 61,217 / 84,630 / 92,687 | 0 | 852 (745) | 185,832 | 2.15 |
| smirnov139 | 7 | 10 | 23 | 43,008 / 62,526 / 75,200 | 0 | 623 (501) | 191,207 | 2.26 |

## 8. HKS classes

The 17,376 schemes fall into 303 HKS classes (name prefix). Per-class table: `trackB_hks_class_table.csv`; per-start records: `trackB_hks_per_start.csv`. Classes with the smallest median component counts (likely tiny rank-23 flip components mod 3):

| class | schemes | min rank | distinct rank-23 states median (min–max) | isolated-vertex walks | excursion return fraction |
|---|---|---|---|---|---|
| 11a2b2dj3k3nw | 1 | 23 | 36 (36–36) | 0 | 0.92 |
| 12a2b2d3k3nw | 1 | 23 | 36 (36–36) | 0 | 0.96 |
| 14a2bd2m4n | 3 | 23 | 72 (36–384) | 0 | 0.88 |
| 8a4b4d4k3n | 3 | 23 | 72 (63–13,677) | 0 | 0.91 |
| 9a4b3d4m3n | 3 | 23 | 144 (72–88,942) | 0 | 0.92 |
| 11a2b2dej3k3n | 3 | 23 | 162 (162–486) | 0 | 0.90 |
| 13a3bdjm4n | 17 | 23 | 216 (216–70,493) | 0 | 0.91 |
| 14a2bdjm4n | 5 | 23 | 252 (216–23,177) | 0 | 0.91 |
| 11a3bdhj2m3np | 2 | 23 | 297 (234–360) | 0 | 0.94 |
| 10a2bc2dej3k3n | 3 | 23 | 486 (162–1,620) | 0 | 0.88 |
| 9a3bcd2ejm4ns | 1 | 23 | 729 (729–729) | 0 | 0.91 |
| 10a2bc2dj2k4ns | 1 | 23 | 768 (768–768) | 0 | 0.87 |

Classes with the largest median counts:

| class | schemes | min rank | distinct rank-23 states median (min–max) | isolated-vertex walks | excursion return fraction |
|---|---|---|---|---|---|
| 10a2bcdegjk4ns | 1 | 23 | 104,388 (104,388–104,388) | 0 | 0.96 |
| 10a2bcdegm4n2s | 1 | 23 | 101,332 (101,332–101,332) | 0 | 0.95 |
| 10a2bc2degj4ns | 9 | 23 | 99,313 (79,226–125,081) | 0 | 0.94 |
| 8a2b2c2dgjkm4ns | 2 | 23 | 98,131 (93,879–102,383) | 0 | 0.94 |
| 8a3bc2degj4n2s | 3 | 23 | 98,051 (79,315–105,755) | 0 | 0.93 |
| 9a2bc2degj4n2s | 2 | 23 | 98,016 (96,865–99,166) | 0 | 0.93 |
| 13abcdeg4ns | 16 | 23 | 97,794 (54,843–117,141) | 0 | 0.93 |
| 8a3bc2dg2jm4ns | 34 | 23 | 96,289 (17,686–123,962) | 0 | 0.93 |

## 9. Near-reductions

Definition used: a pair of products (i, j) with one slot proportional (so a flip exists) and another slot at Hamming distance exactly 1 after the best rescaling — one coordinate change away from a reduction. Per state (HKS, p = 3) the mean number of such pairs is 2.42 (quantiles 5/50/95 % of per-walk means 2, 2, 3); distinct states with ≥ 1 near pair per walk: quantiles 0/25/50/75/100 % = 46,492, 137,647, 161,742, 177,621, 189,203; maximum number of near pairs in one state: 12. Near pairs are therefore ubiquitous at rank 23 (≈ 2–3 per state) and far from rare events; a reduction requires the *third* slot to become exactly proportional as well; the 8,415,987,445 near-pair observations (states at rank 23 and 24, counted with multiplicity) produced 1,585,117 reductions, every one of them a 24→23 return and none a 23→22 step. The statistic is not a useful predictor of reducibility; it is recorded because it was pre-registered.

## 10a. Declared launch2 (same code and move policy; config in `runs/launch2/config.json`, declared before it ran)

Launch 2 (declared 22:40, before the HKS pass finished, to run only after it): depth complement to the breadth-first main run — same walker, same move policy, S = 4,000,000 moves per walk (20x the main-run S, matching the 27->23 descent lengths seen in gate (a)), p = 3, 10 seeds per start. Runs on the same 3 workers once the HKS queue is empty; stops at the wall deadline (unfinished walks are not counted). Result: 140 walks from 14 starts, S = 4,000,000, p = 3; 560,000,000 moves, 2.41 CPU-h; **min-rank histogram {23: 140}**; 140 end states independently verified, 0 failures; distinct rank-23 states per walk quantiles 0/25/50/75/100 % = 2, 1,512, 358,908, 804,979, 1,668,299.

| start | walks | min rank | distinct rank-23 states median | max | excursions (returned) |
|---|---|---|---|---|---|
| C01_144 | 10 | 23 | 1,060,716 | 1,362,145 | 20,509 (18,749) |
| bilr_addtlone | 10 | 23 | 1,728 | 2,376 | 18,031 (15,889) |
| bilr_addtlthree | 10 | 23 | 527,208 | 1,078,618 | 20,533 (18,782) |
| bilr_addtltwo | 10 | 23 | 1,512 | 2,160 | 18,116 (15,984) |
| bilr_lad | 10 | 23 | 6 | 12 | 23,886 (19,896) |
| bilr_twofix | 10 | 23 | 897,696 | 1,668,299 | 20,362 (18,575) |
| bilr_zfzt | 10 | 23 | 254 | 148,760 | 112,880 (111,282) |
| hks142_C01class | 10 | 23 | 492,726 | 804,779 | 20,300 (18,532) |
| hks142_nonperfect | 10 | 23 | 687,291 | 1,523,736 | 21,219 (19,564) |
| hks_c235e_139 | 10 | 23 | 792,844 | 1,633,255 | 20,566 (18,835) |
| laderman | 10 | 23 | 5 | 7 | 24,010 (20,020) |
| laneA_139 | 10 | 23 | 820,532 | 1,172,805 | 20,616 (18,891) |
| ours138 | 10 | 23 | 5,198 | 362,239 | 25,463 (24,137) |
| smirnov139 | 10 | 23 | 824,610 | 1,575,093 | 20,388 (18,641) |

## 10b. Declared launch3 (same code and move policy; config in `runs/launch3/config.json`, declared before it ran)

Launch 3 (declared before running, after launch 2 finished): depth complement across all HKS classes - S = 4,000,000 moves, p = 3, one seed per class representative; walks not finished by the wall deadline (STOP file) are not counted. Result: 303 walks from 303 starts, S = 4,000,000, p = 3; 1,212,000,000 moves, 4.58 CPU-h; **min-rank histogram {23: 303}**; 303 end states independently verified, 0 failures; distinct rank-23 states per walk quantiles 0/25/50/75/100 % = 42, 485,241, 767,278, 1,070,374, 1,734,582.

Classes covered: 303 of 303 (per-walk table `trackB_launch3_per_walk.csv`); classes with the fewest distinct rank-23 states at 4 M moves: 11a2b2dj3k3nw (42); 12a3bdejk4n (25,552); 12a4bdgj4n (58,292); 10a2b2d2ef2jk3n (59,372); 13a2bcdm4ns (65,799); 11a3bc2d2j4n (80,140); 10a3b3d3j4n (103,426); 12a3bdh3m3n (111,578).

## 11. Literature context (context only; none of it re-run here)

* Kauers & Moosbauer (ISSAC 2023) introduced flip graphs and found their new schemes mostly over F_2, with reductions as the rank-lowering event and plus transitions (Arai, Ichikawa & Hukushima, ISSAC 2024, "adaptive flip graph") to escape plateaus; Moosbauer & Poole (ISSAC 2025) added symmetry. For 3×3 these searches rediscover rank 23 and never produced 22; after Tomar (arXiv 2610.11823, Oct 2026) R_{F_2}(⟨3,3,3⟩) = 23 is a theorem, so mod-2 flip graphs cannot contain a rank-22 vertex at all, and R_Z = 23 follows.
* Perminov's open-source framework (arXiv 2603.02398, Mar 2026; follow-up arXiv 2606.02480) runs flip graphs over Z_2, Z_3 and the integer ternary set Z_T with meta-dimensional operators, improving 79 formats, none of them 3×3×3 (where the best remains 23). Its Z_3 runs are the published analogue of this track's primary modulus; our walk differs in that it starts from every published rank-23 scheme rather than from the standard algorithm and in bounding excursions to rank 24.
* Consequence used in the pre-registration: a rank-22 scheme over Q must have an even denominator, so it can only be seen mod odd primes; a rank-22 F_3 scheme would be a Hensel-lift candidate to Z[1/2]. None was found.

## 12. Honest reading and caveats

1. **Negative, calibrated, not exhaustive.** 17,376 + 420 walks × 200,000 moves, reductions attempted at every move, never left rank 23 at p = 3, 5, 7. This covers the flip components (mod p) reachable from the published schemes within S moves and with rank-24 excursions of ≤ 10,000 moves. It is not a proof: rank-22 schemes, if any exist over F_3, may lie in flip components not containing any published scheme, or farther than S moves away.
2. **Budget vs. descent length.** Gate (a) shows a 27→23 descent needs 0.4–3.2 M moves; S = 200,000 is 2–16× smaller, chosen so that every HKS start could be covered. A 23→22 reduction, if reachable by flips at all, may need comparable path lengths; the breadth-first design (every start, short walks) trades depth for coverage.
3. **Component trapping.** Many starts (Laderman and other classes with tiny `distinct_home`) live in very small rank-23 flip components mod 3, and the plus/reduce excursion mechanism as implemented returns to the same component almost always (section 6, gate b′). For such starts the walk effectively tests only that component. A stronger escape mechanism (deeper excursions, random restarts from basis-changed copies, or Perminov-style meta operators) would be needed to extend reach.
4. **Mod 5 and mod 7** are secondary (non-HKS starts only); reductions require exact proportionality, which is rarer over larger fields, and the per-walk reduction counts fall accordingly (section 4).
5. **No ternary / ±1 restriction** was imposed (pointless for rank 22 after Tomar); coefficients range over all of F_p.
6. Shared machine: the other two tracks kept all 8 cores busy, so wall times per walk were ≈ 25 % above the calibration; this affected only the schedule, not S.

## 13. Deviations from the pre-registration / task text

* The non-HKS start set has 14 schemes (the task's enumeration: 138, Smirnov, Laderman, Lane A 139, HKS c235e, both 142s, C01 144, six BILR) rather than the pre-registration's '10 non-HKS starts'.
* Gate (b′) (plus-then-scramble recovery) is an extra control, not pre-registered; it is reported for context and does not change the gate verdicts.
* The first launch (21:00) was stopped after 4 minutes because two workers claimed the same job; the partial logs were discarded and the run relaunched at 2026-10-19 21:04:36 with exclusive-lock claiming. No records from the first launch are counted.
* The near-reduction statistic was implemented as 'one slot proportional and another slot at Hamming distance 1 after rescaling' (the task text's 'u, v or w differ in ≤ 1 coordinate' is ambiguous about the scaling and about which slots); the exact definition is in the source.

## 14. Files

* `code/flipgfp2.c` — walker (this document's section 2); `code/bworker.py` — queue worker; `code/tbcommon.py` — independent verifier (`brent_residual` from elementary matrices, `brent_fast`, random-matrix check), HKS parser; `code/analyze.py`, `code/make_result.py` — this report.
* `LAUNCHES.md` (all three launches); `runs/launch2/`, `runs/launch3/` (config, logs); `runs/main/config.json`, `LAUNCH.json`, `logs/*.jsonl` (one record per walk incl. end state), `done/*.json`; `runs/gates/` — gate logs and `gate_c_verification.json`; `runs/starts/` — start lists (HKS parsed to the hill convention).
* Tables: `trackB_nonhks_table.csv`, `trackB_hks_class_table.csv`, `trackB_hks_per_start.csv`, `trackB_nonhks_per_walk.csv`; figures `fig_trackB_distributions.png`, `fig_trackB_excursions.png`.
