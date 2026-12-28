# Phase 22 rehearsals (23 December 2026, scratch folders on k999, before the pin of ledger entry 645)

Rehearsals A and B ran on draft 2's code (audit22.py v2), C to G on draft 3's (v2.1). Folders:
/ephemeral/sarang/scratch/rh22b (A, B) and /ephemeral/sarang/scratch/rh22c (C to G).

- A (draft 2): the three Phase 21 controls and four rows that belong to the sample. The controls ended checked with the
  DIMACS and proof SHA-256s of Phase 21 (0,7,9,12,19,20: 7c557b0e..., 0,1,3,12,14,22: 53638d01..., 1,3,8,12,19,20:
  d4562eb8...). Sample row 1,2,6,7,14,18 ended checked (95.7 CPU-s); the other three were stopped unfinished when review
  round 2 pointed out that sample rows must not be solved before the pin (see the disclosure in PREREG_phase22.md).
- B (draft 2): sample row 0,1,6,10,14,15 with the main-pass solve limit forced to 30 s: attempt 1 ended limit (solve,
  31.0 CPU-s), attempt 2 in the tail pass reused the DIMACS file and ended checked (159.0 CPU-s); POOL_DONE, rc 0.
- C: the three controls and three population rows outside the sample (hash = 1 mod 50): Q3 0,1,2,3,12,15 (a kept-proof
  row), E16 0,1,2,5,15,21, E20 0,1,3,6,10,21. No population row started until all three controls had ended checked; all
  six ended checked; the kept row's proof was written as a zstd copy (82.7 MB); POOL_DONE, rc 0.
- D: a cert folder holding POOL_HALT: the pool refused to start (rc 5).
- E: a control file with a wrong expected proof SHA-256: the control ended checked, the pool halted ("control
  0,7,9,12,19,20 differs from Phase 21"); after POOL_HALT was moved aside the pool again refused to start, re-deriving
  the halt from its records (rc 5).
- F: P22_CAP_H = 1: no row started; both rows were recorded with outcome cap ("not started: a cap keeps it back");
  POOL_DONE, rc 0.
- G: P21_POLL set with the pinned folder: audit22.py refused to start ("test variables set for the pinned run").

subset22.py on the rehearsal rows: every checked row passed (audited clauses a sub-multiset of the original formula's,
DIMACS digest and SHA-256 equal to the builder's).
