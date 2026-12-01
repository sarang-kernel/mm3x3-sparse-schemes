# RESULT (phase 6): cross-field clues — the border-rank obstruction, the barrier height between basins, and the basin census

> **Citation erratum (23 Oct 2026, phase 7).** "the move set is provably incomplete" holds only for the capped rank-23 moves run here; the full flip graph is weakly connected (Kauers–Moosbauer, ISSAC 2023, Thm 9). The basin census has a precedent in Kauers–Moosbauer's F₂ component census. The border-rank obstruction is standard (Bini et al. 1979; de Silva–Lim 2008; Landsberg 2012); symmetric exclusions relate to Jason Yang (ISSAC 2024) and Burichenko (arXiv 2211.03404, 2211.06485). Lane A and class D are new integer classes but reduce mod 2 to Smirnov's F₂ class (RESULT_phase7 §2). Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Direction from the user (20 Oct 2026): try concepts from physics, quantum physics, biology, chemistry, SDP/lattice reformulations, and then from any field at all (knitting, dance, games, crafts), and document everything.  Catalogues: `CLUES_cross_field.md` (physics/quantum/biology/chemistry/SDP, one experiment), `IMAGINATION_catalogue.md` (30 analogies from crafts, arts, games and everyday fields; three became experiments).  Scoring rule unchanged from phase 5: a point is an independently verified rank-23 scheme of support ≤ 138, or any rank ≤ 22, reached from a start outside the 138's flip component.  **Points this phase: 0.**

## 1. The SDP / relaxation obstruction (decided on paper, measured numerically)
Any relaxation continuous in the tensor — SDP/Lasserre hierarchies, nuclear norm, ALS, gradient descent, Riemannian methods — optimises over the closure of the rank-≤r set, i.e. border rank.  For ⟨3,3,3⟩ the border rank is ≤ 20 (Smirnov) while the rank is 23 over F_2 and Z (Tomar) and ≤ 23 over Q; the question "22 or 23?" lives entirely in the non-closed part, exactly as for the W-state (rank 3, border rank 2).  Measured (ALS, 1,500 sweeps, best of 3 starts): rank 22 — residual 0.210 → 0.107 while the largest coefficient grows 25 → 53 (degeneration); rank 23 — residual 1.000 → 0.029 with bounded coefficients 9 → 11 (a genuine solution).  Phase-5 slice S3 supplies the complement: every exact numerical rank-23 solution lies on a 30–48-dimensional family and is dense (support 579–621).  Conclusion: the relaxation toolbox cannot see the target; only methods discontinuous in the data (exact finite-field search, substitution method, flattening/rigidity certificates) have ever decided a case.

## 2. Barrier height between Smirnov's basin and the 138's (plus-augmented BFS, mod 3)
Chemistry (transition states), biology (neutral networks) and physics (percolation) all ask the same question: how high must one climb to leave a basin?  `flipbfs_exc.c` enumerates the *home set* (all rank-23 states of support ≤ CAP reachable by flips + reductions) and from every home state tests every depth-d excursion through rank-24 states of support ≤ CAP24 (plus transition, then flips, then a reduction) for a return to a rank-23 state of support ≤ CAP.  Gate: from the one-flip 139 (`new139_flip_of_138.txt`) the excursion search reaches the 138 (`runs/SUP138_1.txt`).  From Smirnov's 139:

| CAP/CAP24 | depth | status | home states | edges | excursions tested | returned to rank 23 | min support | products shared with the 138 | s |
|---|---|---|---|---|---|---|---|---|---|
| 142/140 | 1 | CLOSED | 39 | 368 | 252 | 0 | 140 | 0 | 1 |
| 143/141 | 1 | CLOSED | 81 | 984 | 1,902 | 16 | 140 | 0 | 1 |
| 143/142 | 2 | CLOSED | 81 | 3,336 | 287,918 | 2,368 | 140 | 0 | 5 |
| 145/143 | 1 | CLOSED | 282 | 5,768 | 34,108 | 1,544 | 140 | 0 | 3 |
| 147/145 | 1 | CLOSED | 769 | 38,044 | 292,488 | 24,156 | 140 | 0 | 13 |
| 150/148 | 1 | CLOSED | 2,563 | 444,740 | 3,670,358 | 387,340 | 140 | 0 | 88 |
| 150/150 | 2 | CLOSED | 2,563 | 31,568,508 | 465,696,498 | 31,511,108 | 140 | 0 | 2684 |
| 153/151 | 1 | CLOSED | 6,231 | 3,093,172 | 26,565,112 | 2,928,460 | 140 | 0 | 673 |
| 155/153 | 1 | CLOSED | 9,733 | 8,964,208 | 79,841,826 | 8,682,992 | 140 | 0 | 1579 |
| 158/156 | 1 | CLOSED | 15,687 | 33,682,696 | 319,052,932 | 33,179,880 | 140 | 0 | 4729 |

At every cap the home set found with excursions is identical in size to the pure-flip component (S2 method 111 / `flipbfs.c`): the excursions return only to states already in the component.  No state of support ≤ 138 and no rank drop appeared in 895,443,394 tested excursions; no reached state shares a single product with the 138.  The barrier between the two basins is therefore higher than every cap tested (158 with depth-1 excursions through support 156); a depth-2 run at 150/150 exceeded a 50-minute wall and remains open.  Barrier CPU: 2.7 h.

## 3. Knot theory: a GL_k rewriting move (decided on paper)
Reidemeister moves are a *complete* move set for knot diagrams; ours is not (Laderman is isolated mod 3; the basins are disjoint).  The natural generalisation — an arbitrary GL_k change of basis on a group of k products sharing a factor — adds nothing over F_3: flips (transvections) plus per-product scaling already generate GL_k(F_3) on such a group.  Any repair must connect products that share no factor; the plus transition is the only known move of that kind.  A provably complete move set for bilinear schemes is an open theoretical problem.

## 4. Basin census (M9; change ringing / endgame tablebases → exhaustive enumeration) — complete
Exhaustive pure-flip BFS mod 3 (`flipbfs.c`, flips + reductions, CAP = start support + 8, at most 175; state limit 10⁶; wall 1,500 s) from 318 starts: the 303 HKS class representatives (`phase5/M7_hks_portfolio/reps/`), Smirnov, Laderman, Lane A, c235e, the two 142s, C01 144, the flip-graph 143, six BILR cyclic schemes and the 138 itself.  Recorded per start: component size, edges, rank-drop hits, floor support, maximum number of products shared with the 138 over the component.

Summary (318 starts): status {'CLOSED': 318}; floor support distribution:

| floor support | starts |
|---|---|
| 138 | 1 |
| 139 | 16 |
| 141 | 26 |
| 142 | 9 |
| 143 | 30 |
| 144 | 51 |
| 146 | 9 |
| 147 | 36 |
| 148 | 31 |
| 149 | 39 |
| 150 | 7 |
| 151 | 7 |
| 152 | 17 |
| 153 | 3 |
| 154 | 15 |
| 155 | 2 |
| 156 | 6 |
| 157 | 2 |
| 158 | 5 |
| 159 | 3 |
| 186 | 2 |
| 201 | 1 |

Rank-drop hits over all components: 0.  Starts whose floor is ≤ 139 (other than the 138): 16 (10a4b4dj4n, 11a3b3d2k4n, 11a3b3djk4n, 11a4b3dk4n, 11a5b3d4n, 9a5b5d4n, smirnov, laneA139, 10a4b4dk4n, 10a5b4d4n, 11a3b3dkm4n, 11a4b3dm4n, 11a3b3d2j4n, 11a4b3dj4n, 11a4b4d4n, c235e).  Starts reaching ≤ 138 other than the 138's own start: **0**.  Maximum products shared with the 138 by any state in any other basin: **1**.  Starts whose component improves on the start support: 283 of 318.  Component sizes: median 2513, max 962622.  8 starts have a component whose size equals Smirnov's component at the same cap (39/81/282/769/2,563/6,231/9,733 at caps 142/143/145/147/150/153/155) — either Smirnov's basin itself or an isomorphic one (identical component statistics do not imply equivalence: see §6).  Three BILR starts (support 186, 186, 201) lie above the 175 cap and record one-state components (floor = start).  Census CPU: 2.02 h.

Full table (sorted by floor):

