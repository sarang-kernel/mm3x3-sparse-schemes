# Population run: unbiased flip-graph core generation (PREREG_population.md)

## Question
Smirnov's core keeps reappearing. Does an unbiased flip-graph walk from the schoolbook scheme produce other perfect-pairing cores, and can any of them reach support ≤ 139?

## Run
- 70 flip-graph walks over GF(3) starting from the schoolbook scheme (seeds 1000–1069): 4M steps of rank reduction, then 2M steps of annealing, with GL3(F3) gauge descent every 20k steps.
- **47/70 reached rank 23**; 23 stalled at rank 24.
- Rank-23 supports (sorted): [143, 144, 144, 144, 144, 144, 145, 145, 146, 147, 147, 148, 148, 149, 149, 151, 152, 153, 153, 153, 154, 155, 155, 155, 156, 156, 156, 157, 157, 158, 158, 159, 160, 160, 160, 161, 161, 162, 162, 164, 165, 166, 167, 167, 170, 177, 177]
- Best: 143 (Smirnov core class). None ≤ 142.

## Core classification (`classify_cores.py`, calibrated on Smirnov 139, the 138, the 143 and Laderman)
- 25/47 have a perfect-pairing core (each of the 27 needed cells is covered by exactly one product). These fall into **8 classes** under the order-1296 monomial group.
- 22/47 have no perfect-pairing core (some cells are covered 2–3 times).
- **Every perfect-pairing class has block profile {1:19, 2:4}, the same shape as Smirnov's core.** None of the 47 schemes shows a different block structure.

| class | Smirnov core? | schemes | best support | walk3 plant at own support (40 seeds) | exact 4-product LNS from best scheme (50 min) |
|---|---|---|---|---|---|
| C00 | yes | 16 | 143 | 5/40 | — |
| C01 | no | 2 | 144 | 1/40 | 266 sets, 144 |
| C02 | no | 1 | 151 | 0/40 | 281 sets, 151 |
| C03 | no | 2 | 156 | 0/40 | 262 sets, 156 |
| C04 | no | 1 | 157 | 0/40 | 257 sets, 157 |
| C05 | no | 1 | 160 | 0/40 | 244 sets, 160 |
| C06 | no | 1 | 160 | 0/40 | 233 sets, 160 |
| C07 | no | 1 | 162 | 0/40 | 213 sets, 162 |

## Instrument findings
1. **walk3 (capped planting) only works on Smirnov's core.** It fails at loose caps for C02 (cap 170), C05 (cap 180) and C07 (cap 180) at the normal step budget (11 seeds each), although a feasible completion exists at 151/160/162 (the source scheme itself). Only C02 got a 10× longer run (cap 151, 11 seeds; also 0 hits); C05 and C07 were not tested with longer runs. walk3 fixes only the planted entries and caps the total, with no other constraint, so this is a search-power limit and not a bug. **Consequence: earlier planting results ("walk3 reaches 139 from core X") only test Smirnov-shaped cores.** The method cannot answer questions about other cores.
2. Exact LNS (random 4-product SAT rebuilds, mod 3) found no improvement on any of the 7 non-Smirnov sources in 213–281 sets each (~3% of the 8855 4-subsets). This is a sample, not exhaustive.

## Conclusion
Negative. The unbiased generator finds 7 non-Smirnov core classes, but they share Smirnov's block shape, start 5–19 terms worse (144–162), and did not improve under either instrument. Nothing ≤ 142 came out of this run, so no candidate went to the 137 pipeline. Combined with the earlier flip-graph result (unbiased walks drift to Smirnov's structure), this is evidence that the low-support region is reached through Smirnov-shaped cores. It does not show that other cores are unproductive, because the planting instrument cannot test them.

## What would test the open question
Exhaustive 4-product rebuild of C01 (144) mod 3, the same procedure as RESULT_m4_exhaustive.md: about 24 CPU-h, ~3.5 h wall on 7 cores. If a non-Smirnov core can get below 144, this is the cheapest decisive local test.
