Phase 11 strict slice 4 (T41-T50): population, learning and hybrid methods.
s4lib.py is the shared exact engine (integer flip graph with cap, reductions, plus transitions, parity law and +-1 sign
oracle for support patterns, SAT re-completion over Z with entries in {-1,0,1}, candidate recorder).
One script per method: T41_reinforce.py, T42_ga.py, T43_memetic.py, T44_fresh.py, T45_qlearn.py, T46_pattern_sa.py,
T47_pattern_dpll.py, T48_es.py, T49_clonalg.py, T50_pbil.py; usage: python SCRIPT control|scored OUT.json [wall_s] [seed].
The scripts expect, next to this folder, starts/ (copies of P11/starts/*139.json and laderman.json) and hks_all.npy;
build_hks.py regenerates hks_all.npy from the public HKS expression file hks_exp.jsonl. classify_cands.py tests
candidates for equality with the 139 start files up to sign gauges (and optionally permutation matrices).
Run outputs (out/*.json), candidates (cand/) and logs are in the archive slice4_runs.tgz saved with the task report.
