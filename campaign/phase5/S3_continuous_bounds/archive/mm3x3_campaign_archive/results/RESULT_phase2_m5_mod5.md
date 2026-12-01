# RESULT (phase 2, job 03): every 5-product rebuild of the 138, mod 5, at budget 137

Run folder: `Documents\mm3x3-sweeps\phase2\m5_p5\` (`gfplns_span.py`, `m5pworker.py`, `kruskal_sets.py`, `sweep5p.py`, `log.jsonl`, `status.json`, `sets.json`, `kruskal_certified.json`, `ctrl_flip_mod5.txt`).  Pre-registered as job 03 of `PREREG_phase2.md`; resumption 03b declared in `LAUNCHES.md`.

## Question
Is there a rank-23 scheme with support ≤ 137 that agrees with the 138 on at least 18 of its 23 rank-one terms and whose coefficients are 5-adic units (which includes every scheme with coefficients in ±1, ±1/3, ±3, ±2^k)?  The mod-3 version of this certificate was proven earlier (`RESULT_m5_138.md`); mod 3 is blind to coefficients divisible by 3.

## Method
- New general-prime encoder `gfplns_span.py`: one-hot values over F_p, mod-p counters per Brent identity, loss-free symmetry breaking (first nonzero of each U and V factor = 1; freed products ordered by first-nonzero position), and the span restriction (each new factor in a slot whose residual flattening has rank m is a combination of a basis of that column space, encoded as mod-p counters).  Kruskal filter with k-ranks computed mod 5.
- Instance set: the 33,649 five-subsets reduced to 16,897 representatives under the scaled mirror (verified earlier to be a mod-5 tensor symmetry fixing the 138; coverage of all 33,649 subsets by the orbits asserted in `kruskal_sets.py`).  Kruskal certifies 13,831 representatives; 3,066 went to the solver (the same count as mod 3, as the k-ranks of the 138's ±2^k factors do not depend on the prime).
- Solver limits: 60 M conflicts, 1 h wall; CaDiCaL 1.5.3; 6 workers.

## Calibration (all passed before the sweep started)
- Gate A: 5 random five-subsets rebuilt at budget 138 → 5/5 SAT, support 138, valid mod 5.
- Gate B: 6 Kruskal-certified subsets sent to the solver at budget 137 → 6/6 UNSAT.
- Gate C (known improvement): the 138 worsened by one support-raising flip mod 5 (support 141, products 6 and 15 changed), with those two plus three random products freed at budget 140 → 3/3 SAT, each repaired to support 138.

## Result
| | |
|---|---|
| representatives | 16,897 (covering 33,649 subsets) |
| Kruskal-certified UNSAT (no solver) | 13,831 |
| solver UNSAT | **3,066 of 3,066** (3,060 in the sweep, 6 in the follow-up) |
| solver SAT | 0 |
| unresolved after two 1 h attempts | 6 — **all six UNSAT** in the 6 h follow-up (job 03d, no conflict limit; 68–91 min each) |
| solver time | 203 CPU-h over the first launch and the resumption; median 40 s, mean 238 s; 32.9 h wall + 1.7 h |

Instances with two span-restricted slots solve in seconds; the slow tail (mean ≈ 630 s) is the single-restricted-slot instances.

## Claim
**No rank-23 scheme with support ≤ 137 whose coefficients are 5-adic units differs from the 138 in five or fewer products.**  All 33,649 five-subsets are covered (13,831 mirror-orbit representatives by Kruskal's theorem, 3,066 by the solver, 0 open).  Combined with the mod-3 certificate (`RESULT_m5_138.md`), a support-137 scheme within five products of the 138 would need coefficients whose numerators or denominators are divisible by both 3 and 5.

## Mod-3 vs mod-5 cost
Mod 3: 33.9 CPU-h (median 18 s).  Mod 5: 203 CPU-h (median 40 s), i.e. about 6× — far below the 16× observed for p = 7 vs p = 5 on the symmetric instances, thanks to the span restriction (one Kruskal-certified test instance: 3.0 s with span vs 825 s with the earlier plain mod-5 encoder).