| start | start support | cap | status | size | edges | rank hits | floor | max shared with 138 | s |
|---|---|---|---|---|---|---|---|---|---|
| ours138_mod3 | 138 | 146 | CLOSED | 233 | 1,952 | 0 | 138 | 21 | 0.1 |
| 11a3b3d2j4n | 139 | 147 | CLOSED | 769 | 6,944 | 0 | 139 | 0 | 0.5 |
| c235e | 139 | 147 | CLOSED | 769 | 6,944 | 0 | 139 | 0 | 0.5 |
| laneA139 | 139 | 147 | CLOSED | 769 | 6,944 | 0 | 139 | 1 | 0.5 |
| smirnov | 139 | 147 | CLOSED | 769 | 6,944 | 0 | 139 | 0 | 0.5 |
| 11a4b3dj4n | 140 | 148 | CLOSED | 1,193 | 11,672 | 0 | 139 | 0 | 0.7 |
| 11a3b3djk4n | 141 | 149 | CLOSED | 1,795 | 18,932 | 0 | 139 | 0 | 1.1 |
| 11a4b4d4n | 141 | 149 | CLOSED | 1,795 | 18,932 | 0 | 139 | 0 | 1.0 |
| 11a5b3d4n | 141 | 149 | CLOSED | 1,795 | 18,932 | 0 | 139 | 0 | 1.2 |
| 11a4b3dk4n | 142 | 150 | CLOSED | 2,563 | 28,700 | 0 | 139 | 0 | 1.5 |
| 11a4b3dm4n | 142 | 150 | CLOSED | 2,563 | 28,700 | 0 | 139 | 0 | 1.6 |
| 10a4b4dj4n | 143 | 151 | CLOSED | 3,551 | 42,388 | 0 | 139 | 0 | 2.2 |
| 11a3b3d2k4n | 143 | 151 | CLOSED | 3,551 | 42,388 | 0 | 139 | 0 | 2.4 |
| 11a3b3dkm4n | 143 | 151 | CLOSED | 3,551 | 42,388 | 0 | 139 | 0 | 2.2 |
| 10a5b4d4n | 144 | 152 | CLOSED | 4,787 | 60,220 | 0 | 139 | 0 | 3.5 |
| 10a4b4dk4n | 145 | 153 | CLOSED | 6,231 | 82,356 | 0 | 139 | 0 | 3.9 |
| 9a5b5d4n | 147 | 155 | CLOSED | 9,733 | 140,608 | 0 | 139 | 0 | 5.6 |
| 13a2bdgjm4n | 141 | 149 | CLOSED | 1,410 | 13,286 | 0 | 141 | 0 | 0.9 |
| 14abcdej4n | 142 | 150 | CLOSED | 2,256 | 23,158 | 0 | 141 | 0 | 1.4 |
| 11a3b2dgjm4n | 144 | 152 | CLOSED | 5,381 | 62,938 | 0 | 141 | 0 | 3.2 |
| 11a4b2dej4n | 144 | 152 | CLOSED | 878 | 8,224 | 0 | 141 | 0 | 0.4 |
| 12a3bdgjm4n | 144 | 152 | CLOSED | 5,381 | 62,938 | 0 | 141 | 0 | 3.3 |
| 13a3bdej4n | 144 | 152 | CLOSED | 878 | 8,224 | 0 | 141 | 0 | 0.5 |
| 12a2b2de2j4n | 145 | 153 | CLOSED | 1,064 | 10,420 | 0 | 141 | 0 | 0.5 |
| 12a2bc2djk4n | 145 | 153 | CLOSED | 7,405 | 91,618 | 0 | 141 | 0 | 4.2 |
| 11a3b2de2j4n | 146 | 154 | CLOSED | 1,244 | 12,538 | 0 | 141 | 0 | 0.5 |
| 9a3b3de3j4n | 146 | 154 | CLOSED | 1,244 | 12,538 | 0 | 141 | 0 | 0.5 |
| 10a4b2dgjm4n | 147 | 155 | CLOSED | 13,651 | 185,370 | 0 | 141 | 0 | 9.9 |
| 11a4bdgjm4n | 147 | 155 | CLOSED | 13,651 | 185,370 | 0 | 141 | 0 | 8.0 |
| 12a3b2djk4n | 147 | 155 | CLOSED | 1,422 | 14,778 | 0 | 141 | 0 | 0.6 |
| 13a2bcdej4n | 147 | 155 | CLOSED | 13,651 | 185,370 | 0 | 141 | 0 | 7.9 |
| 13a2bdegj4n | 147 | 155 | CLOSED | 13,651 | 185,370 | 0 | 141 | 0 | 7.8 |
| 13a2bdejk4n | 147 | 155 | CLOSED | 1,422 | 14,778 | 0 | 141 | 0 | 0.7 |
| 11a3b2d2jm4n | 148 | 156 | CLOSED | 1,590 | 16,938 | 0 | 141 | 0 | 0.7 |
| 11a3b2djm4ns | 148 | 156 | CLOSED | 16,923 | 238,514 | 0 | 141 | 0 | 11.7 |
| 13a2b2djk4n | 148 | 156 | CLOSED | 1,590 | 16,938 | 0 | 141 | 0 | 0.8 |
| 12a2b2dejk4n | 149 | 157 | CLOSED | 1,723 | 18,692 | 0 | 141 | 1 | 0.8 |
| 12a2b2djk4ns | 150 | 158 | CLOSED | 25,455 | 384,418 | 0 | 141 | 0 | 15.2 |
| 9a3b3de2jk4n | 150 | 158 | CLOSED | 1,855 | 20,556 | 0 | 141 | 0 | 0.8 |
| 9a5b2dgjm4n | 150 | 158 | CLOSED | 25,455 | 384,418 | 0 | 141 | 0 | 15.2 |
| 10a4b2djm4ns | 151 | 159 | CLOSED | 29,218 | 452,414 | 0 | 141 | 0 | 17.5 |
| 9a5b2djm4ns | 152 | 160 | CLOSED | 33,394 | 532,136 | 0 | 141 | 0 | 18.8 |
| 11a3bdgj2m4n | 158 | 166 | CLOSED | 49,232 | 855,372 | 0 | 141 | 0 | 33.6 |
| 14a2b2dj4n | 142 | 150 | CLOSED | 1,047 | 9,756 | 0 | 142 | 0 | 0.6 |
| hks142a | 142 | 150 | CLOSED | 72 | 536 | 0 | 142 | 0 | 0.1 |
| hks142b | 142 | 150 | CLOSED | 1,047 | 9,756 | 0 | 142 | 0 | 0.7 |
| 12a3b2d2j4n | 143 | 151 | CLOSED | 1,773 | 18,030 | 0 | 142 | 0 | 1.1 |
| 15a2b2d4n | 143 | 151 | CLOSED | 1,773 | 18,030 | 0 | 142 | 0 | 1.1 |
| 10a4b3d2j4n | 146 | 154 | CLOSED | 6,322 | 78,354 | 0 | 142 | 0 | 3.9 |
| 12a3b3dj4n | 146 | 154 | CLOSED | 6,322 | 78,354 | 0 | 142 | 0 | 4.1 |
| 13a3b2dm4n | 151 | 159 | CLOSED | 26,974 | 415,866 | 0 | 142 | 0 | 18.8 |
| 10a4b2d2jm4n | 152 | 160 | CLOSED | 33,461 | 533,384 | 0 | 142 | 0 | 22.2 |
| 12abcdegj4ns | 143 | 151 | CLOSED | 3,053 | 29,626 | 0 | 143 | 0 | 2.2 |
| flipgraph143 | 143 | 151 | CLOSED | 3,053 | 29,626 | 0 | 143 | 0 | 2.3 |
| 13a3b2dj4n | 144 | 152 | CLOSED | 777 | 7,080 | 0 | 143 | 0 | 0.5 |
| 13abcdeg4ns | 144 | 152 | CLOSED | 5,646 | 60,164 | 0 | 143 | 0 | 4.1 |
| 11a2bcdgjm4ns | 146 | 154 | CLOSED | 16,403 | 198,598 | 0 | 143 | 0 | 11.3 |
| 11a2bcdegj4ns | 147 | 155 | CLOSED | 26,240 | 336,996 | 0 | 143 | 0 | 19.2 |
| 10a2bc2dgjk4ns | 148 | 156 | CLOSED | 39,853 | 534,362 | 0 | 143 | 0 | 30.5 |
| 12a2bcdeg4ns | 149 | 157 | CLOSED | 57,896 | 809,530 | 0 | 143 | 0 | 40.9 |
| 8a3bc3dgjk4ns | 149 | 157 | CLOSED | 57,896 | 809,530 | 0 | 143 | 0 | 35.0 |
| 9a3bc2dgjm4ns | 149 | 157 | CLOSED | 57,896 | 809,530 | 0 | 143 | 0 | 38.6 |
| 8a3bc2dg2jm4ns | 150 | 158 | CLOSED | 82,615 | 1,199,856 | 0 | 143 | 0 | 61.9 |
| 9a3bc2dgjk4ns | 150 | 158 | CLOSED | 82,615 | 1,199,856 | 0 | 143 | 0 | 58.8 |
| 10a3bcdgjm4ns | 151 | 159 | CLOSED | 112,542 | 1,684,134 | 0 | 143 | 0 | 89.8 |
| 10a3bcdegj4ns | 152 | 160 | CLOSED | 149,315 | 2,303,996 | 0 | 143 | 0 | 103.1 |
| 7a4bc3dgjm4ns | 152 | 160 | CLOSED | 149,315 | 2,303,996 | 0 | 143 | 1 | 101.7 |
| 9a2bc2deg2j4ns | 152 | 160 | CLOSED | 149,315 | 2,303,996 | 0 | 143 | 0 | 103.0 |
| 7a4bc2dg2jm4ns | 153 | 161 | CLOSED | 194,129 | 3,077,342 | 0 | 143 | 0 | 134.6 |
| 10a2bc2deg4n2s | 154 | 162 | CLOSED | 243,227 | 3,945,486 | 0 | 143 | 0 | 192.8 |
| 10a2bc2degj4ns | 154 | 162 | CLOSED | 243,227 | 3,945,486 | 0 | 143 | 0 | 184.7 |
| 9a2bc2degj4n2s | 155 | 163 | CLOSED | 298,992 | 4,961,298 | 0 | 143 | 0 | 213.7 |
| 10a2bcdegm4n2s | 156 | 164 | CLOSED | 359,773 | 6,089,384 | 0 | 143 | 0 | 297.4 |
| 17abd4n | 156 | 164 | CLOSED | 16,736 | 275,240 | 0 | 143 | 0 | 9.0 |
| 8a2b2c2dg2jm4ns | 156 | 164 | CLOSED | 359,773 | 6,089,384 | 0 | 143 | 0 | 240.5 |
| 8a3bc2degj4n2s | 156 | 164 | CLOSED | 359,773 | 6,089,384 | 0 | 143 | 0 | 222.3 |
| 8a4bc2dgjm4ns | 156 | 164 | CLOSED | 359,773 | 6,089,384 | 0 | 143 | 0 | 238.6 |
| 7a3bc2deg2j4n2s | 158 | 166 | CLOSED | 484,893 | 8,497,148 | 0 | 143 | 0 | 287.6 |
| 12abcdegk4ns | 160 | 168 | CLOSED | 606,413 | 10,934,376 | 0 | 143 | 0 | 396.4 |
| 8a2b2c2dgjkm4ns | 162 | 170 | CLOSED | 711,395 | 13,128,676 | 0 | 143 | 0 | 419.3 |
| 9a3bc2deg4n2s | 162 | 170 | CLOSED | 711,395 | 13,128,676 | 0 | 143 | 0 | 456.2 |
| 10a2bcdegjk4ns | 165 | 173 | CLOSED | 820,896 | 15,523,412 | 0 | 143 | 0 | 552.3 |
| 11a3b2djk4ns | 144 | 152 | CLOSED | 806 | 6,740 | 0 | 144 | 0 | 0.6 |
| 11a5b2dj4n | 144 | 152 | CLOSED | 665 | 5,992 | 0 | 144 | 0 | 0.5 |
| C01_144 | 144 | 152 | CLOSED | 1,001 | 8,794 | 0 | 144 | 0 | 0.7 |
| 12a3bdegj4n | 145 | 153 | CLOSED | 1,275 | 11,480 | 0 | 144 | 0 | 0.8 |
| 12a4b2dj4n | 145 | 153 | CLOSED | 2,758 | 28,768 | 0 | 144 | 0 | 1.9 |
| 12a4b3d4n | 145 | 153 | CLOSED | 2,391 | 25,576 | 0 | 144 | 0 | 1.7 |
| 13a4b2d4n | 145 | 153 | CLOSED | 2,391 | 25,576 | 0 | 144 | 0 | 1.7 |
| 15a3bd4n | 145 | 153 | CLOSED | 671 | 6,020 | 0 | 144 | 0 | 0.4 |
| 11a5bdjm4n | 146 | 154 | CLOSED | 1,535 | 16,154 | 0 | 144 | 0 | 0.9 |
| 12a4b2dm4n | 146 | 154 | CLOSED | 3,772 | 43,228 | 0 | 144 | 0 | 2.8 |
| 12a5bdj4n | 146 | 154 | CLOSED | 4,504 | 50,236 | 0 | 144 | 0 | 3.2 |
| 13a4bdj4n | 146 | 154 | CLOSED | 3,772 | 43,228 | 0 | 144 | 0 | 2.5 |
| 13a4bdm4n | 146 | 154 | CLOSED | 3,772 | 43,228 | 0 | 144 | 0 | 2.6 |
| 11a5b2dm4n | 147 | 155 | CLOSED | 2,195 | 24,482 | 0 | 144 | 0 | 1.4 |
| 12a4bd2m4n | 147 | 155 | CLOSED | 5,755 | 70,310 | 0 | 144 | 0 | 3.8 |
| 12a4bdjm4n | 147 | 155 | CLOSED | 7,056 | 83,766 | 0 | 144 | 0 | 5.1 |
| 12a5b2d4n | 147 | 155 | CLOSED | 7,056 | 83,766 | 0 | 144 | 0 | 4.8 |
| 13a5bd4n | 147 | 155 | CLOSED | 7,056 | 83,766 | 0 | 144 | 0 | 4.8 |
| 14a3b2d4n | 147 | 155 | CLOSED | 1,519 | 15,950 | 0 | 144 | 0 | 1.0 |
| 9a3b3d2jk4ns | 147 | 155 | CLOSED | 2,937 | 30,162 | 0 | 144 | 0 | 1.6 |
| 9a4b3djk4ns | 147 | 155 | CLOSED | 2,937 | 30,162 | 0 | 144 | 0 | 1.6 |
| 10a3b2deg2j4n | 148 | 156 | CLOSED | 4,170 | 45,190 | 0 | 144 | 0 | 2.2 |
| 10a4b2djk4ns | 148 | 156 | CLOSED | 4,170 | 45,190 | 0 | 144 | 0 | 2.4 |
| 11a5bd2m4n | 148 | 156 | CLOSED | 3,041 | 35,906 | 0 | 144 | 0 | 1.8 |
| 12a5bdm4n | 148 | 156 | CLOSED | 10,647 | 133,372 | 0 | 144 | 0 | 7.2 |
| 10a3b3djk4ns | 149 | 157 | CLOSED | 5,711 | 65,146 | 0 | 144 | 0 | 3.3 |
| 12a4bdej4n | 149 | 157 | CLOSED | 11,838 | 160,584 | 0 | 144 | 0 | 8.5 |
| 10a3b2dejk4ns | 150 | 158 | CLOSED | 7,678 | 92,084 | 0 | 144 | 0 | 4.2 |
| 11a4b2d2j4n | 150 | 158 | CLOSED | 21,987 | 302,902 | 0 | 144 | 0 | 16.3 |
| 11a4b2djm4n | 150 | 158 | CLOSED | 16,259 | 230,996 | 0 | 144 | 0 | 11.4 |
| 12a4b2dk4n | 150 | 158 | CLOSED | 16,259 | 230,996 | 0 | 144 | 0 | 11.5 |
| 13a3b3d4n | 150 | 158 | CLOSED | 3,896 | 48,162 | 0 | 144 | 0 | 2.3 |
| 13a4bdk4n | 150 | 158 | CLOSED | 16,259 | 230,996 | 0 | 144 | 0 | 10.8 |
| 7a4b4d2jk4ns | 150 | 158 | CLOSED | 7,678 | 92,084 | 0 | 144 | 0 | 4.2 |
| 11a3bdegjk4n | 151 | 159 | CLOSED | 9,980 | 124,892 | 0 | 144 | 1 | 6.2 |
| 12a4bdkm4n | 151 | 159 | CLOSED | 21,536 | 318,842 | 0 | 144 | 0 | 15.0 |
| 8a4b3d2jk4ns | 151 | 159 | CLOSED | 9,980 | 124,892 | 0 | 144 | 0 | 5.1 |
| 8a4b3d2jm4ns | 151 | 159 | CLOSED | 9,980 | 124,892 | 0 | 144 | 0 | 5.8 |
| 8a4b4djk4ns | 151 | 159 | CLOSED | 9,980 | 124,892 | 0 | 144 | 0 | 5.5 |
| 10a5b2d2j4n | 152 | 160 | CLOSED | 27,709 | 425,962 | 0 | 144 | 0 | 20.9 |
| 10a5b3dj4n | 152 | 160 | CLOSED | 27,709 | 425,962 | 0 | 144 | 0 | 19.5 |
| 11a4bdj2m4n | 152 | 160 | CLOSED | 27,709 | 425,962 | 0 | 144 | 0 | 18.9 |
| 11a5bdej4n | 152 | 160 | CLOSED | 40,175 | 598,800 | 0 | 144 | 0 | 27.9 |
| 11a5b2dk4n | 153 | 161 | CLOSED | 52,261 | 806,308 | 0 | 144 | 0 | 36.5 |
| 12a5bdk4n | 153 | 161 | CLOSED | 52,261 | 806,308 | 0 | 144 | 0 | 38.3 |
| 9a4b3djm4ns | 153 | 161 | CLOSED | 15,519 | 209,818 | 0 | 144 | 0 | 8.3 |
| 10a5b2djm4n | 154 | 162 | CLOSED | 42,643 | 699,754 | 0 | 144 | 0 | 30.2 |
| 11a4bdegj4n | 154 | 162 | CLOSED | 18,739 | 261,928 | 0 | 144 | 0 | 11.0 |
| 6a5b4d2jm4ns | 154 | 162 | CLOSED | 18,739 | 261,928 | 0 | 144 | 0 | 9.5 |
| 9a3b3dejk4ns | 154 | 162 | CLOSED | 18,739 | 261,928 | 0 | 144 | 0 | 10.8 |
| 8a5b3djm4ns | 158 | 166 | CLOSED | 32,345 | 504,004 | 0 | 144 | 0 | 23.7 |
| 8a4b4d4k3n | 146 | 154 | CLOSED | 13 | 56 | 0 | 146 | 0 | 0.1 |
| 14a4bd4n | 147 | 155 | CLOSED | 650 | 5,834 | 0 | 146 | 0 | 0.3 |
| 16a2bd4n | 147 | 155 | CLOSED | 496 | 4,388 | 0 | 146 | 0 | 0.3 |
| 10a3b3d3j4n | 149 | 157 | CLOSED | 546 | 6,010 | 0 | 146 | 0 | 0.3 |
| 9a4b3d4m3n | 149 | 157 | CLOSED | 25 | 154 | 0 | 146 | 0 | 0.1 |
| 8a4b3dj4m3n | 151 | 159 | CLOSED | 30 | 208 | 0 | 146 | 0 | 0.0 |
| 11a2bc2dejk4n | 152 | 160 | CLOSED | 1,162 | 13,276 | 0 | 146 | 0 | 0.6 |
| 14abcdem4n | 157 | 165 | CLOSED | 52,946 | 802,144 | 0 | 146 | 0 | 32.3 |
| 10a3b2degjm4n | 159 | 167 | CLOSED | 2,873 | 38,634 | 0 | 146 | 0 | 1.8 |
| 12a3b2djm4n | 147 | 155 | CLOSED | 47 | 304 | 0 | 147 | 0 | 0.1 |
| 14a3bdj4n | 147 | 155 | CLOSED | 564 | 5,236 | 0 | 147 | 0 | 0.3 |
| 16abdj4n | 147 | 155 | CLOSED | 2,421 | 24,528 | 0 | 147 | 0 | 1.8 |
| cyclic_bilr_addtlthree | 147 | 155 | CLOSED | 2,421 | 24,528 | 0 | 147 | 0 | 1.6 |
| 12a3b2dgj4n | 148 | 156 | CLOSED | 994 | 9,530 | 0 | 147 | 0 | 0.7 |
| 13a3b2dg4n | 148 | 156 | CLOSED | 994 | 9,530 | 0 | 147 | 0 | 0.6 |
| 13a3bdgj4n | 148 | 156 | CLOSED | 994 | 9,530 | 0 | 147 | 0 | 0.6 |
| 14a2bd2m4n | 148 | 156 | CLOSED | 244 | 2,176 | 0 | 147 | 0 | 0.1 |
| 15a2bdj4n | 148 | 156 | CLOSED | 4,128 | 45,150 | 0 | 147 | 0 | 2.9 |
| 11a4bdejm4n | 149 | 157 | CLOSED | 1,224 | 10,662 | 0 | 147 | 1 | 0.7 |
| 12a2bc2dgj4n | 149 | 157 | CLOSED | 989 | 9,972 | 0 | 147 | 0 | 0.6 |
| 11a4b2dj4ns | 150 | 158 | CLOSED | 2,128 | 23,500 | 0 | 147 | 0 | 1.6 |
| 11a4b2djk4n | 150 | 158 | CLOSED | 7,705 | 77,582 | 0 | 147 | 0 | 4.6 |
| 13a2b2d2j4n | 150 | 158 | CLOSED | 10,035 | 122,442 | 0 | 147 | 0 | 6.6 |
| 11a4b2dgj4n | 151 | 159 | CLOSED | 2,994 | 35,112 | 0 | 147 | 0 | 2.0 |
| 12a2b2d3k3nw | 151 | 159 | CLOSED | 35 | 272 | 0 | 147 | 0 | 0.1 |
| 13a2bcdgj4n | 151 | 159 | CLOSED | 1,835 | 20,494 | 0 | 147 | 0 | 1.0 |
| 10a5bdejm4n | 152 | 160 | CLOSED | 3,038 | 33,128 | 0 | 147 | 0 | 1.5 |
| 11a3bc2dgj4n | 152 | 160 | CLOSED | 2,616 | 30,580 | 0 | 147 | 0 | 1.7 |
| 11a4b3dg4n | 152 | 160 | CLOSED | 4,041 | 49,864 | 0 | 147 | 0 | 2.4 |
| 12a3bc3d4n | 152 | 160 | CLOSED | 4,041 | 49,864 | 0 | 147 | 0 | 2.3 |
| 12a4b2dg4n | 152 | 160 | CLOSED | 4,041 | 49,864 | 0 | 147 | 0 | 2.5 |
| 14a2b2dk4n | 152 | 160 | CLOSED | 169 | 1,768 | 0 | 147 | 0 | 0.1 |
| 14a3bdg4n | 152 | 160 | CLOSED | 4,041 | 49,864 | 0 | 147 | 0 | 2.4 |
| 10a5b2djk4n | 153 | 161 | CLOSED | 24,483 | 305,286 | 0 | 147 | 0 | 15.2 |
| 11a5bdkm4n | 153 | 161 | CLOSED | 24,483 | 305,286 | 0 | 147 | 0 | 16.1 |
| 12a3bcdgj4n | 154 | 162 | CLOSED | 3,992 | 49,880 | 0 | 147 | 0 | 2.2 |
| 10a5b2dej4n | 155 | 163 | CLOSED | 44,999 | 628,436 | 0 | 147 | 0 | 27.1 |
| 11a2b2dj3k3nw | 155 | 163 | CLOSED | 36 | 288 | 0 | 147 | 0 | 0.1 |
| 9a3bc3dg2j4n | 155 | 163 | CLOSED | 5,056 | 65,594 | 0 | 147 | 0 | 2.9 |
| 10a3bc2dg2j4n | 157 | 165 | CLOSED | 6,554 | 88,844 | 0 | 147 | 0 | 3.2 |
| 11a4bcdgj4n | 157 | 165 | CLOSED | 6,554 | 88,844 | 0 | 147 | 0 | 4.3 |
| 10a4bdegjl4n | 158 | 166 | CLOSED | 7,442 | 103,276 | 0 | 147 | 0 | 3.7 |
| 12a2bc2dej4n | 159 | 167 | CLOSED | 97,843 | 1,664,552 | 0 | 147 | 0 | 66.7 |
| 9a4bc2dg2j4n | 160 | 168 | CLOSED | 8,717 | 124,402 | 0 | 147 | 0 | 4.2 |
| 9a4b3d3j4n | 164 | 172 | CLOSED | 183,932 | 2,955,204 | 0 | 147 | 0 | 104.6 |
| 13a2b2dej4n | 148 | 156 | CLOSED | 477 | 3,862 | 0 | 148 | 0 | 0.2 |
| 13a2b2dj4ns | 148 | 156 | CLOSED | 549 | 4,698 | 0 | 148 | 0 | 0.3 |
| 12a3b2dj4ns | 149 | 157 | CLOSED | 872 | 8,166 | 0 | 148 | 0 | 0.4 |
| 13a3b2d4ns | 149 | 157 | CLOSED | 724 | 7,324 | 0 | 148 | 0 | 0.4 |
| 14a2bcde4n | 149 | 157 | CLOSED | 759 | 7,392 | 0 | 148 | 0 | 0.4 |
| 12a2bc2d2j4n | 151 | 159 | CLOSED | 1,837 | 19,748 | 0 | 148 | 0 | 1.0 |
| 15abcde4n | 151 | 159 | CLOSED | 1,354 | 14,762 | 0 | 148 | 0 | 0.7 |
| 10a2bc2dg2j5n | 152 | 160 | CLOSED | 213 | 1,686 | 0 | 148 | 0 | 0.1 |
| 11a3b2dg2j4n | 152 | 160 | CLOSED | 2,513 | 28,576 | 0 | 148 | 0 | 1.4 |
| 11a3b3dj4ns | 152 | 160 | CLOSED | 2,513 | 28,576 | 0 | 148 | 0 | 1.5 |
| 11a3bc2d2j4n | 152 | 160 | CLOSED | 2,513 | 28,576 | 0 | 148 | 0 | 1.4 |
| 10a3bc3d2j4n | 153 | 161 | CLOSED | 3,403 | 40,706 | 0 | 148 | 0 | 1.9 |
| 10a4b2dg2j4n | 153 | 161 | CLOSED | 3,403 | 40,706 | 0 | 148 | 0 | 2.0 |
| 10a4b3dj4ns | 153 | 161 | CLOSED | 3,403 | 40,706 | 0 | 148 | 0 | 1.9 |
| 12a3bd2ej4n | 153 | 161 | CLOSED | 1,092 | 10,886 | 0 | 148 | 0 | 0.5 |
| 10a3b3d2j4ns | 154 | 162 | CLOSED | 4,355 | 54,238 | 0 | 148 | 0 | 3.0 |
| 11a3b3dej4n | 155 | 163 | CLOSED | 1,734 | 21,142 | 0 | 148 | 0 | 0.9 |
| 9a3bc3d3j4n | 155 | 163 | CLOSED | 5,399 | 69,630 | 0 | 148 | 0 | 3.0 |
| 9a4b3d2j4ns | 155 | 163 | CLOSED | 5,399 | 69,630 | 0 | 148 | 0 | 2.8 |
| 8a4b3dg3j4n | 156 | 164 | CLOSED | 6,594 | 87,580 | 0 | 148 | 0 | 3.6 |
| 8a4b4d2j4ns | 156 | 164 | CLOSED | 6,594 | 87,580 | 0 | 148 | 0 | 3.6 |
| 8a5b3d2j4ns | 156 | 164 | CLOSED | 6,594 | 87,580 | 0 | 148 | 0 | 3.6 |
| 9a5b3d2j4n | 156 | 164 | CLOSED | 2,005 | 24,980 | 0 | 148 | 0 | 0.9 |
| 8a4bc3d3j4n | 158 | 166 | CLOSED | 9,129 | 127,452 | 0 | 148 | 0 | 5.5 |
| 10a2bc2de2jk4n | 159 | 167 | CLOSED | 2,924 | 38,970 | 0 | 148 | 0 | 1.8 |
| 6a5b4d3j4ns | 159 | 167 | CLOSED | 10,404 | 148,178 | 0 | 148 | 0 | 5.7 |
| 7a4b4d3j4ns | 159 | 167 | CLOSED | 10,404 | 148,178 | 0 | 148 | 0 | 4.9 |
| 6a4bc4d4j4n | 160 | 168 | CLOSED | 11,623 | 168,586 | 0 | 148 | 0 | 6.5 |
| 13a5be4n | 163 | 171 | CLOSED | 523,091 | 8,846,786 | 0 | 148 | 0 | 336.5 |
| 4a5b5d4j4ns | 164 | 172 | CLOSED | 15,889 | 242,966 | 0 | 148 | 0 | 9.3 |
| 12a5bde4n | 168 | 175 | CLOSED | 962,622 | 17,315,372 | 0 | 148 | 0 | 694.0 |
| 14a5b4n | 149 | 157 | CLOSED | 1,272 | 11,026 | 0 | 149 | 0 | 0.9 |
| 12a3bdejk4n | 150 | 158 | CLOSED | 220 | 1,440 | 0 | 149 | 0 | 0.1 |
| 13a4bde4n | 150 | 158 | CLOSED | 1,046 | 8,762 | 0 | 149 | 0 | 0.6 |
| 14a4be4n | 151 | 159 | CLOSED | 1,628 | 14,854 | 0 | 149 | 0 | 1.1 |
| 10a3b2de2jk4n | 153 | 161 | CLOSED | 525 | 4,466 | 0 | 149 | 0 | 0.3 |
| 12a2bcdgjm4n | 153 | 161 | CLOSED | 129 | 984 | 0 | 149 | 0 | 0.1 |
| 12a4bdgj4n | 153 | 161 | CLOSED | 1,122 | 10,746 | 0 | 149 | 0 | 0.6 |
| 11a3b2dejk4n | 154 | 162 | CLOSED | 671 | 6,060 | 0 | 149 | 0 | 0.3 |
| 11a3bcdgjm4n | 154 | 162 | CLOSED | 237 | 2,192 | 0 | 149 | 0 | 0.1 |
| 12a3b2dej4n | 154 | 162 | CLOSED | 671 | 6,060 | 0 | 149 | 0 | 0.3 |
| 12a4bdgm4n | 154 | 162 | CLOSED | 3,276 | 40,184 | 0 | 149 | 0 | 2.1 |
| 13a3bdm4ns | 154 | 162 | CLOSED | 237 | 2,192 | 0 | 149 | 0 | 0.2 |
| 10a3b3d2jk4n | 155 | 163 | CLOSED | 806 | 7,694 | 0 | 149 | 0 | 0.4 |
| 11a4b2dgm4n | 155 | 163 | CLOSED | 4,415 | 57,332 | 0 | 149 | 0 | 3.1 |
| 13a6b4n | 155 | 163 | CLOSED | 26,246 | 331,778 | 0 | 149 | 0 | 19.9 |
| 7a3bc3de2jm4ns | 155 | 163 | CLOSED | 386 | 3,568 | 0 | 149 | 0 | 0.2 |
| 7a4b3dg2jkm4n | 155 | 163 | CLOSED | 386 | 3,568 | 0 | 149 | 0 | 0.2 |
| 8a3bc2de2jm4ns | 155 | 163 | CLOSED | 386 | 3,568 | 0 | 149 | 0 | 0.2 |
| 12a2bcdegj4n | 156 | 164 | CLOSED | 2,339 | 26,108 | 0 | 149 | 0 | 1.3 |
| 12a6bd4n | 156 | 164 | CLOSED | 38,721 | 509,552 | 0 | 149 | 0 | 29.0 |
| 10a3b3de2j4n | 157 | 165 | CLOSED | 1,254 | 12,742 | 0 | 149 | 0 | 0.7 |
| 10a3bc2djm4ns | 157 | 165 | CLOSED | 341 | 3,400 | 0 | 149 | 0 | 0.2 |
| 11a2bc2degj4n | 157 | 165 | CLOSED | 2,833 | 32,688 | 0 | 149 | 0 | 1.7 |
| 12a4bdm4ns | 158 | 166 | CLOSED | 421 | 4,488 | 0 | 149 | 0 | 0.2 |
| 13a2bcdm4ns | 158 | 166 | CLOSED | 421 | 4,488 | 0 | 149 | 0 | 0.2 |
| 9a4bc2djm4ns | 158 | 166 | CLOSED | 421 | 4,488 | 0 | 149 | 0 | 0.2 |
| 9a6b2d2j4n | 158 | 166 | CLOSED | 152,440 | 2,251,006 | 0 | 149 | 0 | 108.6 |
| 11a3bcdegj4n | 159 | 167 | CLOSED | 3,987 | 49,130 | 0 | 149 | 0 | 2.8 |
| 11a6bdj4n | 159 | 167 | CLOSED | 106,199 | 1,544,432 | 0 | 149 | 0 | 73.0 |
| 12a3bcdm4ns | 159 | 167 | CLOSED | 537 | 6,136 | 0 | 149 | 0 | 0.3 |
| 9a4b2dgjkm4n | 159 | 167 | CLOSED | 563 | 5,622 | 0 | 149 | 0 | 0.2 |
| 10a6b2dj4n | 160 | 168 | CLOSED | 141,725 | 2,120,388 | 0 | 149 | 0 | 99.8 |
| 11a3bdegjl4n | 160 | 168 | CLOSED | 4,586 | 57,828 | 0 | 149 | 0 | 2.5 |
| 11a6b2d4n | 160 | 168 | CLOSED | 141,725 | 2,120,388 | 0 | 149 | 0 | 101.9 |
| 9a3bc2deg2j4n | 160 | 168 | CLOSED | 4,586 | 57,828 | 0 | 149 | 0 | 2.2 |
| 10a3b2degjl4n | 161 | 169 | CLOSED | 5,215 | 67,310 | 0 | 149 | 0 | 2.5 |
| 11a2b2de2jk4n | 162 | 170 | CLOSED | 1,645 | 19,386 | 0 | 149 | 0 | 0.7 |
| 11a4bcdm4ns | 163 | 171 | CLOSED | 740 | 9,006 | 0 | 149 | 0 | 0.4 |
| 8a4b2deg2jl4n | 164 | 172 | CLOSED | 6,994 | 95,480 | 0 | 149 | 0 | 3.6 |
| cyclic_bilr_twofix | 150 | 158 | CLOSED | 1,928 | 15,900 | 0 | 150 | 1 | 1.1 |
| 14a3bdm4n | 152 | 160 | CLOSED | 370 | 3,192 | 0 | 150 | 0 | 0.2 |
| 14a2bdjm4n | 153 | 161 | CLOSED | 98 | 822 | 0 | 150 | 0 | 0.1 |
| 8a4b4d3j4n | 156 | 164 | CLOSED | 968 | 9,866 | 0 | 150 | 0 | 0.5 |
| 13a3bdjm4n | 157 | 165 | CLOSED | 171 | 1,798 | 0 | 150 | 0 | 0.1 |
| 9a4b4d2j4n | 157 | 165 | CLOSED | 1,198 | 12,812 | 0 | 150 | 0 | 0.7 |
| 13a4bdg4n | 158 | 166 | CLOSED | 11,684 | 142,642 | 0 | 150 | 0 | 6.6 |
| 13a3b2dk4n | 151 | 159 | CLOSED | 16 | 78 | 0 | 151 | 0 | 0.0 |
| 13a2bc2dj4n | 154 | 162 | CLOSED | 420 | 3,596 | 0 | 151 | 0 | 0.2 |
| 14a4bg4n | 157 | 165 | CLOSED | 7,772 | 90,950 | 0 | 151 | 0 | 4.4 |
| 15a3bg4n | 163 | 171 | CLOSED | 32,789 | 472,216 | 0 | 151 | 0 | 19.1 |
| 9a4b2dg2jm4n | 163 | 171 | CLOSED | 41,194 | 606,954 | 0 | 151 | 0 | 26.9 |
| 11a2bc2de2j4n | 165 | 173 | CLOSED | 57,877 | 901,350 | 0 | 151 | 0 | 38.4 |
| 11a3bc3dj4n | 166 | 174 | CLOSED | 1,876 | 22,908 | 0 | 151 | 0 | 0.8 |
| 11a3bdejm4ns | 152 | 160 | CLOSED | 138 | 1,006 | 0 | 152 | 0 | 0.1 |
| 14a2bcdj4n | 152 | 160 | CLOSED | 189 | 1,550 | 0 | 152 | 0 | 0.1 |
| 10a3b2dgjkm4n | 154 | 162 | CLOSED | 256 | 2,162 | 0 | 152 | 0 | 0.1 |
| 10a2bc2dejm4ns | 155 | 163 | CLOSED | 316 | 2,788 | 0 | 152 | 1 | 0.2 |
| 10a4bdejm4ns | 155 | 163 | CLOSED | 316 | 2,788 | 0 | 152 | 0 | 0.2 |
| 9a4b2djkm4ns | 156 | 164 | CLOSED | 338 | 3,058 | 0 | 152 | 0 | 0.2 |
| 8a4b2de2jm4ns | 157 | 165 | CLOSED | 436 | 4,128 | 0 | 152 | 0 | 0.2 |
| 9a2bc2de2jm4ns | 157 | 165 | CLOSED | 444 | 4,240 | 0 | 152 | 0 | 0.2 |
| 9a3bc3djkm4n | 157 | 165 | CLOSED | 436 | 4,128 | 0 | 152 | 0 | 0.2 |
| 8a5b2djkm4ns | 158 | 166 | CLOSED | 419 | 4,026 | 0 | 152 | 0 | 0.2 |
| 9a3bc2dejm4ns | 158 | 166 | CLOSED | 498 | 4,828 | 0 | 152 | 0 | 0.2 |
| 8a3b3d2jkm4ns | 159 | 167 | CLOSED | 1,282 | 13,904 | 0 | 152 | 0 | 0.7 |
| 9a3bcd2ejm4ns | 159 | 167 | CLOSED | 547 | 5,408 | 0 | 152 | 0 | 0.3 |
| 7a3bc2d2e2jm4ns | 162 | 170 | CLOSED | 664 | 6,892 | 0 | 152 | 0 | 0.3 |
| 7a4b3d2jkm4ns | 162 | 170 | CLOSED | 1,668 | 19,530 | 0 | 152 | 0 | 0.8 |
| 7a4b3dg3jm4n | 162 | 170 | CLOSED | 1,668 | 19,530 | 0 | 152 | 0 | 0.8 |
| 5a5b4d2jkm4ns | 165 | 173 | CLOSED | 1,860 | 22,636 | 0 | 152 | 0 | 0.8 |
| cyclic_bilr_lad | 153 | 161 | CLOSED | 1 | 0 | 0 | 153 | 0 | 0.0 |
| laderman | 153 | 161 | CLOSED | 1 | 0 | 0 | 153 | 0 | 0.0 |
| 14a3bdk4n | 155 | 163 | CLOSED | 538 | 4,404 | 0 | 153 | 0 | 0.2 |
| 11a2b2dej3k3n | 154 | 162 | CLOSED | 56 | 314 | 0 | 154 | 0 | 0.1 |
| 12a2b2de3k3n | 157 | 165 | CLOSED | 102 | 768 | 0 | 154 | 0 | 0.1 |
| 9a5b4dm4n | 157 | 165 | CLOSED | 157 | 1,604 | 0 | 154 | 0 | 0.1 |
| 10a2bc2dej3k3n | 158 | 166 | CLOSED | 120 | 970 | 0 | 154 | 0 | 0.1 |
| 10a2b2d2ef2jk3n | 159 | 167 | CLOSED | 134 | 1,150 | 0 | 154 | 0 | 0.1 |
| 11a2bc2de3k3n | 159 | 167 | CLOSED | 134 | 1,150 | 0 | 154 | 0 | 0.1 |
| 9a4b2dgj5ns | 159 | 167 | CLOSED | 294 | 2,552 | 0 | 154 | 0 | 0.2 |
| 11a2b2dej2kl3n | 160 | 168 | CLOSED | 138 | 1,212 | 0 | 154 | 0 | 0.1 |
| 7a5b3d2jm4ns | 163 | 171 | CLOSED | 1,110 | 11,696 | 0 | 154 | 0 | 0.5 |
| 7a6b3djm4ns | 164 | 172 | CLOSED | 1,203 | 12,934 | 0 | 154 | 0 | 0.6 |
| 8a3bc3de3j4n | 165 | 173 | CLOSED | 1,363 | 15,246 | 0 | 154 | 0 | 0.6 |
| 5a6b4d2jm4ns | 166 | 174 | CLOSED | 1,482 | 16,968 | 0 | 154 | 0 | 0.5 |
| 6a4b4d2jkm4ns | 166 | 174 | CLOSED | 1,482 | 16,968 | 0 | 154 | 0 | 0.7 |
| 11a5bdgj4n | 167 | 175 | CLOSED | 60,210 | 932,824 | 0 | 154 | 0 | 41.3 |
| 10a4b3djk4n | 169 | 175 | CLOSED | 33,952 | 484,410 | 0 | 154 | 0 | 19.7 |
| 11a3bc3dm4n | 155 | 163 | CLOSED | 27 | 152 | 0 | 155 | 0 | 0.1 |
| 10a4b3dgk4n | 161 | 169 | CLOSED | 118 | 1,062 | 0 | 155 | 0 | 0.1 |
| 11a5bdgm4n | 156 | 164 | CLOSED | 38 | 232 | 0 | 156 | 0 | 0.1 |
| 10a5b2dgm4n | 157 | 165 | CLOSED | 54 | 368 | 0 | 156 | 0 | 0.1 |
| 16abdk4n | 159 | 167 | CLOSED | 227 | 1,928 | 0 | 156 | 0 | 0.1 |
| 10a2bc2dj2k4ns | 161 | 169 | CLOSED | 177 | 1,318 | 0 | 156 | 0 | 0.1 |
| 11a2bc2d2k4ns | 163 | 171 | CLOSED | 241 | 1,940 | 0 | 156 | 0 | 0.1 |
| 15a2bdm4n | 166 | 174 | CLOSED | 6,414 | 83,314 | 0 | 156 | 0 | 3.5 |
| 10a6bd2m4n | 162 | 170 | CLOSED | 124 | 1,028 | 0 | 157 | 0 | 0.1 |
| classic | 162 | 170 | CLOSED | 35 | 272 | 0 | 157 | 0 | 0.1 |
| 12a3bdh3m3n | 158 | 166 | CLOSED | 9 | 32 | 0 | 158 | 0 | 0.1 |
| 14a2bdej4n | 161 | 169 | CLOSED | 663 | 5,590 | 0 | 158 | 0 | 0.3 |
| 11a3bdgh3m3n | 162 | 170 | CLOSED | 23 | 136 | 0 | 158 | 0 | 0.0 |
| 13a2bdj2m4n | 162 | 170 | CLOSED | 405 | 3,516 | 0 | 158 | 0 | 0.2 |
| 11a3bdhj2m3np | 169 | 175 | CLOSED | 33 | 246 | 0 | 158 | 0 | 0.1 |
| 11a3bdj3m4n | 161 | 169 | CLOSED | 22 | 128 | 0 | 159 | 0 | 0.1 |
| 9a3b3djkm4ns | 162 | 170 | CLOSED | 585 | 5,868 | 0 | 159 | 0 | 0.3 |
| 8a4b3djkm4ns | 163 | 171 | CLOSED | 1,080 | 11,096 | 0 | 159 | 0 | 0.5 |
| cyclic_bilr_addtlone | 186 | 175 | CLOSED | 1 | 0 | 0 | 186 | 0 | 0.0 |
| cyclic_bilr_addtltwo | 186 | 175 | CLOSED | 1 | 0 | 0 | 186 | 0 | 0.1 |
| cyclic_bilr_zfzt | 201 | 175 | CLOSED | 1 | 0 | 0 | 201 | 0 | 0.0 |

