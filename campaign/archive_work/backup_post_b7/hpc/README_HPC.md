# HPC package — everything the campaign could not finish on one desktop, ready to run

This folder makes every open computation of the 3×3 matrix-multiplication campaign runnable on a cluster: code (`common/`, `bin/` after
`env/build.sh`), data (`data/`), one directory per job family (`jobs/J1…J9`, each with a README, job generator and SLURM template) and the
open-problem list (`docs/OPEN_PROBLEMS.md`).  Everything was developed and run on Windows with MinGW gcc and PySAT; the C tools are plain C99 and the
Python needs only numpy/scipy/sympy/psutil/python-sat.  Paths inside job scripts are relative to this folder.

## Quick start
```
conda env create -f env/environment.yml && conda activate mm3x3
bash env/build.sh                      # builds bin/flipbfs* flipx3 flipxd flipgfp2 flipgf3 drat-trim and checks pysat
python tools/verify_scheme.py data/schemes/laneA_139.txt          # (any scheme file; the exact 138 is data/schemes/s138_exact_dyadic.txt) — the independent checker; use it on every SAT output
cd jobs/J2_dyadic_bfs_closure && sbatch run.sbatch                 # edit partition/account/memory first
```

## Job families, by value per core-hour
| job | question | measured here | HPC estimate | what a hit means |
|---|---|---|---|---|
| J2 dyadic BFS closure | 138 reachable from Smirnov over Z[1/2] at caps 145–148? | cap 144 closed: 900,515 states, 48 min, 2.3 GB | 10–320 GB, 3 h–2 d per cap | structural; a 'target-reached' is a route theorem over Z[1/2] |
| J1 symmetric rank-22 | 10 S4 + 38 track-A classes over F_3/F_5 | all TIMEOUT at 4 h / 30 min, 19–57 k vars | ≤ 48×168 core-h, or cube-and-conquer | UNSAT = theorem; SAT = rank 22 over F_3 → lift → 100 points |
| J4 7-product neighbourhoods | 137 within 7 products of the 138, mod 3 | 74/3,066 cubes run, 30 timeouts | ≤ 37,000 core-h, embarrassingly parallel | 6 × UNSAT = 7-product rigidity; SAT = a 137 (10 points) |
| J5 rank rigidity m=5 (p=5,7), m=6,7 | rank-22 sharing ≥ 16–18 products with a known scheme | m=5 mod 3 complete (1,591 UNSAT) | 300 / 3,000 / 70,000 core-h | SAT = rank-22 over F_p near a known scheme |
| J3 barrier ladder | barrier between the two basins above cap 158 | closed at every cap to 158; 319 M excursions | 3 h – 3 d per rung | a path to a 138 = route theorem |
| J6 phase-2 leftovers | mirror k=2 p=5, sym-9, cyclic chain | 24 / 95 / ~30 cases open | ≈ 2,700 core-h | 137 or extended certificates |
| J8 dyadic census | floors of all 318 basins over Z[1/2] | mod-3 census: floors ≥ 139 | 318 × (1–10 h, 10–40 GB) | any floor ≤ 138 outside the 138's basin = new 138 (1–2 points) |
| J7 global rank-22 CNF | the question itself, as DIMACS | no desktop progress at B=80 | open-ended | SAT = rank 22 over F_3 |
| J9 HKS classes | GL3^3 ⋊ S3 classes of the published collection | sig2 separates 17,366/17,376 | ≈ 10 core-h | bookkeeping; new 139 classes |

## Verification discipline (unchanged from the campaign)
Every SAT output is re-verified by `tools/verify_scheme.py` (729 Brent identities, exact over Q or mod p) before it is reported; every UNSAT instance
family is run behind a planted gate (each job README names its gate); TIMEOUT is never read as UNSAT; results are logged as JSONL next to the job.
A rank-22 scheme over F_3 is lifted with `common/hensel.py scheme_mod3.txt 3 12 out.json` (Newton steps + rational reconstruction with powers of 2);
if the lift fails, the scheme is still a new object over F_3 (publishable), not a hill entry.

## What is not here
A Tomar-style exhaustive rank-22 decision over F_3 (a research project: see docs/OPEN_PROBLEMS.md and the cost model), an exact-ring excursion BFS,
and a complete move set for bilinear schemes.  Everything else that was ever proposed in the campaign is either done (REPORT §§1–15) or in this folder.
Generated 2026-10-22 by build_hpc.py.
