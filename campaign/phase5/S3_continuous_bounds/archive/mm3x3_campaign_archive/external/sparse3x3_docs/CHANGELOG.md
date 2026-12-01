# Changelog

## 2026-10-04 — v2.2
- Rank-22 attempts (E128–E131): `relax.c` BASE knob, `walk4s22.c`, 22-slot cores in `results/rank22/`; report II.14; paper section on rank 22.

## 2026-10-04 — v2.1
- Pattern-deletion tests (`code/ancient.py`, E123–E126): no smaller scheme inside the pattern of the 138 (GF(3), GF(5), GF(7)) or of any known 139 (GF(3)); Egyptian-fraction cores (E127, uninformative). Report II.13, paper section 5.11, figure F9 updated.

## 2026-10-04 — v2.0 (research archive)
- `paper/`: 12-page manuscript (LaTeX source, bibliography, compiled PDF).
- `figures/`: 11 figures (PNG, PDF), generator script, CSV data behind every figure; two blog panels.
- `REPORT.md` Part II (cross-review, base-problem check, Navier–Stokes translation, relax walker, siblings, sandbox campaign, updated evidence map); `REPORT.html`.
- `START_HERE.md`: reading order for the archive.

## 2026-10-04 — v1.5
- Sandbox-scale relax campaign and identification (E121–E122); `data/new139_b_smirnov_neighbour.txt`.

## 2026-10-04 — v1.4
- `code/minsupp.py`: exact minimum-support SAT for small formats over GF(2), GF(3), GF(5); ledger E118–E120.

## 2026-10-04 — v1.3
- `code/relax.c`, `kits/laneB_relax_kit.tgz`: guided relax-and-tighten walker and campaign; ledger E111–E117.
- `code/fliprank.py`, `code/walk4s24.c`, `results/rank24/`: relaxation tests E108–E110.

## 2026-10-04 — v1.2
- `kits/laneB2_help_bundle.tgz`: briefing and calibrated tools for the parallel Lane B (walk6s, signed Laderman core, split-core generator and screen, new 139).
- `walk4s.c`: `REPORT_EVERY`; `data/laderman_core_signed.txt`, `data/new139.txt`; ledger E100–E107.

## 2026-10-04 — v1.1
- Cross-review against the parallel Lane B repository (E093–E099); correction: the two 139 classes are one scheme.
- `lane_b2/`: the parallel repository included verbatim with a provenance note.
- `walk5s.c`: `REPORT_EVERY` environment variable (per-seed residual reporting).
- `kits/laneB_merged_kit.tgz`: merged job kit (`run_merged.sh`, `select_cores.py`, `classify.py`).
- `code/walk5_exactness_check.c`: the instrumented walk5 used for E096.

## 2026-10-04 — codebase v1.0 (this bundle)
- `experiments/EXPERIMENTS.md`: full ledger of every run (E001-E131) and measurement (M01-M10).
- `docs/REPRODUCING.md`, `CITATION.cff`, this changelog.
- Campaign results and raw sandbox outputs included.

## 2026-10-03 — compute kit v4 (`run_all.sh` job selection)
- `ONLY`, `NJ1..NJ4`, `SKIP_SANITY`, `SCALE`, `JOBS` knobs; `collect` mode; per-job joblist files.

## 2026-10-03 — compute kit v3
- `run_all.sh`: build, sanity check, 250-seed chunks over all cores, `ALERT_le137.log`, results zip.

## 2026-10-03 — compute kit v2
- Added `smirnov_core.txt`, `mirror_map.txt`, `pi.txt`, `ours138_mod3.txt`, `smirnov.txt` (v1 lacked them and segfaulted).
- `fopen` guards with `cannot open ...` messages in `walk4s.c`, `walk5s.c`.

## 2026-10-03 — compute kit v1
- `walk4s.c`, `walk5s.c` (shape cap via `MAXSHAPE`), `dedupe.py`, `laderman_core.txt`, job README.

## 2026-10-02 .. 03 — Lane B tools
- `orbit.py`, `orbit_sa.py` (Oct 2); `bp3.py`, `bprein.py`, `bpsat.py`, `repair.py`, `battery.py` (Oct 3).

## 2026-10-01 — handover from Lane A
- `walk3.c`, `walk4.c`, `walk5.c`, `flip3.c`, exact SAT and lift tools, cross-checkers, data files.