## 5. Equivalence classes of the support-139 schemes under GL3(F3)^3 ⋊ S3 (`gl3equiv.py`, `classify139b.py`, `equiv139_summary.json`)
Open bookkeeping item since phase 1: whether Lane A's 139, Smirnov's 139 and HKS c235e are one scheme up to a general basis change.  Exact test mod 3: for (X,Y,Z) ∈ GL3(F3)^3 acting as u' = XᵀuY⁻ᵀ, v' = YᵀvZ⁻ᵀ, W' = X⁻¹WZ, composed with the six role maps σ (cyclic/transposition of the three slots), guess the images of three source products (23·22·21 ordered triples × 4 scalar patterns), solve the resulting *linear* system for (Xᵀ, Yᵀ) over F_3, check all u-images, solve Zᵀ linearly from the v-factors, and compare canonical product multisets; the test is run for every σ.  Controls (`gl3equiv_controls.json`): for Lane A and for c235e, every role σ and a random g, the search recovers σ(g·P) at role σ⁻¹ and at no wrong role (12/12); the phase-2 monomial alignment `smirnov_aligned.txt` is recovered under role cyc² only.  Invariants used as pre-filters are computed over F_3 (an earlier draft used real ranks, which are not GL3(F3)-invariants; that error is corrected here): the multiset of factor-rank triples is [((1, 1, 1), 11), ((1, 1, 2), 8), ((2, 2, 2), 4)] for all four classes below, so it separates nothing; the pencil-rank signature sig2 (for every pair of products and every slot, the ranks of u_i, u_j, u_i+u_j, u_i−u_j, aggregated role-invariantly) separates 17,366 of the 17,376 HKS schemes and is therefore close to a complete invariant.

