# Notes on results_stratum2_local.jsonl

results_stratum2_local.jsonl is append-only; corrections to its records are written here.

## 17 November 2026: the restored record of set [0, 1, 2, 3, 6, 7]

The record `{"set": [0, 1, 2, 3, 6, 7], "status": "TIMEOUT", "wall_s": 1800.0, "solver": "glucose4", "note": "killed at
the 1,800 s limit; record lost in the driver crash and restored"}` was written by hand after the crash of the local driver
on 14 November 2026. The worker's output file `_w_0-1-2-3-6-7.out` was empty, so neither the wall time of 1,800.0 s nor
the statement that the instance was killed at the limit was measured. The limit was not enforced while the driver was
down: the two answers recovered in the same window (sets [1, 2, 3, 7, 18, 22] and [6, 8, 12, 15, 19, 20]) took 2,799 s and
2,902 s of wall time and carry `beyond_wall_limit`. The record should be read as "no answer recorded".

The counts reported for stratum 2 (RESULT_phase12.md, Section 2.3; ledger) are read from
`results/m6/results_stratum2_k999_final.jsonl`, the full run on the GPU node, and not from this file. There the set
[0, 1, 2, 3, 6, 7] is UNSAT (cadical153, measured wall time 190.0 s, no certificate, like every UNSAT answer of the
six-product sweep).
