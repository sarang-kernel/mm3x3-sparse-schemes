# Phase 15 pre-registration: support-138 schemes off R's pattern near the library, and five-product rebuilds of the low-support library patterns (22 November 2026)

Registered before any scored run of this phase. Results are appended to this campaign's records and never replace them.
The planning pilots named below were run before this text was written and are not results.

## 1. Background

Phase 14 (`campaign/phase14_cores/PREREG_phase14.md`, pinned in ledger entry 597) completed its library questions: for
each of the 142 library patterns (support 139 to 145; R's pattern and the support-139 pattern excluded because Phase 13
covers them), no scheme of rank at most 23 (freed products may vanish) and support at most 137 over any field keeps the
supports of any 20 (L3, entry 604) or any 19 (L4, entry 605) of its 23 products. Its Section 6 left out library rebuilds
with k of 5 or more and budget 138 on library patterns (a support-138 scheme on a pattern other than R's). The 89 known
support-138 classes all lie on R's pattern (Phase 11; every rational scheme with R's exact pattern is trivially
equivalent to a member of one family, Phase 9).

Phase 15 asks two questions with the unchanged Phase 14 instrument. Question B (budget 138) asks, for each library
pattern P and k = 3 and 4, whether a scheme of rank at most 23 and support at most 138 keeps the supports of 23 - k
products of P, and if so, whether its pattern is R's. A scheme of support 138 on any other pattern would be the first one
known; one of support 137 or less would contradict entries 604 and 605, which are complete for all 142 patterns at k = 3
and 4. Question L5 (k = 5, budget 137) covers the 27
library patterns of support 139 to 141 (L000 to L026), which need the smallest reduction of support to reach 137.

**Pilots** (node k999, run tree `/data/ruchita-v2/runs/P15_lib_20261122`, 22 November 05:33Z to 05:37Z; not scored; sets
and patterns chosen as stated, not by the rules below; question folders pilot15_B3_L000, pilot15_B3_L003,
pilot15_B3_L030, pilot15_B3_L100, pilot15_L5_L000 and pilot15_L5_L022 in phase14_cores of the tree, so none begins with
B3_, B4_ or L5_). B3 (k = 3, budget 138) on L000, L003, L030 and L100, W = 8 each: 7,084 freed sets in 6,551 CPU-s (0.92
s per set); L000 gave 21 SOLVED sets and L003 one, every SOLVED scheme exact (t2core.valid_exact), of support 138 and on
R's pattern (canonical pattern key); L030 and L100 all UNSAT; `summarize15.py hits` on these four folders: all four
B-complete, field class every field, no new hit, no contradiction. L5 samples (64 seeded random freed quintuples each,
budget 137, W = 16): L000 64 UNSAT in 575 CPU-s (9.0 s per set), L022 64 UNSAT in 384 CPU-s (6.0 s per set). A synthetic
control of summarize15.py (`t15_synth.py`: a copy of pilot15_B3_L000 with five SOLVED rows changed, one each with the
support-139 scheme, a cap_reason, a 0/1 library pattern file of support 142 in place of a scheme, a scheme made invalid
by tripling one entry, and an undecided extra pattern, and one HIT file with an invalid scheme) gave the expected
report: not B-complete, 16 'R only', 1 new, 1 capped, 4 open, 3 contradictions, exit 2, and exit 3 of the per-pattern
check; on an unchanged copy with a dummy key in place of R's (a stand-in for a genuine support-138 hit off R's pattern)
it gave 21 new hits, no contradiction, not B-complete and exit 4 of the per-pattern check
(`results/dev/t15_synth_run2.out`). A rehearsal of the yield path (`rehearse15.sh`, question folder rehearse15_B3_L141,
W = 8, B3's settings on L141, 07:28:19Z to 07:31:52Z): a yield STOP written by hand after the sampling loop (41 s after
the start) ended the shards 1 s later and run_q14.sh 10 s later, with 352 sets done (all UNSAT); after the STOP file was
renamed, the second pass completed the question (1,771 UNSAT, summarize13 complete, no missing set, no conflicting
duplicate, 0.427 CPU-h in all); of 100 samples of the shard count during the first pass, 97 gave 40 (32 of Phase 13 and
8) and the 3 taken before the shards started gave 32, with the parent filter and with a plain pgrep alike
(`results/dev/rehearse15.out`, `rehearse15_counts.txt`). The rehearsal wrote and renamed the STOP by hand; the driver's
own code for these steps (q, watch_yield, wait_slots, alert_l5, taken unchanged from `p15_driver.sh`) was run by
`t15_yield.sh` with stubs for the detectors, the instrument and the summary: a yield during a pass, the rename and a
second pass; one short excess over the bound (no STOP) and a lasting one (STOP after three checks); a CPU-cap STOP; a
STOP of another kind (exit 5); one resume pass; ALERT_L5 files only when the list grows (`results/dev/t15_yield.out`).
The B statements of `summarize15.py hits` were produced with the final files for both kinds on complete planning folders
('R only' on pilot15_B3_L000 and L003; 'no scheme' on L030, L100 and rehearse15_B3_L141), and the per-pattern check gave
exit 0 on pilot15_B3_L000 and rehearse15_B3_L141 (`results/dev/t15_branches.out`). A further planning pilot on the
desktop (not on these questions): a focused local search on the Brent equations modulo 3 found no valid rank-23 scheme
from random starts even without a support cap (`pilots/sls/README.md`); no GPU question is registered here.