**Result.**  The 15 support-139 states known mod 3 (Smirnov, Lane A, c235e and the 12 floor-139 states found by the census from HKS classes of support 140–147) fall into **four equivalence classes**: Smirnov's (4 states), c235e's (3), Lane A's (4) and a fourth class (4) first reached from HKS class 10a4b4dj4n.  Within a class the search finds the basis change (and role) explicitly; across classes it finds none (Smirnov/c235e/class D are separated by sig2 already; Lane A and c235e share sig2 and the finer sig3, and are separated only by the exhaustive search — the one invariant collision, consistent with their sharing 18 of 23 products after monomial alignment).  All 15 states are exact ±1 schemes over Z (verified on all 729 Brent identities).  Against the HKS collection, sig2 matches: Smirnov's class ↔ `classic/smirnov` = `c367g`; c235e's class ↔ `c235e`; **Lane A's class and class D match no HKS scheme**, so both are new relative to the collection (Lane A proven by invariant against 17,375 schemes and by search against c235e; class D by invariant against all 17,376).  The campaign therefore holds four pairwise inequivalent rank-23 support-139 schemes, two of them unpublished; the class-D representative is saved as `data/schemes/new139_classD_flip_of_hks_10a4b4dj4n.txt`.  Caveat: equivalence over Q by a basis change with denominators divisible by 3 is not excluded by a mod-3 test.

