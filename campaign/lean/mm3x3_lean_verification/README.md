# mm3x3 Lean re-verification

This is a Lean 4 package that re-checks the computational results of the study of sparse rank-23 schemes for 3 by 3
matrix multiplication.  It is separate from the research release and does not depend on it; the scheme files it needs
are copied into data_src/.  The methods, the results and the differences found are described in VERIFICATION_REPORT.md.

## Requirements

Lean 4.35.0 (fixed by lean-toolchain; the official release archive contains lean, lake and the CaDiCaL solver), and
Python 3 with python-sat, numpy and sympy for the drivers.  No Lean libraries outside the core distribution are used.

## Use

`lake build` compiles the library and the executable.  Compilation makes the Lean kernel check 405 theorems,
among them the validity of every scheme and the explicit equivalences; it takes about ten minutes, most of it in
Mm3x3Verify/Certificates.lean.  `python tools/run_all.py` then runs every check and writes results/summary.json, and
`python tools/build_report.py` rebuilds this file and the report from the results.  Set LEAN_BIN to the directory of
lake, lean and cadical if they are not on the path.

The executable `.lake/build/bin/mm3x3verify` has the commands transcription, schemes, provenance, bfs NAME P CAP,
f3orbit NAME THR TASKS, f3check NAME THR K, jacobian NAME, monomial A B, glcond A B and lrat CNF PROOF; each prints one
line of JSON per result.  Scheme names are those of data_src/MANIFEST.json.  Commands added after the report of 1 November
are described in the addenda: kruskal and orbits in ADDENDUM_2026-11-02.md, bfsdy and excbfs (flip components over
Z[1/2] and the excursion ladder) in ADDENDUM_2026-11-03.md.

## Layout

Mm3x3Verify/Basic.lean defines schemes and the Brent identities and proves that the identities imply correct matrix
products.  Canon.lean defines canonical forms and changes of basis.  Data.lean (generated) holds the schemes,
Certificates.lean (generated) the per-scheme theorems, Relations.lean the identities between files, Provenance.lean the
published Smirnov scheme and Equivalence.lean the symmetry witnesses.  Flip.lean, F3Orbit.lean and Algebra.lean are the
search and linear algebra programs, Lrat.lean the interface to the verified LRAT checker and Parse.lean the file readers.
Main.lean is the command-line driver.  tools/ holds the Python drivers, the reference values of the original study and
the unchanged copies of the original SAT encoder; results/ holds the outputs.

## Summary of results

| check | level | result |
|---|---|---|
| transcription of the source files | N | 70 files, 0 mismatches |
| validity, rank and support of every scheme | K | 70 of 70 |
| flip-graph components against bfsp.c | N | 93 of 93 agree |
| PGL3(F3)^3 orbit scans against Phase 8 | N | 5 of 5 agree |
| Jacobian ranks against Phase 8 | N | 4 of 4 agree |
| LRAT sample (48 UNSAT, 8 SAT controls) | C | 56 of 56 certified |
| LRAT full sweep of the 138 at budget 137 | C | 8,855 of 8,855 certified |
| main theorems rechecked by nanoda | K | 10 of 10 accepted |
| A and B equivalent (explicit witness) | K | proved; corrects the study |
| smirnov139_solution.json is the Lane A scheme | K | proved; corrects a file label |
