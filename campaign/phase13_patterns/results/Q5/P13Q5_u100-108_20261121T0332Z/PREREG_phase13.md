# Phase 13 pre-registration: pattern-level rebuilds with every admissible pattern decided (20 November 2026)

Registered before any scored run of this phase. Results are appended to this campaign's records and never replace them.
The planning pilots named below were run before this text was written; they are not scored and are kept in
`results/pilot/`. This text was revised after review rounds 1 to 4 (process/REVIEW_phase13.md) before any scored run.

## 1. Why this phase

Way R14 of Phase 11 (`campaign/phase11_methods/track2/sat_rebuild.py`) asks, at the level of support patterns, whether a
rebuild of R can reach support 137: the supports of the kept products of R are fixed (their values are free), the freed
products may take any supports or vanish, and the pattern must meet the necessary cell conditions (every target cell has
a term, no zero cell has exactly one term) within the budget. A freed set without an admissible pattern excludes, over
every field, every scheme of rank at most 23 and support at most the budget that keeps those supports. R14 decided every
representative of 3 and 4 freed products of R at budget 137 (ledger entries 258, 417, 418 and 449), and the 4
representatives that were SAT were decided by the integer certificate of way R17 (entries 448 and 450).

Two gaps follow from the code and the pilots.

1. In budget mode `sat_rebuild.decide` returns the first admissible pattern of a freed set, and `r14_continue.py` decided
   only that pattern. A freed set is excluded only when every admissible pattern is refuted. The planning pilot counted
   the admissible patterns of the four SAT freed sets by no-goods, with the freed rows in lexicographic order (`results/pilot/pilot2.jsonl`): {3, 8, 11, 16},
   {3, 8, 16, 20} and {8, 16, 20, 22} have exactly one, so their decisions stand; {3, 8, 16, 22} has 16, of which one
   was decided. The statement of entry 449 ("no scheme over any field with support at most 137 keeps the supports of
   any 19 of the 23 products of R") is therefore open for 15 patterns until question Q0 below is answered. The other
   silent cap of `decide` (50 iterations, used only for k = 3 at budget 138) was not reached: entry 417 records that no
   R-equivalent solution had to be excluded.
2. The pattern level is independent of the field only as far as the refutations are. An UNSAT freed set excludes every
   field. A refuted pattern excludes the fields named by its verdict (Section 3). A rebuild modulo an odd prime p keeps
   23 - k products of R exactly, and since every entry of R is plus or minus a power of 2, a unit modulo p, it keeps
   their supports. A complete pattern-level answer for k freed products therefore covers the sweep modulo p for k
   freed products when every freed set is UNSAT or refuted by verdicts that include characteristic p. Only then is a
   modulo-p sweep implied; in particular the mod-7 four-product sweep recommended first in Section 18.6 of the paper is
   dropped only if Q0 ends with verdicts that include characteristic 7. A complete answer for 6 freed products (Q3)
   would in the same way cover the mod-3 six-product strata 0 and 1, which were not run in Phase 12.

The four support-139 classes share one support pattern (Phase 10; checked again by `class_check` before Q2 and Q4 start,
which stop if it fails); its pattern-level rebuilds at budget 137 were not run beyond 2 freed products.

## 2. Questions, in run order

| id | scheme pattern | freed products k | budget | freed sets | status before this phase |
|---|---|---|---|---|---|
| Q0 | R | 4: the four freed sets of entries 417 and 449 | 137 | 4 (19 patterns by the pilot) | 4 of 19 patterns decided |
| Q1 | R | 5 | 137 | 16,897 representatives | not run at pattern level (mod 3 and mod 5 by exact rebuilds) |
| Q2 | Smirnov's 139 pattern (shared by the four 139 classes) | 3, 4, 5 | 137 | 901, 4,465, 16,897 | not run |
| Q3a | R | 6: the 5 TIMEOUT sets of the mod-3 stratum 2 (entry 559) | 137 | 5 | undecided modulo 3 |
| Q3 | R | 6 | 137 | 50,601 representatives | not run at pattern level (mod 3: stratum 2 only) |
| Q4 | Smirnov's 139 pattern | 6 | 137 | 50,601 | not run |
| Q5 | GPU walks with G02's temperature, cap and plus settings | - | - | 9 units | these settings not rerun with fixed walk length |

Representatives are taken up to the automorphisms of the pattern (`sat_rebuild.automorphisms`, checked to be a group
of permutations; 2 maps for R and 2 for Smirnov's pattern). The counts for Smirnov's pattern were computed on that
pattern (header of `results/pilot/pilot2.jsonl`) and are equal to those of R (by Burnside's count each nontrivial
automorphism fixes the same number of freed sets, for example 145 five-sets). A rank question without a support bound is not registered:
with no bound and 3 or more freed products, two freed rows with all 27 entries give every cell two terms, so every
freed set is admissible by construction (the pilot found 16 of 16 at each k). Rank 22 or below within the budget is
included in every question, since freed products may vanish.

## 3. Procedure

Programs: `campaign/phase13_patterns/r14x.py` (encoding `cnf_x` = `sat_rebuild.cnf_for` with the redundant clauses),
started by `run_q.sh` and counted by `summarize13.py`.

For each freed set:

1. If the kept supports alone exceed the budget, the set is UNSAT at once. Otherwise enumerate the admissible patterns
   with one incremental CaDiCaL 1.5.3 solver (PySAT, `cadical153`): the freed rows are kept in lexicographic order and
   each solution is excluded by a no-good, until the encoding is UNSAT or the cap is reached. Caps: Q0 and Q3a 100,000
   patterns per freed set; Q1, Q2, Q3 and Q4 1,000. The enumeration runs in a child process with a hard limit of 7,200 s;
   a set that reaches it is UNDECIDED (reason enumeration_timeout).
2. Decide each admissible pattern in two child processes, each with a hard wall-clock limit of 900 s, and at most
   14,400 s of decisions per freed set (later patterns are undecided, reason set_decision_budget). The first child runs
   the integer certificate of R17 (`r17_decide.certificate`) and, if it gives none, the moduli Groebner test of R17
   (`qbar`, mode grow, 600 s). If neither decides, or if the first child times out or fails, the second child runs the
   exact pattern solver of Phase 10 (`pattern_solver.solve_pattern`, sign-pattern cap 4,096, passed explicitly), so a
   feasible pattern always reaches the step that can solve it within the set budget. Verdicts:
   - `infeasible_all_fields`: certificate cells whose values D have gcd 1. `certificate`
     (`campaign/phase11_methods/track2/r17_decide.py`, docstring and function `certificate`) rewrites every term of a
     multi-term cell as a sign times a monomial using exact integer combinations of the binomial cells, which hold over
     any field, and reports a cell whose terms reduce to a nonzero integer constant D, or to D times one monomial with no
     constant; on every solution that cell reads D = 0, a contradiction in characteristic 0 and in every p not dividing
     D, so one cell suffices and only the primes dividing every D are excepted (an empty, all-zero or non-integer D set
     is not used). No pattern with a certificate value other than plus or minus 1 is known from earlier phases, so the
     `infeasible_char0_except` path is tested only on fixed inputs (control c11);
   - `infeasible_char0_except`: gcd g > 1; characteristic 0 and every p not dividing g; the primes of g are recorded;
   - `infeasible_char0`: `qbar` status `infeasible_over_C` with `binomial_lattice_saturated` true (Groebner basis {1}
     with the saturated lattice: no scheme over any field of characteristic 0);
   - `infeasible_R`: `qbar` status `no_real_signs` (the binomial sign system has no solution over F_2, which excludes
     real schemes and so rational schemes);
   - `infeasible_Q`: `pattern_solver` status `infeasible` (no rational scheme on the pattern);
   - `SOLVED`: `pattern_solver` returned a scheme that `valid_exact` accepts with support at most the budget;
   - `undecided`: everything else, including `infeasible_on_this_torus`, time-outs, errors, a child without output and a
     solver answer that fails the check.
   Each child runs in its own session with an address-space limit of 32 GB and dies with its shard (parent-death
   signal); on a time-out its process group is killed. All limits are wall-clock limits on a shared node, so a time-out
   depends on load; the wall and CPU time of every timed-out child are recorded. The pattern, its freed rows and the
   certificate's D values are stored, so every refutation can be recomputed.
3. Status of the freed set: SOLVED (some pattern SOLVED; takes priority), NOT_EXHAUSTED (cap reached), UNDECIDED,
   ALL_REFUTED, UNSAT (no admissible pattern), ERROR (an exception; retried at once in the same pass, and after a second
   failure counted as processed and open), INTERRUPTED (STOP or the deadline came first; written with its CPU time and
   never counted as done).
4. One UNSAT freed set in 100 (chosen by a hash of the set) is solved again with glucose4 on the Phase 11 encoder
   (`sat_rebuild.cnf_for` without the redundant clauses), in a child with a hard limit of 3,600 s; SAT is a disagreement
   and makes the set an ERROR, a time-out is recorded, and a stop makes the set INTERRUPTED. UNSAT answers carry no
   proof certificate, and the report says so. The sample covers UNSAT freed sets only: that an ALL_REFUTED set has no
   further admissible pattern rests on the first solver alone, and the report says so too. The cost of the sample is not
   in the planning estimates of Section 4; each check is one more answer of the size of a first answer, so about 1% is
   expected, with at most 3,600 s per check.

What counts: a SOLVED pattern gives an exact scheme of support at most 137 and rank at most 23 (or rank at most 22). It
is written at once to `QDIR/HIT_<freed>.json` (one JSON line per solved pattern); the value under the key `scheme` of each
line is written to a scheme file, checked with `verify.check` of `verify.py` (as control c1 does) and classified with
`classify_hits.py`, and reported as hit137
or hit_rank22 as in `PREREG_phase12.md` ('What counts'). Nothing stops on a hit; the other questions continue.

Controls (gated: `run_q.sh` refuses to start unless `controls.json` has all_ok, the code SHA-256 of the current
instrument files (`r14x.py`, `run_q.sh`, `summarize13.py`, the R14, R17, Phase 10 and Phase 9 modules it imports,
`verify.py`, `classify_hits.py`) and scheme files, the same interpreter (resolved path) and the same Python, SymPy and PySAT versions;
measured wall time of the control run whose `controls.json` is pinned in the ledger: about 3.5 minutes on the node, 22:08:19Z to
22:11:49Z on 20 November):
c1, the support-139 state of R's dyadic component (`R_den8_cap142/minsup_cap142_s139.txt`) with products 1, 2, 9 freed
at budget 138 has exactly one admissible pattern up to row order, SOLVED on R's pattern, its HIT file is written,
passes `verify.py` and is on R's pattern by `classify_hits.py`, and there are 6 = 3! ordered solutions without the row order (R08's control in entry 258 reports the
first 5 of these, its cap being 5); c2, R with 5 and with 6 freed products at budget 138 is admissible (cap 0 reports the
cap); c3, the pattern solver solves R's own pattern on R's pattern; c5, R with products 0 to 3 freed at budget 137 is
UNSAT, as in entry 449; c6, R's pattern without its first position is `infeasible_all_fields`, and the pattern solver does not solve it; c7, the freed sets
{3, 8, 11, 16}, {3, 8, 16, 20} and {8, 16, 20, 22} are ALL_REFUTED with one pattern each, verdict
`infeasible_all_fields`, as entries 448 and 450 state; c8, {3, 8, 16, 22} is NOT_EXHAUSTED at cap 1, has 16 sorted
patterns when exhausted, and an unsorted enumeration whose count equals the sum of the distinct orderings of the 16;
c9, the four 139 classes share one pattern, Smirnov's pattern has a group of 2 automorphisms, and with products 0, 7, 15
freed at budget 139 it is SOLVED on its own pattern with a HIT file; c10, `cnf_x` and `sat_rebuild.cnf_for`, both with the redundant clauses, agree on
200 random four-product representatives of R at budget 137, the 4 SAT sets of entries 417 and 449, and 10 sets at budget
138; c11, the verdict mapping on fixed inputs (D sets {2, 4}, {2, 3}, {6}, {3, -1}, {0}, {0, 2} and empty; every `qbar`
and `pattern_solver` status listed in step 2); c12, `qbar` on the pattern of {3, 8, 11, 16} gives `infeasible_over_C` with a saturated
lattice (entry 448); c13, a child that forks a sleeping grandchild (whose process id it records) is timed out at 5 s and the grandchild is gone;
c14, an enumeration child with a 0.5 s limit times out; c15, the second-solver check is SAT on {3, 8, 16, 22} and UNSAT
on {0, 1, 2, 3}; c16, a run of 41 freed sets in two shards in a seeded order gives a complete summary with prefix 41, a
resumed run adds nothing, a run with other parameters is refused, an injected failure (active only under a control flag) gives exactly two ERROR rows (the first attempt and its immediate retry; the control counts them after the run and its
resume pass) and an incomplete summary that counts the set as processed and lists it as open, a STOP written during an enumeration gives an INTERRUPTED row with its
CPU time, the CPU monitor writes STOP at its cap, after which a run does nothing, and the monitor writes STOP when a CPU file is unreadable; c17, a shard killed while its enumeration child (observed before the kill) runs leaves no child process. Three paths have no control and rest on reading the code: the fall-through from a timed-out or
failed R17 child to the pattern solver, the choice of the one set in 100 for the second-solver check (c15 checks the
check itself), and the reporting of a hit by `summarize13.py` (c1 checks the HIT file).

## 4. Compute

Node k999 (shared), processes at nice 19, at most W = 32 worker processes of this phase at a time unless the owner
allows more (a larger W changes wall time, not the design). Each question runs as W shards over its freed sets in a
fixed order; shards are resumable, and a STOP file or the deadline ends them at the next check (polled every 2 s while
a child runs). CPU time is process time including child processes; each shard keeps its cumulative CPU time in `cpu_<shard>.json`,
updated after every freed set and every 30 s while a child runs (the running child's CPU read from /proc), and the caps
below are on the sum over the shards of a question, checked by a monitor every 600 s that writes STOP (also when it cannot
read a CPU file or fails); the cap can therefore be exceeded by at most about 10 minutes of the question's workers. After a question ends, `run_q.sh` is started once more with the same arguments
(a resume pass that retries ERROR and INTERRUPTED sets) before the final summary; when a cap was reached, the STOP file
stays and no resume pass is made. A STOP written by the monitor for another reason (its text says that the monitor
failed or could not read a CPU file) is recorded in the ledger with its cause; the STOP file is then removed and the
question resumed with the same arguments and cap. The monitor does not notice a CPU file that was never written (its
docstring says it does; the code is frozen and this text governs); the ledger entry of each question states the number
of CPU files found against W.

| id | command (in `campaign/phase13_patterns`; the fifth argument is W: 32, except 1 for Q0 and 5 for Q3a) | planning estimate | rule |
|---|---|---|---|
| Q0 | `run_q.sh Q0 R 4 137 1 100000 - none - Q0_sets.json` | under 1 CPU-h (19 patterns) | to completion |
| Q1 | `run_q.sh Q1 R 5 137 32 1000 - 11 300` | first answers 16,897 x 7.2 s = 34 CPU-h | to completion; cap 300 CPU-h |
| Q2 | `run_q.sh Q2k3 S139 3 137 32 1000 - 12 50`, then `run_q.sh Q2k4 S139 4 137 32 1000 - 12 50`, then `run_q.sh Q2k5 S139 5 137 32 1000 - 12 450` | k = 3 under 1; k = 4 0.5; k = 5 16,897 x 5.4 s = 25 CPU-h | to completion; caps 50, 50 and 450 CPU-h |
| Q3a | `run_q.sh Q3a R 6 137 5 100000 - none - Q3a_sets.json` | 5 x 339 s plus decisions, about 1 CPU-h | to completion, before Q3 |
| Q3 | `run_q.sh Q3 R 6 137 32 1000 - 13 2500` | first answers 50,601 x 339 s = 4,765 CPU-h | cap 2,500 CPU-h; expected to end as a sample |
| Q4 | `run_q.sh Q4 S139 6 137 32 1000 - 17 1500` | first answers 50,601 x 198 s = 2,784 CPU-h | starts when Q3 ends (completed or at its cap); cap 1,500 CPU-h |
| Q5 | job script with the T range as a parameter, after code review | 9 units x 34 to 49 busy GPU minutes | after the long run and its futility check |

`Q0_sets.json` holds the four freed sets of entries 417 and 449, `Q3a_sets.json` the five TIMEOUT sets of entry 559 (`ours138_mod3.txt` of that sweep has the product order and the supports of `R.txt`, checked 20 November);
their SHA-256 values are appended to the ledger with the others. Estimates: first answers only, from
`results/pilot/r14_pilot.jsonl` (R at budget 137: 48 five-product rows, mean 7.2 s, none admissible; 24 six-product rows,
mean 339 s, median 196 s, maximum 895 s, one admissible with one pattern; all 72 sampled rows finished) and from the
'first' rows of `results/pilot/pilot2.jsonl` for Smirnov's pattern (12 rows at k = 3, 4 and 5, 8 at k = 6); the
rank-mode rows of that file are not used. Admissible sets add the enumeration and the decisions: with 1 of 12 admissible
at k = 5 on Smirnov's pattern, about 1,400 sets of Q2 k = 5 need them; with none of 48 for Q1, up to about 6% (95%
bound) might. The caps bound the total in either case.

Q5: nine units, one GPU, through the Block 2 unit machinery (census, statistic, hit check, harvest, W2) with its 'What
counts'. They differ from the long-run units of Block 2 in two parameters and the seeds: T 0.5 to 3.0 (long run 0.3 to
2.0) and plus probability 0.0005 (long run 0.002); seeds 5400 to 5408. All else is as in the long run: p 3, 262,144
walks, 2,000 steps per launch, exactly 30,000,000 steps per walk, target rank 23, rank cap 24, cap 165, plus cap 170,
record threshold 138, record gap 20,000,000, nbest 2,000, no scramble, `starts_strict_v2.npz`. Of G02 (ledger 556) the
units keep the temperature range, the caps and the plus probability; they differ from G02 in the start file (G02 used
`starts_strict.npz`, whose three immobile cyclic starts took 11.5% of the walks), the fixed walk length (G02 was
wall-limited and stopped by the watchdog) and the record gap. The job script changes only by taking the T range as a
parameter; it goes through a code review loop, and its SHA-256 is appended to the ledger before Q5 starts. The units are
reported descriptively (events, N138, D139, N140); there is no decision rule. A support-138 walk lifted to a known class
is reported as such and is not a result; anything below 138 or of rank below 23 is a result under 'What counts'.