Cross-check by BFS: the three original 139s lie in three *disjoint* closed flip components with identical statistics (769 states / 6,944 edges at cap 147; 2,563 at cap 150); max shared products across components 17 (Smirnov ↔ c235e) and 0 (Lane A ↔ either).  The phase-2 note that c235e "is flip-connected to Smirnov" must be read as connected under the walker's plus-excursion moves in an aligned frame, not under flips alone.

## 5b. Exact dyadic flip graph from Smirnov at cap 145 (`flipbfs_dy`, DEN = 8, |numerator| ≤ 64)
Over Z[1/2] the exact flip component of Smirnov's 139 under support cap 145 exceeds the 1.5 M-state memory limit of this machine (TRUNCATED at 1,500,000 states, 25.7 M edges, 4,127 s): support histogram 139:1, 140:4, 141:1,563, 142:4,447, 143:96,335, 144:210,644, 145:1,187,006; **no state of support ≤ 138, no rank drop, the 138 never reached**.  The low end (one 139, four 140s) coincides with the mod-3 component; the exact graph fans out at support ≥ 141 because coefficient values are distinguished.  At cap 144 the component **closes** within the memory limit: 900,515 states, 12,334,474 edges (2,899 s), histogram 139:1, 140:4, 141:1,796, 142:5,570, 143:271,946, 144:621,198 — no state of support ≤ 138, no rank drop, the 138 not reached.  So the exact Z[1/2] statement is now a closure, not a sample, at cap 144 (within the dyadic grid |numerator| ≤ 64 over denominator 8); cap 145 needs ≈10 GB per 4 M states and remains the item for a larger machine.