## 2. Questions, in run order

| id | patterns | k | budget | freed sets |
|---|---|---|---|---|
| B3 | each of the 142 library patterns | 3 | 138 | all orbit representatives (248,002) |
| L5 | the 27 library patterns of support 139 to 141 (L000 to L026), in library order | 5 | 137 | all orbit representatives |
| B4 | each library pattern, in library order | 4 | 138 | all orbit representatives (1,239,850) |

Each asks, for library pattern P: is there a scheme of rank at most 23 (freed products may vanish) and support at most
the budget that keeps the supports of 23 - k products of P? L5 has 33,649 representatives for each pattern with a
trivial automorphism group (one of the 27, L014, has two maps).

## 3. Procedure

Instrument: the Phase 14 instrument unchanged (`r14c.py`, `core_nogoods.py`, `run_q14.sh` and `summarize14.py` of
`campaign/phase14_cores`, over the frozen Phase 13 files), code SHA-256
697c779073dba902c435bca10ff75469b3ab261e7ebed32fe313da8a1434ad68 (entry 597), run in its own tree
`/data/ruchita-v2/runs/P15_lib_20261122`, a copy of the Phase 14 run tree's code (campaign folders phase5, phase8,
phase9_more138, phase10_search, phase11_methods, phase13_patterns, the instrument files and library of phase14_cores,
`results/k5_counts.json`, and the reverification folder); `python r14c.py code_sha` in this tree gives the value above.
The controls of Phase 14 (`python r14c.py control controls.json`, the 22 controls of r14x and k1 to k16) were run again in
this tree from 05:50:28Z to 06:47:27Z on 22 November: all_ok, code SHA-256 the value above; their SHA-256 values go into
the pin entry. The driver halts unless controls.json has all_ok and the code SHA-256 of the tree (run_q14.sh checks the
same), and while a controls process runs. The controls copied from the Phase 14 tree are kept aside in `results/dev/` and
not used.

New files (this folder): `p15_driver.sh` (Section 4) and `summarize15.py` (Section 5). A freed set is decided as in
Phase 14 (`r14c.close_set_c`): the whole enumeration of the set (the cegar child) ends before any residual pattern is
decided; at budget 138 a residual pattern for which the pattern solver returns a scheme that `t2core.valid_exact`
accepts with support at most 138 is SOLVED, the scheme is written to the set's HIT file, and the other residual patterns
of the set are still decided. A set with a SOLVED pattern has status SOLVED even when its enumeration stopped at a cap;
the cap is then in the row's cap_reason.

## 4. Compute

