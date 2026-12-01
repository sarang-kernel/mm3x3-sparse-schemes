# Making the exact rebuild sweeps cheaper (measured Oct 8 2026)

## Where the time went (C01 m=4 sweep, 8855 instances, 33.4 solver CPU-h)
- Python process startup: 4.3% of wall. CNF encoding plus solver load: ~0.4 s of a 2–12 s instance. **85–95% is the SAT search itself.**
- Instance cost is uniform: the slowest 10% of instances account for only 18% of the time.

## Levers measured
| lever | gain | notes |
|---|---|---|
| incremental solver (one CNF, counter starts and support bound as assumptions) | ~6% | correct (3/3 calibration SAT, 6/6 UNSAT agree), but few learned clauses carry across subsets |
| SAT backend | ≤12% | 8 fixed UNSAT instances: glucose4 52.9 s, cadical153 59.9 s, glucose42 61.2 s, cadical195 61.3 s, minisat22 82.6 s, lingeling 135.4 s, maplechrono >200 s; kissat404 and cadical300 crash (access violation) in this Windows pysat build |
| more parallel workers | saturates | 1/2/4/6/8 workers → 472/796/1164/1316/1317 instances/h; beyond 6 workers there is no gain |
| **Kruskal pre-filter** (exact) | **5–10× fewer SAT calls** | see below |
| **span restriction** (exact) | **~2.5× mean on what remains, up to 10–15×** | see below |

## Kruskal pre-filter
If the freed products' factor matrices have k-ranks with k_U + k_V + k_W ≥ 2m+2, Kruskal's theorem says the residual has rank m and a unique rank-m decomposition up to scaling. The theorem holds over any field, including GF(3). A unique decomposition cannot change support, so the instance is UNSAT at budget − 1 without any SAT call.
- m=4, C01: 7423/8855 certified (83.8%). They used 29.2 of the 33.4 solver CPU-h, i.e. 87% of the sweep was spent on instances settled by microsecond linear algebra.
- m=4, the 138: 7974/8855 (90.1%).
- m=5, the 138: 27538/33649 (81.8%), leaving 6111. m=5, C01: 24362/33649 (72.4%).
- Uncertified cases are dominated by k-rank profile (1,m,m): two freed products share a factor up to scale, which is exactly where flips act.

## Span restriction
If a flattening of the residual has rank m, every new factor in that slot lies in its m-dimensional column space: 3^m candidate vectors instead of 3^9. It is encoded as x = Σ c_q b_q (mod 3) with mod-3 counters. Sound (a necessary condition).
- Calibration: 7/7 SAT at current support with valid schemes; 4/4 known-UNSAT m=4 instances agree. m=4 timings: 12.5 s vs 38.1 s.
- m=5, the 138, budget 137, 6 uncertified instances (6 in parallel): base [122.5, 67.3, 145.5, 152.6, 40.3, 271.5] s (mean 133); span [35.2, 57.6, 13.5, 9.9, 4.4, 200.3] s (mean 53). With 2 restricted slots the gain was 10–15×; with 1 slot, 1.2–3.5×.

## Consequence for the m=5 rebuild of the 138 (previously judged infeasible locally)
- Before: all 33649 subsets × ~133 s / 6 workers ≈ 208 h wall.
- Now: 6111 uncertified × ~53 s / 6 workers ≈ 15 h wall. Halving with the mirror involution's orbit reduction would give ≈ 8 h.
- Caveat: a 6-instance sample with a heavy tail (one instance 200 s). Expect roughly 10–30 h wall.
