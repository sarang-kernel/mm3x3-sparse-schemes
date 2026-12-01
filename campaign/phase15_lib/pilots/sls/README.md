# Planning pilot: stochastic local search on the Brent equations modulo 3 (not scored)

21 November 2026, desktop, before Phase 15 was written. Method 3 of the method catalogue (artifacts/100_ways.csv), stochastic
local search of the kind that found the Heule-Kauers-Seidl schemes modulo 2, had not been run modulo 3 in this campaign. A focused
search on the residual of the Brent equations modulo 3 (pick a nonzero residual cell; change one coefficient of u_r, v_r or w_r
at that cell; best cost change with noise; support cap S) was ported to numba (sls3_numba.py; sls3.c is the same algorithm in C,
not compiled here because the compiler could not be started in this sandbox).

Results, rank 23, support cap 400 (no effective cap), random starts with about 6 nonzero entries per product:

| variant | steps | solutions | lowest residual (nonzero cells) |
|---|---|---|---|
| plain, noise 0.2, restart after 200,000 steps without improvement | 2,000,000 | 0 | 20 |
| cell weights (+1 at each local minimum), noise 0.1, decay every 50 | 600,000 | 0 | 8 |
| cell weights, noise 0.05, decay every 10 | 600,000 | 0 | 12 |

The search found no valid rank-23 scheme modulo 3 even without a support cap, so it has no power at support 137 at this
scale; a GPU version (about 10^4 to 10^5 times the throughput) was not built. This is a planning observation about one
implementation, not a statement about local search in general.
