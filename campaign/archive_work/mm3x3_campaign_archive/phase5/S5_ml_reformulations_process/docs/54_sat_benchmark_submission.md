# #54 Submit the exclusions to the SAT benchmark community (matrix-multiplication challenges)

Decision: NOT-RUNNABLE as a scored method.  Candidate benchmark families (all already encoded in the archive's code):
- rank-22, F_3, with Z3-cyclic symmetry (cyc3sat.py): open; our solvers time out at > 24 h on the unsymmetrised instance.
- rank-23 support-<=137 neighbourhood instances (gf3lns): m=4,5 exhausted (UNSAT), m=6,7 open except sampled cubes.
Format: DIMACS CNF, one file per (modulus, symmetry choice, support bound), with a README listing the known SAT instances as sanity checks
(planted 138 / Smirnov 139) so a solver author can verify the encoding.  Points: 0.