## 5c. Four-product rebuild certificates for Lane A's 139 and c235e (`rebuild4_sweep.py`, `rebuild4/summary.json`)
The two inequivalent 139s that lacked the certificate Smirnov's 139 and the 138 already have.  For every one of the C(23,4) = 8,855 four-subsets of products, the other 19 were fixed and an exact mod-3 SAT instance (the campaign's calibrated `gf3lns_span` encoder, glucose4, conflict budget 2·10⁸) asked for a valid rank-23 completion of total support ≤ 138.  Gate (each run): Smirnov minus products 0–3 at budget 139 is re-completed (SAT, support 139) — passed.  Result: **Lane A's 139: 8,855/8,855 UNSAT** (22.41 CPU-h, median 7.8 s, max 45 s); **c235e: 8,855/8,855 UNSAT** (19.71 CPU-h, median 7.2 s, max 47 s); no LIMIT verdicts.  Theorem (mod 3, hence over Z[1/2] and Z_(3)): no valid rank-23 scheme of support ≤ 138 shares ≥ 19 products with Lane A's 139 or with c235e.  **Class D: 8,855/8,855 UNSAT** (23.16 CPU-h, median 8.6 s, max 69 s; gate passed).  Every known support-139 class is therefore 4-product rigid at budget 138 mod 3.

