# J3 — barrier height between Smirnov's basin and the 138's, mod 3, beyond cap 158
Tool: `common/flipbfs_exc.c` — `flipbfs_exc start outdir CAP CAP24 DEPTH MAXS TARGETSUP [target]` (home set under flips+reductions with support ≤ CAP;
depth-DEPTH excursions through rank-24 states of support ≤ CAP24).  Measured: 158/156 d1 → 15,687 states, 319 M excursions, 79 min; excursions ×2.5
per 3 units of cap; depth 2 at 150/150 → 466 M excursions, 45 min.  Memory is small (MAXS·2 KB).  Suggested array: d1 at 161/159, 164/162, 167/165,
170/168 (≈3 h, 9 h, 1 d, 3 d); d2 at 153/153, 156/156 (≈4 h, 15 h); d3 at 145/145, 150/150.  Any 'support hits (<=138)' > 0 means a path from
Smirnov's basin to a 138 exists under that cap — a structural result (and a candidate file in outdir).  Gate: from
`data/schemes/new139_flip_of_138.txt` at 139/141 the tool reaches the 138 (SUP138 file) — rerun it first on the new machine.
