# Addendum of 3 November 2026

Two modules were added: Mm3x3Verify/FlipDy.lean (command `bfsdy FILE DEN CAPN CAP [MAXS]`) and Mm3x3Verify/ExcBfs.lean (command `excbfs NAME CAP CAP24 DEPTH TS [THREADS]`). They recompute the flip components over Z[1/2] of Phase 8 and Phase 6 and the excursion ladder modulo 3, from the documented move sets of the original programs bfsdy.c, flipbfs_dy.c and flipbfs_exc.c. States are identified by exact canonical forms stored in full, and the arithmetic is exact. The command `benchdy` only times the components of `bfsdy`.

All 28 runs agree with the records of the study in every counter and in the complete histograms of support (reverification/phase8_bfs in the repository, with comparison.tsv). The statement of VERIFICATION_REPORT.md that the search over Z[1/2] and the excursion ladder were not re-implemented is superseded by this addendum; the report itself is kept as generated on 1 November.
