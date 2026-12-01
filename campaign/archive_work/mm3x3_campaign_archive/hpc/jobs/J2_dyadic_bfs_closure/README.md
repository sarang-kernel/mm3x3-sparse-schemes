# J2 — exact Z[1/2] flip-graph closures (the first thing to run on a big-memory node)
Tool: `common/flipbfs_dy.c` (env DEN=8 CAPN=64: coefficients n/8 with |n| ≤ 64).  Usage: `flipbfs_dy start.txt outdir CAP MAXS [target]`.
Memory: 2.6 KB per state (MAXS states are pre-allocated) + 100 MB hash.  Measured from Smirnov's 139: cap 143 → 30,387 states; cap 144 → 900,515 states
(CLOSED, 48 min, no 138); cap 145 → >1.5 M (truncated at our 4 GB).  Growth ≈ ×3–4 per unit of cap, so: cap 145 ≈ 4 M states / 10 GB / ~3 h;
cap 146 ≈ 12 M / 32 GB / ~10 h; cap 147 ≈ 40 M / 105 GB / ~1.5 d; cap 148 ≈ 120 M / 320 GB (needs the hash HBITS raised to 28 in the source).
Runs (edit MAXS to fit the node): from Smirnov (`data/schemes/smirnov.txt`) and from the 138 (`data/schemes/s138_exact_dyadic.txt`), caps 145–148, target = the other.
Question answered: is the 138 reachable from Smirnov's 139 by exact dyadic flips under a support cap — the exact-ring version of the mod-3 closure
(RESULT_phase6 §5b).  'target-reached 1' or any 'RANK' file would be a 1-point / 100-point event; verify with tools/verify_scheme.py.
