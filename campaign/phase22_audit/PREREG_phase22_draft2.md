# Phase 22 pre-registration: an audit of the earlier phases' UNSAT answers in the six-product rebuild of R

Draft 2, 23 December 2026. Written before any row of the sample was solved; the rehearsal rows of Section 8 are not
in the sample's result. Changes from draft 1 answer the three reviews of round 1 (Section 10).

## 1. Question and statement licensed

The six-product rebuild of R (Phases 13, 16, 17, 20 and 21) decides 50,601 orbit representatives. 47,268 of them are
decided UNSAT by one SAT solver's answer that the pattern enumeration has no admissible pattern, with no proof (tier
(i)). Phase 21's Section 7 audited a 2 % hash sample of Phase 21's own 3,862 UNSAT rows (69 rows, all checked). The
other 43,406 UNSAT rows, decided in Phases 13, 16 and 20, were never audited.

This phase re-solves a pre-declared hash sample of those 43,406 rows on the pattern formula alone, with CaDiCaL 3.1.0
emitting an LRAT proof, and checks every proof with lrat-check. A complete run licenses exactly this statement:

> Of n = 861 sampled UNSAT rows of Phases 13, 16 and 20, c were confirmed UNSAT by an independently checked proof of a
> formula whose clauses are a subset of the formula that the original enumeration solved, d contradicted the original
> answer (listed), and u ended without a proof (listed, with the limit that ended each).

The primary bound is the one-sided 95 % Clopper–Pearson upper bound on the rate of false UNSAT answers among the 43,406
rows, with x = d + u over all n rows (every row without a proof counts as false), treating the hash as a uniform random
selection. With x = 0 it is 0.347 %. The same bound is reported per source (Q3 n = 250: 1.19 %; E16 n = 428: 0.70 %;
E20 n = 183: 1.62 % at x = 0) and the counts by group of strata (27–36, 37–38, 39–42). No bound is stated for a single
stratum. Rows confirmed with a checked proof move from tier (i) to tier (i′), "one-solver answer confirmed by a checked
proof"; nothing else about tier (i) changes, and no statement about an unsampled row is made except through the bound.

## 2. Population

Every orbit representative F of a freed sextuple of R (strata s = 27 to 42) whose deciding row, by the rules of
summarize20.phase20_entries and summarize21.entries21 (the combined Phase 16/17 row first, then the credited Phase 13
Q3 snapshot row, then a Phase 20 row), has status UNSAT, is not trivial and has no certificate cores (an UNSAT row
closed with cores is tier (ii) or (iii) and is not audited). Phase 21's rows are excluded. Built by `collect22.py`:
43,406 rows, by source Q3 13,704, E16 20,551, E20 9,151 (draft 1 gave 9,704 and 24,551 by an addition error; the
per-stratum counts in `sample22.json` are the record), equal to 47,268 − 3,862. Excluded as cored: 0 (every E16 and
E20 row records cores = 0; Phase 13 had no cores). All rows use scheme R and budget 137.

## 3. Sample

F is in the sample when int(sha256("phase22:" + key(F)), 16) mod 50 = 0, where key(F) is the comma-joined sorted
indices. The salt differs from Phase 21's selection (unsalted key), so the two samples are independent. n = 861 (Q3 250,
E16 428, E20 183; expected 274, 411, 183: z = −1.5, +0.8, 0.0). By group of strata: 27–36: 551, 37–38: 271, 39–42: 39.
The sample file `sample22.json` and its SHA-256 are pinned before any sampled row is solved.

## 4. Instrument

`audit22.py` (version 2) runs Phase 21's pinned certification pool, `cert21.py` class `Pool`, unchanged, and replaces only
its job source, its cap and its pin check (draft 1's own `multiprocessing.Pool` runner is withdrawn: round 1 found it
had no process-group cleanup, no disk or proof-size control and no retry). Each row runs as Phase 21's audit rows ran:

- build: `cert21.py xcore_build` in mode audit, the pattern formula `r14x.cnf_x(masks(R), F, 137, lex=True,
  redundant=False)`, clause digest and DIMACS read-back checked (phase21_cores code SHA-256 07bd5d96…);
- solve: `cadical --lrat=true --binary=false -q` (rel-3.1.0, SHA-256 a00b12a1…); check: `lrat-check` (drat-trim commit
  2e3b2dc0, SHA-256 24a56122…); digest: `sha256sum` of the proof; verdicts by cert21's `verified` and `rejected`;
- a satisfiable answer: the model is checked against the DIMACS file and decoded to a pattern, which is decided
  (`cert21.py xcore_decode`); any sat outcome halts the pool;
- process control (cert21's `Step`): one process per running step, its own session, nice 19, a parent-death signal,
  RLIMIT_CPU and RLIMIT_AS; the proof file watched against its limit and the step killed above it; at most 96 of our
  processes; admission by proof reservations (at most 4,000 GB reserved) and free space (1,000 GB floor, 750 GB kill);
  MemAvailable stop at 200 GiB; orphans of an earlier pool killed at start; one pool per folder (flock);
- limits: main pass 12 h solve, 3 h check CPU, 16 GiB, 100 GiB proof; a row whose first attempt ends limit, crash,
  disk or rejected gets one second attempt in the tail pass at 24 h, 6 h, 64 GiB, 300 GiB (at most 4 at once);
- records: `cert/xcert.jsonl`, one JSON line per attempt, fsync'd; each records the steps (return code, signal, CPU,
  wall, peak memory), the limits' pass, the proof size and SHA-256, the DIMACS SHA-256 and digests, host, nice, load,
  the SHA-256 of `pinned22.sha256` and of the sample, and the row's source and stratum;
