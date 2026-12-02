# Phase 20 planning data (node, 1 December 2026)

Q3 rows per stratum (Phase 13 instrument, pattern cap 1,000): n, status counts, UNSAT and ALL_REFUTED CPU seconds (mean, p50, p95, max), ALL_REFUTED pattern counts.

| s | n | status | UNSAT mean/p95/max | ALL_REFUTED mean/p95/max | AR patterns mean/p95/max |
|---|---|---|---|---|---|
| 33 | 1095 | {'UNSAT': 1077, 'ALL_REFUTED': 18} | 126.3/305.9/1439.9 | 132.3/293.0/293.0 | 4.2/35/35 |
| 34 | 1695 | {'UNSAT': 1675, 'ALL_REFUTED': 19, 'INTERRUPTED': 1} | 203.2/508.0/4289.9 | 332.5/1099.8/1099.8 | 1.4/3/3 |
| 35 | 2218 | {'UNSAT': 2158, 'ALL_REFUTED': 58, 'INTERRUPTED': 2} | 312.5/808.3/4530.2 | 535.8/1295.6/1981.0 | 5.4/27/34 |
| 36 | 2437 | {'UNSAT': 2344, 'ALL_REFUTED': 84, 'INTERRUPTED': 4, 'NOT_EXHAUSTED': 5} | 454.0/1161.0/4530.0 | 739.4/1593.0/2389.2 | 35.2/262/300 |
| 37 | 2322 | {'UNSAT': 2160, 'ALL_REFUTED': 150, 'NOT_EXHAUSTED': 7, 'INTERRUPTED': 5} | 629.8/1546.9/4882.6 | 1061.8/3273.1/5381.8 | 5.6/20/80 |
| 38 | 1863 | {'UNSAT': 1696, 'ALL_REFUTED': 156, 'INTERRUPTED': 7, 'NOT_EXHAUSTED': 4} | 899.6/2183.6/6629.7 | 1537.4/4354.3/5411.5 | 45.4/282/489 |
| 39 | 1222 | {'UNSAT': 1003, 'ALL_REFUTED': 197, 'NOT_EXHAUSTED': 10, 'INTERRUPTED': 7, 'UNDECIDED': 5} | 1103.6/2478.3/6709.1 | 1926.5/5402.9/7090.2 | 9.0/22/221 |
| 40 | 600 | {'UNSAT': 462, 'ALL_REFUTED': 110, 'UNDECIDED': 18, 'NOT_EXHAUSTED': 9, 'INTERRUPTED': 1} | 1468.4/4053.3/6976.3 | 2442.9/5548.4/8647.3 | 58.7/302/538 |
| 41 | 216 | {'UNSAT': 111, 'INTERRUPTED': 4, 'ALL_REFUTED': 75, 'NOT_EXHAUSTED': 18, 'UNDECIDED': 8} | 1569.9/4700.1/6890.3 | 2423.8/5761.2/7031.4 | 4.1/12/30 |
| 42 | 35 | {'UNSAT': 20, 'ALL_REFUTED': 10, 'NOT_EXHAUSTED': 2, 'UNDECIDED': 2, 'INTERRUPTED': 1} | 2206.6/6064.1/6064.1 | 4831.2/8950.8/8950.8 | 124.5/318/318 |

Phase 16 folders (Phase 14 instrument, old limits): rows, status counts, UNSAT and ALL_REFUTED CPU seconds, ALL_REFUTED time after the cegar step (second solver).

| folder | n | status | UNSAT mean/p95/max | ALL_REFUTED mean/p95/max | AR after cegar mean/p95/max |
|---|---|---|---|---|---|
| E16_S33 | 1086 | {'UNSAT': 1084, 'ALL_REFUTED': 2} | 195.4/497.6/1417.9 | 399.9/410.5/410.5 | 244.0/264.3/264.3 |
| E16_S34 | 2294 | {'UNSAT': 2291, 'ALL_REFUTED': 3} | 345.9/916.6/5543.9 | 1454.5/1919.5/1919.5 | 860.1/1116.4/1116.4 |
| E16_S35 | 3811 | {'UNSAT': 3738, 'ALL_REFUTED': 71, 'UNDECIDED': 2} | 420.3/1139.7/4168.9 | 1842.4/3693.6/4610.1 | 1317.9/2800.4/3463.7 |
| E16_S36 | 4927 | {'UNSAT': 4817, 'ALL_REFUTED': 73, 'UNDECIDED': 37} | 617.8/1585.0/5515.7 | 2475.1/4818.4/4949.2 | 1797.7/3490.2/3535.0 |
| E16_T | 8397 | {'UNSAT': 8083, 'UNDECIDED': 91, 'ALL_REFUTED': 223} | 345.5/1157.1/4813.7 | 1816.4/4182.2/4881.6 | 1346.4/3170.8/3465.3 |
| E16_X | 39 | {'UNDECIDED': 34, 'ALL_REFUTED': 5} | None/None/None | 4409.9/5425.5/5425.5 | 3169.7/3374.9/3374.9 |
| E16_XT | 91 | {'UNDECIDED': 86, 'ALL_REFUTED': 4, 'UNSAT': 1} | 275.6/275.6/275.6 | 4506.6/4892.9/4892.9 | 3350.5/3524.5/3524.5 |

