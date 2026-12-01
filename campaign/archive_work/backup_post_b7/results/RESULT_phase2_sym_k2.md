# RESULT (phase 2, jobs 04 and 05): the 42 open k = 2 mirror-symmetric cases at p = 5, and the gauge-free variant

Run folder: `Documents\mm3x3-sweeps\phase2\sym_k2\` (`gfpbbsym.py` with the `FREEW` switch, `symk2.py`, `symk2.jsonl`, `gates.json`, `specs.json`).  Pre-registered as jobs 04/05 of `PREREG_phase2.md`.

## Question
`ATTEMPT_137_pNE3.md` left 42 of the 45 "self-mirror products + two mirrored pairs" cases at p = 5 (budget 137, scaled mirror λ = (−2)^k) unresolved after 7 min each with a per-factor shape cap of 3.  Job 04 reruns them with no shape cap and a 2 h wall.  Job 05 runs the same cases with the gauge caveat removed: on the W-factor coordinates of the three self-mirror products the multiplier λ is left free (only the zero pattern is tied), which is a superset of every scaled mirror that is a tensor symmetry, so UNSAT there is UNSAT for every admissible multiplier.

## Gates (all passed, `gates.json`)
- budget 138, first spec, standard: SAT, support 138 (191 s) — the encoder recovers the 138 through a 7-product symmetric rebuild;
- budget 138, first spec, gauge-free: SAT, support 138 (186 s);
- budget 137, a case proven UNSAT in the earlier run: UNSAT (176 s).

## Results (2 h wall per instance, 6 workers, 16 h cap reached)
| variant | cases run | UNSAT | TIMEOUT (2 h) | not reached |
|---|---|---|---|---|
| standard scaled mirror (job 04) | 42 | 18 | 24 | 0 |
| gauge-free W (job 05) | 23 | 10 | 13 | 19 |

UNSAT solve times in the standard variant: median 2530 s, max 6825 s.  Cases UNSAT in both variants: 9.  No SAT anywhere.

## Claim
With the three earlier UNSAT cases, 21 of the 45 two-pair symmetric neighbourhoods of the 138 are now proven empty at support 137 mod 5 (for the (−2)^k multiplier), 10 of them for every admissible multiplier; 24 remain open at 2 h.  The pattern of the earlier mod-3 and mod-5/7 k = 1 results continues: no mirror-symmetric 137 appears in any resolved neighbourhood.

## Note
These 7-product symmetric instances are among the hardest in the campaign (2 h timeouts on more than half); the cost is dominated by the mod-5 one-hot encoding of 7 free products with only the mirror tying them.  Longer limits (≥ 8 h) would be needed to close the remaining 24.
