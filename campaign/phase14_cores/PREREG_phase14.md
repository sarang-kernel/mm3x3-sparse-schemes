# Phase 14 pre-registration: certificate-core no-goods, the open sets of Phase 13, and rebuilds of a library of patterns (21 November 2026)

Registered before any scored run of this phase. Results are appended to this campaign's records and never replace them.
The planning pilots named below were run before this text was written and are not results.

## 1. Background

Phase 13 (`campaign/phase13_patterns/PREREG_phase13.md`, pinned in ledger entry 579) decides pattern-level rebuilds of R
and of Smirnov's support-139 pattern: for a freed set of k products, every admissible pattern (supports of the other
products kept, freed products free or vanishing, support at most the budget, the necessary cell conditions met) is
enumerated with one no-good per pattern, up to a cap of 1,000, and each is decided exactly (R17 certificate, R17 moduli
test, pattern solver). In its question Q1 (R, k = 5, budget 137) four freed sets reached the cap with every enumerated
pattern refuted over every field ({3, 8, 9, 16, 22}, {3, 8, 11, 16, 22}, {3, 8, 14, 16, 22}, {3, 8, 16, 20, 22}; the first
after 1,629 s), so they are NOT_EXHAUSTED and leave the statement for k = 5 open.

**Core no-goods.** An R17 certificate cell reduces, on every solution of the binomial cells (cells with exactly two terms
and target value 0, or one term and target value 1), to a nonzero constant D = 0 or to D times a monomial = 0. Its proof
uses only (a) the cell itself with its set of terms and (b) the binomial cells whose rows enter, with nonzero
multipliers, the lattice combinations recorded for its terms (the `lam` of each step in `r17_decide.certificate`). Call
these cells the core. Any pattern in which every core cell has exactly the same set of terms (the same products
contribute to it) has the same binomial equations for these cells and the same reduction of the certificate cell: the
recorded combinations remain valid when other binomial rows are present, and the terms of the certificate cell that have
no recorded combination enter the reduced equation only as nonzero monomials (every coordinate of a present term is
nonzero), so the equation D = 0 or D times a monomial = 0 holds in the agreeing pattern whether or not those monomials
merge or become constants there. So when D = +-1 the agreeing pattern is infeasible over every field for the same
reason. The core no-good excludes all such patterns slot by slot: for the freed slots f (the freed
rows in the lexicographic order of the encoding) and core cells c, OR over (f, c) of [the term of slot f in cell c differs
from the refuted pattern]; kept products are fixed. A pattern with the same core terms in permuted slots is not
excluded by that clause and is met later with its own core (sound, not minimal). The method is sound if the R17
certificate is (it is the deciding step of Phase 13) and if the core cells are identified correctly. The second point
rests on the construction: `r17_decide.certificate` checks every recorded combination by exact integer arithmetic and
keeps only its nonzero multipliers, `core_nogoods.cert_cores` puts the cell of every row with a nonzero multiplier into
the core, and `core_nogoods.row_cells` rebuilds each binomial row from its cell and checks it and its right-hand side
against `r17_decide.binomial_data`. Controls k5 and k5b test the clause against the agreement rule, k5 shows on seven
sets that no admissible pattern is excluded without its core's certificate, and k7 that no core agrees with a known
feasible pattern; k3 and k6 are agreement checks of the same kind, and k6 records that they have little power against a
core that lacks a binomial cell (Section 3). No control, k7 included, has been shown to fail on a missing binomial cell.

