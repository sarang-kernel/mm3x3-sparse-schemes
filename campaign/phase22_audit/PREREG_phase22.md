# Phase 22 pre-registration: an audit of the earlier phases' UNSAT answers in the six-product rebuild of R

Draft 3, 23 December 2026. Changes from draft 1 answer the reviews of round 1 (Section 10), and changes from draft 2
answer round 2 (Section 11).

Disclosure. Draft 2 said that it was written before any row of the sample was solved. That is not true of draft 2's
rehearsals: rehearsal A (Section 8) included four sample rows and rehearsal B one, chosen by me while preparing the
rehearsal, before the pin. Two of them ended checked (1,2,6,7,14,18 and 0,1,6,10,14,15); the other three were stopped
unfinished when round 2 pointed this out. The sample itself was fixed by the salted hash before any of this, and no
choice in this draft depends on those two results. The pinned run solves all 861 rows again from an empty folder, and
the rehearsal results are reported in the rehearsal record but not counted. Rehearsals from draft 3 on use only
population rows outside the sample (hash = 1 mod 50).

## 1. Question and statement licensed

The six-product rebuild of R (Phases 13, 16, 17, 20 and 21) decides 50,601 orbit representatives. 47,268 of them are
decided UNSAT by one SAT solver's answer that the pattern enumeration has no admissible pattern, with no proof (tier
(i)). Phase 21's Section 7 audited a 2 % hash sample of Phase 21's own 3,862 UNSAT rows (69 rows, all checked). The
other 43,406 UNSAT rows, decided in Phases 13, 16 and 20, were never audited.

This phase re-solves a pre-declared hash sample of those 43,406 rows on the pattern formula alone, with CaDiCaL 3.1.0
emitting an LRAT proof, and checks every proof with lrat-check. A complete run licenses exactly this statement:

> Of n = 861 sampled UNSAT rows of Phases 13, 16 and 20, c were confirmed UNSAT by an independently checked proof of the
> encoded formula that the original solver answered (up to clauses that it implies), s contradicted the original
> answer (a model of that formula, listed), and the rest ended without a checked proof (listed, with the reason).

The primary bound is the one-sided 95 % Clopper–Pearson upper bound on the rate of false UNSAT answers among the 43,406
rows, with x = n − c over all n rows (every row without a checked proof counts as false), treating the hash as a
uniform random selection of orbit representatives, independent of correctness (the bound is binomial, slightly
conservative against the hypergeometric for N = 43,406; its unit is the orbit representative). With x = 0 it is 0.347 %. The same bound is reported per source (Q3 n = 250: 1.19 %; E16 n = 428: 0.70 %;
E20 n = 183: 1.62 % at x = 0), each at 95 % separately (not simultaneous), and the counts by group of strata (27–36,
37–38, 39–42), without bounds; no bound is stated for a group of strata or a single stratum. No pooled bound with Phase
21's audit is stated. Rows confirmed with a checked proof move from tier (i) to tier (i′), "the solver's answer
confirmed by a checked proof of the encoded formula"; the proof checks the CNF formula, not the encoding of the problem
or the soundness of its lex symmetry breaking, which rest on the controls of Phases 13 to 21. Nothing else about tier
(i) changes, and no statement about an unsampled row is made except through the bound. The audit bounds an error rate;
it does not make the unsampled answers proofs.

## 2. Population

Every orbit representative F of a freed sextuple of R (strata s = 27 to 42) whose deciding row, by the rules of
summarize20.phase20_entries and summarize21.entries21 (the combined Phase 16/17 row first, then the credited Phase 13
Q3 snapshot row, then a Phase 20 row), has status UNSAT, is not trivial and has no certificate cores (an UNSAT row
closed with cores is tier (ii) or (iii) and is not audited). Phase 21's rows are excluded. Built by `collect22.py`:
43,406 rows, by source Q3 13,704, E16 20,551, E20 9,151 (draft 1 gave 9,704 and 24,551 by an addition error; the
per-stratum counts in `sample22.json` are the record), equal to 47,268 − 3,862. Excluded as cored: 0 (every E16 and
E20 row records cores = 0; Phase 13 had no cores). The budget of each row is read from its own record (E16, E20) or
from the header of the Q3 snapshot (scheme R, budget 137); rows at another budget are excluded (none: the budget-138
folder E20_TC holds only SOLVED positive controls). By folder: Q3 13,704; E16_T 8,083, E16_S30 to S36 12,467, E16_XT 1;
E20_S37 4,956, E20_S38 4,185, E20_CAL 10. All rows use scheme R and budget 137, and `audit22.py` refuses a sample row
at another budget.

