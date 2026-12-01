# 3×3 matrix multiplication at rank 23: the search for support 137 — campaign archive

Target: the hill `alejandrozu/matrix-multiplication-tensor-3x3` (rank first, then support; baseline Laderman 153).
Outcome (six phases, 4–21 October 2026, ≈1,960 logged CPU-hours): no scheme below support 138 was found; exhaustive certificates, instrument calibrations, a landscape census, a set of speed-ups, an analytic support lower bound of 87 for any rank-23 scheme, drat-trim-checked proofs for a sample of the certificates, and (phase 4) exact exclusions for rank 22 over F_3 and near the known schemes are documented.  Rank 22 is impossible over F_2 and Z (Tomar, Oct 2026); it remains open over F_3, Q, C.  Phase 5 ran a pre-registered, scored sweep of 138 untried methods (0 points) and phase 6 closed the continuous/SDP direction on principle (border rank) and censused every known scheme's flip basin.  Phase 7 answered most outreach questions from public data (every one of the 62,239 published F₂ decompositions has orbit-minimum support ≥ 139; Smirnov's ε-algorithm gives no route to rank 22) and audited every citation (`results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`). Phase 8 (`results/RESULT_phase8.md`) found three exact 138s in hand (`data/schemes/s138_variantA_exact.txt`, `s138_variantB_exact.txt` besides the inherited one), pairwise inequivalent under every gauge tested (monomial and diagonal gauges with slot symmetries; GL₃(Q) gauges that respect their common mod-3 product correspondence — other correspondences not excluded), and that the 138 is an isolated minimum in every exhaustive test. <!-- phase8-2026-10-28 --> <!-- phase7-2026-10-23 -->  Nothing has been submitted yet; see `reports/REPORT.md` §7.6.

> Correction (1 and 2 November 2026). A and B are not two schemes: a symmetry of the problem that pairs their products differently from their common mod-3 image, and so lies outside these tests (a slot permutation followed by permutation and diagonal changes of basis), carries A onto B product for product (kernel-checked, theorem Mm3x3.Equivalence.A_equiv_B in campaign/lean/mm3x3_lean_verification). The 138s in hand are two schemes up to symmetry, R and A, and R and A are inequivalent under the full symmetry group over the rationals and every extension field (reverification/gl_equivalence). On R's support pattern the dyadic schemes are exactly R, A and B for every bound on the exponents (reverification/dyadic). See ERRATA.md. <!-- correction readme-p8 -->


## Start here
- `reports/REPORT.md` — the full technical report (research question, inherited state, instruments, every experiment, synthesis, references).
- `blog/index.md` — the same material as a seven-part narrative with subpages.
- `results/ALL_EFFORTS_SUMMARY.md` — one table of every effort (earlier lanes P1–P17 and this campaign S1–S23).
- `reports/REPORT.md` §7.7 — disposition of the eight-idea programme; §10 — phase 2; Appendix A — run ledger with costs; Appendix B — verified scheme inventory.
- `blog/08_phase2.md` — the phase-2 narrative; `blog/09_phase3.md` — phase 3 (REPORT §12); `blog/10_phase4.md` — phase 4, rank 22 (REPORT §13); `blog/11_phase5.md` — phase 5, the scored sweep (REPORT §14); `blog/12_phase6.md` — phase 6, cross-field clues (REPORT §15).
- `results/100_WAYS.md`, `results/UNTRIED_methods.md`, `results/RESULT_phase5.md` (+ `_S1…_S5.md`), `results/COST_MODEL_F3_enumeration.md`, `results/OUTREACH_note.md`; `results/CLUES_cross_field.md`, `results/IMAGINATION_catalogue.md`, `results/RESULT_phase6.md`; `prereg/PREREG_phase5.md`.
- `results/RESULT_phase7.md`, `results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`, `results/REFERENCES.md`, `results/OUTREACH_computed_answers.md`, `results/OUTREACH_emails.md`, `results/COST_MODEL_F3_addendum.md`; `blog/13_phase7.md` — phase 7 (REPORT §16).
- `results/RESULT_phase4_trackD.md` (reduction lemma), `_trackA.md` (symmetric rank-22 SAT), `_trackB.md` (flip-graph rank reduction), `_trackR.md` (rank-rigidity certificates); `prereg/PREREG_phase4.md`.
- `results/RESULT_phase3_trackT.md` — the support lower bound; `results/RESULT_phase3_trackP.md` — DRAT proof checking and cube-and-conquer; `results/RESULT_phase3_trackG.md` — global SAT ladder; `results/RESULT_components.md` — flip-graph components; `prereg/PREREG_phase3.md`.
- `external/MERGE_REPORT.md` — verification and cross-check of the two merged parallel-lane archives (REPORT §11).
- `figures/` — Figures 1–11 (PNG, 300 dpi) used by the report and blog.
- **`hpc/` — every open computation packaged for a cluster**: `README_HPC.md` (runbook, estimates), `docs/OPEN_PROBLEMS.md`, `common/` (all solvers and encoders), `tools/` (CNF export shim, model decoder, independent verifier), `jobs/J1…J9` (job generators + SLURM templates: symmetric rank-22 instances, exact Z[1/2] closures, barrier ladder, 7-product neighbourhoods, rank rigidity m ≥ 5, phase-2 leftovers, global rank-22 CNFs, dyadic census, HKS classes).