**Pilots** (node; `campaign/phase14_cores/results/pilot`; not scored; sets chosen as stated, not by the rules below).
Core pilot (`pilot.jsonl`, 10 verification samples per core): each of the four SAT freed sets of R14 (k = 4) gave one
pattern, closed by one core of 4 cells; for {3, 8, 16, 22} Phase 13's Q0 had enumerated 16 patterns. The NOT_EXHAUSTED
set {3, 8, 9, 16, 22} of Q1 gave 7 patterns, closed by 7 cores of 4 cells each, in 48 s; 70 other admissible patterns
that agree with one of these cores each had the same certificate cell with D = +-1. The feasible pattern of control c1
gave no core (residual). 40 R k = 5 freed sets (orbit representatives, seed 41): 39 without an admissible pattern and 1
({3, 8, 9, 16, 21}) with one pattern closed by a core; Phase 13 Q1 has the same statuses (39 UNSAT, 1 ALL_REFUTED with 1
pattern). 9 R k = 6 freed sets (seed 43; all 9 finished): 8 without an admissible
pattern, 31 to 271 s (mean 139 s), and {3, 10, 14, 15, 16, 22} with 4 patterns closed by 4 cores in 586 s. Library pilot (`libpilot.jsonl`, seed 61): 25 freed triples each of L000, L004, L030 and L141, all UNSAT,
mean 0.61 to 0.63 s (most of it child start-up); 15 freed quadruples each of L000 and L020, all UNSAT, mean 0.89 and 0.78 s.

**Library.** `library/library.json` lists 142 support patterns written by `build_library.py` from the 370 candidates of
`library_candidates.json`, which `collect_candidates.py` writes from files of the repository: the patterns of support at
most 145 in the exact flip components of Phase 10 (`campaign/phase10_search/states/*/dump.txt`; R, Smirnov, Lane A,
C235e, class D and the HKS components; 222 candidates), the published schemes of the Heule-Kauers-Seidl collection with
support at most 145 (`campaign/phase4/trackB/runs/starts/hks_all.txt`; 121), and the canonical patterns of support at
most 145 off the known patterns that the GPU walks of Phase 12 met (`ck/off_known.json` of every harvested unit; 27, of
support 139 to 141; the censuses kept the patterns of these mod-3 states, not their coefficients). Every dump and HKS
candidate was checked by `collect_candidates.py` to be an exact scheme over Q (343 of 343). Patterns are identified up to the pattern maps; R's pattern and the support-139 pattern (shared by
the four 139 classes) are excluded (12 candidates), because Phase 13 covers them. By support: 139: 1, 140: 8, 141: 18,
142: 12, 143: 13, 144: 35, 145: 55; 138 have a trivial automorphism group and 4 have two maps. Orbit representatives:
248,002 freed triples and 1,239,850 freed quadruples. A library pattern file is written from an exact scheme of its
class where one exists: 130 patterns, the 115 of support 142 to 145 and 15 of the 27 classes of support 139 to 141 that
the GPU candidates fall in. The other 12 (L003, L006, L007 and L008 of support 140; L010, L012, L016, L017 and L023 to
L026 of support 141) are GPU patterns without an exact scheme. Control k7 uses that a pattern of an exact scheme is
feasible. The library pilot above was run on the pattern files written before this rebuild; the supports of the piloted
patterns agree with the index.

## 2. Questions, in run order

| id | patterns | k | budget | freed sets |
|---|---|---|---|---|
| C1 | R | 5 | 137 | the freed sets of Phase 13 Q1 not decided there (below) |
| C2_Q2k3, C2_Q2k4, C2_Q2k5, C2_Q3a | S139 (k = 3, 4, 5); R (k = 6) | as in Phase 13 | 137 | the same for those Phase 13 questions |
| L3 | each of the 142 library patterns | 3 | 137 | all orbit representatives |
| L4 | each library pattern, in library order | 4 | 137 | all orbit representatives |
| C2_Q3, C2_Q4 | R, S139 | 6 | 137 | the freed sets with an open final row in Phase 13 Q3 and Q4, after they end (below) |

