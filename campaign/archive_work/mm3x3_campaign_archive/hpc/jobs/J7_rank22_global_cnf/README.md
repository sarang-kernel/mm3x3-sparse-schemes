# J7 — the global, unplanted rank-22 question over F_3 / F_5 as CNF
`python make_cnf.py 3 137 r22_p3_B137.cnf` (and p=5, other budgets).  These are the honest 'moonshot' instances: ≈ 1.8 k one-hot coefficient
variables plus the 729 Brent identities as linear/XOR-like constraints over F_p (≈ 10⁶ clauses).  Desktop solvers made no progress (phase 3 track G);
this is where a SAT group with cube-and-conquer at scale (Heule-style) could decide the F_3 case for a given support budget.  Also worth exporting:
the 2-adic 'shadow-first' streamliner (fix a leading mod-2 collision pattern as in the 138; RESULT_phase4_trackD.md §4) — not implemented, design only.