## 5d. Irreducible / non-monomial symmetry ansätze at rank 22 over F_3, re-run at a 4 h wall (`sym_irreducible/`, `PREREG_sym_irreducible.md`, `summary.json`)
Prompted by the user's "Standard Model" question (colour-like irreducible group actions).  The 11 rank-22 instances that slice S4 built for non-monomial subgroups of GL3(F3)^3 — simultaneous conjugation by a full Jordan block J3 (f = 1, 4 fixed products), left-only J3 (f = 1, 4), Z3×Z3 = slot rotation × conj(J3) (three orbit structures), the signed-rotation Z4 (two), the Singer cycle Z13 (irreducible on F_3^3; 9 fixed + one 13-orbit) and Z8 — were re-run unchanged (S4's `linsat.py`/`linworker.py`, CaDiCaL, 19–40 k variables, 77–166 k clauses) with the wall raised from 900 s to 14,400 s.  **Result: 11/11 TIMEOUT** (44.0 CPU-h; no SAT, no UNSAT).  Nothing is decided: these families remain open, and a 16× longer budget did not move any of them, which places them with the cyclic f ≤ 16 and mirror classes of phase 4 as instances beyond CaDiCaL on this machine — cube-and-conquer or a different encoding would be the next step, not more wall time.  Process note: the first wave's driver and workers were killed by a kernel reset after ~80 min (second wave) and the remaining seven were relaunched as one wave; the four J3 instances' 4 h verdicts come from the first wave.

