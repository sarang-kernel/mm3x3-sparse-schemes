# Experiment ledger (Lane B, Oct 2–4, 2026; E001–E131)

Every run, in order, whether or not it bore on the final result. One row per experiment. "Sandbox" = Lane B's
environment (1 CPU, 300 s per command, no persistent background jobs). "User machine" = the 8-core Linux host.
Commands are given exactly as run, from a directory holding code and data side by side (`work/` after `make setup`).
Raw files that survived are in `raw_sandbox/` (Lane B) and `../results/campaign_2026-10-03/` (user machine);
rows marked "not retained" produced files that were lost when the sandbox working directory was reset.

Result columns: for discrete mod-3 states "(v, s)" = (violated identities, support); for walks "hits a/b" = hits
in b seeds; "residual" in walk logs = violated identities at the end of a failing seed.

## Day 1 — Oct 2, 2026 (sandbox)

| ID | Tool / command | Parameters | Result | Notes |
| --- | --- | --- | --- | --- |
| E001 | Read handover; extracted `handover_bundle.tgz` | — | — | Wrote five own ideas before section 4 as instructed: basis-change orbit search, BP on the mod-3 CSP, shape/hit budget (design theory), sparse-vector-in-subspace via lattices for the lift, continuous orbital-localization analogue |
| E002 | `orbit.py` sanity | p=3, 2,000 random group elements applied to the 138 | random orbit points: mean support 321.5, min 213 | Established that support varies strongly across the orbit |
| E003 | `orbit.py` count | X ranging over all 11,232 elements of GL₃(F₃), Y=Z=I, on the 138 | 48 elements keep support ≤138 | Exactly the monomial matrices (6 permutations × 8 sign/scale patterns): the pattern's stabiliser |
| E004 | `python3 orbit.py smirnov.txt 3 30 1 smir3` | exact block-coordinate descent, 30 random restarts | floor 139 in 30/30 restarts | |
| E005 | `python3 orbit.py ours138_mod3.txt 3 60 7 o138` | 60 restarts | floor 138 in 60/60 | |
| E006 | `python3 orbit.py laderman.txt 3 20 3 lad3` | 20 restarts | floor 153 in 20/20 | |
| E007 | `python3 orbit_sa.py ours138_mod3.txt 3 20000 6 11` | annealing, elementary-matrix moves, T0=2.0 | 138 in 6/6 restarts | calibration of the annealer against E005 |
| E008 | `python3 orbit_sa.py best138_solution.json 5 30000 6 12` | p=5 (exact rationals reduced mod 5) | 138 in 6/6 | |
| E009 | `python3 orbit_sa.py best138_solution.json 7 30000 6 13` | p=7 | 138 in 6/6 | |
| E010 | `python3 orbit_sa.py smirnov.txt 5 30000 6 21` | p=5 | 139 in 6/6 | |
| E011 | `python3 orbit_sa.py smirnov.txt 7 30000 6 22` | p=7 | 139 in 6/6 | |
| E012 | shape/hit profile script (inline python) | Smirnov 139 and the 138 | Smirnov: support 139, hits 163, contains four products of shape (1,2,4). The 138: support 138, hits 169, shapes 3×(1,1,2), 4×(1,2,2), 6×(1,2,3), 3×(1,3,3), 7×(2,2,3); max part 3 | Source of the "shape law" (E058 onward). Smirnov's full shape multiset was printed but not retained |
| E013 | Assessment (no run) | SDP, lattices, information theory, graph theory, chemistry | SDP: rigidity leaves no slack for alternating LPs; Lasserre too large. Lattices: lift only. Info theory: hits/nonzero 1.17 vs 1.22. Graph: shape law. Chemistry: localisation = E004–E011 | Written up in chat; no code |

## Day 2 — Oct 3, 2026 (sandbox): belief propagation