## Layout
| folder | contents |
|---|---|
| `code/` | all programs written in the campaign (33 files): exact SAT rebuild workers and sweep drivers (`m4worker.py`, `m5worker.py`, `sweep_m4.py`, `sweep.py`, `sweep5.py`, `sweep45.py`, `span_worker.py`, `gf3lns_span.py`, `lnsdescent.py`), flip-graph walkers (`flipgf3.c`, `flipgfp.c`, `walk6.c`, `walk7.c`), symmetric/mirror SAT (`gfpbbsym.py`), exact column pricing (`price.c`), recombination MIP (`recomb_mip.py`), core classifier (`classify_cores.py`), MAP-Elites (`mapelites.py`), HKS census (`census.py`), cyclic-subspace encoder and drivers (`cyc3sat.py`, `symdescent.py`, `chain.py`), verifier (`verify_candidate.py`), solver benchmark (`bench_sat.py`); `code/inherited/`: the earlier lanes' programs as received (handover `code/` and Lane B `src/`, the latter prefixed `laneB_`), including `gf3lns.py`/`gfplns.py`/`gfplift.py` on which our workers build |
| `prereg/` | pre-registration of every sweep, written before launch, with amendments |
| `results/` | one RESULT document per experiment plus verification report, retrospective, mod-7 correction, overlap audit, optimisation notes, progress reports |
| `logs/` | per-instance JSONL logs of every exhaustive sweep (subset, budget, status, seconds) |
| `data/` | run tarballs (MAP-Elites archive, HKS collection and census, population run, low-addition schemes, cyclic run), the cyclic run's logs/status/scheme files (`cyclic_*`), and `data/schemes/`: canonical copies of every key scheme (the 138 exact and mod 3, Smirnov 139, Laderman, schoolbook, the flip-graph 143, the C01 144, both HKS 142s), the mirror involution `pi.txt`/`mirror_map.txt` and `smirnov_core.txt` — each re-verified (REPORT Appendix B) |
| `inputs/` | inherited handover bundles, the exact 138 (`best138_solution.json`), the hill specification |
| `figures/` | report figures (fig1–fig7) |
| `phase2/` | the 13–18 October "pursue everything" phase: `code/` (queue runner, route search, general-prime span encoder `gfplns_span.py`, symmetric solvers, deformation continuation, symmetry census), `logs/` (per-instance JSONL and status files of every phase-2 job, plus `queue.json`), `results/` (one RESULT per job, also copied to `results/`), `prereg/` (`PREREG_phase2.md`, `LAUNCHES_phase2.md`). Run folders on disk: `Documents\mm3x3-sweeps\phase2\<job>\` |
| `phase3/` | phase-3 code (`code/trackG/`: global encoder, cube-and-conquer runner; `code/trackP/`: proof-logging worker `pworker.py`, cube workers, patched `drat-trim_patched.c`) and logs (`logs/`: Track G queue log, Track P proof and cube logs, the gate SAT hit); the 466 MB CNF+DRAT bundle `trackP_run.tgz` is a separate artifact, not in this archive; `phase2/components/` holds the capped flip-walk code and results |
| `phase4/` | rank-22 phase: `code/trackA/` (symmetric encoder `symsat.py`, `mm3group.py`, `hensel.py`), `code/trackB/` (`flipgfp2.c`, `tbcommon.py`), `code/trackR/` (`rfilter.py`, `rworker.py`); `logs/` (track A instance log, track B per-start CSVs and summary, track R log and filter outputs); `runs/` (track A and B run bundles) |
| `phase5/` | the scored sweep: lead methods `M1_cpsat/`, `M2_lm/`, `M34_walkers/`, `M5_dyadic/` (`flipdy.c`), `M7_hks_portfolio/` (303 HKS class representatives as scheme files); slices `S1_exact/` … `S5_ml_reformulations_process/` (code, logs, per-method results); `scoreboard_phase5_master.jsonl`; catalogues and protocol copies |
| `phase6/` | cross-field phase: `flipbfs.c` (exhaustive flip BFS), `flipbfs_plus.c`, `flipbfs_exc.c` (rank-24 excursions), drivers; `runs/` (barrier ladder outputs), `census/` (per-start basin census records and floors) |
| `hpc/` | cluster package for the open problems: `README_HPC.md`, `docs/OPEN_PROBLEMS.md`, `env/` (conda env + build script), `common/` (encoders, workers, C tools), `tools/` (`dumpshim.py` DIMACS export, `decode_linsat_model.py`, `verify_scheme.py`), `data/`, `jobs/J1…J9/` (READMEs, generators, `*.sbatch`) |
| `external/` | two parallel-lane research archives merged verbatim on 18 Oct 2026 (`sparse3x3_research_archive.zip`, `laneB1-sparse3x3-research-archive.zip`), their top-level reports unpacked in `*_docs/`, the re-verification table `scheme_verification.json`, and `MERGE_REPORT.md` (what was checked, what agreed, naming hazards) |
| `MANIFEST.md` | file list with sizes and sha256 prefixes |

## Verifying a scheme
```
python code/verify_candidate.py <solution.json>      # exact check of all 729 Brent identities, reports rank and support
```
Scheme text files: first line `n`, then `n` lines of 27 integers `u[0..8] v[0..8] w[0..8]`
(A row-major, B row-major, W indexed by 3·col+row of C). In mod-3 files, 2 means −1.

## Re-running a sweep
1. Compile: `gcc -O3 -march=native -o flipgf3 code/flipgf3.c` (same for the other C files).
2. Install: `pip install python-sat numpy scipy`.
3. Read the sweep's PREREG in `prereg/` for exact parameters, then run the matching driver in `code/`
   (e.g. `python code/sweep5.py` for the 5-product rebuild of the 138; `python code/cyc3sat.py` with the argument list documented in its header for cyclic rebuilds).
4. Compare the JSONL log with the one in `logs/`.

The drivers were run from per-sweep working folders and expect their inputs (scheme files such as `ours138_mod3.txt`, `smirnov.txt`, `smirnov_core.txt`, `pi.txt`) in the current directory; copy them from `data/schemes/` first. Full file list: `MANIFEST.md`.

Hardware used: Windows, 8 logical cores, 16 GiB RAM, no GPU, no remote compute. Throughput saturated at 6 solver workers.

## Provenance notes
- The 138 scheme was inherited; the handover attributes it to a report by C. Sharma et al. (30 Sep 2026). This attribution is unresolved and the scheme should not be submitted as original work until it is.
- Two inherited tools were valid only mod 3; see `results/MOD7_CORRECTION.md`.
- Two experiments in this campaign repeated ideas recorded as tried in the handover; see `results/OVERLAP_AUDIT.md`.
- The cyclic sweep chain finished during phase 2; `results/RESULT_cyclic.md` carries the final table.

## Machine-readable knowledge base <!-- kb-v1 -->
`kb/KB_ENTRY.md` is the entry point for workers: compiled failure log (`kb/FAILURES.tsv`), experiment table, do-not-repeat list, open items and hand-curated state records; the full indexed version (SQLite FTS5 + LSA vectors, raw transcripts) ships separately as `mm3x3_kb.tgz`.
