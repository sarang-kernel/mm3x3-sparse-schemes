# RESULT (phase 2, job 02): the route from Smirnov's 139 to the 138

Run folder: `Documents\mm3x3-sweeps\phase2\lab\` (`route.py`, `route_worker.py`, `route_exact.py`, `routewalk.c`, logs `route_fwd.jsonl`, `route_fwd_big.jsonl`, `route_exact.jsonl`, `gate_*_status.json`, `rw/`).  Pre-registered as job 02 of `PREREG_phase2.md`.

## Question
The 139 → 138 step changed 19 of 23 products (§6.9 of the report).  Can it be decomposed into smaller valid steps?  Concretely: starting from Smirnov's 139 in the frame that shares 4 products with the 138 (`smirnov_aligned.txt`, alignment recomputed over all 663,552 signed-monomial symmetries: 4 shared, distance 19), find a sequence of valid mod-3 rank-23 schemes that gains the 138's products one at a time, and record how high the support has to climb along the way.

## Instruments
1. **Planted-step exact search** (`route_worker.py`): fix all current products except a chosen set of m, plant one missing target product, rebuild the other m−1 by span-restricted exact SAT with support ≤ current + slack.  Greedy driver (`route.py`) samples (subset, target) pairs per step, slack ladder 0/2/4/8/16, restarts on dead ends.
2. **Exact enumeration of the first step** (`route_exact.py`): every missing target product (19) × every subset of 2 or 3 of the 19 non-shared Smirnov products, **no support bound** (budget 999): is there any valid completion at all?
3. **Target-directed flip walk** (`routewalk.c`, derived from `flipgf3.c`): simulated annealing on E = support − A·(number of target products present), rank kept at 23 with plus/reduce excursions.

## Calibration (gates)
- Planted-step search: the 138 with two random flips applied (support 140, 21 shared) is routed back to the 138 in 1 step (profile [[140, 21], [138, 23]]); Smirnov's 139 with three flips (support 148, 17 shared) is routed back in 3 steps (profile [[148, 17], [144, 19], [142, 21], [139, 23]]).  Both at slack 0, in 12 s total.
- Flip walk: the same two controls reach 23 shared products within 23 accepted moves.

## Results
**Small rebuilds (m = 3–5 freed, 2–4 rebuilt, slack ≤ 16, 4 h, 6 workers):** 257 batches over 52 restarts, 18504 instances, **all UNSAT at step 1** — no SAT at any slack:

| slack | instances | UNSAT | SAT | limit |
|---|---|---|---|---|
| 0 | 3744 | 3744 | 0 | 0 |
| 2 | 3744 | 3744 | 0 | 0 |
| 4 | 3672 | 3672 | 0 | 0 |
| 8 | 3672 | 3672 | 0 | 0 |
| 16 | 3672 | 3672 | 0 | 0 |

**Exact enumeration, first step, no support bound:** all 21660 instances UNSAT (3249 with 2 Smirnov products removed, 18411 with 3; median 0.3 s, max 0.6 s).  **Theorem (mod 3):** no valid rank-23 scheme of any support keeps 20 or more of Smirnov's 23 products (in the aligned frame) and contains any of the 19 products of the 138 that Smirnov's scheme lacks.

**Large rebuilds (m = 6–8 freed, 5–7 rebuilt, slack 8/16/32, 20 M conflicts / 20 min per instance, 2 workers, 10 h):** slack 8: 36 tried, {'UNSAT': 10, 'TIMEOUT': 26}; slack 16: 33 tried, {'TIMEOUT': 30, 'UNSAT': 3}; slack 32: 1 tried, {'TIMEOUT': 1} — no SAT; the timeouts leave the m ≥ 6 question open.

**Directed flip walk:** from the aligned 139, 8 M steps (A = 4, T 3 → 0.5, 2 % plus moves): the number of shared products never rises above the starting 4; the Pareto front visited is {{shared 4: support 139, 2: 140, 1: 142, 0: 147}}.

## Interpretation
- The barrier between the 139 and the 138 is not a support barrier but a validity barrier: within the 139's structure there is no room for any single product of the 138 unless at least 4 (sampled: at least 6) of Smirnov's products are changed at once, at any support.  The 19-product step cannot be taken piecewise.
- Together with the exhaustive rebuild certificates (no 137 within 5 products of the 138 mod 3 and mod 5; no 138 within 5 products of the 139 mod 3), this says the low-support schemes known at rank 23 are isolated points for every local operator tried, and that an improving search must change roughly 20 products in one coordinated move — which is what the campaign's instruments cannot do.
- Outcome B of the pre-registration (no path at any slack); the shared count never exceeded 4 from either instrument.  **Reverse direction (138 → 139, job 02d, 5–7 products rebuilt, slack 8/16/32, 20 min per instance, 6 workers, 6 h):** 123 instances, 40 UNSAT, 83 timeouts, 0 SAT — no first step from the 138 toward Smirnov's 139 either.