| ID | Tool / command | Parameters | Result | Notes |
| --- | --- | --- | --- | --- |
| E014 | `bp3.py` first run | core file format mismatch | crash (`ValueError` broadcasting (23,9) vs (80,4)) | Core file is `t s e v` rows, not a scheme; loader fixed |
| E015 | `bp3.py` second run | polish called with all variables fixed | crash (`randrange` empty) | polish given the core mask instead of the decimation mask; fixed |
| E016 | `python3 bp3.py 1.0 1 smirnov_core.txt none 0.08 40` | μ=1.0, decimate 8%/round, 40 BP iters/round | decimated (16, 155) after 64 rounds, 129 s; polish no change | first complete BP run |
| E017 | `python3 bp3.py 0.7 2 smirnov_core.txt none 0.03 80` | finer decimation | exceeded 300 s, no output captured | sandbox limit; three background variants (seeds 2, 3, 4) were launched with nohup and killed when the command ended |
| E018 | profile of one BP iteration | — | 60 ms per sweep; einsum not the bottleneck | run-time is rounds × iters |
| E019 | `python3 bp3.py 0.7 2 smirnov_core.txt none 0.05 45` | μ=0.7, 5%, 45 iters | decimated (6, 132) after 95 rounds, 208 s; polish (cap +3) no change | file `raw_sandbox/bpdec_mu0.7_s2_132_v6.txt` |
| E020 | `python3 repair.py bpdec_mu0.7_s2_132_v6.txt 160 1 400000` | targeted repair walk, cap 160 | unchanged (6, 132) | first sign these states are frozen |
| E021 | `python3 bp3.py 0.7 4 smirnov_core.txt ours138_mod3.txt 0.05 45` | soft bias +1.5 toward the 138 | valid (0, 138) in 77 s | calibration; identical to the known 138 mod 3 (checked entrywise) |
| E022 | `python3 bp3.py 0.7 5 smirnov_core.txt smirnov.txt 0.05 45` | bias toward Smirnov | (8, 142) | file `raw_sandbox/bpdec_mu0.7_s5_142_v8.txt` |
| E023 | `python3 bpsat.py bpdec_mu0.7_s2_132_v6.txt 4 145 1 1` | free 4 most-involved products {2,3,7,15}; fixed support 99; budget 46 for the freed | UNSAT in 5 s | product involvement scores: 7:5, 3:4, 2:4, 15:4, 13:4, 19:4, 18:4, 4:3, 14:3, 12:3 |
| E024 | `python3 bpsat.py bpdec_mu0.7_s2_132_v6.txt 6 150 1 1` | free 6 | did not finish in 240 s | log `raw_sandbox/bpsat6.log` |
| E025 | `python3 bpsat.py ... 8 150 1 1` | free 8 | not reached (command timed out) | |
| E026 | `python3 bprein.py 0.7 1 400 1.0 smirnov_core.txt none` | reinforced BP, γ→1.0 | best (3, 135); end state oscillates (3,141)/(4,139); 66 s | file `raw_sandbox/reinbest_mu0.7_s1_135_v3.txt` (re-run E033) |
| E027 | `python3 bprein.py 0.7 2 400 1.5 smirnov_core.txt none` | γ→1.5 | (10, 131) | |
| E028 | `python3 bprein.py 0.5 3 400 1.2 smirnov_core.txt none` | μ=0.5 | (5, 137) | |
| E029 | `python3 bprein.py 1.0 4 400 1.2 smirnov_core.txt none` | μ=1.0 | (8, 131) | |
| E030 | `python3 bprein.py 0.7 5 400 1.0 smirnov_core.txt smirnov.txt` | bias toward Smirnov | (9, 133) | |
| E031 | `python3 bprein.py 0.7 6 400 1.0 smirnov_core.txt ours138_mod3.txt` | bias toward the 138 | valid (0, 138) | file `raw_sandbox/rein_mu0.7_s6_138.txt` |
| E032 | `python3 bprein.py 0.7 7 400 1.0 none none` | no core | (22, 136) | |
| E033 | `python3 bprein.py 0.3 8 400 1.0`, `0.1 9`, `0.0 10` | μ sweep | (5, 133), (5, 133), (356, 474) | sparsity independent of μ for μ ≥ 0.1; files in `raw_sandbox/` |
| E034 | `python3 repair.py reinbest_mu0.7_s1_135_v3.txt 139 1 300000` | cap 139 | unchanged (3, 135) | |
| E035 | `python3 bpsat.py reinbest_mu0.7_s1_135_v3.txt 4 150 1 3` | 3 tries | try 0 free {5,6,14,17} (fixed 110, budget 40) UNSAT 6 s; try 1 {3,6,14,19} (111, 39) UNSAT 4 s; try 2 {3,5,10,17} (109, 41) UNSAT 7 s | pseudo-solution confirmed |

## Day 3 — Oct 3, 2026 (sandbox): battery, engines, shape constraint

