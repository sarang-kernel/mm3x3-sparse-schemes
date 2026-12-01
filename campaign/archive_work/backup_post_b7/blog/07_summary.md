# Summary and recommendations

## Standing
| | |
|---|---|
| Hill baseline | 153 (Laderman) |
| Best public | 139 (Smirnov) — +14 |
| Best in hand | 138 — +15, attribution unresolved |
| Found below 138 | nothing, by any method, ours or earlier |
| Rank 22 | not found; lower bound 22 proven elsewhere for integer coefficients |

## Proven (modulo the stated prime)
- No 137 within 5 product changes of the 138 (mod 3); within 4 also mod 5.
- No 138 within 5 product changes of Smirnov's 139 (mod 3).
- The three best non-Smirnov schemes (142, 142, 144) and the best cyclic schemes (147, 150, 153) are rigid under 4-product (cyclic: 9–12-product) rebuilds.

## Observed
- The 139 → 138 step changed 19 of 23 products; exact methods reach 5–12.
- Every search ends in Smirnov's core class; 134 classes seen, all others floor at ≥ 142.
- Low-addition schemes are not sparse (149–177).

## The eight-idea programme
Midway through, an eight-point programme was proposed (order 0 → 4 → 3 → 1 → 2 → 5 → 6 → 7). Checked against the inherited record first:

| Idea | Disposition |
|---|---|
| 0 — distance 139↔138 and the 139 sweep | run; distance 19, all UNSAT, positive control passed |
| 1 — min-conflicts with a hard support cap | already done by the earlier lanes (~90,000 capped WalkSAT starts); not repeated |
| 2 — structured 6–12-product neighbourhoods | run at size 6–7 (all timeouts); 8–12 not run, instrument fails its control |
| 3 — Jacobian rigidity, Gröbner support minimisation | already in the record (deformation space 1-dimensional at the 138; continuation failed; basis-minimality proven) |
| 4 — parity laws from symmetry | already in the record (mirror parity, cyclic ≡ 0 mod 3); used to set cyclic budgets |
| 5 — MAP-Elites over cores | run twice; 134 classes; top unchanged |
| 6 — library assembly from 17,376 schemes | run in modified form: census, class-best merge, rigidity of the 142s; full exact-cover assembly not attempted after the MIP failed its gate |
| 7 — evolving the search programs | not run; beyond one desktop |

## Methods worth keeping
- Kruskal uniqueness as a pre-filter for exact neighbourhood search (72–90% of instances settled free).
- Span restriction in the SAT encoding (2–15×).
- Flip-based positive controls for every neighbourhood instrument.
- Pre-registration with amendments; timeouts as unresolved; novelty tests under the full symmetry group.

## Recommendations
1. Submit Smirnov's 139 to the hill now; submit the 138 once its provenance is settled.
2. With more compute: the mod-5 five-product sweep; 6–7-product neighbourhoods at 24 h; a mod-7 four-product sweep; the earlier lanes' 115 open symmetric cases with the new filters.
3. A 137, if it exists, is probably about as far from the 138 as the 138 is from the 139. Finding it needs a method that takes 15–20-product steps with some guidance — not more of the local search catalogued here.

*Technical details, every number, and every caveat: `reports/REPORT.md` in the archive.*
