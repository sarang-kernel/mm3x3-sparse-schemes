# RESULT (idea 2): structured 6–12-product neighbourhoods of the 138, mod 3, budget 137

**Outcome: inconclusive. No 137 was found and none was ruled out.**

## What ran
- 28 structured neighbourhoods were built: output/input-coordinate sets, flip clusters, unions of cancellation triples, and mirror closures (sizes 6–12, mirror-orbit reduced).
  - 5 are UNSAT by Kruskal.
  - None coincides with P12's cases.
- Launch 1 (all 23 remaining):
  - gate A passed (3/3 valid 138 at budget 138);
  - gate B passed (2/2 Kruskal-certified 6-product sets UNSAT);
  - **gate C failed**: the 12-product positive control (138 + support-raising flip, support 142) was not rebuilt within 3 h. The run stopped by rule.
- Control-size scan (30-min limit): 6 products SAT in 338 s; 7 products SAT in 421 s; 8, 9, 10 products TIMEOUT. **Exact SAT is a working instrument only up to 7 freed products.**
- Launch 2 (amendment 1, declared): the 10 neighbourhoods of size 6–7. The size-matched gate C passed (7-product control → valid 138).
  **All 10 hit the 3 h limit** (TIMEOUT; never counted as UNSAT):

| size | products | family | status |
|---|---|---|---|
| 6 | [0, 3, 8, 16, 18, 21] | tri02, tri12 | TIMEOUT (3 h) |
| 6 | [2, 3, 8, 14, 16, 22] | tri03+2, tri13+2 | TIMEOUT (3 h) |
| 6 | [3, 5, 8, 10, 14, 16] | tri01, tri01_mc | TIMEOUT (3 h) |
| 6 | [3, 7, 8, 11, 13, 20] | A2, B0 | TIMEOUT (3 h) |
| 7 | [0, 2, 3, 8, 16, 18, 21] | tri02+2, tri12+2 | TIMEOUT (3 h) |
| 7 | [1, 3, 7, 9, 11, 12, 21] | A5, B2 | TIMEOUT (3 h) |
| 7 | [2, 3, 5, 8, 10, 14, 16] | tri01+2, tri01+2_mc | TIMEOUT (3 h) |
| 7 | [3, 5, 8, 10, 14, 16, 22] | tri03_mc, tri13_mc | TIMEOUT (3 h) |
| 7 | [3, 5, 8, 14, 16, 20, 22] | A6, B7 | TIMEOUT (3 h) |
| 7 | [3, 7, 10, 12, 15, 21, 22] | C2, C3 | TIMEOUT (3 h) |

- The 13 neighbourhoods of size 8–12 were not run: the instrument fails its positive control at that size.
- Compute: ~3.25 h (launch 1) + 6.1 h wall (launch 2) on 6 workers, ≈ 40 CPU-h.

## What it means
- At 6–7 products a known improvement is found in ~6–7 min, but none of these neighbourhoods yielded a 137 in 3 h. So **no easily reachable 137** exists in them. This is evidence, not proof.
- Exact methods have hit a wall on this machine:
  - full proofs are cheap to 5 products (median 14 s), but each 6–7-product neighbourhood takes more than 3 h;
  - SAT cannot even *find* a known improvement once 8+ products are freed.
  Since the one known improving step changed ~19 products, local exact search, proof or search, cannot reach the step size the problem seems to need.
- Options: rerun these 10 with longer limits (e.g. 24 h each, ≈ 40 h wall on 6 cores) to turn TIMEOUTs into proofs; or move to non-local ideas (5, 6, 7).