## 3. Sample

F is in the sample when int(sha256("phase22:" + key(F)), 16) mod 50 = 0, where key(F) is the comma-joined sorted
indices. The salt differs from Phase 21's selection (unsalted key), so the two samples are independent in the sense that the populations are disjoint and the salt prevents reusing Phase 21's selection rule;
of the 861 rows, 21 also satisfy the unsalted rule (17.2 expected). n = 861 (Q3 250,
E16 428, E20 183; expected 274, 411, 183: z = −1.5, +0.8, 0.0). By group of strata: 27–36: 551, 37–38: 271, 39–42: 39.
Exact binomial tails at p = 1/50: Q3 P(X ≤ 250) = 0.074, E16 P(X ≥ 428) = 0.21. The sample file `sample22.json` and
its SHA-256 are pinned (with the disclosure above about the rehearsal rows).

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
- kept proofs: for the 27 sample rows with int(sha256("phase22-keep:" + key), 16) mod 20 = 0 (a salt independent of
  the sample's; 43 expected, a chance shortfall: the rate over all sextuples is 0.0503), a zstd copy of the checked
  proof is kept with its SHA-256 (a zstd failure raises an alert); every DIMACS file is kept gzip-compressed;
- additions of round 2 (`audit22.py`, version 2.1): the tool SHA-256s are pinned in the code, not only against the
  run's own self-test; test variables (P21_LIMITS, P22_CAP_H, P22_CONTROLS, P22_CONTROLS_FILE, P22_SAMPLE, P22_PROOFS,
  P21_TOOLS, P21_CORES, P21_OURS, P21_POLL and the other P21 path variables) are refused when the folder is the pinned
  `cert/`; the pool refuses to start while `cert/POOL_HALT` exists or while the records hold a halting outcome; a
  second lock on the proof folder; a wall deadline of 3 times the CPU limit for every step (build and decode 2 h,
  digest 4 h CPU); a partial last record is moved aside with an alert before the records are read; each attempt
  starts in an emptied folder; each record carries the limits in force, the cap, the steps' nice value (19) and the
  number of controls. `run22.sh` (pinned) writes `pool_limit` = 40 and `END`, runs the self-test once and starts the
  pool detached at nice 19.

## 5. Formula identity

The original UNSAT answer was given by the first solve of the pattern enumeration, before any no-good was added, on
`cnf_x(..., lex=True, redundant=True)` (Phase 13's
`r14x.enumerate_patterns`; for E16 and E20 rows the cegar child of `core_nogoods.py`, which adds no core clause to a row
that ends with cores = 0). The audited formula drops the redundant clauses. These are implied by the
others (for each cover cell, the clause over the z variables and the clauses not-z or y give the clause over the y
variables), so the two formulas have the same models: a checked proof of the audited formula certifies the original
answer, and a model of it contradicts the original answer, which makes a sat outcome a real discrepancy whatever the
decoding says. `subset22.py` checks, for every checked row,
that the audited clauses (literals sorted) are a sub-multiset of the original formula's and that the kept DIMACS file has
the audited clause digest. A subset that is UNSAT makes every superset UNSAT, so a checked proof of the audited formula
certifies the original answer. `subset22.py` also checks that the gunzipped DIMACS file has the SHA-256 recorded by the builder. A row that fails is
counted as not checked and reported as a construction fault, not as a false answer. (Example: the Phase 21 control
F = 0,7,9,12,19,20 gives 34,864 audited clauses, all among the original 34,978.) The check rebuilds the original
formula with today's code, so the link to the original runs is the code digest: `r14x.py` has SHA-256 0439f9ec… in
the Phase 13 copy and in the pins of Phases 16, 17, 20 and 21, and `summarize22.py` rejects a subset record made with
any other `r14x.py`; the composite code SHA-256 in the Q3 snapshot header is feadfa51…; `core_nogoods.py` is 922bc3cc… in
Phases 14 and 17. There is no environment record for Phase 13 (pysat in `satlib`, hash a972d29d…, the same in the
records of Phases 16 and 21). The originals' formula digests were not recorded, so no byte-level comparison with the
original runs is possible.

## 6. Outcomes, rules and summary

- checked: UNSAT, proof verified, subset check passed. sat: the audited formula is satisfiable, which contradicts the
  original answer (the model is checked and decoded; a sat outcome is a discrepancy whatever `model_ok` and the decoded
  verdict say; `model_ok` false would point to a solver fault). rejected: rejected at both attempts. subset_failed: a
  construction fault. open: limit, crash, disk, cap, halt, rejected at attempt 1 with no second attempt, or not run.
  Every outcome other than checked counts as false in the bound; only sat counts as a contradicted answer.