Node k999 (shared; 208 cores), processes at nice 19 with one thread each, W = 64 per question. The user, who administers
our use of the node, allowed up to 96 worker processes of ours (ledger 597). Phase 13 runs Q3 and then Q4 with 32
workers; Phase 14's driver waits for them and then runs C2_Q3 and C2_Q4 with up to 64. `p15_driver.sh` (one instance,
lock file) starts a pass of a question only when at most 96 - 64 = 32 shard processes of ours run (processes whose
command line contains `r14x.py run ` or `r14c.py run ` and whose parent is not such a process, so that a child forked by
a shard is not counted before its exec) and no yield is due. A yield is due when Phase 13's Q4 has a DONE file and Phase
14's driver runs (a bash process of ours whose command line is `bash` followed by a path ending in p14_driver.sh; at
06:58:16Z on 22 November `pgrep -af` showed it as `bash p14_driver.sh`, pid 381188). While a pass runs, a watcher checks
every 5 s and, unless a STOP is there already, writes STOP ("yield: ...") into the question when a yield is due or when
more than 96 shard processes run at three checks in a row (for example after a restart by hand of another driver; 90
samples at 0.5 s intervals on 22 November, with Phase 13's Q3 running alone, all counted 32); the shards end at their
next check, within seconds (INTERRUPTED rows); the driver renames the STOP file and resumes the question when the bound
allows. Phase 14's driver checks every 300 s and starts C2_Q3 only when no Phase 13 process runs, so more than 96
workers can run only between such a start and the end of our shards: up to 5 s until the watcher sees the yield (15 s on
the watchdog path, which needs three checks), plus the time for each shard to reach its next check (1 s in the rehearsal
at k = 3; L5 sets take 6 to 9 s on average in the pilots). The CPU of interrupted sets stays in the CPU files and counts
against the caps; a yield does not use up the resume pass. One resume pass follows a pass that left ERROR or INTERRUPTED
rows or unprocessed sets without a STOP. The driver halts (reason in driver15.log, recorded in the ledger before a
restart by hand) on: a missing or stale controls.json or a running controls process at the start, a library other than
142 patterns with 27 of support 139 to 141, the run tree of Phase 13 or 14, a STOP that is neither the CPU cap nor a
yield, a nonzero exit of run_q14.sh, a failed check for unfinished work, a failed summary, report or alert check, a
second-solver disagreement, an error of the CPU sum, a failed per-pattern B check (Section 5) and a contradiction in a
budget-138 report. After a contradiction or a failed B check this phase ends until a new registration. It never starts
or stops the drivers of Phases 13 and 14. To stop the driver cleanly, a STOP file is written into the running question
by hand (its signal traps act only after the running pass).

| id | command (in phase14_cores of the tree; fifth argument W) | planning estimate | rule |
|---|---|---|---|
| B3 | `run_q14.sh B3_<name> <name> 3 138 64 1000 - 81 20` for each name | 248,002 x 0.92 s = 63 CPU-h (the pilot) | to completion; cap 20 CPU-h per pattern |
| L5 | `run_q14.sh L5_<name> <name> 5 137 64 1000 - 85 150` for L000 to L026 in library order | at least 26 x 33,649 x 7.5 s + L014 = 1,860 CPU-h | cap 150 CPU-h per pattern; no pattern starts once the CPU files of L5 sum to 3,000 CPU-h |
| B4 | `run_q14.sh B4_<name> <name> 4 138 64 1000 - 83 40` for each name, in library order | 400 to 600 CPU-h | cap 40 CPU-h per pattern; no pattern starts once the CPU files of B4 sum to 900 CPU-h |

The L5 figure is a lower bound: the 128 sampled sets were all UNSAT, and sets with admissible patterns cost more (Phase
14's pilots: 48 s to 1,629 s). B4 has no pilot: L4 used 413.5 CPU-h at budget 137, the B3 pilot ran at 0.92 s per set
against L3's mean of 1.03 s, and in the B3 pilot folders of L000 and L003 a SOLVED set cost 3.5 s on average against
0.92 s for an UNSAT set (22 and 3,520 sets). A sum cap can end L5 or B4 before their last patterns, which are then
reported as not started. A capped question can exceed a cap, per pass, by one pattern's cap plus the monitor delay of
`run_q14.sh` (about 12 CPU-h).

## 5. Reporting

`summarize13.py` for each question folder; `summarize14.py lib B3_`, `lib L5_` and `lib B4_` (L5's report lists the 115
patterns outside L5 as not started; at budget 138 summarize13 counts SOLVED rows as open, so the lib reports of B3 and
B4 mark patterns with SOLVED rows as incomplete); `summarize15.py hits B3_` and `hits B4_` for the B questions: every
SOLVED scheme of a final row is re-checked (`t2core.valid_exact`, support) and classified by its canonical pattern key
(`r14x.SR.canon_key`): R's pattern, the support-139 pattern, or new. A SOLVED row is 'R only' when its enumeration
was exhausted (cap_reason None), all its SOLVED patterns are valid schemes of support 138 with R's canonical key (under
the pattern maps, products unordered) and every other pattern of the row has a refutation verdict. A library pattern is
B-complete when summarize13 finds consistent headers, every shard, no conflicting duplicate and no missing
representative, every final row is UNSAT, ALL_REFUTED or an 'R only' SOLVED row, there is no new hit and no
contradiction, and every row with cores has the second-solver answer UNSAT; its field class F is summarize13's rule over
the ALL_REFUTED rows and the refuted patterns of the SOLVED rows; the report gives the statement below for each
B-complete pattern. A contradiction is a SOLVED scheme that fails the re-check, has a support other than 138, or lies on
the support-139 pattern; after each B pattern, `summarize15.py check` halts the driver if a HIT scheme of that pattern
fails the re-check or has a support below 138 (results/ALERT_B_<stamp>), and the report after the question halts it on
any contradiction.

Statements. B, for a B-complete pattern P: "every scheme of rank at most 23 (freed products may vanish) and support at
most 138 over F that keeps the supports of any 23 - k products of P has R's support pattern (up to the pattern maps)"
(with "no such scheme exists" when P has no SOLVED row). L5, for a complete pattern P (Phase 14 Section 5): "no scheme
of rank at most 23 (freed products may vanish) and support at most 137 over F keeps the supports of any 18 products of
P". They rest on uncertified UNSAT answers of one solver (r14x's 1-in-100 second-solver sample, which covers UNSAT sets
only; every set closed with cores and exhausted re-solved by glucose4; a set closed without cores, ALL_REFUTED through
residual patterns only or SOLVED, has no second-solver check of the exhaustion of its enumeration), on the R17
certificates behind the cores, and on the identification of core cells by construction (Phase 14 Section 1); B also
rests on the pattern solver and `valid_exact` for the SOLVED schemes and on `canon_key` for their classification.