| ID | Tool / command | Parameters | Result | Notes |
| --- | --- | --- | --- | --- |
| E036 | `gcc -O3 -march=native` on `walk3.c`, `walk4.c`, `walk5.c` | — | compiled | |
| E037 | `./walk3 smirnov_core.txt ones 139 1 3 400000 600000 1.5 out` | cap 139, 3 seeds | 0/3; seed 1 best residual 2; 10 s total | speed ~3 s per failing seed |
| E038 | Laderman analysis (inline python) | hits per needed cell | Laderman {1:23, 3:4}; Smirnov {1:27}; the 138 {1:27}; Laderman core = 69 plantable entries | Laderman is non-perfect-pairing; wrote `laderman_core.txt` |
| E039 | `./walk4 5 smirnov_core.txt ones none 23 139 10001 10006 300000 300000 1.5 out` | mod 5 | 0/6 | |
| E040 | `./walk4 7 ... 139 10001 10006 ...` | mod 7 | 0/6 | |
| E041 | `./walk4 3 laderman_core.txt ones none 23 150 10001 10006 ...` | Laderman core, cap 150 | 0/6 | |
| E042 | `./walk4 11 smirnov_core.txt ones none 23 139 10001 10004 ...` | mod 11 | 0/4; best residual 4 | |
| E043 | `./walk4 13 ... 139 10001 10004` | mod 13 | 0/4; best residual 2 | |
| E044 | `./walk4 3 none ones none 23 145 10001 10004` | no core, cap 145 | 0/4; best residual 18 | |
| E045 | `./walk4 3 laderman_core.txt ones none 23 153 10001 10004` | Laderman core, cap 153 | 0/4; best residual 13 | |
| E046 | `python3 battery.py 35 jackernel` | Jacobian at the exact 138 restricted to its support | 53 null directions (46 product scalings + 6 diagonal sandwichings = 52 gauge, 1 genuine) | confirms handover fact 8; the script's printed gauge count (55) over-counted and is corrected here |
| E047 | `battery.py 35 flip` from `ours138_mod3.txt` | rank-preserving flips, T=1.5 | 4,104 flips; min support 138; supports seen 138–143 | |
| E048 | `battery.py 35 sa` | λ=0.5, random moves | (209, 187), 658,524 moves | weak baseline |
| E049 | `battery.py 35 pt` | 8 replicas, T∈[0.2,3.0] | (11, 132), 1,589 swaps | pseudo-solution |
| E050 | `battery.py 35 tabu` | tenure 40 | (40, 152), 21,224 steps | |
| E051 | `battery.py 35 shapewalk` | SA + ≤3 per factor | (244, 165) | random moves too weak; constraint later moved into the C engines |
| E052 | `battery.py 35 popanneal` | 40 replicas | (15, 134) | |
| E053 | `battery.py 30 lm_random` | LM, 40 iters, μ fixed | 40 starts, no exact decomposition | |
| E054 | `battery.py 30 irls` | reweighted L1 | 39 starts, none exact | |
| E055 | `battery.py 30 iht` | threshold to 137 | residual 0.091 at support 620; 14 starts | |
| E056 | `battery.py 30 admm` | ρ=1, λ=0.02 | residual 0.114 at support 496; 16 starts | |
| E057 | `battery.py 30 selci`, `basinhop` | — | 38 starts none exact; 58 hops none exact | |
| E058 | adaptive LM test (inline) | 4 random starts, 300 iterations, adaptive damping | residuals 1.0e-2, 1.6e-2, 1.1e-2, 5.3e-3; numeric support 619–621; 20 s | real methods stall in the swamp |
| E059 | `battery.m_flip(60, 'smirnov.txt')` | — | 7,938 flips; min 139; supports 139–144 | |
| E060 | `battery.m_flip(60, 'laderman.txt')` | — | 0 flips available | no two products share a factor mod 3 |
| E061 | `battery.m_ce(40)`, `m_aco(40)`, `m_ga(40)` | — | (405, 278) 42 gen; (423, 253) 82 gen; (18, 106) 11,252 gen | GA drifts to tiny support because penalty applies only above 137 |
| E062 | patch `walk4.c` → `walk4s.c` (`MAXSHAPE`) | — | compiled | |
| E063 | `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones ours138_mod3.txt 14 138 1 10 200000 200000 1.5 out` | first run | segfault | also in the original `walk4`: `out/` had vanished; `fopen` returned NULL; found with AddressSanitizer (`fprintf` to NULL) |
| E064 | same, after `mkdir -p out` | shape cap 3 | 10/10 | matches handover calibration (20/20 unconstrained) |
| E065 | `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones ours138_mod3.txt 23 139 1 5 300000 300000 1.5 out` | all products free, start from the 138 | 5/5 | trivial check |
| E066 | `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones none 23 139 10001 10030 400000 600000 1.5 out` | core only, cap 139 | 5/30: seed 10002 nz139; 10011 nz138 (iter 35,290, 30 s); 10022 nz139 (iter 282,709); 10025 nz138 (iter 313,384); one more nz139 | files not retained (sandbox reset) |
| E067 | class check (inline) on E066 hits | canonical products up to scalar | 10011 and 10025 = the known 138 (same 23 products); 10022: hits 171, 4 triples, not Smirnov; Smirnov shares 0/23 products with the 138 | |
| E068 | `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones none 23 137 20001 20060 400000 600000 1.5 out` | cap 137 | 0/60 | ~4 min |
| E069 | patch `walk5.c` → `walk5s.c` | — | compiled | |
| E070 | `MAXSHAPE=3 ./walk5s smirnov_core.txt ones 138 11 25 400000 600000 1.5 out` | symmetric + shape cap | 14/15 (e.g. seed 23 iter 208,356; 24 iter 186,754; 25 iter 469,674) | handover: ~4/10 unconstrained |
| E071 | `MAXSHAPE=3 ./walk5s smirnov_core.txt ones 137 30001 30070 ...` | cap 137 | output lost (timeout before summary) | |
| E072 | `MAXSHAPE=3 ./walk5s smirnov_core.txt ones 137 30001 30040 ... > w5s137.log` | cap 137 | ran seeds 30001–30021 in 250 s (~12 s/seed), best residual 1 | log `raw_sandbox/w5s137.log` |
| E073 | `MAXSHAPE=3 ./walk5s smirnov_core.txt ones 137 30001 30012 ...` | cap 137 | 0/12, best residual 1 | total E068+E072+E073: 0 hits in ~105 seeds at cap 137 |
| E074 | `dedupe.py` on all sandbox outputs | — | 138 class ×33; Smirnov ×1; new-139 class (hits 171, triples 4) ×2 | |
| E075 | compute kit v1 (`laneB_compute_kit.tgz`) | walk4s.c, walk5s.c, dedupe.py, README, laderman_core.txt, orbit.py | shipped **without** `smirnov_core.txt`, `mirror_map.txt`, `pi.txt` | caused E080 |

