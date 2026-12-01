# RESULT: cost of a complete six-product rebuild sweep of the 138 mod 3 at budget 137 (measured estimate; sweep not run)

Phase 12 W3, 14 Nov 2026.  **No budget-137 instance answered SAT** (5 UNSAT, 5 TIMEOUT, 14 not started).  All numbers
below that rest on the timing sample are **provisional**: 10 of the 24 drawn instances ran, and 5 of those 10 hit the
1,800 s limit.

## 1. Instances (exact, from the m5mod3 construction)
| k | subsets | Kruskal-settled | remaining | pi-fixed | orbit reps sent to the solver |
|---|---|---|---|---|---|
| 4 | 8,855 | 7,974 | 881 | | 442 (4,465 orbits of all subsets) |
| 5 | 33,649 | 27,538 | 6,111 | | 3,066 |
| 6 | 100,947 | 68,285 | 32,662 | 56 | **16,359** |

- Construction as in campaign/m5_138: Kruskal filter k_U + k_V + k_W >= 2k + 2 (14 for k = 6) over F_3 with the
  krank code of reverification/kruskal_orbits/check_kruskal_orbits.py (verbatim; a cached version agrees with it on
  2,000 random subsets per k); the remaining subsets are closed under the mirror involution pi.txt and one subset per
  orbit is kept (the lexicographically smaller of I and pi(I)).
- Check of the construction: at k = 5 it reproduces original/m5_138/kruskal_certified.json exactly (same 27,538 subsets,
  same k-ranks) and sets.json exactly (the same 3,066 representatives); at k = 4 it gives 7,974 (OPTIMIZATION.md) and
  4,465 orbits (the m4 reps).
- Span-restricted slots over the 16,359 k = 6 reps: 0 slots 1,308, 1 slot
  7,832, 2 slots 7,219.  (For m = 5 the
  split of the 3,066 reps was 74 / 882 / 2,110, so far fewer six-product instances get two restricted slots.)

## 2. Encoder, solver, controls
- Encoder: original/m5_138/gf3lns_span.py, ours138_mod3.txt and pi.txt copied byte-for-byte (SHA-256 equal); rank_basis
  and spans_for verbatim from m5worker.py; lns.py replaced by a stand-in with the verbatim TGT definition.  The copies
  regenerate the CNFs of three stored m5mod3 instances (reps 2927, 3053, 2444) with the body SHA-256 values recorded
  in rebuild_lrat/results/m5mod3.jsonl (validate_encoder.json).
- m6worker.py = m5worker.py in span mode for six freed products; glucose4 replaces the cadical153 hard-coded in
  gf3lns_span (the original m5 sweep used cadical153); no conflict limit, the driver kills a worker at 1,800 s wall.
  PySAT 1.9.dev15 from the conda env 'python' (Python 3.11): the env 'mm3x3' has no PySAT.
- Positive control, solver run (budget 138, freed [0, 1, 2, 18, 19, 20], the first sampled rep): **TIMEOUT at
  1,800 s** (no answer).  The specified control therefore did not pass as a solver run.
- Positive control by assignment (control_assume.py): R's six freed products in the encoder's normal form, given to
  glucose4 as assumptions on the coefficient literals, complete to a model of the budget-138 CNF in 0.024 s;
  decoded scheme valid mod 3, support 138, equal to R's normal form.  So the six-product encoding admits
  the known solution; the solver just does not find it unaided within 30 minutes.
- Calibration (4 random m = 5 reps from the m5 sweep log, budget 137): all UNSAT; solve time this run / m5 sweep =
  **1.41** (glucose4 under today's load, 6 cores busy with another job, vs
  cadical153 with 6 workers in October).  Python start-up adds ~5-12 s per instance under this load.

## 3. Timing sample (seed 20261114, random.Random(seed).sample over the 16,359 reps, 24 drawn, run in draw order)
| order | rep index | freed | span slots | status | wall s | solve s | conflicts |
|---|---|---|---|---|---|---|---|
| 0 | 1049 | 0,1,2,18,19,20 | 1 | TIMEOUT | 1806.0 | - | - |
| 1 | 3947 | 1,2,3,12,14,20 | 2 | UNSAT | 330.9 | 326.46 | 227858 |
| 2 | 9069 | 1,5,11,13,15,22 | 1 | UNSAT | 345.5 | 334.37 | 198685 |
| 3 | 9616 | 1,6,11,14,15,16 | 2 | UNSAT | 105.4 | 97.77 | 57912 |
| 4 | 15229 | 6,8,10,15,20,21 | 2 | UNSAT | 178.1 | 170.9 | 180336 |
| 5 | 7935 | 1,3,7,9,17,21 | 1 | TIMEOUT | 1800.1 | - | - |
| 6 | 8280 | 1,3,11,12,13,18 | 2 | UNSAT | 479.9 | 439.94 | 322228 |
| 7 | 12525 | 3,6,7,13,16,22 | 1 | TIMEOUT | 1800.9 | - | - |
| 8 | 2112 | 0,3,7,8,9,16 | 1 | TIMEOUT | 1801.2 | - | - |
| 9 | 8145 | 1,3,8,16,17,22 | 0 | TIMEOUT | 1800.4 | - | - |

