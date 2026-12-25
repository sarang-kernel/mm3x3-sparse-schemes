# Phase 22 pre-registration: an audit of the earlier phases' UNSAT answers in the six-product rebuild of R

Draft 1, 22 December 2026. Written before any row of the sample was solved.

## 1. Question and statement licensed

The six-product rebuild of R (Phases 13, 16, 17, 20 and 21) decides 50,601 orbit representatives. 47,268 of them are
decided UNSAT by one SAT solver's answer on the pattern formula, with no proof. Phase 21's Section 7 audited a 2 % hash
sample of Phase 21's own 3,862 UNSAT rows (69 rows, all checked). The UNSAT rows of the earlier phases, 43,406 of them,
were never audited.

This phase re-solves a pre-declared hash sample of those 43,406 rows on the pattern formula alone, with CaDiCaL 3.1.0
emitting an LRAT proof, and checks every proof with lrat-check. A complete run licenses exactly this statement:

> Of n sampled UNSAT rows of Phases 13, 16 and 20, c were confirmed UNSAT with an independently checked proof, d gave a
> discrepancy (listed), and u ended undecided by a limit (listed).

If d = 0 and u = 0, the rate of false UNSAT answers among the 43,406 rows is below 3/n with 95 % confidence (the rule of
three; exact Clopper–Pearson bound reported alongside). Rows confirmed with a checked proof move from tier (i) to a new
tier (i′) "one-solver answer confirmed by a checked proof"; nothing else about tier (i) changes.

## 2. Population

Every orbit representative F of a freed sextuple of R (strata s = 27 to 42) whose deciding row, by the rules of
summarize20.phase20_entries and summarize21.entries21 (the combined Phase 16/17 row first, then the credited Phase 13 Q3
snapshot row, then a Phase 20 row), has status UNSAT and is not trivial. Phase 21's rows are excluded (audited in its
Section 7). Built by `collect22.py`: 43,406 rows (E16 24,551; E20 9,151; Q3 9,704 — Phase 17 has no UNSAT rows),
equal to 47,268 − 3,862, the counts of the final report (ledger 643/644). All rows use scheme R and budget 137 (headers of
the E16 and E20 folders and of the Q3 snapshot).

## 3. Sample

F is in the sample when int(sha256("phase22:" + key(F)), 16) mod 50 = 0, where key(F) is the comma-joined sorted
indices. The salt differs from Phase 21's selection, so the two samples are independent. This gives n = 861 rows
(Q3 250, E16 428, E20 183). The sample list and its SHA-256 are pinned before any sampled row is solved.

## 4. Instrument

`audit22.py`, per row: Phase 21's pinned builder `cert21.py xcore_build` in mode audit (the pattern formula
`r14x.cnf_x(masks(R), F, 137, lex=True, redundant=False)`, with the clause digest and DIMACS read-back checked; code
SHA-256 of phase21_cores 07bd5d96…); `cadical --lrat=true --binary=false -q` (rel-3.1.0, SHA-256 a00b12a1…);
`lrat-check` from the drat-trim repository (commit 2e3b2dc0, SHA-256 24a56122…). Verdicts by cert21's own `verified`
and `rejected` functions. Limits per row: build 2 h, solve 12 h, check 3 h CPU, 16 GiB memory, 100 GiB proof.

Controls before the sample runs: (a) cert21's tool self-test (a proof verified; a corrupted and a truncated proof
rejected; a satisfiable formula answered SAT); (b) a rehearsal on three rows that Phase 21 already certified, which must
reproduce Phase 21's DIMACS SHA-256 and give a verified proof. Both must pass.

## 5. Outcomes and rules

- checked: UNSAT, proof verified. rejected: UNSAT, proof rejected (proof kept). sat: CaDiCaL finds the formula
  satisfiable, a discrepancy (formula kept; the model is decoded and reported). construction: the builder's checks
  failed. limit, crash: undecided.
- Any rejected or sat row is a discrepancy: it is reported with its row, and the statement for its stratum in the paper
  is withdrawn until that set is decided again.
- limit or crash rows are retried once with doubled limits; rows still undecided are listed, and the bound of Section 1
  is computed on the decided rows only, with the undecided count stated.

## 6. Resources

k999 (shared), our processes at nice 19: W = 64 parallel jobs, each one process at a time, within the standing limit of
96 of our processes. Cap 600 CPU-h for the sample (projected 250–450 CPU-h from Phase 21's audit: median 16 min per row,
maximum 1.9 h); proofs on /ephemeral, deleted after checking. If the cap is reached, the run stops and the rows not
started are listed as not run; no other row is added.

## 7. Recording

Results in `results22.jsonl` (one line per row), a summary `RESULT_phase22.md`, and ledger entries for the pin and the
result. The paper's tier statement is updated only from the summary.