Hits. A new hit of B (a support-138 scheme off R's pattern) is a result: the per-pattern check writes
results/ALERT_B_NEW_<stamp> and the driver goes on; its HIT file, the scheme, its canonical key and the re-check go into
the B question's ledger entry; a follow-up is registered separately. A scheme of support 137 or less found by B
(ALERT_B_<stamp>, which halts the driver) gets the rule of L5's hits below. Any HIT file of L5 (a
scheme of support at most 137) is found by the watcher within about a minute and listed in
results/ALERT_L5_<stamp> (a new stamped file each time the list of HIT files grows; none is overwritten), and the driver
goes on; the lead verifies the scheme with the campaign's
exact verifier and with the hill's scoring before any claim, and reports it at once.

The ledger gets one entry per question (B3, L5, B4), written from these reports; the pin entry before the first scored
run gives the SHA-256 values of this file, `p15_driver.sh`, `summarize15.py`, `t15_synth.py` and its outputs,
`rehearse15.sh` and its outputs, `t15_yield.sh` and its output, `results/dev/t15_branches.out`, the two pilot sets
files, the new `controls.json` (with its two parts and log) and its code SHA-256, the planning pilot outputs, the
interpreter (the driver's `python` resolves to the one recorded in `controls.json`, which run_q14.sh checks), and the
allowance of 96 workers.

## 6. Not in this phase

k = 5 on library patterns of support 142 to 145; k = 6 on any library pattern; budget 138 with k = 5; library patterns
of support 146 or more; a GPU question; follow-ups of new hits.