## Day 3–4 — Oct 3–4, 2026 (user machine): compute campaign

| ID | Tool / command | Parameters | Result | Notes |
| --- | --- | --- | --- | --- |
| E076 | `./walk4s 3 laderman_core.txt ones none 23 153 500001 500200 400000 600000 1.5 out` | Job 5, Laderman core, cap 153, serial | 0/200; residuals at seeds 500001/051/101/151: 12, 9, 13, 12; 642 s for 150 seeds (4.3 s/seed) | engine cannot recover Laderman's class |
| E077 | `MAXSHAPE=3 ./walk4s 3 none ones none 23 145 600001 600500 ...` | Job 6, no core, cap 145, serial | 0/500; residuals 15,15,12,14,14,14,16,14,16,15 every 50 seeds; 2,022 s at 450 seeds | core essential |
| E078 | kit v2 | added the three data files and `cannot open` guards on every `fopen` | — | |
| E079 | kit v3 (`run_all.sh`), v4 (`ONLY`, `NJ1..4`, `SKIP_SANITY`, `SCALE`, `JOBS`, `collect`) | tested in sandbox with `quick` mode | pipeline works end to end (sandbox quick: sanity 3/6 at 60k iterations) | |
| E080 | user runs kit v1 jobs 1–4 | — | all segfault | missing input files (E075) |
| E081 | `./run_all.sh` (full) started 16:42:26 | parallel 8; sanity 20 seeds cap 138 | sanity 12/20 at 16:45:09 (seeds 90001, 90004, 90006, 90007, 90008, 90009, 90010, 90012, 90015, 90017, 90019, 90020; e.g. 90009 solved at iteration 27,429, 90020 at 795,969); 162 s | |
| E082 | Job 1 round 1: `MAXSHAPE=3 ./walk5s smirnov_core.txt ones 137 <s> <s+249> 400000 600000 1.5 out` for s = 100001…101751 | 8 chunks × 250 seeds | 0/2,000; done 19:40:13–19:41:46 (176 min per chunk, 42 s/seed); per-seed residuals 1, 2 or 3 | logs `J1_sym137_100001.log` … `101751.log` |
| E083 | Job 1 round 2 (seeds 102001–104000) | 8 chunks | killed at 21:44 after ~7,000 s each (seeds up to ~1036xx reached); residuals 1–3; no hits | partial logs `J1_sym137_102001.log` … `103751.log` |
| E084 | `ONLY="J2 J3 J4" SKIP_SANITY=1 NJ2=5000 ./run_all.sh` started 21:44:46 | 32 chunks queued | — | |
| E085 | Job 2 rounds 1–2: `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones none 23 137 <s> <s+249> ...` for s = 200001…203751 | 16 chunks | 0/4,000; done 22:32:44–22:33:18 and 23:20:42–23:21:33 (48 min per chunk, 11.6 s/seed); residuals 1–4 | logs `J2_asym137_200001.log` … `203751.log` |
| E086 | Job 2 round 3 (seeds 204001–205000) + Job 3 harvest cap 139 (seeds 300001–301000) | 8 chunks, started 23:21 | still running at 10:19 Oct 4; walker clocks jump 1,954 s → 39,356 s (host asleep ~23:54–10:15) | |
| E087 | Job 3 harvest at cap 139 (partial, ~800 seeds) | `MAXSHAPE=3 ./walk4s 3 smirnov_core.txt ones none 23 139 ...` | 97 hits: 138s and 139s (e.g. 300026 nz139 iter 107,418; 300845 nz138 iter 117,303; 300187 nz138 iter 324,590) | all SOLVED lines in `SUMMARY.txt` |
| E088 | `./run_all.sh collect` at 10:19:39 Oct 4 | — | `results_20261004_101939.zip` | the interim results in `../results/campaign_2026-10-03/` |
| E089 | `dedupe.py` + product-overlap check on all 111 files (sandbox) | — | all valid; 3 classes: the 138 ×64 (23/23 products shared), 139a ×25 (21/23), 139b ×22 (21/23); hits 169/171/171, triples 4/4/4; 139a and 139b later shown to be one scheme (E094) | no new family |
| E090 | Jobs J3b (cap 138 harvest), J4 (mod 7, caps 139/138) | queued | not started as of collection | |