- the pin: before the start and every hour, the tool SHA-256s against `cert/selftest.json`, the phase21_cores code
  SHA-256, every file of Phase 21's `pinned21.sha256` and every file of `pinned22.sha256`; a difference halts the pool;
- kept proofs: for the rows with int(sha256("phase22-keep:" + key), 16) mod 20 = 0 (a salt independent of the
  sample's), a zstd copy of the checked proof is kept with its SHA-256; every DIMACS file is kept gzip-compressed.

## 5. Formula identity

The original UNSAT answer was given by the pattern enumeration on `cnf_x(..., lex=True, redundant=True)` (Phase 13's
`r14x.enumerate_patterns`; for E16 and E20 rows the cegar child of `core_nogoods.py`, which adds no core clause to a row
that ends with cores = 0). The audited formula drops the redundant clauses. `subset22.py` checks, for every checked row,
that the audited clauses (literals sorted) are a sub-multiset of the original formula's and that the kept DIMACS file has
the audited clause digest. A subset that is UNSAT makes every superset UNSAT, so a checked proof of the audited formula
certifies the original answer. A row that fails this check is a discrepancy. (First instance, 23 Dec: F = 0,7,9,12,19,20
gives 34,864 audited clauses, all among the original 34,978.) The originals' formula digests were not recorded in Phases
13 to 20, so no byte-level comparison with the original runs is possible; the subset check replaces it.

## 6. Outcomes, rules and summary

- checked: UNSAT, proof verified, subset check passed. discrepancy: sat; rejected at the final attempt; or a failed
  subset check. open: limit, crash, disk, cap, or not run.
- A rejected proof at the first attempt is solved and checked again in the tail pass before it is called a discrepancy;
  two rows rejected at their final attempt, or a rejected control, halt the pool (cert21's rule).
- A discrepancy is reported with its row, and the paper's statement for its group of strata is withdrawn until that set
  is decided again.
- `summarize22.py` writes `RESULT_phase22.json` and the paper's macros `numbers22.tex` from the records alone, with the
  bound of Section 1.

## 7. Resources

k999 (shared), every step at nice 19; pool limit W = 40 (the proof reservations allow 40 main-pass rows at once), so
at most 41 of our processes. Cap 600 CPU-h for everything this phase runs: a row starts only if used + 15 h ≤ 600 h,
and at 600 h running rows are killed (outcome cap, counted open). Projection from Phase 21's audit (mean 0.46 CPU-h per
row): about 400 CPU-h, about 10 h wall. If the cap is reached, the rows not started are recorded with outcome cap.

## 8. Controls

(a) cert21's tool self-test, run into this phase's `cert/` (a proof verified; a corrupted and a truncated proof
rejected; a satisfiable formula answered SAT). (b) Three rows of Phase 21's audit, re-run first as controls: each must
end checked with the DIMACS SHA-256 and the proof SHA-256 that Phase 21 recorded; a control that differs or ends
otherwise halts the pool. (Round 1 asked for three controls per source; no row of Q3, E16 or E20 has a recorded proof,
so per-source controls with known answers do not exist. The source-specific risk, a different formula, is covered by
the subset check of Section 5 on every row.) (c) Rehearsals on a scratch folder before the pin (23 Dec): A, the three
controls and four sample rows (one of them a kept-proof row); B, one row with the main-pass solve limit forced to 30 s,
which must end limit and then checked in the tail pass. Results in `rh/REHEARSAL_phase22.md`.

## 9. Recording

Ledger entries for the pin (the SHA-256 of `pinned22.sha256`, which lists `audit22.py`, `subset22.py`,
`summarize22.py`, `collect22.py`, `sample22.json` and `controls22.json`) and for the result. `RESULT_phase22.md` is
written from `RESULT_phase22.json`. The paper's tier statement is updated only from the summary.

## 10. Changes from draft 1 (review round 1: A 5/10, B 6/10, C 5/10, all GO WITH CHANGES)

- Runner replaced by Phase 21's pinned pool (process groups, kills, signals, nice, parent-death signal, process count,
  proof and disk limits, memory watchdog, retry pass, fsync'd records, flock).
- classify(): cert21's own (SIGXCPU and kills as limits, checker verdicts by text and return code).
- Formula identity: the subset check of Section 5 on every row.
- Statistics: x = d + u over all n; per-source bounds; no per-stratum claim.
- Population counts corrected (Section 2); cored UNSAT rows excluded explicitly (none exist).
- SAT path: model checked, decoded and decided; a sat outcome halts the pool.
- Controls: see Section 8(b).
- Records: attempt, pass, limits, host, nice, load, pin and sample digests; kept proofs for a subset.
