# sparse3x3 — the hunt for a 137-support 3×3 matrix-multiplication scheme

Code, data, results and documentation for the search for a rank-23 scheme that multiplies two 3×3 matrices
with fewer than 138 nonzero coefficients. The best known scheme has support 138 (`data/best138_solution.json`,
coefficients ±2^k, C. Sharma et al., Sep 30 2026). **No 137 has been found.** `REPORT.md` is the full chronicle
of what was tried, including failures.

## Contents

| Path | What |
| --- | --- |
| `paper/main.pdf`, `paper/main.tex`, `paper/references.bib` | Research-paper manuscript (12 pages) with all figures |
| `figures/` | 11 figures (PNG and PDF), `make_figures.py` to regenerate, `figures/data/*.csv` with the numbers behind each |
| `REPORT.md`, `REPORT.html` | Complete chronicle of the Oct 2–4, 2026 phase: every experiment, parameters, seeds, outcomes, mistakes, evidence map, next steps |
| `code/` | All search engines and tools (C and Python), Lane A's and Lane B's; see `docs/METHODS.md` |
| `data/` | Known schemes, exact solutions, planted cores, symmetry maps |
| `experiments/EXPERIMENTS.md` | **The complete ledger: every run (E001–E131), exact commands, results, bugs, dead ends, measurements** |
| `experiments/raw_sandbox/` | Surviving raw outputs from Lane B's sandbox |
| `docs/METHODS.md` | Per-tool documentation: purpose, usage, calibration test, origin |
| `docs/REPRODUCING.md` | Commands to reproduce each experiment group and to verify a candidate |
| `docs/COMPUTE_JOBS.md` | The compute campaign job list and how to run it |
| `docs/HANDOVER_2026-10-01.md` | The project state at the start of this phase (prior facts, prior attempts, lane split) |
| `results/campaign_2026-10-03/` | Every scheme found on the 8-core campaign (111 files), all logs, `SUMMARY.txt` |
| `results/pseudo_solutions/` | Two belief-propagation near-misses (support 132/135, 6/3 violated identities) proven unrepairable by rebuilding 4 products |
| `lane_b2/` | The parallel Lane B repository, verbatim (core classification, k=2/k=3 symmetric SAT proofs, GF(5) proofs, cyclic law), with a provenance note |
| `kits/laneB_merged_kit.tgz` | Merged job kit: the parallel lane's cores and k=3 SAT cases through the shape-capped engine (`run_merged.sh`) |
| `kits/laneB_relax_kit.tgz` | Guided relax-and-tighten campaign (`relax.c`, `run_relax.sh`): walks valid schemes with 23–25 products and merges back toward support ≤ 137 |
| `Makefile` | `make setup` builds a working directory and the engines; `make calibrate` runs the three sanity checks |
| `CHANGELOG.md`, `CITATION.cff` | Version history of the kit and tools; citation metadata |

## Quick start

Requirements: `gcc`, Python 3.10+, `pip install numpy python-sat`. Lane A's exact tools additionally need
`sympy scipy ortools pycryptosat` (see `requirements.txt`).

```bash
make setup          # creates work/ with code+data side by side, builds walk3 walk4 walk5 walk4s walk5s flip3
make calibrate      # ~3 min: walk3 at cap 139 (expect ~2 hits/10 seeds), walk4 recovery of the 138 (20/20),
                    #         walk5s symmetric+shape-cap at cap 138 (expect 12-18 hits/20 seeds)
cd work
MAXSHAPE=3 ./walk5s smirnov_core.txt ones 137 100001 100250 400000 600000 1.5 out   # one 250-seed chunk at cap 137
python3 dedupe.py out/*.txt ours138_mod3.txt smirnov.txt                            # classify whatever was found
```

All scripts assume code and data are in the same directory (`work/` after `make setup`), as the engines open
`smirnov_core.txt`, `mirror_map.txt`, `pi.txt` by name.

## The problem in one paragraph

A scheme is 23 products M_t = (Σ_i U[t][i]·A[i]) · (Σ_j V[t][j]·B[j]) with C[row][col] = Σ_t W[t][3·col+row]·M_t.
A and B are row-major, W is column-major. Correctness = all 729 Brent identities hold exactly over the rationals.
Score = support, the number of nonzeros among the 621 coefficients. Schemes valid mod a prime p whose coefficients
are units mod p lift to exact rationals with the same support (`gfplift.py`), which is why the searches run mod 3,
5 or 7. Scheme text format: first line `23`, then 23 lines of 27 integers (u, v, w); mod-3 files use −1 for 2.

## Key results of this phase (details in REPORT.md)

- **Shape constraint.** No factor of any product in the 138 has more than 3 nonzeros. Enforcing this (`MAXSHAPE=3`
  in `walk4s`/`walk5s`) makes the proven walk engines ~20× more efficient at reaching the 138.
- **6,000+ seeds at cap 137** with the shape-capped engines (symmetric and not): 0 hits. A harvest at cap 139
  returned 111 valid schemes, all in the 138's basin (the 138 itself, plus one new 139, in two labelings, sharing 21 of 23 products).
- **Pseudo-solutions.** Belief propagation, parallel tempering, population annealing and genetic algorithms all
  converge to states with support 131–135 and only 3–6 violated identities that are provably not repairable by
  rebuilding 4 products. "Violated identities" is a misleading distance in this landscape.
- **Basis changes** of the 138 and Smirnov's 139 (mod 3, 5, 7) never reduce support; rank-preserving flips don't
  either. Laderman's 153 is a non-perfect-pairing scheme (4 needed products computed by 3 terms each).

## Standard for claiming a result

Valid mod p → lifted with `gfplift.py` → all 729 identities exact over Q → `crosscheck_mm.py` and
`crosscheck2.py` pass → coefficients within 1e6 → shown not to be a known scheme in disguise (`dedupe.py`).

## Attribution and license

Lane A (prior sessions) wrote `walk3.c`, `walk4.c`, `walk5.c`, `flip3.c` and the Python tools listed as
Lane A in `docs/METHODS.md`. Lane B (this phase) wrote `walk4s.c`, `walk5s.c`, `orbit*.py`, `bp*.py`,
`repair.py`, `battery.py`, `dedupe.py`, `run_all.sh`, and all documentation. The 138 is due to C. Sharma et al.;
the 139 to A. V. Smirnov (2013); the 153 to J. Laderman (1976). No license has been chosen yet; this bundle is
for the project's own use until its owners decide one.
