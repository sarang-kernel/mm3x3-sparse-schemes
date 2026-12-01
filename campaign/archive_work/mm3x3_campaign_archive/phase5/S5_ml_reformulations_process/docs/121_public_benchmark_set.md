# #121 Public rank-22 F_3 benchmark set

Decision: document only (a benchmark release cannot score).  Content of the set, to be cut from archive code:
1. `r22_f3_sym_k.cnf` : rank 22 over F_3 with the k-th symmetry subgroup from symcensus (RESULT_phase2_symcensus.md), Brent identities as XOR-free
   ternary constraints (one-hot per coefficient in {0,1,2}), lex-leader symmetry breaking.
2. `r22_f3_free.cnf` : the unsymmetrised instance (open, > 24 h).
3. `r23_s137_nbhd_m6_*.cnf` : Smirnov 6-product neighbourhood cubes (gf3lns encoding) with the support cardinality constraint <= 137.
4. Known-SAT controls: the same encodings at rank 23 (Smirnov 139) and the planted-138 cube, so that an encoding bug shows up as UNSAT on a control.
Points: 0.
