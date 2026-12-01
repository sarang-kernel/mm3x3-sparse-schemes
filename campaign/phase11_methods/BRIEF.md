# Phase 11 brief: fifty algorithms, their configurations, and R-based ways (4 November 2026)

Project root: `C:\Users\saran\Documents\Development\mm3x3-sparse-schemes` (below: ROOT). Phase folder: `ROOT\campaign\phase11_methods` (P11).

## Problem and target

A scheme is a rank-r decomposition of the 3x3 matrix multiplication tensor, stored in the hill format `{"u","v","w"}`: r rows of 9
entries each, an entry an int or `[num, den]`. With A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x] the scheme is valid when
sum_t u_t (x) v_t (x) w_t = sum_{x,y,z} e_(3x+y) (x) e_(3y+z) (x) e_(3z+x), i.e. tensor cell (i, j, k) is 1 exactly when
i = 3x+y, j = 3y+z, k = 3z+x. Support = number of nonzero entries. The best support known before this campaign is 138 (rank 23).
The target is a valid rank-23 scheme of support at most 137, or any valid scheme of rank 22. A support-138 scheme in a class not yet
known is a secondary result. Verify every candidate with `python P11\verify.py FILE.json` (exact 729 identities plus 200 exact
random matrix products); only `"valid": true` counts.

## Tracks and independence

Strict track (method ids T11 to T50): a method may NOT read, be seeded with, or be tuned on R or anything derived from R. Forbidden:
`best138_solution.json`, any `s138_*` file, `campaign\phase8\schemes`, `campaign\phase9_more138`, the 138 files and family files of
`campaign\phase10_search` (`s138_62_classes.json`, `family_more`, `states\R_*`, `screen\R_*`, `screen_R`), `new139_flip_of_138.txt`,
`ours139.txt`, and any mod-p 138 file. Allowed starts are the verified files in `P11\starts\` (schoolbook, Laderman, the four
support-139 classes smirnov139 / laneA139 / c235e139 / classD139, two support-142 collection schemes, six BILR schemes), random
states, nothing, and the integer collection `ROOT\campaign\phase5\S5_ml_reformulations_process\hks\hks_all.npy` (17,376 x 23 x 27
int8, rows u|v|w in exactly this convention, all valid as stored, supports 139 to 186). R-allowed track (ids R07, R08, ...): anything
may be used. Sub-method track (ids like T17.c2): a materially different configuration of an already registered algorithm.

## Rules

Distinct algorithms: a strict method must be a different algorithm from every other strict method and from the methods already run
(`P11\METHODS_ALREADY_RUN.txt`: the 138 Phase 5 method lines, the 122-method pool, and T01 to T10). A different prime, seed, budget,
start or parameter of the same algorithm is a configuration (sub-method track), not a new algorithm. If an assigned algorithm turns
out to coincide with one already run, replace it by a different one and say so.

Pre-registration and append-only results: before running a method, append a line to your fragment file `P11\fragments\<your
name>.jsonl` with `track`, `method_id`, `algorithm`, `principle` (one sentence), `start`, `independent`, `budget` (declared before
the run: wall minutes, cores = 1, seeds), `positive_control` plan, `closest_previous` (nearest entry of METHODS_ALREADY_RUN or
"none") and `outcome: "registered"`. After the run append a second line with the same method_id and the result: `outcome`
(`hit137`, `hit_rank22`, `new138`, `known138`, `best_support_N`, `infeasible`, `timeout`, `control_failed`, `not_runnable`),
`best_support`, `best_rank`, `positive_control: {"passed": bool, "what": str}`, `cpu_seconds`, `schemes` (paths), `verified`,
`points`, `files`, `notes`. Never edit or delete a line; corrections are new lines. Save every scheme you find with support at
most 139 or rank at most 22 as a new file `P11\schemes\<method_id>_<n>.json` (never overwrite an existing file). The lead merges
fragments into the hash-chained `P11\ledger.jsonl` with `ledger.py merge`; do not write `ledger.jsonl` yourself.

Positive control: each method must first show that it can find a known valid object of comparable difficulty without being told the
answer (for example: re-complete a support-139 class with 3 to 6 products removed; recover a 139 from a perturbed or support-raised
state; re-find a scheme from a random start at a relaxed target). A method whose control fails is still run and recorded, with
`control_failed` or a note.

Scoring (PREREG_phase5): strict track only; known-class 138 = 1, new-class 138 = 2, support 137 = 10, rank 22 = 100. The lead
classifies any support-138 hit.

## Compute

The machine has 8 cores but only about 2 to 3 are free; several workers share them. Use ONE core per process (no multiprocessing,
set solver threads to 1), at most 20 minutes wall per scored run unless the registration declares otherwise, and keep the whole task
within about 6 hours. Record `cpu_seconds`. Python env `python` has numpy, scipy (milp/HiGHS, linprog), sympy, ortools (CP-SAT),
pysat (glucose4, cadical153), psutil. Do not install packages into it.

## Tools (all in ROOT\campaign)

`phase11_methods\verify.py` (verifier). `phase10_search\pattern_solver.py` (`solve_pattern(positions, extra=None)`: decides whether a
support pattern, a list of (product, coefficient-index 0..26) pairs, carries a rational scheme; signs over F_2, torus, Groebner with
nonvanishing; returns status solved/infeasible/undecided and verified schemes), `pattern_job.py` (same in a subprocess, for
timeouts), `pattern_canon.py` (`canon_fast(positions)`: canonical form of a pattern under the 1,296 slot and basis-permutation
maps), `pv_tools.py` (`structure`, `special_analysis`, `degeneration`), `screen_states.py` (`subpatterns(scheme, budget, maxsol)`:
admissible sub-patterns by integer program), `qpattern_rebuild.py` (`rebuild_ilp`), `descent.py`, `rank_deficiency.py`.
`phase9_more138\flipq.py` (rational flips: `neighbours(scheme_as_triples, cap)`). `phase8\code\bfsdy.exe` (exact flip BFS over
Z[1/DEN]; env DEN, CAPN, DUMP; usage `bfsdy.exe start.txt outdir CAP MAXSTATES`). Mod-3 engines and encoders from earlier phases are
under `phase1`..`phase6` (search the knowledge base: `C:\Users\saran\<toolhome>\conda\envs\mm3x3\python.exe
campaign\kb\kbq.py "query"`). Importing `family138` (pulled in by pv_tools) is allowed; calling its functions on R is not, on the
strict track.
