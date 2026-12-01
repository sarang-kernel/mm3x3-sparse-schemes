# PREREG: exhaustive m=4 rebuild of C01 (support 144, non-Smirnov perfect-pairing core), mod 3

- Scheme: C01_s144.txt (= pop/flip3_r23_s144_seed1043.txt), core class C01 from RESULT_population.md.
- Instance: every one of the C(23,4)=8855 4-subsets, others fixed, total support <= 143, symmetry-broken encoding (gf3lns_sb).
  No orbit reduction (C01's symmetry group is not computed).
- Per-instance limits: 10M conflicts, 300 s wall. LIMIT/TIMEOUT recorded and reported separately (not counted as UNSAT).
- Calibration gate: 5 random sets at budget 144 must all return SAT at 144. Otherwise stop.
- Stop rules: first SAT at <=143 (then verify, classify core, continue descent); STOP file; 8 h deadline; completion.
- Interpretation: all UNSAT => C01's 144 is 4-rebuild-optimal mod 3, i.e. the non-Smirnov core does not descend locally.
  A SAT => the population stall at 144 was a search-power artefact, and descent from C01 continues.
- Workers: 5 (leaves cores for the parallel column-generation build).
