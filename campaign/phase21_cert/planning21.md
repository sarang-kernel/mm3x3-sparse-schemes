# Phase 21 planning data (node, 2 December 2026)

## Q3 rows at s = 39 to 42 (Phase 13 instrument, pattern cap 1,000; from planning20.md)

| s | Q3 rows | status | UNSAT mean/p95/max s | ALL_REFUTED mean/p95/max s |
|---|---|---|---|---|
| 39 | 1222 | UNSAT 1003, ALL_REFUTED 197, NOT_EXHAUSTED 10, INTERRUPTED 7, UNDECIDED 5 | 1103.6/2478.3/6709.1 | 1926.5/5402.9/7090.2 |
| 40 | 600 | UNSAT 462, ALL_REFUTED 110, UNDECIDED 18, NOT_EXHAUSTED 9, INTERRUPTED 1 | 1468.4/4053.3/6976.3 | 2442.9/5548.4/8647.3 |
| 41 | 216 | UNSAT 111, ALL_REFUTED 75, NOT_EXHAUSTED 18, UNDECIDED 8, INTERRUPTED 4 | 1569.9/4700.1/6890.3 | 2423.8/5761.2/7031.4 |
| 42 | 35 | UNSAT 20, ALL_REFUTED 10, NOT_EXHAUSTED 2, UNDECIDED 2, INTERRUPTED 1 | 2206.6/6064.1/6064.1 | 4831.2/8950.8/8950.8 |

## Known-hard sets of s = 39 to 42 (manifest20.json), by (Q3 status, C2_Q3 status)

- s = 39 (22): (INTERRUPTED, ALL_REFUTED) 1, (INTERRUPTED, UNSAT) 6, (NOT_EXHAUSTED, ALL_REFUTED) 1, (NOT_EXHAUSTED, UNDECIDED) 9,
  (UNDECIDED, UNDECIDED) 4, (UNDECIDED, UNSAT) 1.
- s = 40 (28): (INTERRUPTED, UNDECIDED) 1, (NOT_EXHAUSTED, UNDECIDED) 9, (UNDECIDED, UNDECIDED) 14, (UNDECIDED, UNSAT) 4.
- s = 41 (30): (INTERRUPTED, UNDECIDED) 4, (NOT_EXHAUSTED, ALL_REFUTED) 1, (NOT_EXHAUSTED, UNDECIDED) 17, (UNDECIDED, UNDECIDED) 8.
- s = 42 (5): (INTERRUPTED, UNDECIDED) 1, (NOT_EXHAUSTED, UNDECIDED) 2, (UNDECIDED, UNDECIDED) 2.
- C2_Q3 decided 14 of them (11 UNSAT at s = 39 and 40, 3 ALL_REFUTED at s = 39 and 41); C2_Q3 rows are not credited (agreement checks).
- V1 (Phase 17, raised limits, code SHA-256 d173a4bf...) is not among the known-hard sets: its 11 sets are the E16_G0 controls
  of s = 39 to 42 that Phase 16's instrument left undecided (PREREG_phase17.md, "V1"), all with credited Q3 ALL_REFUTED rows
  (checked on the node). V1 decided 4 (0,1,10,17,18,21 at s = 39; 3,8,10,16,20,21 at 41; 3,5,8,18,21,22 and 3,8,10,12,20,22
  at 42) and left 7 undecided by second-solver time-out (all 7 closed by the pilot; pilot20_rows.md).

## manifest20 roles at s = 39 to 42 (Phase 20's E20_CAL and E20_TC, running now)

G20_U 10 per stratum; G20_A_COST 4 per stratum; G20_A_RAND 3, 3, 3, 2; G20_IMG 1 at 40, 41, 42; TC 1 per stratum; TC_IMG 1 at
40, 41, 42. Rehearsal sets of Phase 20 at s = 42: 3,8,10,20,21,22 and 3,5,8,20,21,22 (costliest credited), 3,10,18,20,21,22 (TC).

## Phase 20 status at 19:30Z, 2 December