## 5. Reporting

For each question `summarize13.py` gives: header consistency, the processed freed sets (finished with any status; a set
that failed twice counts as processed and open) and the decided ones (UNSAT, ALL_REFUTED or SOLVED), the counts by
status, the verdicts of all admissible patterns, the field class of the refutations and whether it covers
characteristics 3, 5 and 7 (stated for the question only when it is complete), the hits (SOLVED patterns and HIT files),
CPU time, the prefix m (every position below m processed) with the counts below m and beyond m, every open freed set,
and whether the question is complete. A complete statement for k freed products reads "no scheme of rank at most 23 (freed
products may vanish) and support at most 137 over F keeps the supports of any 23 - k products of the pattern", where F
is the field class of the refutations: every field if every refuted pattern is `infeasible_all_fields`; characteristic 0
and every p outside the listed primes if some pattern is `infeasible_char0_except`; characteristic 0 if some pattern is
`infeasible_char0`; real schemes if some pattern is `infeasible_R`; rational schemes if some pattern is `infeasible_Q`. It is made only when every freed set
is UNSAT or ALL_REFUTED, and it is stated as resting on uncertified UNSAT answers of one solver, with the numbers of
second-solver confirmations, disagreements, time-outs and failures. For Q0 and Q3a, which run sets files, the statement
is limited to the listed freed sets: Q3a decides the five TIMEOUT instances of entry 559 modulo 3 only if its verdicts
cover characteristic 3. A question that stops early is reported as counts: the number decided out of the total, and for Q3 and Q4 the
counts within the prefix of length m of the seeded random order of the orbit representatives (every question has a
seeded order except Q0 and Q3a, which run their sets files in the listed order) (every position below m
processed) and, separately, the sets decided beyond m. Counts are reported, not rates; a rate quoted from the prefix would
be a rate over orbit representatives, not over freed sets. UNDECIDED, NOT_EXHAUSTED, ERROR and INTERRUPTED freed sets are
listed and leave the statement open. SOLVED sets are listed among the open sets of the summary as well as under hits,
since they also prevent the statement.