Not started (start deadline 1.25 h of the second launch reached): orders 10-23
(14 instances).  Draw order is random, so the 10 that ran are a random sample of the reps.
Span-slot counts of the 10 that ran: 0 slots 1, 1 slot 5, 2 slots 4 (timeouts: slots of orders 0, 5, 7, 8, 9 =
1, 1, 1, 1, 0).

By stratum: 2 restricted slots 4/4 UNSAT, 105.4, 178.1, 330.9, 479.9 s (mean 274 s);
0-1 restricted slots 1/6 UNSAT (346 s), 5/6 TIMEOUT.

## 4. Projection of the full sweep (16,359 instances)
| estimator | CPU-h | note |
|---|---|---|
| N x sample mean (timeouts at 1,800 s) | **4,744.0** | lower bound; bootstrap 5-95 %: 2,924.5-6,705.5 |
| N x sample median | 5,180.1 | median 1140.0 s is itself a lower bound |
| stratified (2 / 0-1 slots) mean | 4,503.1 | lower bound |
| censored log-normal, pooled | **38,150.8** | heavy-tail-aware; mu = 7.226, sigma = 1.902 (median 1374.5 s, mean 8395.6 s) |
| censored log-normal, stratified | 1,455,920.9 | not usable: 5 of 6 in the 0-1-slot stratum censored |
| 2-slot stratum only (7,219 reps) | 548.6 | bootstrap 5-95 %: 320.7-811.0 (n = 4) |
| 0-1-slot stratum (9,140 reps) | >= 3,954.6 | lower bound only |

- Headline: the full six-product sweep costs **at least ~4,744 CPU-h** (about 32.9
  days wall at 6 workers, 98.8 days at 2), i.e. >= 142x the
  33.4 CPU-h of the five-product sweep.  The heavy-tail (log-normal) estimate is **~38,151 CPU-h**
  (~264.9 days at 6 workers).
- Honest uncertainty: the lower bound is solid in direction but carries sampling noise (bootstrap 5 % point
  2,924.5 CPU-h).  Above it the sample gives no upper bound: half the instances ran past
  30 minutes, so the tail beyond 1,800 s is unobserved and the log-normal figure is an extrapolation whose sigma is set
  by the censoring fraction; it could be off by a factor of several in either direction, and a fraction of the 0-1-slot
  instances may not finish in hours at all.  For scale, on the completed m5 sweep the mean and log-normal estimators applied to random
  10-instance subsamples (no censoring) land within a factor of ~0.4-2.0 of the true total (5-95 %: mean 0.39-2.04,
  log-normal 0.39-1.85), so even the uncensored part of this estimate is good to about a factor of 2.  The median
  estimator is biased low there (0.28-0.83).  The same check says nothing about the m5shape estimator (0.67-2.02):
  it takes its mean/median ratio from the m5 sweep itself, so for it the check is circular.
- The measured times are for today's load (calibration factor 1.41 vs the m5 sweep);
  on the m5-sweep machine state the lower bound would be roughly 3,365 CPU-h.
- What is cheap: the 7,219 reps with two span-restricted slots (44 %) project to ~548.6 CPU-h
  (~3.8 days at 6 workers).  The cost sits in the 9,140 reps with 0-1 restricted slots.

## Files (this folder)
validate_encoder.py / validate_encoder.json; m6common.py; enumerate_m6.py -> m6_enumeration.json, m6_reps_unsettled.json,
m6_sample.json; m6worker.py; run_sample.py -> m6_sample_log.jsonl (first launch: control TIMEOUT; second launch with
`nocontrol`: calibration + sample), m6_status.json, wlogs/; control_assume.py -> control_assume.json; calib.json;
analyze_m6.py -> m6_estimate_results.json; make_report.py -> this file.  Inputs: gf3lns_span.py, lns.py, ours138_mod3.txt,
pi.txt (copies), m5_138_log.jsonl (copy of campaign/m5_138's log).