E20_TC passed (9 of 9 SOLVED with valid support-138 schemes on R's pattern, 22.97 CPU-h; results/tc20_20261202T183914Z.json).
E20_CAL (125 sets, W = 64) started 18:39:19Z. Phase 20's processes: 64. Free under the bound: 32.

## Facts checked in the code (lead, after the brainstorm)

- r14x.run (pinned r14x.py, SHA-256 0439f9ec...): set i of the (optionally seeded-shuffled) order goes to shard i mod W
  (lines 505-507, 552-553); with no seed the file order is the run order.
- A child's live CPU (_proc_cpu) is its own utime + stime; reaped grandchildren appear in the child's totals only at exit.
- Instrument children: RLIMIT_AS 32 GB, killed with their shard (prctl PDEATHSIG) (lines 279-288).
- p20_driver.sh: free memory is MemAvailable; its last line at a normal end is "driver end" (line 352).
- Phase 20's process count (p20_driver.sh procs, copied in cert20.our_processes): our processes whose command line names
  /data/ruchita-v2/runs/ or /ephemeral/sarang/ and one of its registered programs (r14c.py run|cegar|xcore, cadical,
  lrat-check, ...), counted once per process-tree root among them.
- Pilot formulas are small: 5,522 to 5,780 variables, 34,718 to 35,558 clauses; all 17 cegar reruns EXHAUSTED with 1 to 16
  cores and no residual patterns.

## Projection at draft 1 (registered fallbacks only: Q3 shares, mU = 1.4 x Q3's UNSAT mean, mA = 2.75 x Q3's ALL_REFUTED mean, T = 43,200 s)

| block | sets | a | u | mU s | mA s | CPU-h |
|---|---|---|---|---|---|---|
| E21_S42 | 75 | 0.286 | 0.143 | 3,089 | 13,286 | 244 |
| E21_S41 | 540 | 0.347 | 0.139 | 2,198 | 6,665 | 1,417 |
| E21_S40a-c | 1,494 | 0.183 | 0.047 | 2,056 | 6,718 | 2,005 |
| E21_S39a-f | 2,882 | 0.161 | 0.018 | 1,545 | 5,298 | 2,322 |
| E21_H | 85 | | | | | 1,020 (85 x 12 h) |

Total of these 7,008 CPU-h; with E21_TC and E21_CTL (about 100), the audit (at most 200), the earlier closures (at most 400),
the rehearsal (at most 80) and E21_P20 (unknown; Phase 20's u = 0.75 % gives about 75 sets) the total is about 7,900 CPU-h
against the cap of 8,000. Bracket: if undecided sets cost 3 h (the pilot's figure) instead of 12 h, E21_H is 255 instead of 1,020
and the bulk 4,121 instead of 5,988, so the total is about 5,300 CPU-h; the cap is sized for the middle of 5,300 to 7,900. The undecided term (u x T) is 2,488 of the 5,988 bulk CPU-h; at the pilot's 3 h per hard set instead
of 12 h the bulk is about 4,121. Reserve at W = 24 with the 4 h and 2 h floors: 24 x 4 + 8 x 2 = 112 CPU-h; at W = 80: 352.

## Measurements before the registration (p21pre, unscored, counted in "used"; started 19:23Z)

On /ephemeral/sarang/p21pre, CaDiCaL 3.1.0 (--lrat=true --binary=false -q) and lrat-check under /usr/bin/time -v, six jobs at once
on a node with Phase 20's 64 shards running:

| job | formula | solve user s | check user s | proof bytes | proof SHA-256 | peak RSS solve / check |
|---|---|---|---|---|---|---|
| det_small | pilot formula of 0,1,9,11,14,18 | 925.7 | 41.7 | 2,455,402,679 | 371890d1bcb35ea274a8708368ea66347d1b88b1... (the pilot's, bit for bit) | 45 MB / 40 MB |
| u40 | cnf_x (no redundant clauses) of 0,1,3,12,21,22 (s = 40, credited Q3 UNSAT) | 663.1 | 32.2 | 1,928,897,314 | 6d5f99eb... | 40 MB / 42 MB |
| u41 | cnf_x of 0,3,10,12,16,20 (s = 41, credited Q3 UNSAT) | 1078.8 | 47.1 | 2,802,132,484 | 3f11e48b... | 51 MB / 40 MB |
| big | pilot formula of 8,9,14,16,20,22 (pilot proof 14.8 GB) | 8038.5 | 256.3 | 14,814,892,641 | c24c765d6b7b5558... (the pilot's, bit for bit) | 80,696 kB / 181,376 kB |
| u39 | cnf_x of 0,1,3,8,19,22 (s = 39, credited Q3 UNSAT) | 1545.4 | 66.5 | 3,916,752,105 | c00ec220... | 62 MB / 60 MB |
| u42 | cnf_x of 0,3,10,12,18,21 (s = 42, credited Q3 UNSAT) | 1797.8 | 65.8 | 3,969,512,033 | a6a2b120... | 59 MB / 58 MB |

The pilot's solve of 0,1,9,11,14,18 took 745 s; 925.7 s here (the node is loaded by Phase 20). lrat-check's memory stays near
40 MB on a 2.5 GB proof (it streams the proof). The same four sets' E20_CAL rows (Phase 20, same cegar code, UNSAT, 0 patterns) took 1,319.4, 715.1, 1,127.6 and 1,410.8 CPU s,
so the audit's ratio r = (solve + check) / row CPU is 1.22 (s = 39), 0.97 (40), 1.00 (41) and 1.32 (42), mean 1.13: a checked
proof of a zero-pattern UNSAT set costs about as much as the row (both measured under the same load).

Measurement CPU (user + system, solve and check, from /usr/bin/time): det_small 974.7 s, u39 1,624.4 s, u40 700.5 s, u41
1,134.5 s, u42 1,879.2 s, big 8,354.1 s; 14,667.4 s = 4.07 CPU-h in all (results/measurements21.json, counted in "used").
The big job's solve took 2 h 15 min wall; lrat-check verified its 14.8 GB proof in 262 s with a peak resident size of
181,376 kB, so the check's memory does not grow with the proof beyond a few hundred MB at this size.