The ledger gets one entry per question and one for Q5, written from the summaries. Before the first scored run, the
SHA-256 values of this file, `r14x.py`, `run_q.sh`, `summarize13.py`, `controls.json`, `Q0_sets.json`, `Q3a_sets.json`
and the code SHA-256 of `controls.json` are appended to the ledger. Entry 449 stands as written only if Q0 refutes all
19 patterns with verdict `infeasible_all_fields`; an erratum records in any case that it rested on one pattern of
{3, 8, 16, 22} until this phase, and narrows it to the field class of Q0 if that class is smaller, or withdraws it if
Q0 leaves a pattern open or SOLVED. Section 18.6 of the paper is corrected in the same erratum: the mod-7 four-product
sweep is implied by Q0 if Q0 covers characteristic 7.

## 6. Not in this phase

Listed for a later registration, in no fixed order: the exact dyadic breadth-first search from Smirnov's 139 at cap 146
(it needs a compact state layout or about 1.3 TB of memory); the 3,022 open cubes of the six 7-product neighbourhoods;
the 23 open mirror cases at p = 5 and the 95 open symmetric 9-product cases; the six undecided radius-6 pattern
neighbourhoods (OR-Tools is not installed on the node); rank rigidity with 5 products modulo 5 and 7; rank 22 over F4
and F9; the mod-7 four-product sweep, if Q0 does not cover characteristic 7.