## 5e. The Singer-cycle Z13 symmetry is excluded exactly — a theorem, after SAT failed (`z13_orbit/z13_orbit.py`, `z13_orbit_result.json`; `cc_sym/`)
Cube-and-conquer was tried first on the Z13 instance (`cc_sym/`): cubes on the zero pattern (24 sampled of 511) or on the full value (24 sampled of 9,841) of the orbit generator's A-factor, 300 s each — **48/48 TIMEOUT**; the gate (a planted cyclic BILR instance with one free 3-orbit: the matching cube SAT and valid, the all-zero cube UNSAT) passed, so the mechanics are sound but single-factor cubes do not help: the hardness sits in the nine fixed products.  A representation-theoretic argument then settles the instance without a solver.

Let g generate the Z13 action (simultaneous conjugation by a Singer cycle; on product coordinates a block-diagonal 27×27 matrix with three 9×9 blocks of order 13).  (1) A g-fixed rank-one product has each factor an eigenvector with eigenvalue in F_3^* whose product is 1; the blocks have odd order, so −1 is not an eigenvalue and every factor lies in the fixed space W_s = Fix(M_s), of dimension 3 — the fixed part of any invariant scheme lies in W_u⊗W_v⊗W_w (dimension 27).  (2) Orbits have size 13, so a scheme of rank < 26 has at most one orbit, and zero orbits is impossible because T ∉ W^{⊗3} (456 of its 729 coordinates survive the projection off W^{⊗3}).  (3) With one orbit, O = Σ_k g^k·(a⊗b⊗c) and T − O ∈ W^{⊗3}, i.e. Φ(O) = Φ(T) with Φ = I − P_u⊗P_v⊗P_w, P_s = Σ_k M_s^k (13 ≡ 1 mod 3 makes this the projector).  For fixed a this is a *linear* system in the 81 unknowns Y = b⊗c, which we relax to an arbitrary Y.  (4) Enumerating a over nonzero vectors up to scalar and the g-action (769 representatives) and solving each 729×81 system over F_3: **no a is consistent**.  Controls: planted orbit sums are consistent at their own a (5/5); random a against a planted sum: 6/20 consistent (the relaxation is loose in general — which makes the uniform inconsistency for T the stronger).

**Theorem (F_3).** No decomposition of ⟨3,3,3⟩ of rank < 26 is invariant under simultaneous conjugation by a Singer cycle of order 13; in particular there is no Z13-symmetric scheme of rank 22 or 23 over F_3 (hence none over Z or Z[1/2] with this symmetry).  This closes the instance that 16 CPU-h of CaDiCaL and 48 cubes could not, and it is the first of the phase-4/5 symmetric families closed by structure rather than search.  **Extension to every order-13 symmetry.**  Elements of order 13 in GL3(F3)^3 ⋊ S3 lie in GL3(F3)^3 (13 ∤ 6); up to conjugacy, generator change, per-slot Frobenius and slot permutation there are exactly 9 classes (g^a, g^b, g^c) (`z13_all_embeddings.py/.json`):

| class (a,b,c) | fixed-space dims (u,v,w) | a-classes | consistent | how excluded |
|---|---|---|---|---|
| (0, 0, 1) | [9, 0, 0] | 9,841 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (0, 1, 1) | [0, 3, 0] | 757 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (0, 1, 2) | [0, 0, 0] | 757 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (0, 1, 4) | [0, 0, 0] | 757 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (1, 1, 1) | [3, 3, 3] | 769 | 0 | orbit equation |
| (1, 1, 2) | [3, 0, 0] | 769 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (1, 1, 4) | [3, 0, 0] | 769 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (1, 1, 7) | [3, 0, 0] | 769 | 0 | no fixed products ⇒ rank 13 < 19 (Bläser) |
| (1, 2, 4) | [0, 0, 0] | 757 | 676 | no fixed products ⇒ rank 13 < 19 (Bläser) |

Eight classes have a zero fixed space in some slot, so an invariant scheme has no fixed products and its rank is a multiple of 13 — rank 13 is below Bläser's field-independent bound of 19, so nothing below 26 exists (the relaxed orbit equation is loose there, e.g. 676 consistent a for (1,2,4), because without fixed products it only asks whether T lies in a 13-fold orbit span of a ⊗ Y with Y arbitrary); the ninth class, simultaneous conjugation (1,1,1), is the one decided by the orbit equation above.  **Corollary (F_3): no decomposition of ⟨3,3,3⟩ of rank < 26 has a symmetry of order 13.**  The same reduction applies to any single-orbit symmetry of prime order coprime to 3 (over F_3 that leaves only 13 — the primes dividing |GL3(F3)| = 2⁵·3³·13); the Z8 and Z4 instances have several orbits and the J3 / Z3×Z3 instances have order divisible by 3 (no Maschke projector), so they stay open.

## 5f. Phase-4 track R completed mod 3 (`phase4/trackR/runs/m5_rerun900/`)
The 25 rank-rigidity instances left TIMEOUT in phase 4 (120 s wall, 3·10⁶-conflict budget under full machine load) were re-run at 900 s with a 3·10⁷ budget: **all 22 mod-3 instances are UNSAT** (median under a minute once the budget was raised); the 3 mod-7 m = 4 instances (two for the flip-graph 143, one for BILR zfzt) still time out.  Totals over track R are now TIMEOUT 3, UNSAT 1,638; the m = 5 mod-3 sweep is complete for all 15 schemes: UNSAT 1,591.  Theorem (F_3, hence Z[1/2] and Z_(3)): no rank-22 decomposition shares ≥ 18 of its 23 rank-one terms with any of the 15 known rank-23 schemes (previously ≥ 19, and complete for only 9 of 15).  Rerun cost 1.08 CPU-h.

## 6. What the phase changes
Nothing in the standing (138 in hand, Smirnov 139 public, rank 22 open over F_3/Q/C).  What is new: (i) a clean statement of why the entire continuous/convex toolbox is blind to the question; (ii) a measured lower bound on the barrier between the two known basins; (iii) a census showing that every known scheme's basin, under the flip + reduction move set, has a floor ≥ 139 except the 138's own; (iv) the realisation that the move set is provably incomplete and that completing it is the open theoretical problem; (v) the known support-139 states form four pairwise inequivalent classes under GL3(F3)^3 ⋊ S3, two of them absent from the HKS collection; (vi) the exact dyadic flip component of Smirnov at cap 145 exceeds 1.5 M states with no 138 inside; (vii) all four support-139 classes are 4-product rigid at budget 138 mod 3 (8,855/8,855 UNSAT each); (viii) ten irreducible-symmetry rank-22 instances stay open at a 4 h wall, while the Singer Z13 case is settled by an exact orbit-equation theorem: no Z13-invariant decomposition of rank < 26 over F_3.  Files: `phase6/` (code `flipbfs*.c`, drivers, `runs/`, `census/`), `results/CLUES_cross_field.md`, `results/IMAGINATION_catalogue.md`.
