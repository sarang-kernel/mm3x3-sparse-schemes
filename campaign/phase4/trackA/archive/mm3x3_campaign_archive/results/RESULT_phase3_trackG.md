# RESULT (phase 3, track G): global, unplanted, support-bounded SAT — "search from below"

Run folder: `Documents\mm3x3-sweeps\phase3\trackG\` (code `code/g*.py`: global encoder over F_p with one-hot coefficients, mod-p identity counters, seqcounter cardinality, symmetry breaking; cube-and-conquer runner `grun.py`/`grung.py`; log `runs/main/log.jsonl`, 280 records).  Pre-registered as track G of `PREREG_phase3.md`.  The worker running this track was stopped by the parent after it blocked for three hours on a package build; the queue was then halted (STOP file) and this document was written from the log.  Logged solver time: 16 CPU-h.

## Gates (2 h wall each, as pre-registered)
| gate | instance | verdict | wall |
|---|---|---|---|
| (a) find Laderman | p = 2, B = 153, unplanted | TIMEOUT | 7201.9 s |
| (a') same with shape streamliner (≤3 per factor) | p = 2, B = 153 | cancelled by the worker after 20 s (not pursued) | — |
| (b) find a 138 | p = 3, B = 138, shape multiset of the 138 streamlined | TIMEOUT | 7202.0 s |
| (c) soundness (flipped target bit, B = 200) | — | **not run** (worker did not reach it) | — |

Both find-gates timed out: **the instrument is "unable to find"** in the pre-registered sense.  Only UNSAT verdicts below are usable, and because gate (c) was not run the UNSAT verdicts carry the encoder's soundness only by inspection of the code (the identity encoding is the one used throughout the campaign, where it passed soundness gates many times) — this is recorded as a caveat.

## Ladder
| prime | B | plain run | cubes | UNSAT | TIMEOUT | verdict |
|---|---|---|---|---|---|---|
| 2 | 69 | UNSAT in 15.0 s | — | — | — | **UNSAT** (trivial: 23 products of shape (1,1,1) cannot form T) |
| 3 | 69 | UNSAT in 25.0 s | — | — | — | **UNSAT** (trivial) |
| 2 | 80 | TIMEOUT (30 min) | 123 cube records | 6 | 120 | **open** (cubes re-split twice; 300 s sub-cubes still time out) |
| 3 | 80 | queued behind p = 2 | 23 cubes, 5 settled by arithmetic | — | — | **open** |
| ≥ 90 | — | not reached | | | | |

## Reading
- The only proven rungs (B = 69, both primes) lie below the analytic lower bound of track T (support ≥ 87 for every rank-23 scheme over any field), so the computational ladder added nothing beyond that theorem.  The B = 80 rung — also below 87, hence known UNSAT by the theorem — could not be settled by the solver in ~16 CPU-h, which calibrates how far global support-bounded SAT is from reaching B ≈ 137 on this machine: the first rung that would improve the bound (B = 90) is out of reach by a wide margin.
- Finding is likewise out of reach: the unplanted solver could not reproduce Laderman's scheme mod 2 or a 138 mod 3 (with its shape multiset given) in 2 h.  This matches the earlier failure of the cyclic global solve and the Lane B1 note that GF(3) global searches need far more compute; the Heule–Kauers–Seidl collection was produced with heavy streamlining and large compute.
- Process: the worker's controlling kernel was terminated three times (killing solver workers mid-run, each time relaunched from the log), and it finally blocked on compiling `pycryptosat` from source; the parent stopped it.  The secondary cyclic/S3 ladder was not started.

## Claim
No new certificate.  The approach "search from below" is sound in design but, on this hardware, cannot decide rank-23 existence at any support budget above the trivial floor; the lower bound on support stands at the analytic 87 (track T).
