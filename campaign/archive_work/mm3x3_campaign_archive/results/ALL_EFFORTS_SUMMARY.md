# 3×3 matmul hill: summary of all efforts (prior workers + this session), Oct 21 2026 (v7, phases 1–6 included)

## Standing
| | |
|---|---|
| Hill baseline (Laderman) | 153 |
| Best public, submittable now | Smirnov 139 (+14) |
| Best in hand | 138 (+15), provenance unresolved (handover credits C. Sharma et al.) |
| Found below 138 | nothing, by any effort |
| Submitted to the hill | nothing yet |

## A. Prior workers (from HANDOVER.md, the mm3x3 package, Lane B archives)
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

## B. This session
| # | Who | What | Result | Verified by us |
|---|---|---|---|---|
| S1 | This session | Verified bundle + 3 archives from first principles | All valid; the 3 archives are one 138 (byte-identical); no 137 anywhere | — |
| S2 | This session | Spec review, retrospective, submission package | Smirnov 139 + the 138 pass all rules; packaged, not submitted | — |
| S3 | This session | Tool audit | Two inherited tools valid only mod 3 (silent empty searches); mirror needs scaling (−2)^k | — |
| S4 | This session | Scaled-mirror symmetric exact SAT, k=1, budget 137 | 20/20 UNSAT at p=5 and p=7 | — |
| S5 | This session | Same, k=2 at p=5 | 3 UNSAT, 42 timeouts | — |
| S6 | This session | Every 4-product rebuild of the 138, mod 3 | 8,855/8,855 UNSAT (23.7 CPU-h) | — |
| S7 | This session | Every 4-product rebuild of the 138, mod 5 | 8,855/8,855 UNSAT (112 CPU-h) | — |
| S8 | This session | Mod-3 flip graph from schoolbook (no Smirnov input) | Best 143; couldn't recover 139/138; the 143 has Smirnov's core | — |
| S9 | This session | 70-walk population → core classes → planting | 7 new core classes (144–162), same block shape; none improved; planting only works on Smirnov's core | — |
| S10 | This session | Every 4-product rebuild of the new-core 144 | 8,855/8,855 UNSAT (33.4 CPU-h) | — |
| S11 | This session | Column generation with exact pricing | LPs vacuous (rank LP = 1, support LP ≤ 27); finds only Smirnov | — |
| S12 | This session | Recombination MIP over symmetric copies | Check failed (can't find the known 139) | — |
| S13 | This session | Rank-22 flip walks mod 5 | 45 seeds × 10M steps: no rank 22 | — |
| S14 | This session | Speed-up: Kruskal filter + span restriction | 72–90% of instances proven without SAT; 5-product sweep ~208 h → 5.7 h | — |
| S15 | This session | Every 5-product rebuild of the 138, mod 3 | 33,649/33,649 UNSAT (5.7 h) | — |
| S16 | This session | Literature check | Rank ≥ 22 proven for integer schemes (arXiv 2610.01639) | — |
| S17 | This session | Idea 0: product distance 139↔138; all 4- and 5-product rebuilds of the 139 mod 3 at 138 | distance 19; all UNSAT; gate C passed | — |
| S18 | This session | Idea 2: structured 6–12-product neighbourhoods | 10/10 size 6–7 timeouts (open); 8–12 not run | — |
| S19 | This session | Idea 5: MAP-Elites launch 1 (17,962 mutations) and 2 (+28 HKS cell bests, 17,004 mutations) | 115 → 134 cells; top 138/142/142/144 unchanged | — |
| S20 | This session | HKS census: 17,376 schemes verified, basis-descended mod 3, core-classified | best 139; best non-Smirnov 142 ×2; 28 classes | — |
| S21 | This session | Every 4-product rebuild of both HKS 142s, mod 3, at 141 | 8,855/8,855 UNSAT each (655 + 1,438 solver instances after Kruskal) | — |
| S22 | This session | 2025–26 low-addition schemes (52, 55, 56, 58, 60 additions) rebuilt and measured | supports 149–177; 148–155 after basis change; all in known classes | — |
| S23 | This session | Cyclic-subspace exact search on the six BILR schemes | 147: k3 84/84, k4 118/126 UNSAT; 150: k3 84/84, k4 94 UNSAT + 16 timeouts of 110 done; 153: k3 163/165; chain continuing | — |

| S25 | This session (phase 2) | Phase 2: route 139→138 exact first step (≤3 products) + sampled 3–5 freed + 6–8 freed both directions | 21,660 + 18,504 UNSAT; 53 UNSAT/140 timeouts; 0 SAT | — |
| S26 | This session (phase 2) | Phase 2: idea 3 deformation analysis | zero-preserving dims 1 (138) / 3 (139); asymptotic degeneration, no finite 137 | — |
| S27 | This session (phase 2) | Phase 2: every 5-product rebuild of the 138, mod 5 | 3,066/3,066 solver UNSAT + 13,831 Kruskal; complete | — |
| S28 | This session (phase 2) | Phase 2: cyclic cleanup + deferred levels (186 k3, 201 k3) | all 3-generator levels complete; 4-generator open cases 4/31/13 | — |
| S29 | This session (phase 2) | Phase 2: 42 open mirror k=2 p=5 cases + gauge-free variant | 18 (+10 gauge-free) UNSAT; 24 open | — |
| S30 | This session (phase 2) | Phase 2: ten structured 6–7-product neighbourhoods, 24 h | 4 UNSAT (size 6); 6 open (size 7) | — |
| S31 | This session (phase 2) | Phase 2: symmetric 9-product cases — Kruskal + pilot | 20/120 Kruskal UNSAT; pilot 0/6 in 4 h; full run not launched | — |
| S32 | This session (phase 2) | Phase 2: symmetry census of 17,376 schemes | 4 symmetric schemes only (138, Laderman, two cyclic BILR) | — |
| S33 | This session (post-phase 2) | Flip-graph components between 5 schemes at support cap 150 | 138 ↔ flip139 and HKS c235e → Smirnov connected; 138 never >4 shared with any ±1 139 | — |
| S34 | This session (phase 3, track T) | Analytic lower bound on support of any rank-23 scheme | per slot ≥ 29, support ≥ 87, any field | — |
| S35 | This session (phase 3, track G) | Global unplanted support-bounded SAT ladder, p = 2 and 3 | find-gates timed out; B = 69 UNSAT; B = 80 open after 16 CPU-h | — |
| S36 | This session (phase 3, track P) | DRAT proof logging + drat-trim on 103 sampled UNSAT certificates | 102/103 VERIFIED, 1 timeout, 0 rejected; gates pass | — |
| S37 | This session (phase 3, track P) | Cube-and-conquer on the six 7-product neighbourhoods | gate pass; 74/3,066 cubes (44 UNSAT, 30 timeouts); all 6 open | — |
| S38 | This session (phase 4, track D) | Rank-22 reduction lemma + 2-adic analysis of the 138 | F_2/Z rank = 23 (Tomar 2026); rational 22 needs even denominators; shadows mod odd p | — |
| S39 | This session (phase 4, track A) | Symmetric rank-22 exact SAT over F_3/F_5 | 38 symmetry classes excluded (no S3 with f=16, no cyclic f=19/22 over F_3); 35 open; no SAT | — |
| S40 | This session (phase 4, track B) | Flip-graph rank reduction mod 3/5/7 from 17,390 schemes | 18,239 walks / 5,331,200,000 moves; min rank 23 everywhere; Laderman isolated mod 3 | — |
| S41 | This session (phase 4, track R) | Rank-rigidity certificates around 15 schemes | no rank-22 within 3 products (over C) / 4 products (mod 3) of any known scheme | — |
| S42 | This session (phase 5) | Catalogues: 131 ways, 122 untried methods, gates, scoring protocol | method space enumerated | — |
| S43 | This session (phase 5, lead) | M1–M7: dyadic CP-SAT, LM+dyadic rounding, novelty, late-acceptance, exact dyadic walker, tabu, HKS portfolio | 0 points; M5 gate passes inside the 138's component only; best independent 139 | — |
| S44 | This session (phase 5, slices S1–S5) | 131 untried method-lines across exact/metaheuristic/continuous/algebraic/ML slices | 0 points; Smirnov's mod-3 component closed with one 139; continuous solutions dense; A4/transvection/Cohn–Umans/syzygy/index-shift exclusions | — |
| S45 | This session (phase 6) | Border-rank obstruction to SDP/continuous relaxations | relaxations see border rank ≤ 20; cannot separate rank 22 from 23 | — |
| S46 | This session (phase 6) | Barrier height, plus-augmented BFS from Smirnov mod 3 to cap 158 | basin closed at every cap; 895,443,394 excursions; nothing ≤ 138 | — |
| S47 | This session (phase 6) | Basin census, exhaustive flip BFS from 318 starts (318 done) | floors ≥ 139 outside the 138's basin; max shared with the 138 = 1 | — |
| S49 | This session (phase 6) | Equivalence classification of support-139 states under GL3(F3)^3 ⋊ S3; dyadic BFS | four inequivalent classes, two new vs HKS (Lane A, class D — new as integer classes; mod 2 all four are Smirnov's F₂ class, S54); dyadic cap-145 component >1.5 M states, no 138 | — |
| S48 | This session (phase 6) | Imagination catalogue (30 analogies) + GL_k move analysis | 3 computations, no construction; capped rank-23 move set incomplete (full flip graph weakly connected, Kauers–Moosbauer 2023) | — |
| S50 | This session (phase 6) | Complete 4-product rebuild sweeps for Lane A 139, c235e and class D at budget 138 | 8,855/8,855 UNSAT each (all four 139 classes 4-product rigid mod 3) | — |
| S51 | This session (phase 6) | Irreducible/non-monomial symmetry rank-22 SAT over F_3 at 4 h wall (11 instances) | 11/11 TIMEOUT — open | — |
| S52 | This session (phase 6) | Z13 Singer symmetry: exact orbit-equation argument (after SAT and cubes failed) | theorem: no Z13-invariant decomposition of rank < 26 over F_3 | — |
| S53 | This session (phase 6) | Track R mod-3 leftovers re-run; exact dyadic BFS cap 144 | m=5 mod 3 complete for all 15 schemes (no rank-22 within 5 products); Smirnov Z[1/2] component closed at cap 144, no 138 | — |
| S54 | This session (phase 7) | F₂ orbit-minimum support of all 62,239 published F₂ decompositions | min 139, Smirnov's class only; none ≤ 138 | — |
| S55 | This session (phase 7) | HKS duplicate check | 2 exact duplicate pairs | — |
| S56 | This session (phase 7) | Smirnov ε-algorithm error-rank test | no rank-22 route absorbing ≤ 6 products | — |
| S57 | This session (phase 7) | fast-matmul rank-23 schemes | F₂ floors ≥ 139 | — |
| S58 | This session (phase 7) | citation and novelty audit; outreach answers and email drafts | 17 corrections; 78 references <!-- phase7-2026-10-23 --> | — |
| S59–S66 | This session (phase 8) | 138 inventory; F₃ gauge-orbit scan; flip BFS over F₃–F₁₃ and Z[1/2]; excursion ladder from the 138; complete dyadic pattern enumeration; sub-pattern searches | three exact 138s (R, A, B), inequivalent under the gauges tested, one mod-3 scheme (corrected 1 November 2026: A and B are equivalent, so two schemes; see ERRATA.md) <!-- correction summary-S59 -->; the 138 isolated in every test; nothing ≤ 137 <!-- phase8-2026-10-28 --> | — |

## Combined certificates around the 138 and Smirnov's 139
| Neighbourhood | Mod 2 | Mod 3 | Mod 5 |
|---|---|---|---|
| Smirnov 139, rebuild ≤ 5 products, budget 138 | all impossible (P2) | all UNSAT (S17) | — |
| The 138, rebuild ≤ 4 products, budget 137 | blind (138 invisible mod 2) | all UNSAT (S6) | all UNSAT (S7) |
| The 138, rebuild 5 products, budget 137 | blind | all UNSAT (S15) | all UNSAT (S27) |
| The 138, symmetric 9-product cases | — | 5/120 UNSAT (P12); 20/120 by Kruskal (S31) | — |
| The 138, 10 structured 6–7-product neighbourhoods, budget 137 | — | 4 size-6 UNSAT at 24 h (S30); 6 size-7 open after 24 h and a partial cube pass (S37) | — |
| HKS 142 ×2, rebuild ≤ 4 products, budget 141 | — | all UNSAT (S21) | — |
| C01 144, rebuild ≤ 4 products, budget 143 | — | all UNSAT (S10) | — |
| Cyclic 147 / 150 / 153, any 3 generators, budget support − 3 | — | 84/84; 84/84; 163/165 (S23) | — |

## Lower bound (phase 3)
Any rank-23 scheme over any field has support ≥ 87 (each factor slot ≥ 29); known schemes have per-slot 44–51 (S34).  Global SAT could not improve this computationally (S35).

## Rank 22 (phase 4)
Impossible over F_2 and Z (Tomar, arXiv 2610.11823).  Over F_3: impossible with the symmetric structures of S39; impossible within 4 products of any known scheme (S41).  Over C: impossible within 3 products of any known scheme.  No reduction found in 5.3 × 10^9 flip moves (S40).  Open over F_3, Q, C in general.

## Phases 5–6 (the scored sweep and the cross-field clues)
Phase 5 ran or decided 93 of 138 method-lines from the untried pool under a pre-registered scoring rule and scored 0 points; its structural outputs (closed flip components with floors equal to the known supports; dense-only continuous solutions; exact symmetry exclusions) are in REPORT §14.  Phase 6 closed the relaxation direction on principle (border rank), measured the barrier between Smirnov's basin and the 138's (> cap 158 mod 3), and censused every known scheme's basin (318/318 starts; floors ≥ 139 except the 138's own); REPORT §15.