## Measurements and incidental facts recorded along the way

| ID | Fact | Where it came from |
| --- | --- | --- |
| M01 | Random sandwiching-orbit points of the 138 have mean support 321.5 (2,000 samples, min 213) | E002 |
| M02 | The 138's zero pattern is stabilised exactly by the 48 monomial matrices acting on X alone | E003 |
| M03 | Per-product shapes of the 138: 3×(1,1,2), 4×(1,2,2), 6×(1,2,3), 3×(1,3,3), 7×(2,2,3) | E012 |
| M04 | Unwanted-cell cancellation multiplicities: Smirnov {2:68}; the 138 and its copies {2:65, 3:4}; the new 139s {2:66, 3:4} | E067, E089 |
| M05 | Laderman's 153: 23 needed cells hit once, 4 hit three times; 69 plantable core entries | E038 |
| M06 | Pattern-preserving tangent space of the 138 has dimension 53 | E046 |
| M07 | BP sweep cost 60 ms; `walk3` ~3 s per failing seed serial; `walk4s` 4.3 s serial / 11.6 s under 8-way load; `walk5s` ~8 s succeeding / 12 s failing serial / 42 s failing under load | E018, E037, E076, E082, E085 |
| M08 | Smirnov's 139 and the 138 share no product (up to scalar) | E067 |
| M09 | BP pseudo-solution sparsity is independent of μ for μ ∈ [0.1, 0.7] | E033 |
| M10 | Rule-of-three bound from 6,000 failing seeds: per-seed hit rate at cap 137 < 0.05% (95%) | E082, E085 |

## Addendum, Oct 4 (two measurements made while writing the report)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E091 | inline analysis of `smirnov.txt` (hits per slot) | Smirnov's 4 double slots are 14, 18, 11, 1; in each the two needed cells share no A, B or C entry; product shapes (2,2,2), (3,2,3), (3,3,2), (2,2,2) | basis for the core-enumeration filter |
| E092 | inline analysis of `laderman.txt` (slot structure and signs) | 19 slots carry 1 needed cell, 4 slots carry 4 each; in each heavy slot one cell has coefficient product −1, so an all-ones planting of a heavy slot is impossible by gauge | explains the failed Laderman calibration; non-perfect pairing needs `given` mode with signs |

## Addendum, Oct 4 (cross-review against the parallel Lane B repository)

