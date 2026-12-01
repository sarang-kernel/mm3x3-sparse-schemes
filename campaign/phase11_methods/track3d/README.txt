track3d -- Phase 11 sub-method track for the strict slice-4 parents T41-T50 (4 Nov 2026).
t3lib.py     shared helpers on top of slice4/s4lib.py (read-only import): campaign copy of the integer collection,
             candidate recorder without file cap (cand/), stronger flip control pool cs_pool() (30 collection schemes
             of support 150-160, seed 777).
flipcfg.py   T41.c1, T41.c2, T42.c1, T43.c1, T45.c1, T48.c1, T49.c1, T49.c2 (CONFIGS dict).
patcfg.py    T46.c1, T50.c1 (hinge energy + zero-temperature steepest descent; sign oracle).
t47cfg.py    T47.c1 (DPLL at budget 138, values widened to Z_(2) via reduction mod 2, CP-SAT {-2,0,2} leaf step).
t44cfg.py    T44.c1, T44.c2 (fresh rank-23 schemes from the schoolbook).
calib_cs.py  yardstick for the stronger control (plain Metropolis walks on cs_pool()).
runq.py      sequential one-core queue (jobs.json, jobs2.json); status in out/queue_status.jsonl.
post.py      classification against the 139 start files (sign gauges), verify.py, copy to ../schemes/<id>_<n>.json.
out/         per-run JSON summaries and logs; results_summary*.json.  cand/ raw candidates.  smoke/ 20-60 s smoke tests.
Usage: python SCRIPT CONFIG_ID control|scored OUT.json WALL_S SEED
Fragment: ../fragments/track3_T41_T50.jsonl (13 registrations, 13 results, calibration and verification lines).