E16_T status by s: {"27": {"UNSAT": 1}, "28": {"UNSAT": 16}, "29": {"UNSAT": 64}, "30": {"UNSAT": 226, "ALL_REFUTED": 1}, "31": {"UNSAT": 537, "ALL_REFUTED": 1}, "32": {"UNSAT": 1022, "UNDECIDED": 1, "ALL_REFUTED": 1}, "33": {"UNSAT": 1561, "ALL_REFUTED": 28}, "34": {"UNSAT": 1717, "ALL_REFUTED": 47}, "35": {"UNSAT": 1497, "UNDECIDED": 11, "ALL_REFUTED": 63}, "36": {"UNSAT": 1112, "UNDECIDED": 41, "ALL_REFUTED": 63}, "37": {"UNSAT": 330, "ALL_REFUTED": 19, "UNDECIDED": 38}}

Phase 17 rows (raised limits): s, status, CPU h, cegar h, time after cegar h, reason.

- E17_T: 86 rows; by (s, status): {(35, 'ALL_REFUTED'): 11, (36, 'ALL_REFUTED'): 38, (37, 'ALL_REFUTED'): 37}; mean CPU h 2.49; max after-cegar h 6.66
- E17_S35: 1 rows; by (s, status): {(35, 'ALL_REFUTED'): 1}; mean CPU h 1.17; max after-cegar h 0.91
- E17_S36: 33 rows; by (s, status): {(36, 'ALL_REFUTED'): 33}; mean CPU h 1.97; max after-cegar h 2.86
- E17_V1: 11 rows; by (s, status): {(39, 'ALL_REFUTED'): 1, (39, 'UNDECIDED'): 4, (40, 'UNDECIDED'): 3, (41, 'ALL_REFUTED'): 1, (42, 'ALL_REFUTED'): 2}; mean CPU h 12.52; max after-cegar h 15.31
- E17_V2: 10 rows; by (s, status): {(35, 'ALL_REFUTED'): 2, (36, 'ALL_REFUTED'): 8}; mean CPU h 0.93; max after-cegar h 0.87

V1 rows: [{"s": 40, "status": "UNDECIDED", "cpu_h": 15.12, "cegar_h": 0.0, "after_h": 15.17, "reason": null, "patterns": null}, {"s": 42, "status": "ALL_REFUTED", "cpu_h": 13.11, "cegar_h": 2.74, "after_h": 10.4, "reason": null, "patterns": 4}, {"s": 39, "status": "ALL_REFUTED", "cpu_h": 4.76, "cegar_h": 0.76, "after_h": 4.01, "reason": null, "patterns": 2}, {"s": 39, "status": "UNDECIDED", "cpu_h": 14.74, "cegar_h": 0.0, "after_h": 14.79, "reason": null, "patterns": null}, {"s": 40, "status": "UNDECIDED", "cpu_h": 14.94, "cegar_h": 0.0, "after_h": 14.98, "reason": null, "patterns": null}, {"s": 42, "status": "ALL_REFUTED", "cpu_h": 7.79, "cegar_h": 1.3, "after_h": 6.5, "reason": null, "patterns": 3}, {"s": 39, "status": "UNDECIDED", "cpu_h": 14.48, "cegar_h": 0.0, "after_h": 14.53, "reason": null, "patterns": null}, {"s": 40, "status": "UNDECIDED", "cpu_h": 15.26, "cegar_h": 0.0, "after_h": 15.31, "reason": null, "patterns": null}, {"s": 39, "status": "UNDECIDED", "cpu_h": 14.32, "cegar_h": 0.0, "after_h": 14.36, "reason": null, "patterns": null}, {"s": 39, "status": "UNDECIDED", "cpu_h": 15.17, "cegar_h": 0.0, "after_h": 15.22, "reason": null, "patterns": null}, {"s": 41, "status": "ALL_REFUTED", "cpu_h": 8.03, "cegar_h": 1.85, "after_h": 6.2, "reason": null, "patterns": 2}]

Projection of draft 1 (CPU-h; two-class model, rho_U 1.40, rho_A 3.4, T 12 h): {"37": {"a": 0.065, "u": 0.0052, "body": 1541, "tail": 327, "total": 1867, "mean_h": 0.355}, "38": {"a": 0.084, "u": 0.0059, "body": 2034, "tail": 328, "total": 2362, "mean_h": 0.511}, "39": {"a": 0.161, "u": 0.018, "body": 1875, "tail": 627, "total": 2502, "mean_h": 0.862}, "40": {"a": 0.183, "u": 0.0467, "body": 1313, "tail": 852, "total": 2165, "mean_h": 1.423}, "41": {"a": 0.347, "u": 0.1389, "body": 632, "tail": 950, "total": 1582, "mean_h": 2.775}, "42": {"a": 0.286, "u": 0.1429, "body": 144, "tail": 137, "total": 281, "mean_h": 3.508}}
