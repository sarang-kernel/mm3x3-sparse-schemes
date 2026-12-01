# RESULT (phase 2, job 07): the earlier lanes' 120 symmetric 9-product cases — Kruskal filter and solver pilot

Run folder: `Documents\mm3x3-sweeps\phase2\sym9_pilot\` (`cases.json`, `kruskal_sym9.json`, `sym9_pilot.py`, `sym9_pilot.jsonl`).

## Background
The mm3x3 package's job 1 (`P12`) enumerated the 120 ways to free the three self-mirror products of the 138 plus 3 of its 10 mirrored pairs (9 products) and asked for a mirror-symmetric rebuild at support ≤ 137 mod 3.  Five cases were proven UNSAT at 3.3–14.8 h each; 115 were left open.

## Kruskal filter (exact, no solver)
For each case, the k-ranks of the 9 freed products' U, V, W factors mod 3 were computed; Kruskal's condition k_U + k_V + k_W ≥ 2·9 + 2 = 20 holds for **20 of the 120 cases** (case ids [43, 45, 54, 64, 66, 68, 75, 80, 85, 86, 88, 90, 95, 96, 101, 105, 110, 116, 118, 119]), none of which is among the five already solved.  In those cases the sum of the nine freed rank-one tensors has a unique rank-9 decomposition, so no rebuild (symmetric or not) can change the support: they are UNSAT at 137.  Distribution of k-rank sums over the 120 cases: {4: 5, 5: 6, 6: 7, 7: 15, 8: 10, 9: 2, 10: 4, 11: 29, 12: 1, 13: 7, 15: 11, 17: 1, 19: 2, 20: 3, 21: 6, 22: 2, 23: 1, 24: 1, 27: 7}.

Open after the filter and the five earlier proofs: **95 cases**.

## Solver pilot (`gfpbbsym.py`, p = 3, λ ≡ 1, no shape cap, 4 h wall, 6 workers)
Gate: case 4 at budget 138 → SAT, support 138, 69 s.
Pilot at budget 137: cases [4, 6, 7, 8, 9, 10] → Counter({'TIMEOUT': 6}) (all hit the 4 h wall).

## Projection and decision
With six concurrent workers none of six cases finished in 4 h, so the per-case cost is ≥ 4 h here (the earlier lane measured 3.3–14.8 h with three workers on its machine).  The 95 open cases therefore need ≥ 63 h of wall time at 6 workers and likely several times that; this exceeds the pre-registered 48 h threshold, so the full run (07b) is **not launched**.  The span restriction cannot help here (with 9 freed products every slot flattening has rank ≤ 9 = m, so the restriction is vacuous), and the Kruskal filter has already taken what it can.

## Standing of the symmetric 9-product family
25 of 120 cases proven UNSAT at 137 mod 3 (5 by the earlier lane's solver, 20 by Kruskal); 95 open.
