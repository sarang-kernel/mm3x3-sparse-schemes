# RESULT — Phase 3, Track P: checkable proofs (DRAT + drat-trim) and cube-and-conquer on the open cases

Generated 2026-10-19 05:49 by `code/make_result.py` from the run logs in `C:\Users\saran\Documents\mm3x3-sweeps\phase3\trackP\` (proofs/log.jsonl, proofs/gateB_corrupt.jsonl, cubes/cubes.jsonl).  Pre-registration: PREREG_phase3.md, section *Track P*.

**Headline.** No SAT cube outside the gates: no scheme with support ≤ 137 was found.  Proof study: 102 of 103 sampled UNSAT certificates re-proved with drat-trim-checked DRAT proofs, 1 timeout, 0 rejected; all gates passed.  Cube-and-conquer: gate passed; the six 7-product neighbourhoods remain open after a partial pass (74 of 3066 cubes).

## Questions
1. Do this campaign's UNSAT certificates survive independent proof checking?  Re-solve a stratified, seeded sample of archived UNSAT instances with CaDiCaL 1.5.3 emitting DRAT proofs and check every proof with drat-trim built from source.
2. Can cube-and-conquer (split on the nonzero pattern of the first freed product's U factor, 20 min per cube, 3 workers) finish the six 7-product neighbourhoods of the 138 at budget 137 mod 3 that timed out at 24 h, and (if time remains) the open symmetric k=2 p=5 cases?

## Method
- Instances are rebuilt with the archive's own encoders, imported unchanged (`gf3lns_span.py`, `gfplns_span.py`, `gfpbbsym.py`, `cyc3sat.py`, route logic of `route_worker.py`); only the `Solver` class they call is swapped for a capturing class (`code/pworker.py`) that writes the exact clause list to DIMACS, solves it with CaDiCaL 1.5.3 (PySAT `cadical153`) with binary DRAT tracing to a named file, and runs `drat-trim CNF DRAT` on UNSAT.
- Checker: `drat-trim` from github.com/marijnheule/drat-trim (single C file) compiled with MinGW gcc 14.2.0.  Two Windows port edits were needed and are recorded: `getc_unlocked` → `getc`, and the input/proof files opened with `"rb"` instead of `"r"` (Windows text mode stops at a 0x1A byte inside binary proofs).
- PySAT caveat found and worked around: on Windows, PySAT's `with_proof=True` for CaDiCaL returns a truncated proof (CaDiCaL's `FILE*` buffer is never flushed; the trace ends at a 64 KiB boundary).  `pworker.py` passes its own file to `cadical153_tracepr`, deletes the solver (`cadical153_del`) and then calls `ucrtbase.fflush(NULL)` before reading; proofs are complete (they end with the empty clause) and drat-trim verifies them.
- SAT models are re-verified by `verify_modp()` in `pworker.py`, which recomputes the 729 Brent identities from the matrix-product definition and shares no code with the encoders.
- Sampling: `random.Random(20261018)`, 20 instances per family drawn from the archived UNSAT logs (pool sizes: m4 4465, m5 3066, m5p5 3060, route 21660, cyclic 82, symk2_unsat 19), plus 3 symmetric k=2 cases.  Per-instance wall limit 3600 s (solve + check) with 3 concurrent workers on the shared 8-core machine.

## Part 1 — proof logging and checking
### Gates

- **Gate A (known-SAT instance must give SAT and no UNSAT proof):** gate_sat_m4_b138 (set [0, 1, 2, 6] b138): solver verdict **SAT**, model independently valid mod 3 = True, support 138; the solver's trace (1423139 bytes, no empty clause) fed to drat-trim gives **NOT VERIFIED** (`c ERROR: no conflict`).  → PASS.
- **Gate B (corrupted proof must be rejected):** operationalised before running as *delete one seeded-random lemma from the drat-trim core* (seed 20261018; one instance per family, chosen by the same seed).  A uniformly random line deletion was also run but is informational only — DRAT deletion lines are optional and non-core lemmas are redundant, so such a proof may legitimately still verify.  Results:

| instance | proof lines | core lemmas | core lemma deleted | checker on core-deleted proof | random line deleted | checker on random-deleted proof |
|---|---|---|---|---|---|---|
| m4_06 | 205444 | 14567 | `-39 -224 -278 0` | **NOT VERIFIED** | `-11339 0` | VERIFIED |
| m5_10 | 443992 | 49322 | `-18285 345 0` | **NOT VERIFIED** | `d 277 -20550 20553 0` | VERIFIED |
| m5p5_02 | 389793 | 16456 | `6961 -41472 -26 -6145 -411 281 61 -95 91` | **NOT VERIFIED** | `d 43463 506 -43462 0` | VERIFIED |
| route_14 | 24962 | 1 | `0` | **VERIFIED** | `d -2308 2305 0` | VERIFIED |
| cyclic_16 | 623976 | 2803 | `-46220 46223 0` | **NOT VERIFIED** | `-53058 53065 0` | VERIFIED |
| symk2_01 | 2705546 | 310858 | `-361 1232 1006 -35491 40381 386 -35466 -` | **NOT VERIFIED** | `d -57382 -24325 0` | VERIFIED |

  5 of 6 core-deleted proofs were rejected.  The exception(s) ['route_14'] have a core of [1] lemma(s) — the empty clause only: the formula is refuted by unit propagation alone, so drat-trim verifies it with *any* proof file (including the empty proof) and no corruption of the proof can be detected there.  That is a property of the instance (trivially UNSAT), not a checker failure; the gate is judged on the instances with a non-trivial core: 5/5 rejected → **PASS**.

### Per-instance table

| family | instance | parameters | restricted slots | vars | clauses | solver verdict | solve s | proof bytes | checker verdict | check s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| m4 | m4_00 | set [1, 4, 7, 16] b137 | [0, 1, 2] | 27678 | 104144 | UNSAT | 0.66 | 971878 | VERIFIED | 1.28 | 4.0 |
| m4 | m4_01 | set [3, 6, 20, 21] b137 | [0, 1, 2] | 28478 | 106016 | UNSAT | 3.26 | 2258266 | VERIFIED | 2.22 | 7.5 |
| m4 | m4_02 | set [2, 6, 15, 17] b137 | [0, 2] | 26935 | 102508 | UNSAT | 0.67 | 948819 | VERIFIED | 1.23 | 3.8 |
| m4 | m4_03 | set [6, 16, 18, 21] b137 | [0, 1, 2] | 28227 | 105320 | UNSAT | 2.61 | 1457649 | VERIFIED | 1.26 | 5.9 |
| m4 | m4_04 | set [8, 9, 12, 18] b137 | [0, 1] | 28371 | 105504 | UNSAT | 1.48 | 753078 | VERIFIED | 1.1 | 4.6 |
| m4 | m4_05 | set [14, 18, 21, 22] b137 | [0, 1, 2] | 28547 | 105928 | UNSAT | 1.67 | 1544981 | VERIFIED | 1.77 | 5.5 |
| m4 | m4_06 | set [0, 1, 17, 18] b137 | [0, 1, 2] | 28167 | 105060 | UNSAT | 2.61 | 2366411 | VERIFIED | 2.78 | 6.9 |
| m4 | m4_07 | set [1, 5, 16, 17] b137 | [0, 1, 2] | 28070 | 105036 | UNSAT | 1.53 | 1141315 | VERIFIED | 1.52 | 4.5 |
| m4 | m4_08 | set [2, 6, 8, 17] b137 | [0, 1, 2] | 27690 | 104196 | UNSAT | 1.11 | 1075106 | VERIFIED | 1.47 | 3.9 |
| m4 | m4_09 | set [1, 10, 12, 13] b137 | [0, 1, 2] | 27839 | 104436 | UNSAT | 1.04 | 1042714 | VERIFIED | 1.34 | 3.8 |
| m4 | m4_10 | set [1, 8, 13, 14] b137 | [0, 1, 2] | 27690 | 104196 | UNSAT | 0.75 | 917103 | VERIFIED | 1.09 | 3.2 |
| m4 | m4_11 | set [1, 3, 8, 14] b137 | [0, 1, 2] | 28227 | 105320 | UNSAT | 1.16 | 1019023 | VERIFIED | 1.32 | 4.0 |
| m4 | m4_12 | set [12, 14, 15, 18] b137 | [0, 1, 2] | 28034 | 104880 | UNSAT | 1.22 | 1077118 | VERIFIED | 1.5 | 4.1 |
| m4 | m4_13 | set [8, 10, 12, 18] b137 | [0, 1, 2] | 28734 | 106356 | UNSAT | 1.32 | 1028055 | VERIFIED | 1.37 | 4.1 |
| m4 | m4_14 | set [2, 3, 14, 19] b137 | [0, 1, 2] | 27863 | 104540 | UNSAT | 1.06 | 1141644 | VERIFIED | 1.18 | 3.8 |
| m4 | m4_15 | set [1, 7, 9, 11] b137 | [0] | 27206 | 102776 | UNSAT | 3.13 | 2213056 | VERIFIED | 1.78 | 6.4 |
| m4 | m4_16 | set [0, 3, 10, 16] b137 | [0, 1, 2] | 28607 | 106188 | UNSAT | 0.88 | 1004257 | VERIFIED | 1.1 | 3.4 |
| m4 | m4_17 | set [0, 1, 12, 16] b137 | [0, 1, 2] | 28239 | 105372 | UNSAT | 0.9 | 1044824 | VERIFIED | 0.99 | 3.2 |
| m4 | m4_18 | set [2, 7, 17, 18] b137 | [0, 1, 2] | 27851 | 104488 | UNSAT | 0.69 | 1080459 | VERIFIED | 1.1 | 3.1 |
| m4 | m4_19 | set [1, 5, 18, 21] b137 | [0, 1, 2] | 28418 | 105756 | UNSAT | 1.28 | 1171815 | VERIFIED | 1.36 | 4.0 |
| m5 | m5_00 | set [3, 10, 11, 13, 16] b137 | [1, 2] | 35508 | 132251 | UNSAT | 10.33 | 4719768 | VERIFIED | 6.38 | 18.4 |
| m5 | m5_01 | set [1, 2, 6, 11, 15] b137 | [2] | 33898 | 128828 | UNSAT | 5.78 | 3005729 | VERIFIED | 1.87 | 9.2 |
| m5 | m5_02 | set [3, 6, 10, 15, 21] b137 | [0, 2] | 35781 | 132935 | UNSAT | 8.45 | 4226249 | VERIFIED | 5.5 | 15.3 |
| m5 | m5_03 | set [2, 6, 8, 15, 22] b137 | [0, 2] | 35121 | 131586 | UNSAT | 5.5 | 3059391 | VERIFIED | 2.77 | 9.8 |
| m5 | m5_04 | set [0, 3, 5, 6, 15] b137 | [0, 2] | 35766 | 132870 | UNSAT | 16.93 | 5461622 | VERIFIED | 7.78 | 26.9 |
| m5 | m5_05 | set [6, 15, 17, 18, 20] b137 | [0, 2] | 35493 | 132186 | UNSAT | 15.48 | 5437960 | VERIFIED | 8.72 | 26.4 |
| m5 | m5_06 | set [0, 6, 15, 16, 20] b137 | [0, 2] | 35553 | 132446 | UNSAT | 10.66 | 3674397 | VERIFIED | 4.0 | 16.7 |
| m5 | m5_07 | set [6, 9, 12, 15, 16] b137 | [0, 2] | 35278 | 131758 | UNSAT | 10.24 | 4860539 | VERIFIED | 8.57 | 20.2 |
| m5 | m5_08 | set [6, 9, 15, 16, 20] b137 | [0, 2] | 35308 | 131888 | UNSAT | 8.25 | 3207869 | VERIFIED | 4.03 | 13.8 |
| m5 | m5_09 | set [2, 3, 6, 12, 15] b137 | [0, 2] | 35046 | 131261 | UNSAT | 8.91 | 3391231 | VERIFIED | 5.42 | 15.9 |
| m5 | m5_10 | set [0, 1, 2, 3, 5] b137 | [1, 2] | 35691 | 132545 | UNSAT | 19.09 | 6038860 | VERIFIED | 12.78 | 33.7 |
| m5 | m5_11 | set [0, 6, 7, 15, 20] b137 | [0, 2] | 35568 | 132511 | UNSAT | 16.67 | 5568785 | VERIFIED | 8.85 | 27.2 |
| m5 | m5_12 | set [3, 6, 13, 15, 19] b137 | [0, 2] | 34842 | 130890 | UNSAT | 5.57 | 3570577 | VERIFIED | 3.49 | 10.5 |
| m5 | m5_13 | set [0, 8, 12, 18, 20] b137 | [1] | 36496 | 134070 | UNSAT | 43.88 | 8904081 | VERIFIED | 26.16 | 71.4 |
| m5 | m5_14 | set [6, 9, 15, 17, 20] b137 | [0, 2] | 35308 | 131888 | UNSAT | 12.67 | 4593586 | VERIFIED | 6.88 | 21.2 |
| m5 | m5_15 | set [1, 2, 5, 7, 18] b137 | [1, 2] | 35523 | 132316 | UNSAT | 8.19 | 3308078 | VERIFIED | 5.08 | 15.0 |
| m5 | m5_16 | set [0, 6, 12, 15, 18] b137 | [0, 2] | 35706 | 132610 | UNSAT | 15.28 | 5179435 | VERIFIED | 9.79 | 26.5 |
| m5 | m5_17 | set [3, 13, 16, 17, 22] b137 | [2] | 35431 | 131880 | UNSAT | 57.58 | 10530000 | VERIFIED | 31.59 | 90.7 |
| m5 | m5_18 | set [3, 8, 9, 11, 16] b137 | [2] | 35642 | 132300 | UNSAT | 72.1 | 12645872 | VERIFIED | 44.42 | 118.4 |
| m5 | m5_19 | set [0, 1, 2, 20, 22] b137 | [1, 2] | 35706 | 132610 | UNSAT | 21.67 | 6371670 | VERIFIED | 13.29 | 37.2 |
| m5p5 | m5p5_00 | set [3, 7, 8, 14, 16] b137 | [2] | 44594 | 430864 | UNSAT | 800.16 | 56610876 | VERIFIED | 396.59 | 1201.3 |
| m5p5 | m5p5_01 | set [0, 1, 2, 12, 22] b137 | [1, 2] | 44944 | 432373 | UNSAT | 52.35 | 8112724 | VERIFIED | 37.49 | 97.0 |
| m5p5 | m5p5_02 | set [1, 2, 13, 14, 18] b137 | [1] | 44095 | 429748 | UNSAT | 38.58 | 4428608 | VERIFIED | 14.27 | 59.7 |
| m5p5 | m5p5_03 | set [3, 6, 11, 12, 13] b137 | [1, 2] | 44761 | 431881 | UNSAT | 62.9 | 7922885 | VERIFIED | 27.7 | 98.1 |
| m5p5 | m5p5_04 | set [6, 12, 15, 16, 22] b137 | [0, 2] | 44891 | 432399 | UNSAT | 47.62 | 6883983 | VERIFIED | 22.67 | 79.2 |
| m5p5 | m5p5_05 | set [1, 2, 3, 6, 13] b137 | [1, 2] | 44559 | 431743 | UNSAT | 11.41 | 3330106 | VERIFIED | 6.92 | 26.9 |
| m5p5 | m5p5_06 | set [1, 2, 10, 11, 17] b137 | [1, 2] | 44754 | 432259 | UNSAT | 11.72 | 4058825 | VERIFIED | 7.61 | 28.4 |
| m5p5 | m5p5_07 | set [0, 6, 15, 17, 19] b137 | [0, 2] | 44686 | 431341 | UNSAT | 129.31 | 14982055 | VERIFIED | 86.5 | 223.6 |
| m5p5 | m5p5_08 | set [3, 6, 8, 16, 22] b137 | [1] | 44469 | 429964 | UNSAT | 1441.54 | 141772640 | VERIFIED | 1074.8 | 2525.0 |
| m5p5 | m5p5_09 | set [0, 2, 6, 8, 15] b137 | [0, 2] | 44704 | 431899 | UNSAT | 21.54 | 3673646 | VERIFIED | 10.87 | 40.2 |
| m5p5 | m5p5_10 | set [0, 6, 8, 15, 16] b137 | [0, 2] | 44991 | 433119 | UNSAT | 28.17 | 3166010 | VERIFIED | 9.39 | 45.1 |
| m5p5 | m5p5_11 | set [6, 12, 13, 14, 15] b137 | [0, 2] | 44520 | 431013 | UNSAT | 34.61 | 7599303 | VERIFIED | 17.26 | 59.6 |
| m5p5 | m5p5_12 | set [1, 9, 11, 13, 18] b137 | [] | 43604 | 427569 | UNSAT | 1133.5 | 75851198 | VERIFIED | 418.72 | 1558.2 |
| m5p5 | m5p5_13 | set [2, 6, 15, 18, 22] b137 | [0, 2] | 44754 | 432259 | UNSAT | 8.7 | 3982986 | VERIFIED | 5.41 | 20.3 |
| m5p5 | m5p5_14 | set [1, 2, 7, 8, 17] b137 | [1, 2] | 44786 | 432061 | UNSAT | 19.66 | 5649111 | VERIFIED | 9.49 | 35.2 |
| m5p5 | m5p5_15 | set [1, 11, 13, 14, 16] b137 | [1, 2] | 44670 | 432093 | UNSAT | 6.28 | 3356061 | VERIFIED | 5.27 | 16.6 |
| m5p5 | m5p5_16 | set [2, 3, 11, 13, 19] b137 | [1, 2] | 44645 | 431913 | UNSAT | 6.02 | 3506500 | VERIFIED | 4.41 | 15.7 |
| m5p5 | m5p5_17 | set [2, 6, 13, 15, 21] b137 | [0] | 43871 | 429044 | UNSAT | 22.1 | 4783758 | VERIFIED | 5.81 | 33.1 |
| m5p5 | m5p5_18 | set [1, 6, 15, 16, 20] b137 | [0, 2] | 44779 | 432439 | UNSAT | 7.44 | 2167367 | VERIFIED | 3.06 | 14.2 |
| m5p5 | m5p5_19 | set [2, 6, 15, 20, 22] b137 | [0, 2] | 44754 | 432259 | UNSAT | 11.83 | 3423967 | VERIFIED | 4.91 | 20.4 |
| route | route_00 | freed [2, 4, 5] plant 19 | [] | 12555 | 48408 | UNSAT | 0.01 | 140847 | VERIFIED | 0.36 | 1.2 |
| route | route_01 | freed [4, 5] plant 17 | [] | 7371 | 25644 | UNSAT | 0.0 | 149336 | VERIFIED | 0.32 | 1.0 |
| route | route_02 | freed [7, 8, 13] plant 12 | [] | 12555 | 48408 | UNSAT | 0.01 | 121414 | VERIFIED | 0.4 | 1.3 |
| route | route_03 | freed [9, 13, 16] plant 16 | [] | 12555 | 48408 | UNSAT | 0.02 | 127883 | VERIFIED | 0.75 | 2.1 |
| route | route_04 | freed [2, 4, 9] plant 14 | [] | 12555 | 48408 | UNSAT | 0.02 | 120915 | VERIFIED | 0.72 | 2.3 |
| route | route_05 | freed [2, 4, 5] plant 13 | [] | 12555 | 48408 | UNSAT | 0.02 | 124066 | VERIFIED | 0.62 | 2.0 |
| route | route_06 | freed [3, 6] plant 19 | [] | 7371 | 25644 | UNSAT | 0.0 | 119363 | VERIFIED | 0.51 | 1.7 |
| route | route_07 | freed [1, 5, 19] plant 17 | [] | 12555 | 48408 | UNSAT | 0.02 | 123075 | VERIFIED | 0.66 | 2.2 |
| route | route_08 | freed [7, 15, 20] plant 9 | [] | 12555 | 48408 | UNSAT | 0.04 | 124518 | VERIFIED | 0.67 | 2.0 |
| route | route_09 | freed [1, 3, 21] plant 14 | [] | 12555 | 48408 | UNSAT | 0.03 | 125479 | VERIFIED | 0.72 | 2.1 |
| route | route_10 | freed [3, 9, 14] plant 11 | [] | 12555 | 48408 | UNSAT | 0.02 | 122054 | VERIFIED | 0.67 | 2.1 |
| route | route_11 | freed [5, 6, 21] plant 15 | [] | 12555 | 48408 | UNSAT | 0.03 | 122495 | VERIFIED | 0.75 | 2.2 |
| route | route_12 | freed [2, 4, 13] plant 12 | [] | 12555 | 48408 | UNSAT | 0.02 | 121666 | VERIFIED | 0.66 | 2.1 |
| route | route_13 | freed [4, 21] plant 3 | [] | 7371 | 25644 | UNSAT | 0.0 | 127535 | VERIFIED | 0.55 | 1.6 |
| route | route_14 | freed [1, 17] plant 15 | [] | 7371 | 25644 | UNSAT | 0.0 | 172616 | VERIFIED | 0.56 | 1.5 |
| route | route_15 | freed [4, 11, 18] plant 12 | [] | 12555 | 48408 | UNSAT | 0.02 | 123852 | VERIFIED | 0.64 | 2.0 |
| route | route_16 | freed [4, 11, 17] plant 19 | [] | 12555 | 48408 | UNSAT | 0.03 | 124350 | VERIFIED | 0.68 | 2.0 |
| route | route_17 | freed [5, 18, 19] plant 5 | [] | 12555 | 48408 | UNSAT | 0.03 | 124331 | VERIFIED | 0.69 | 2.1 |
| route | route_18 | freed [2, 4, 18] plant 17 | [] | 12555 | 48408 | UNSAT | 0.02 | 122369 | VERIFIED | 0.71 | 2.1 |
| route | route_19 | freed [1, 3, 17] plant 16 | [] | 12555 | 48408 | UNSAT | 0.02 | 124786 | VERIFIED | 0.63 | 2.0 |
| cyclic | cyclic_00 | lad_F5_s153 free F0,F2,O1,O2 b150 | - | 138377 | 560960 | UNSAT | 79.21 | 15880602 | VERIFIED | 105.83 | 193.5 |
| cyclic | cyclic_01 | lad_F5_s153 free F0,F1,F3,O3 b150 | - | 138377 | 560996 | UNSAT | 1.12 | 5613475 | VERIFIED | 5.79 | 17.1 |
| cyclic | cyclic_02 | lad_F5_s153 free F0,F3,O3,O4 b150 | - | 138377 | 560960 | UNSAT | 2.04 | 5686786 | VERIFIED | 7.2 | 19.0 |
| cyclic | cyclic_03 | lad_F5_s153 free F0,F1,O3,O4 b150 | - | 138377 | 560960 | UNSAT | 1.87 | 5656785 | VERIFIED | 6.76 | 18.7 |
| cyclic | cyclic_04 | lad_F5_s153 free F0,F1,F4,O5 b150 | - | 138377 | 560996 | UNSAT | 0.26 | 1191069 | VERIFIED | 4.35 | 14.9 |
| cyclic | cyclic_05 | lad_F5_s153 free F0,F1,O1,O3 b150 | - | 138377 | 560960 | UNSAT | 5.08 | 5436018 | VERIFIED | 10.59 | 25.6 |
| cyclic | cyclic_06 | lad_F5_s153 free F0,F3,F4,O2 b150 | - | 138377 | 560996 | UNSAT | 7.26 | 5416949 | VERIFIED | 11.5 | 28.4 |
| cyclic | cyclic_07 | lad_F5_s153 free F0,F1,F3,O4 b150 | - | 138377 | 560996 | UNSAT | 1.55 | 5484078 | VERIFIED | 5.96 | 17.2 |
| cyclic | cyclic_08 | lad_F5_s153 free F0,F2,O0,O1 b150 | - | 138377 | 560960 | UNSAT | 64.77 | 12589655 | VERIFIED | 60.14 | 134.4 |
| cyclic | cyclic_09 | lad_F5_s153 free F0,F2,F4,O4 b150 | - | 138377 | 560996 | UNSAT | 0.79 | 1205370 | VERIFIED | 4.63 | 15.1 |
| cyclic | cyclic_10 | lad_F5_s153 free F0,F1,O2,O5 b150 | - | 138377 | 560960 | UNSAT | 2.37 | 5335225 | VERIFIED | 8.09 | 19.8 |
| cyclic | cyclic_11 | lad_F5_s153 free F0,F2,O1,O4 b150 | - | 138377 | 560960 | UNSAT | 3.03 | 5035671 | VERIFIED | 8.18 | 20.6 |
| cyclic | cyclic_12 | lad_F5_s153 free F0,F3,F4,O5 b150 | - | 138377 | 560996 | UNSAT | 0.52 | 1043819 | VERIFIED | 4.27 | 14.3 |
| cyclic | cyclic_13 | lad_F5_s153 free F0,F1,O1,O2 b150 | - | 138377 | 560960 | UNSAT | 93.18 | 15990831 | VERIFIED | 114.7 | 217.2 |
| cyclic | cyclic_14 | lad_F5_s153 free F0,F1,O0,O5 b150 | - | 138377 | 560960 | UNSAT | 3.19 | 5341908 | VERIFIED | 7.92 | 21.8 |
| cyclic | cyclic_15 | lad_F5_s153 free F0,F2,O3,O5 b150 | - | 138377 | 560960 | UNSAT | 0.45 | 1085781 | VERIFIED | 4.67 | 15.6 |
| cyclic | cyclic_16 | lad_F5_s153 free F0,F2,O3,O4 b150 | - | 138377 | 560960 | UNSAT | 2.23 | 5664457 | VERIFIED | 9.5 | 23.2 |
| cyclic | cyclic_17 | lad_F5_s153 free F0,F3,O2,O5 b150 | - | 138377 | 560960 | UNSAT | 2.82 | 6710300 | VERIFIED | 11.31 | 24.4 |
| cyclic | cyclic_18 | lad_F5_s153 free F0,F1,O4,O5 b150 | - | 138377 | 560960 | UNSAT | 7.96 | 5558248 | VERIFIED | 13.13 | 34.0 |
| cyclic | cyclic_19 | lad_F5_s153 free F0,F2,F4,O0 b150 | - | 138377 | 560996 | UNSAT | 2.68 | 5580204 | VERIFIED | 8.19 | 23.2 |
| symk2 | symk2_00 | pairs 6,11;7,19 b137 | - | - | - | TIMEOUT | - | - | - | - | 3600.3 |
| symk2 | symk2_01 | pairs 7,19;13,15 b137 | - | 61244 | 600524 | UNSAT | 1229.64 | 53248751 | VERIFIED | 317.7 | 1560.1 |
| symk2 | symk2_02 | pairs 6,11;14,16 b137 | - | 61470 | 600972 | UNSAT | 1140.37 | 51057358 | VERIFIED | 284.04 | 1435.6 |

### Summary

| family | description | sampled | solver UNSAT | proofs VERIFIED | TIMEOUT (no verdict) | median solve s | max solve s | median check s | max check s | total proof MB |
|---|---|---|---|---|---|---|---|---|---|---|
| m4 | mod-3, 4-product rebuild of the 138, budget 137 (gf3lns_span + span restriction) | 20 | 20 | 20 | 0 | 1.19 | 3.26 | 1.33 | 2.78 | 25.3 |
| m5 | mod-3, 5-product rebuild of the 138, budget 137 (gf3lns_span + span restriction) | 20 | 20 | 20 | 0 | 11.66 | 72.1 | 7.33 | 44.42 | 107.8 |
| m5p5 | mod-5, 5-product rebuild of the 138 (ours138_mod5), budget 137 (gfplns_span p=5 + span restriction) | 20 | 20 | 20 | 0 | 25.14 | 1441.54 | 10.18 | 1074.8 | 365.3 |
| route | route-exact first step: Smirnov aligned minus 2-3 products, one 138 product planted, budget 999 (gf3lns_span + spans) | 20 | 20 | 20 | 0 | 0.02 | 0.04 | 0.66 | 0.75 | 2.6 |
| cyclic | Z3-cyclic symmetric descent instances (cyc3sat: planted BILR start, freed generators, budget support-3) | 20 | 20 | 20 | 0 | 2.53 | 93.18 | 8.13 | 114.7 | 121.5 |
| symk2 | scaled-mirror symmetric k=2, p=5, budget 137 (gfpbbsym, FREEW unset) | 3 | 2 | 2 | 1 | 1185.01 | 1229.64 | 300.87 | 317.7 | 104.3 |

**Fraction of sampled certificates independently verified: 102/103 = 0.990** (the remaining 1 gave no solver verdict within the wall limit and are reported as *not verified*, not as failures: no proof was ever rejected).  Every checked proof was accepted by drat-trim (`s VERIFIED`); no `s NOT VERIFIED` occurred on an uncorrupted proof.

Checker rejections of genuine proofs: 0.

## Part 2 — cube-and-conquer

Split: the first freed product (in the encoder's symmetry-broken order, i.e. the freed product whose U factor has the earliest first nonzero entry) is given a fixed 3×3 nonzero pattern of its U factor; the 511 nonzero patterns are the cubes, run as unit clauses on the encoder's own 'U entry nonzero' literals (located structurally and asserted in `code/ccworker.py`).  Each cube is a separate process with a hard 1200 s wall; a kill is recorded as TIMEOUT (open), never as UNSAT.  Cubes are ordered by number of nonzeros, then mask.  Workers: 3.

### Gate C — the cube split must recover the known improvement

Instance: `control_flip.txt` (the 138 with one support-raising flip applied; support 142, differs from the 138 in products 6 and 15), freed set [5, 6, 7, 15, 17, 18, 22], budget 141, mod 3 — the earlier phase-2 gate C instance.  Cubes run before the first SAT cube: 46 ({'UNSAT': 36, 'TIMEOUT': 9, 'SAT': 1}).  SAT cube: pattern `111000000` in 379.7 s, model support 141, independently valid mod 3 = True (file `hit_gate_flip7_111000000_s141.txt`).  → **PASS**.

Observation from the gate: cubes by (U[0] of the pattern, status): {('0', 'UNSAT'): 36, ('1', 'TIMEOUT'): 9, ('1', 'SAT'): 1}; max solver time among UNSAT gate cubes 2.3 s.  Interpretation (not a computed fact): the fixed products appear to leave a residual that needs an A[0,0] term, so some freed product must have U[0] ≠ 0 and the ordering constraint puts it first, which is why U[0]=0 cubes are refuted at once while U[0]≠0 cubes are hard.  Cube `100000000` (also consistent with the known 138, whose products 7 = `111000000` and 15 = `100000000` are tied at first-nonzero index 0) timed out at 1200 s; cube `111000000` was SAT.

### (i) The six 7-product neighbourhoods of the 138, budget 137, mod 3

Run: `code/ccdriver2.py`, cases round-robin (cube i of every case before cube i+1), 3 workers, 1200 s per cube, planned budget 8.0 h wall; actually stopped after 3.46 h (stopped by lead (driver killed); partial pass) with 74 of 3066 cubes done.  Observed throughput 21.4 cubes/h (3 workers; 30 of the 74 cubes hit the 1200 s wall), i.e. one complete pass over the six cases would need about **143 h** on this machine at this granularity — far beyond the budget, so no case could close; the per-case counts below are a partial pass and are reported as such.

| case (freed products) | restricted slots | cubes total | cubes run | UNSAT (closed) | TIMEOUT (open) | not run | verdict | solver s in UNSAT cubes (max) | wall h |
|---|---|---|---|---|---|---|---|---|---|
| [0, 2, 3, 8, 16, 18, 21] | [] | 511 | 13 | 7 | 6 | 498 | open | 2.1 | 2.0 |
| [1, 3, 7, 9, 11, 12, 21] | [] | 511 | 13 | 9 | 4 | 498 | open | 2.2 | 1.34 |
| [2, 3, 5, 8, 10, 14, 16] | [] | 511 | 12 | 7 | 5 | 499 | open | 2.2 | 1.67 |
| [3, 5, 8, 10, 14, 16, 22] | [] | 511 | 12 | 6 | 6 | 499 | open | 2.1 | 2.0 |
| [3, 5, 8, 14, 16, 20, 22] | [1] | 511 | 12 | 6 | 6 | 499 | open | 1.8 | 2.0 |
| [3, 7, 10, 12, 15, 21, 22] | [2] | 511 | 12 | 9 | 3 | 499 | open | 2.1 | 1.01 |

Across the six cases: 74 cubes run, 44 UNSAT, 30 TIMEOUT, 0 SAT; 10.0 CPU-h.  cubes by (U[0] of the pattern, status): {('1', 'TIMEOUT'): 20, ('0', 'UNSAT'): 44, ('0', 'TIMEOUT'): 10}.

### (ii) The open symmetric k=2 p=5 cases

**Not run.** The pass over (i) consumed the available time at 21.4 cubes/h; the 23 open specs (derived from `sym_k2__symk2.jsonl`: no UNSAT at budget 137 with FREEW unset; the task text says 24, the log gives 23) are listed in `cubes/cases.json` with the same split ready to run.

## Claims

1. **Proof checking.** 102 of 103 sampled UNSAT certificates (99.0%) are now backed by DRAT proofs accepted by drat-trim; both pre-registered gates passed (Gate A: SAT instance → SAT, trace not accepted as a proof; Gate B: core-lemma deletion rejected on every instance with a non-trivial core).  No proof was rejected.  The checked families cover the mod-3 m=4 exhaustive sweep, the mod-3 m=5 and mod-5 m=5 sweeps, the route-exact first step, the cyclic descent and the symmetric k=2 cases; the sample is 103 of 32352 archived certificates, so this is a spot check of the solver/encoder pipeline, not a re-proof of every instance.
2. **Cube-and-conquer, 7-product neighbourhoods.** Gate C passed (the known improvement is recovered by the split).  0 of the 6 cases were closed (all 511 cubes UNSAT); the rest remain **open** — TIMEOUT cubes are never counted as UNSAT.  No cube was SAT: no scheme with support ≤ 137 was found.

> Correction (3 November 2026). The parenthesis states the condition for closing a case, not a result: a case is closed only when all 511 of its cubes are UNSAT. In this phase 74 cubes ran (44 UNSAT, 30 TIMEOUT, none SAT; see the table of Part 2), so no case was closed. <!-- correction fccd2d22-cubes -->

3. **No scheme at or below support 137 was found** in any part of this track (0 SAT cubes outside the gates; all SAT models in the gates have support ≥ 138).

## Caveats and deviations

- The symmetric k=2 proof instances are slow with proof logging (the two that finished needed ~1200 s solve + ~300 s check); `symk2_00` hit the 3600 s per-instance wall in the main run and is reported as TIMEOUT / not verified.
- `phase2/logs/sym_k2__specs.json` named in the task is not in the archive; the open symmetric cases were derived from `sym_k2__symk2.jsonl` (23 open specs, not 24 as stated in the task) and `specs.json` from the phase-2 run folder on this machine; `control_flip.txt` was taken from the phase-2 `nbhd_24h` run folder on this machine (identical role to the archive's gate C instance).
- Cube order: the first cube run (`ccdriver.py`) processed the gate case and was stopped after the SAT cube; the six open cases were then run round-robin (`ccdriver2.py`) so that all six receive equal coverage within the time budget — this changes only the order in which pre-registered cubes are run, not the cubes, limits or the UNSAT criterion.  The round-robin pass was stopped early on the lead's instruction once the throughput made it clear no case could close; the symmetric k=2 cases (ii) were not started.
- Proof sizes are those of CaDiCaL's binary DRAT; drat-trim was run in default (backward) mode with a 7200 s limit; checks with no verdict: 0.
- The proof-logging run and the cube runs shared the 8-core machine with two other tracks; all times are wall-clock under that load.

## Compute
Proof study 4.0 process-hours (3 concurrent), Gate B 0.29 h, cube-and-conquer 13.2 process-hours (gate 3.1 h + six cases 10.0 h); total 17.5 process-hours.


## Files
- `proofs/specs.jsonl`, `proofs/sample_seed.json` — the seeded sample; `proofs/log.jsonl` — per-instance records; `proofs/gateB_corrupt.jsonl` — Gate B; `proofs/*.cnf`, `proofs/*.drat` — the checked CNF/proof pairs; `cubes/cases.json`, `cubes/cubes.jsonl`, `cubes/status*.json`, `cubes/hit_*.txt` — cube-and-conquer; `code/` — all scripts; `drat-trim/drat-trim.c` (patched) and the binary.
