# J1 — symmetric rank-22 instances over F_3 / F_5 that no desktop budget decided
10 slice-S4 instances (non-monomial symmetries: J3 conjugation/left action, Z3×Z3, Z4, Z8; 4 h CaDiCaL TIMEOUT each; the Z13 one is
excluded by theorem, RESULT_phase6 §5e) in `s4_jobs/` (linsat format, run with `common/linworker.py job.json`), and 38 track-A classes
(cyclic f ∈ {1,…,16}, all mirror classes; 30 min TIMEOUT) in `trackA_jobs/` (symsat format, run with `common/symworker.py job.json`).
Measured: 19–57 k variables, 77–616 k clauses; none decided at 4 h / 30 min on one core.  Two routes:
1. Long single-solver runs: `sbatch run_linsat.sbatch` / `sbatch run_symsat.sbatch` (7-day walls; results in `results/`).  Cost ≤ 48 × 168 core-h.
2. Cube-and-conquer with native solvers: export DIMACS with `python ../../tools/dumpshim.py OUT.cnf ../../common/linworker.py job.json`
   (or symworker.py), then `march_cu OUT.cnf -o cubes.icnf` and conquer with `cadical`/`kissat` per cube (paracooba or a SLURM array).
   Our own single-factor cubes did NOT help (RESULT_phase6 §5e); use lookahead splitting.  Decode SAT models with `tools/decode_linsat_model.py`
   and verify with `tools/verify_scheme.py scheme.txt 3`.
Reading: UNSAT closes the class over F_3 (hence over Z[1/2] and Z_(3)); SAT = a rank-22 scheme over F_3 → Hensel-lift with `common/hensel.py` (if it
lifts to Z[1/2] with small coefficients it is a rational rank-22 scheme — the campaign's 100-point outcome).  TIMEOUT is never read as UNSAT.
