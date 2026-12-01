# RESULT (phase 2, job 06): the ten structured 6–7-product neighbourhoods of the 138 at 24 h each

Run folder: `Documents\mm3x3-sweeps\phase2\nbhd_24h\` (`sweep_nbhd_24h.py`, `log_24h.jsonl`, `status_24h.json`, `sets_6to7.json`).  These are the ten neighbourhoods of `RESULT_idea2_neighbourhoods.md` that all timed out at 3 h; here each gets a 24 h wall and a 2·10^9 conflict limit (mod 3, budget 137, span-restricted exact rebuild).

## Gate
Known improvement at size 7 (the flip-worsened 138, support 142, with its changed products and five others freed) → SAT, repaired to support 138 (['SAT', 138, True]).  A first launch failed this gate with an error, traced to a conflict limit of 3·10^9 overflowing PySAT's 32-bit budget argument (the worker crashed, no solver verdict); the limit was lowered to 2·10^9 and the gate passed.

## Results
| freed products | size | status | wall |
|---|---|---|---|
| [2, 3, 8, 14, 16, 22] | 6 | UNSAT | 7.2 h |
| [3, 7, 8, 11, 13, 20] | 6 | UNSAT | 10.1 h |
| [0, 3, 8, 16, 18, 21] | 6 | UNSAT | 11.8 h |
| [3, 5, 8, 10, 14, 16] | 6 | UNSAT | 13.6 h |
| [0, 2, 3, 8, 16, 18, 21] | 7 | TIMEOUT | 24.0 h |
| [1, 3, 7, 9, 11, 12, 21] | 7 | TIMEOUT | 24.0 h |
| [2, 3, 5, 8, 10, 14, 16] | 7 | TIMEOUT | 24.0 h |
| [3, 5, 8, 10, 14, 16, 22] | 7 | TIMEOUT | 24.0 h |
| [3, 5, 8, 14, 16, 20, 22] | 7 | TIMEOUT | 24.0 h |
| [3, 7, 10, 12, 15, 21, 22] | 7 | TIMEOUT | 24.0 h |

## Claim
All four 6-product structured neighbourhoods (the three-way cancellation triples and their extensions, products touching one A/B coordinate) are proven empty at support 137 mod 3, in 7–14 h each.  The six 7-product neighbourhoods remain open after 24 h each (144 CPU-h); their cost grows steeply with size, consistent with the earlier measurement that exact rebuild stops being practical beyond 7 freed products.

## Standing of idea 2
Of the 28 structured neighbourhoods designed: 5 Kruskal-certified, 4 proven UNSAT here, 6 open at 24 h, 13 (sizes 8–12) not run because the instrument fails its positive control at that size.