The freed sets of a C question are written by `c_sets.py`: all orbit representatives (or the sets file) of the Phase
13 question's header, recomputed and checked against the header's sets SHA-256, minus those whose final row
(summarize13's rule) is UNSAT, ALL_REFUTED or SOLVED; so NOT_EXHAUSTED, UNDECIDED, ERROR and INTERRUPTED rows and
representatives that have no row are all included. For C2_Q3 and C2_Q4 only the sets with an open final row are
included (`c_sets.py --open-rows-only`): Phase 13 registered Q3 as expected to end as a sample at its CPU cap and
estimated Q4 above its cap, and their
representatives without a row, which would be more than 20,000 sets at a cap of 200 CPU-h, are left to Phase 13's own
seeded order; these two Phase 13 questions are therefore complete together with their C questions only if every
representative has a decided row, which is not expected. Their ledger entries give, within Phase 13's seeded prefix m
(summarize13's prefix) and beyond it, the counts decided in Phase 13, decided in the C question and open, taken from
summarize13 and from the per-set C decisions of the merge report.
The sets keep the order of the representatives. A Phase 13 question is complete
together with its C question when `summarize14.py merge` finds, for every representative recomputed from the Phase 13
header, a final UNSAT or ALL_REFUTED row in the Phase 13 run or else in the C run (whose headers must agree in scheme, k
and budget, and whose sets SHA-256, r14x's hash of the JSON list of the sets, must match its sets file), no SOLVED row,
no conflicting duplicate final rows in either run, the gated Phase 13 code SHA-256 in the Phase 13 headers, and the second-solver answer UNSAT for every
row closed with cores; the field class is then summarize13's over all refutations of both. A SOLVED set in Phase 13 is a
hit and is not rerun.

L3 and L4 ask, for each library pattern P: is there a scheme of rank at most 23 (freed products may vanish) and support
at most 137 that keeps the supports of 23 - k products of P?

## 3. Procedure

Instrument: `r14c.py` with `core_nogoods.py` (this folder) on top of the frozen Phase 13 instrument `r14x.py`
(SHA-256 0439f9ec61f09122d912463f83cacdf02d779842644a8d51c1baa4de92cc3411; not modified) and `summarize13.py`
(b147a8628f437b7c6e801315d18b94375eff10719c7ef1f22cc550fec0a8d514); `r14c.install()` checks both hashes and that
r14x.code_sha() of the uninstalled module, which covers every deciding file and scheme file of Phase 13, equals the value of
Phase 13's controls (feadfa5163876b9c82aa2347f2c55b7635d6052c5ffaa4014e39108f3526c680, ledger 579), and then replaces
three attributes of the imported r14x module: close_set by close_set_c, the scheme table (the library patterns are added
under the names L000 to L141), and the instrument list (this phase's files are added, so r14x.code_sha, the gate and the
headers cover them). close_set_c differs from r14x.close_set in these points only: the enumeration child runs
`core_nogoods.cegar` (hard limit 7,200 s; its own limit 6,000 s, checked before each SAT call): find an admissible pattern;
compute its R17 certificate in the child (limit 900 s per pattern and never past 7,000 s after the child started; on a
time-out or an exception the pattern is residual); if a certificate cell has D = +-1, add the core no-good of the smallest
such core, otherwise keep the pattern as residual with a plain no-good, up to CAP = 1,000 residual patterns or 20,000
patterns seen (then NOT_EXHAUSTED; the row records which cap). With certificates of about 1 s per pattern the own limit of
6,000 s ends an expensive set before 20,000 patterns are seen; such a set is UNDECIDED (cegar time limit), an open status. The residual patterns are
decided as in r14x (R17 child, then the pattern-solver child, r14x's limits; SET_DECIDE_BUDGET counts only these). A
core stands in the row for the pattern that produced it, verdict infeasible_all_fields, with certificate cell, D and
core cells, so a row's 'patterns' counts cores plus residual patterns, not admissible patterns, and rows are not
comparable with Phase 13 rows in that field; rows also carry cores, residual, patterns_seen, cert_errors and
cert_timeouts. Every set closed with at least one core is re-solved by a second solver in its own child (hard limit
3,600 s): glucose4 on the encoding without the redundant clauses (lexicographic clauses kept), with all its core clauses
and residual no-goods rebuilt; SAT makes the set an ERROR (and halts the driver after that question's summary), a time-out makes it UNDECIDED
(its residual patterns are then not decided). This
checks the exhaustion answer of the first solver; it uses the same clause construction, which controls k5 and k5b test. The 1-in-100 second-solver sample of UNSAT sets, statuses, sets, order, shards, headers,
resume, STOP and deadline, CPU files, HIT files and the summaries are r14x's and summarize13's, unchanged.

What counts: a SOLVED pattern gives an exact scheme of support at most 137 and rank at most 23 (or 22); it is written at
once to `QDIR/HIT_<freed>.json`; the value under the key `scheme` is written to a scheme file, checked with
`verify.check` and classified with `classify_hits.py`, and reported as hit137 or hit_rank22 as in `PREREG_phase12.md`.
Nothing stops on a hit.

Controls (`python r14c.py control controls.json`; gated: `run_q14.sh` refuses to start unless `controls.json` has all_ok,
the code SHA-256 of the current instrument files with the library, the same interpreter and versions). First the 22
controls of r14x on the uninstalled module (they check the frozen instrument and the run machinery that r14c shares;
written to controls.json.r14x.json); then `install()` and the core controls: k1, the four SAT freed sets of R14 are
ALL_REFUTED with at least one core each, only infeasible_all_fields, no certificate error and second solver UNSAT; k2,
{3, 8, 9, 16, 22} likewise; k3, for every core of k1 and k2, up to 20 other admissible patterns agreeing with it on the
core each have the same certificate cell with D = +-1 (no failure, at least 50 checked); k4, the one admissible pattern of
c1 is residual and SOLVED, with no core; k5, exact semantics on seven freed sets with 14 to 197 admissible patterns
({3, 8, 16, 22} and five ALL_REFUTED sets of Q1 on R, and {2, 4, 13, 18} of Q2k4 on the support-139 pattern, 27 patterns;
the counts are read from `results/k5_counts.json`, extracted from the Phase 13 rows, and the certificate test uses the
integer D = +-1 rule of `cert_cores`): plain enumeration gives the recorded counts, cegar exhausts, every plain pattern is residual or agrees
with a core, the clause of every core excludes exactly the plain patterns that agree with it (tested by a solver on the
clause itself), every excluded pattern has that core's certificate cell with D = +-1, and the second solver answers
UNSAT; k5b, for every core of k5, 300 random assignments and every single-bit change of the refuted pattern at a
coordinate of a core cell: the clause excludes exactly the agreeing ones, with at least 1,000 non-agreeing assignments;
k6, recorded and not gated (an error in it is recorded and does not stop the controls): the power of the agreement
check of k3 and k5 against a missing cell (in all three development runs, dropping one binomial cell from a core of k2
or of k5 on R gave 0 failures in 483 sampled agreeing patterns, and dropping the certificate cell 1 in 162; the agreement check therefore has
little power against a core that lacks a cell, and the presence of every binomial cell in a core rests on the
construction of Section 1, not on a control); k7, feasible patterns
are never excluded: at the budget equal to a known scheme's support its own pattern agrees with no core found, is not
excluded by the clause of any core found (both tested directly, so the result does not depend on when the own pattern was
met), and is residual whenever the set is exhausted (part A: R at 138 on 20 freed quadruples, S139 at 139 on 15 freed
triples, and on one freed triple each the 27 library patterns of support at most 141 and every fifth of the other 115,
50 in all; gated for R, S139 and the 38 library patterns of the 50 that are written from an exact scheme, the other 12
recorded; in the development runs these sets gave no core, so part A alone is vacuous for the clause; part B: R at 138 on
the ten freed sets of R with many refuted patterns at 137, the six of k5 on R and the four NOT_EXHAUSTED sets of Q1, where
cores are found), with at least 10 exhausted gated tests, 3 of them library patterns, cores in at least 5 of the 10 sets
of part B, and every set of part B exhausted with R's own pattern residual; recorded, not gated: for every core and every
one of its cells, whether the own pattern would agree with the core without that cell (in the third development run, 282
binomial-cell and 94 certificate-cell drops on the 94 cores of part B, none of which the own pattern would agree with: the
own pattern differs from every core's refuted pattern in at least two core cells, so part B detects a gross defect but
not a single missing cell); k8, end-to-end runs of r14c.py on the k1 sets (R) and on three freed triples of L000 write
the installed code SHA-256 and the scheme name in their headers and decided rows; k9, a shard killed while its cegar
child runs leaves no child; k10, a STOP written while a cegar child runs gives an INTERRUPTED row with its CPU time and
leaves no child; k11, the cegar child is killed at a 0.5 s hard limit; k12, the second solver answers UNSAT on the 12 sets
of k1, k2 and k5 with their cores, SAT on {3, 8, 16, 22} without its core and SAT on k2's set with one of its cores
withheld (for at least one core); k13 to k16, the result-bearing branches: residual cap 0 gives NOT_EXHAUSTED (residual),
a cap of 3 patterns seen on k2's set gives NOT_EXHAUSTED (patterns), an own time limit of 0 s gives UNDECIDED, a
certificate limit of 1 ms makes the pattern of {3, 8, 11, 16} residual and the R17 child then refutes it (ALL_REFUTED, no
core). A failed control is changed only by a new registration round before any scored run.

## 4. Compute

Node k999 (shared; 208 cores), processes at nice 19 with one thread each (`run_q14.sh` and `r14c.py` set the thread
variables). A worker process is a shard of `run_q14.sh` (or `run_q.sh`) with at most one single-threaded child running at
a time, as Phase 13 counts W. The Phase 13 driver v2 (ledger entries 585 and 586) was restarted without its stop argument
on 21 November at 02:46:12Z, before this phase was approved (ledger 593), so Phase 13 runs Q3 and then Q4 with 32 workers
while this phase runs. On 21 November the user, who administers our use of the node, allowed up to 96 worker processes of
ours at a time; Phase 14 therefore runs beside Phase 13 with at most 64 workers, and the allowance is recorded in the
ledger entry that pins this phase. The bound of 64 is set by the driver (P14W); `run_q14.sh` does not check it, and no
question is started by hand beside the driver. Q3 and Q4 then run beside up to 64 more of our workers, and their wall-clock limits are
read with that load. Three development runs of the controls were made: the first while Phase 13 ran Q2k5 (32 workers), the
second, on the files of round 3, while Q3 ran (32 workers; results/dev_controls/controls_dev2.json and its two parts), and
the third, on the files of round 4, which are the pinned files, from 12:59Z to 13:55:09Z while Q3 ran (code SHA-256
697c7790..., all_ok; results/dev_controls/controls_dev3.json, its two parts and its log); two earlier starts of the third
run (12:28Z, two copies by mistake) were stopped and their partial files are kept on the node in results/dev3_failed_1 and
results/dev3_failed_2, not used;
the gated run (`nice -n 19 python r14c.py control controls.json`) is made while Q3 runs. `p14_driver.sh` (one instance,
lock file) requires the DONE files of Phase 13 Q1, Q2k3, Q2k4, Q2k5 and Q3a and a tree other than Phase 13's run tree,
runs the C questions for Q1, Q2k3, Q2k4, Q2k5 and Q3a, then L3 and L4, then waits (with a log line every hour) until
Phase 13 Q3 and Q4 are DONE and no Phase 13 process of ours runs, and runs the C questions for Q3 and Q4; it does not start
or stop the Phase 13 driver. Each question runs once; a resume pass follows when the first pass left ERROR or INTERRUPTED
rows or unprocessed sets and its CPU cap was not reached. The driver halts (reason in driver.log, recorded in the ledger
before a resume by hand) at the start if a DONE file is missing or the tree is Phase 13's; on a STOP not from the cap, on a
nonzero exit of run_q14.sh, on a failed check for unfinished work, a failed summary, a failed `c_sets.py`, merge report or
library report, and an error of the CPU sum; after the summary of a question in which a second solver disagreed; and if
the Phase 13 driver ends before Q3 and Q4 are DONE. The SHA-256 of each C sets file (its bytes) is in that C question's
ledger entry, and r14x's hash of its list of sets is in its headers. Every capped question can exceed its cap by about 64
x 11 minutes, about 12 CPU-h, of monitor delay (a cycle of 600 s plus the monitor's run, with CPU files up to 30 s old).

| id | command (in `campaign/phase14_cores`; the fifth argument is W) | planning estimate | rule |
|---|---|---|---|
| C1, C2 | `run_q14.sh C<..> <scheme> <k> 137 <W> 1000 - none <cap> C<..>_sets.json`, W = min(64, number of sets) | about 1 CPU-h per open set or less (C1: 4 sets, C2_Q2k5: 2; C2_Q3 and C2_Q4: the open rows of Q3 and Q4) | to completion; cap 50 CPU-h (C1 and C2 for Q2k3 to Q3a), 200 CPU-h (C2 for Q3 and Q4) |
| L3 | `run_q14.sh L3_<name> <name> 3 137 64 1000 - 71 20` for each name | 248,002 x 0.6 s = 41 CPU-h if almost every set is UNSAT as in the pilot (a lower bound) | to completion; cap 20 CPU-h per pattern |
| L4 | `run_q14.sh L4_<name> <name> 4 137 64 1000 - 73 40` for each name, in library order | 1,239,850 x 1 s = 345 CPU-h (a lower bound in the same sense) | cap 40 CPU-h per pattern; no pattern starts once the CPU files of L4 sum to 600 CPU-h, so L4 can exceed 600 CPU-h by one pattern's 40 CPU-h plus the monitor delay above; the shards' start-up CPU before their CPU clocks start is not counted |

## 5. Reporting

Each question gets `summarize13.py`. `summarize14.py lib L3_` and `lib L4_` aggregate the library questions: per pattern
the final statuses, complete or not, cores, residual patterns, patterns seen, certificate errors and time-outs,
second-solver answers, field class and hits; in all: patterns complete, not started, open sets, hits. `summarize14.py
merge` gives the completeness of each Phase 13 question with its C question. A statement for library pattern P and k
reads "no scheme of rank at most 23 (freed products may vanish) and support at most 137 over F keeps the supports of
any 23 - k products of P"; F is summarize13's field class of that pattern's question ('every field' only if every
refutation, cores included, is infeasible_all_fields); it is made only for patterns whose question is complete. It rests
on uncertified UNSAT answers of one solver (UNSAT sets: with r14x's 1-in-100 second-solver sample; sets closed with
cores: each re-solved by glucose4; sets refuted through residual patterns only have no second-solver check unless the
sample selects them), on the R17 certificates behind the cores, and on the identification of the core cells by
construction (Section 1). No control finds a core on a library pattern; the core step is the same code as for R and the
support-139 pattern (k5), and a failure inside it makes the pattern residual with cert_errors counted, so cert_errors on a
library pattern are read as a cost, not as a result. For the C questions the completed
Phase 13 statements are written as new ledger entries that name both runs.

The ledger gets one entry per C question, one for L3 and one for L4, written from the summaries. Before the first scored
run, the SHA-256 values of this file, `r14c.py`, `core_nogoods.py`, `run_q14.sh`, `p14_driver.sh`, `summarize14.py`,
`c_sets.py`, `collect_candidates.py`, `build_library.py`, `library_candidates.json`, `library/library.json`, the library
index and pattern files (one hash over them), `results/k5_counts.json`, the two pilot files, the three files each of the second and third development runs of the controls,
`controls.json` (with its two parts) and the code SHA-256 in `controls.json` are appended to the ledger, with the allowance of 96 worker processes.

## 6. Not in this phase

Library rebuilds with k of 5 or more; budget 138 on library patterns (a support-138 scheme on a pattern other than R's);
k = 7 around R or Smirnov's pattern; library patterns of support 146 or more; certificate cells with D other than +-1 as
cores (they would need the field class per core).
