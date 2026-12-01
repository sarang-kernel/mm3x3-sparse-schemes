# Start here

This archive is the complete record of the search for a rank-23, support-137 scheme for 3x3 matrix multiplication
(Oct 1-4, 2026). Nothing at 137 was found; the record remains support 138.

Reading order:
1. `paper/main.pdf` - the research-paper write-up (12 pages): methods, results, negative results, limitations.
2. `REPORT.md` (or `REPORT.html`) - the full chronicle, Part I (Oct 2-3) and Part II (Oct 4), every decision and failure.
3. `experiments/EXPERIMENTS.md` - the run-by-run ledger E001-E131 with exact commands, seeds and outcomes.
4. `figures/` - all charts (PNG/PDF) and `figures/data/*.csv`, the numbers behind each one.
5. `docs/METHODS.md`, `docs/REPRODUCING.md` - every tool, its calibration, and how to rerun each experiment.
6. `code/`, `data/`, `results/`, `kits/` - code, inputs, every scheme found and all logs, and the job kits for an 8-core machine.
7. `lane_b2/` - the independent parallel effort, verbatim, with a provenance note.

Regenerate the figures: `python3 figures/make_figures.py`. Build and calibrate the engines: `make setup && make calibrate`.