The user supplied a second, independently produced Lane B repository (`laneB-sparse-3x3-matmul.zip`, Oct 1–4, one CPU
core). These checks were run on its tools and on ours. Its symmetry checker `verify_hits.py` tests equality up to the
tensor's full permutation group (order 1,296) × diagonal sign changes.

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E093 | `python3 verify_hits.py ours139.txt c139a.txt c139b.txt` (their checker; c139a = seed 300026, c139b = seed 300030) | orbit of Lane A's 139: 82,944 canonical forms; neither of our 139s is in it | our 139 is not Lane A's 139 |
| E094 | `python3 verify_hits.py c139a.txt c139b.txt` | c139b is in the symmetry orbit of c139a | **correction**: our two 139 classes are one scheme |
| E095 | `python3 verify_hits.py ours138_mod3.txt c138.txt c139a.txt` (c138 = seed 300016) | 138 orbit: 41,472 forms; c138 identical to the known 138; c139a not in the 138's orbit | confirms the harvest 138s and that the 139 is not the 138 |
| E096 | `walk5.c` instrumented to apply both the move and its mirror after every evaluation and compare violation counts (`w5chk`), Smirnov core, cap 138, seeds 11–13, 100k+100k iterations | 41,416,830 evaluated moves, 0 mismatches | refutes the other repository's statement that `walk5` scores mirrored moves approximately; our J1 results stand |
| E097 | `MAXSHAPE=3 ./walk5s cores/A_419.txt ones 138 11 20 400000 600000 1.5 out` (their core file for Smirnov's core, relabelled) | 7/10 | their unconstrained `walk5` on the same core and seeds: 3/10 |
| E098 | `MAXSHAPE=3 ./walk5s cores/A_545.txt` and `cores/A_528.txt`, cap 140, seeds 50001–50005 | 0/5 each; best residual 6 and 8 | their two best non-Smirnov cores (residual 4) are not rescued by the shape cap in 5 seeds |
| E099 | shape multiset of `smirnov.txt` recomputed | (1,1,2)×2, (1,2,2)×6, (1,2,3)×4, (1,2,4)×4, (1,3,3)×3, (2,2,2)×2, (2,3,3)×2 | confirms E012's four (1,2,4) products; agrees with the other repository's sum-of-sizes histogram {4:2, 5:6, 6:6, 7:7, 8:2} |

## Addendum, Oct 4 (probes run while preparing the briefing for the parallel Lane B)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E100 | `MAXSHAPE=3 ./walk6s 3 smirnov_core.txt ones mirror_map.txt 138 11 16 400000 600000 1.5 out` (their `walk6` + shape cap) | 2/6 | same as their unconstrained `walk6` on these seeds |
| E101 | same, `p = 7`, seeds 10000–10002 | 0/3; best residual 5 (seed 10000) | the shape cap does not rescue mod-7 walks (theirs: 0/12 unconstrained) |
| E102 | `./walk4s 3 laderman_core_signed.txt given none 23 153 1 8 400000 600000 1.5 out` (93 signed core entries, including the 1+1−1 cells) | **7/8**, all support 153 | first calibrated engine for non-perfect pairing; the all-ones planting gave 0/200 (E076) |
| E103 | same core, cap 150 seeds 1–8; cap 145 seeds 1–8 | 0/8; 0/8 (best residual 3) | |
| E104 | same core, caps 152 and 151, seeds 101–108 | 0/8 each | Laderman's own core floors at 153 |
| E105 | `python3 gf3lns.py new139.txt 4 8 137 7` | 8 trials, 0 SAT, 21 s | 8 random 4-product neighbourhoods of the new 139 contain no 137 mod 3 |
| E106 | Smirnov core with one needed cell split 2+2 across two slots, 6 hand-built choices (rng seed 3), `MAXSHAPE=3 walk4s ... given ... cap 141`, seeds 201–204 | 0 hits; best residuals 8, 6, 7, 6, 9 for the 5 consistent cores | the sixth (slots 9+8, residual 4) was **inconsistent** (needed cell (8,8,8) no longer received 1 from the planted entries) and is discarded |
| E107 | `make_split_cores.py half`; `make_split_cores.py three 300 1`; `screen_splits.sh` smoke test (3 cores, 1 seed, 30k+30k) | 363 consistent 2+2 cores of 594 candidates; 300 sampled 1+1+2 cores; smoke residuals 6, 5, 8 | generator rejects inconsistent cores; pipeline test only |

## Addendum, Oct 4 (relax-and-tighten tests, after reviewing the published Navier–Stokes methodology)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E108 | `walk4s24.c` (= `walk4s.c` with 24 products); `MAXSHAPE=3 ./walk4s24 3 smirnov_core.txt ones none 24 137 1 10 400000 600000 1.5 out24` | 2/10 at support 136 (seeds 2, 4); other seeds residual 1–2 | the relaxed problem (one extra product) is easy; files `results/rank24/` |
| E109 | `gf3lns.solve` on the two (24, 136) schemes: free 4 products (two smallest plus two random, or four random), rebuild as 3 under total budget 137 | 383 attempts, all UNSAT, each under 1.1 s | the extra product cannot be absorbed by a local exact jump; the schemes share only 3 and 2 products with the 138 |
| E110 | `fliprank.py` (flips, reductions, plus splits, per-rank support caps): from the 138 (60 s, T 1.0, caps 140/150/160) and (T 2.0, caps 145/155/165); from (24, 136) seed 2 (T 1.0); from Smirnov (50 s, T 1.5) | 12,512 / 43,794 flips: best 138; 32,439 flips at rank 24: **best support 123**; 24,429 flips: best 139; 0 reductions in all runs; plus moves never triggered | rank-24 schemes reach 14 below the 137 target; unguided flips never create a reducible pair |

## Addendum, Oct 4 (guided relax-and-tighten walker `relax.c`)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E111 | `relax school 60 1` with caps 999, KAPPA 0: T 1; T 1000; T 8 | T 1: 2,770,503 flips, 0 merges (stays at 27 products); T 1000: 4 merges, reaches 23 products, best support 273; T 8: best 189 at 23 products | the move set is complete: it descends 27 → 23 |
| E112 | from Smirnov (seed 1) and the 138 (seed 2), 70 s, T 1, KAPPA 2, caps 145/155/165 | Smirnov: 17 splits, 16 merges, ends at 24 products, best 123 there, nothing new at ≤ 139; the 138: 1,104 splits, 1,103 merges, 3 distinct 23-product schemes ≤ 139 | nearly all merges undo the preceding split |
| E113 | KAPPA 6 and 12, COOL 3000 and 20000 (Smirnov seeds 1, 3; the 138 seed 2), 52 s | merges ≈ splits; nothing new ≤ 139 | stronger guidance rewards re-merging the split pair itself |
| E114 | twin tracking (halves of a split never re-merged; excluded from guidance) | Smirnov: 1 and 7 genuine merges; the 138: 26 genuine merges in 52 s; nothing new ≤ 139 | |
| E115 | staged descent from schoolbook (seed 7), then annealed caps (seed 11, DECAY 1,500,000, SLACK 6) | bug: a walk above its cap could not move (fixed: above the cap, non-increasing moves allowed); then trapped at 24 products, support 199 (pure descent); with annealed caps: 24 products from 181 down to 123 within 60 s, 0 merges | |
| E116 | FLOOR knob (below FLOOR, support earns nothing at > 23 products): the 138 seed 22 (FLOOR 140, KAPPA 4); Smirnov seed 21; schoolbook-derived 24-product scheme seed 23 (FLOOR 142, KAPPA 6) | the 138: 136 genuine merges in 48 s (5× E114); Smirnov: 0; schoolbook-derived: 4 merges, best 125 at 24 products | |
| E117 | `run_relax.sh quick` (8 configurations × 1 seed × 20 s) | C1 9 merges, 3 distinct ≤ 139 (best 138); C2 94; C3 (Smirnov) 3 merges, only itself; **C4 (new 139) 41 merges, reached the 138**; C5, C6 (24-product starts) 0 merges, best 127; C7 (schoolbook) at 25–26 products, best 128; C8 (T 2) 245 merges, 3 distinct | pipeline works end to end; no hits |

Measurement: 24-product schemes bottom out at support 123 from three independent starts (E110, E112, E115).

## Addendum, Oct 4 (easier siblings: exact minimum support in smaller formats, `minsupp.py`)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E118 | `minsupp.py` encoding test: Strassen's 2×2 rank-7 scheme forced by assumptions, GF(2), GF(3), GF(5) | accepted in all three fields | the SAT encoding is correct |
| E119 | `minsupp.py 2 2 2 7 q`: Glucose 4 with 30 s per call (q = 2, 3, 5); then CaDiCaL (q = 2, 140 s) | Glucose: no scheme found from scratch in any field; CaDiCaL: support 42 → 40 → 36 within 1 s, "support ≤ 35" undecided after ~138 s | finding is fast, proving minimality is slow even at 2×2; CaDiCaL's binding has no interrupt (outer timeout used) |
| E120 | `minsupp.py 2 2 3 11 q`, CaDiCaL, 85 s each, q = 2, 3, 5 | GF(2): 69 → 68 → 48 within ~12 s, "≤ 47" undecided; GF(3), GF(5): no scheme found in 85 s | 48 = Strassen's 36 + 12 for the extra column (naive composition); the one-hot encoding is too slow over larger fields, so an equal-time comparison is biased toward GF(2) and not yet informative |

## Addendum, Oct 4 (relax campaign at sandbox scale, and identification of its 139s)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E121 | `JOBS=1 JOBSECS=120 SEEDS=2 CONFIGS="C1 C4 C8 C2 C3 C5" ./run_relax.sh` (12 jobs, about 0.4 CPU-hours, under 1% of the planned campaign) | no alerts (nothing ≤ 137, nothing below 23 products); 34 saved 23-product schemes at ≤ 139: all 10 at 138 are the known 138 under the full symmetry group; 24 files at 139 in 9 labellings; C3 (Smirnov start) reached 3 distinct 139s in seed 1002 (first time the walker left Smirnov); C5 (24-product start) never returned to 23 products (best 125) | files in `results/relax_sandbox_2026-10-04/` |
| E122 | `ident.py` (symmetry invariants, then full orbit tests) and two follow-up orbit tests after a sandbox restart killed the background run | 6 labellings = our new 139; C3 seed 1001 file = Smirnov's 139; C3 seed 1002 file 2 = Lane A's 139; **C3 seed 1002 file 1 = none of the four known schemes**: a ±1 scheme (exact over the integers, valid mod 2), support 139, hits 163 with 68 two-way cancellations, Smirnov's exact shape profile, 17 of 23 products identical to Smirnov's | saved as `data/new139_b_smirnov_neighbour.txt`; a six-product rewrite of Smirnov's scheme; not checked against the 17,376-scheme published collection or under non-monomial basis changes; `ident.py`'s printed "hits" are distinct cells hit (boolean einsum), which does not affect the grouping |

## Addendum, Oct 4 (ideas from ancient mathematics: Diophantus, Sunzi, Egyptian fractions, Babylonian regular numbers)

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E123 | `ancient.py ours138_mod3.txt 3 calib` (exact SAT restricted to the 138's zero pattern) | SAT, support 138, instant | calibration: 100,278 variables, 447,588 clauses |
| E124 | `ancient.py ours138_mod3.txt 3 del1` (each of the 138 nonzeros forced to zero in turn) | 138 instances, **0 SAT**, 1 s | over GF(3) no scheme has its nonzeros inside the 138's pattern with fewer than 138 |
| E125 | same over GF(5) and GF(7) (calibrations SAT) | 138 instances each, **0 SAT** (2 s, 3 s) | covers coefficients built from 2, 3 and 5 (the Babylonian regular numbers) on that pattern |
| E126 | `ancient.py <scheme> 3 del2` on Smirnov's 139, the new 139, Lane A's 139, the new 139b (every pair of nonzeros forced to zero) | 9,591 instances each, **0 SAT** (77–88 s each; 38,364 in total) | no 137 lies inside the pattern of any known 139 over GF(3) |
| E127 | mod-5 calibration `MAXSHAPE=3 walk4s 5 smirnov_core.txt ones none 23 140 70001 70008`; 10 Egyptian-fraction cores (one needed cell as 1/2 + 1/3 + 1/6 = 3 + 2 + 1 mod 5; 10 consistent of 11 tries) screened at cap 142, 2 seeds each | calibration 0/8; screen 0 hits, best residuals 7–15 | **uninformative**: the mod-5 engine cannot find known schemes, so its silence says nothing; cores in `results/egyptian_cores/` |

## Addendum, Oct 4 (rank 22: three routes)

Note: the sandbox was reset before these runs; the working directory was restored from `sparse3x3_research_archive.zip` v2.1 and the SAT library reinstalled.

| ID | Tool / command | Result | Notes |
| --- | --- | --- | --- |
| E128 | `relax.c` with new `BASE` knob; `BASE=22 T=2 KAPPA=6 CAP23=400 CAP24=420 CAP25=440 RTOP=25 HOLD23=200000 ./relax <start> 45 31` from schoolbook (RTOP 27), the 138, Smirnov, Laderman, new 139b | no scheme with 22 products; time at 23 products: the 138 61%, Smirnov 7%, Laderman 0%, new 139b 1%; schoolbook stayed at 24–27 products | from Smirnov, 24-product schemes reached support **121** (previous low 123) |
| E129 | `gf3lns.solve(fixed, 3, 81)`: rewrite 4 products as 3 with no support limit; 36 groups per scheme (up to 20 containing a factor-sharing pair, the rest random) on the 138, Smirnov, Laderman, new 139, new 139b, Lane A's 139 | 216 instances, **0 SAT**, about 0.5 s each | no tested group of 4 products in any known scheme can be rewritten as 3 modulo 3 |
| E130 | 22-slot cores: two of Smirnov's single-cell slots merged into one (disjoint cells only), consistency-checked; `walk4s22.c` (= `walk4s.c` with 22 products) | 131 consistent cores of 171 pairs; at cap 400 about one seed per core reached, residuals 8–15; core22_9 at cap 170: residuals 7–10 | **calibration failed at loose caps**: with Smirnov's 23-slot core the engine found nothing at cap 170 or 400 (residuals 2–5), so these runs are uninformative |
| E131 | working regime: `MAXSHAPE=3`, cap 145. 23 slots, Smirnov core, seeds 1–6; 22 slots, core22_9, core22_2, core22_5, seeds 1–5 each | 23 slots: 1/6 (a 139). 22 slots: 0/15; core22_5 stops at exactly 8 in all 5 seeds, core22_2 at exactly 9, core22_9 at 9–11 | identical floors across seeds: the frozen signature; not a proof |

## Things referenced but not included

- Lane A's "Edison's Diary" (48 entries) and Lane A's own logs: not in Lane B's possession.
- The 17,376-scheme Heule–Kauers–Seidl collection: not in the bundle; obtainable from its authors' repository.
- Compute kit versions v1–v3: superseded by the code in `code/`; differences listed in `../CHANGELOG.md`.
- Sandbox hit files from E066 and E070: overwritten when the working directory was reset; the same schemes (the known 138 and the two 139 classes) are present in `../results/campaign_2026-10-03/out/`.