- A rejected proof at the first attempt is solved and checked again in the tail pass before it is called a discrepancy;
  two rows rejected at their final attempt, or a rejected control, halt the pool (cert21's rule).
- A sat row is reported with its decoded pattern, and the paper's tier (i) statement for its group of strata is
  withdrawn until that set is decided again (`summarize22.py` writes the withdrawal into the paper's text).
- `summarize22.py` writes `RESULT_phase22.json` and the paper's macros `numbers22.tex` from the records alone, with the
  bound of Section 1.

## 7. Resources

k999 (shared), every step at nice 19; pool limit W = 40 (the proof reservations allow 40 main-pass rows at once), so
at most 41 of our processes. Cap 600 CPU-h for everything this phase runs: a row starts only if used + 15 h ≤ 600 h,
a tail-pass row only if used + 30 h ≤ 600 h; and at 600 h running rows are killed (outcome cap, counted open).
Sizes: GB in this document means GiB (2^30 bytes). Projection from Phase 21's audit (mean 0.46 CPU-h per
row): about 400 CPU-h, about 10 h wall. If the cap is reached, the rows not started are recorded with outcome cap.

## 8. Controls

(a) the tool SHA-256s pinned in `audit22.py`, and cert21's tool self-test, run into this phase's `cert/` (a proof verified; a corrupted and a truncated proof
rejected; a satisfiable formula answered SAT). (b) Three rows of Phase 21's audit (all from strata 39), run first as controls: no sample row starts until all three
have ended checked with the DIMACS SHA-256 and the proof SHA-256 that Phase 21 recorded; a control that differs or ends
otherwise halts the pool. The controls test reproducibility of the builder, solver and checker, not the mapping of each
source to its formula. (Round 1 asked for three controls per source; no row of Q3, E16 or E20 has a recorded proof,
so per-source controls with known answers do not exist. The source-specific risk, a different formula, is covered by
the subset check of Section 5 on every row.) (c) Rehearsals on scratch folders before the pin (23 Dec): A (draft 2) reproduced the three controls byte for byte;
B (draft 2) ended limit at a forced 30 s solve limit and then checked in the tail pass; for draft 3, on rows outside
the sample: C, the controls and three population rows (one kept-proof row; the sample must wait for the controls); D,
an existing POOL_HALT refuses the start; E, a control with a wrong expected proof SHA-256 halts the pool, and a
restart is refused; F, a cap of 1 h keeps every row from starting and they are recorded as cap; G, a test variable
on the pinned folder is refused. Results in `REHEARSAL_phase22.md`.

## 9. Recording

Ledger entries for the pin (the SHA-256 of `pinned22.sha256`, which lists `audit22.py`, `subset22.py`,
`summarize22.py`, `collect22.py`, `sample22.json`, `controls22.json` and `run22.sh`, together with the SHA-256 of
this file, which is kept in the repository at campaign/phase22_audit/) and for the result. `RESULT_phase22.md` is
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

## 11. Changes from draft 2 (review round 2: A 7/10, B 7/10, C 7.5/10, all GO WITH CHANGES)

- Disclosure of the rehearsal rows solved before the pin (top); later rehearsals use non-sample rows.
- Halt persistence, pinned tool SHA-256s, refusal of test variables, `run22.sh` pinned (A, blocking).
- Pin regenerated with every file named in Section 9 (A, B, C, blocking).
- Budget read per row and enforced; population by folder (C, blocking).
- Outcome classes split (sat, rejected, subset_failed, open); the paper's text generated per class; withdrawal written
  (B, blocking); subset records tied to the pinned `r14x.py` (B, blocking); the equivalence of the audited and original
  formulas stated (C).
- Wording of the licensed statement and tier (i′); statistical assumptions; bounds not simultaneous; no pooled bound;
  27 kept proofs (B).
- Controls gate the sample; wall deadline; partial-line repair; fresh attempt folders; proof-folder lock; zstd alert;
  DIMACS SHA-256 checked in `subset22.py`; tail-pass admission and GiB stated (A, C).
- Not changed: classify() lumps SIGKILL, SIGABRT and rc 0 as memory_or_failure; all are open and retried, so the bound
  is unaffected (A). No synthetic unit tests of the Phase 22 overrides beyond rehearsals C to G.
