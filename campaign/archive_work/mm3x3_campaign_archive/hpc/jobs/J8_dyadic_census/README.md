# J8 — exact Z[1/2] basin census of all 318 known schemes
The mod-3 census (RESULT_phase6 §4) found floors ≥ 139 outside the 138's basin.  Repeat it over Z[1/2]: `common/flipbfs_dy` from each of the 318
starts (`data/census_jobs.json`: name, file, start support; HKS class representatives in `data/hks_class_reps_303.tgz`, others in `data/schemes/`)
at cap = start + 4 (dyadic components are ≈10³× larger than mod-3 ones at the same cap: budget 10–40 GB and 1–10 h per start).  Same read-out as the
mod-3 census: floor support, rank drops, products shared with the 138.  `python ../../common/drv_census.py` is the mod-3 driver to adapt (swap the
binary and the cap rule).
