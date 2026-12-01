# Phase 17 brief: closure of Phase 16's time-outs with raised limits

Draft 3, 25 November 2026, after review round 1 (A 7.5, B 7, C 7; GO with changes; process/REVIEW_phase17.md). Not
registered. Pilot rows (not credited): campaign/phase17_closure/pilot/E17_P_rows.jsonl.

## 1. Why

Phase 16 (entry 609) decides R's freed sextuples at budget 137 with the Phase 14 instrument. A set closed with cores is
re-solved by a second solver (r14c.py's xcore step) before its residual patterns are decided; the step has a hard limit of
3,600 s (XCORE_TIMEOUT), and a time-out gives an UNDECIDED row (reason second_solver_timeout). The cegar step has three
limits (CEGAR_TIME_LIMIT 6,000 s checked before each SAT call, CERT_END 7,000 s for the certificates, CEGAR_TIMEOUT 7,200 s
hard; reasons cegar_time_limit_6000_s and cegar_timeout_7200_s). Phase 16's closure passes keep all limits, so a set that
reaches one stays undecided and its block or stratum gets no statement in Phase 16 (PREREG_phase16.md Section 5).

Phase 16 so far: G0 had 11 such sets of 144 (7 at the second-solver limit, 4 at the cegar limit; 10 among the 20 costliest
Q3 sets; entry 615). T: 86 of its 11,806 representatives are undecided after T and XT, all at the second-solver limit
(entry 616). By removed support s, T's time-outs were 0 per cent of its sets for s <= 34, 0.7 per cent at 35 (11 of 1,571),
3.1 at 36 (38 of 1,216) and 9.6 at 37 (37 of 387). The strata 27 to 32 are complete; S33 had no time-out in its first 1,079
sets. The strata 35 and 36 (3,811 and 4,927 sets, with a larger ALL_REFUTED share than T's) are expected to leave some tens
and a few hundred time-outs; S37 is not expected to run within Phase 16's cap.

## 2. Questions

Phase 17 is a closure of sets that Phase 16 registered; it is not a new rebuild question, and Phase 16's record (entries
609 to 616 and its later entries) stays as issued. Its statements are Phase 17's, issued by its own report script from
Phase 16's rows and its own; Phase 16's programme rule is evaluated on these combined statements and says so.

- V1 (validation, from G0): G0's 11 undecided sets, compared with Q3 by G0's rule (same final status; where Q3's row has no
  cap reason, no more enumerated patterns than Q3's). Any disagreement halts.
- V2 (validation, against Phase 16): the 10 decided ALL_REFUTED sets of Phase 16 (T and strata) whose time after the cegar
  step was closest to 3,600 s, and the 3 pilot sets. Decided rows must have the same status, pattern count and core count as
  Phase 16's (the pilot sets: decided, any status agreeing with Q3 if Q3 has them); a disagreement halts.
- C17: every set of Phase 16's folders E16_T, E16_XT, E16_S27 to E16_S37 and E16_X whose final row is UNDECIDED with reason
  second_solver_timeout, cegar_time_limit_6000_s or cegar_timeout_7200_s, in the order T, then the strata in ascending
  removed support, then X's own sets; each block or stratum is run only if its projection fits the remaining cap.

All on R, k = 6, budget 137, pattern cap 5,000. The set files are written by a pinned script at the first start of the
Phase 17 driver, after Phase 16's driver has ended, from Phase 16's final rows; their digests go into the ledger.

## 3. Instrument

campaign/phase17_cores/ (a sibling of phase14_cores, so that the instrument's relative paths to phase13_patterns and
phase10_search resolve as before): a copy of the Phase 14 instrument files (r14c.py, core_nogoods.py, run_q14.sh,
summarize14.py, c_sets.py, p14_driver.sh, the library and results/k5_counts.json), byte-identical except four constants of
r14c.py: XCORE_TIMEOUT 3,600 -> 43,200 s (12 h), CEGAR_TIME_LIMIT 6,000 -> 42,000, CERT_END 7,000 -> 43,000 and
CEGAR_TIMEOUT 7,200 -> 43,200 s. The same file name keeps every driver's worker count ('r14c.py run ') and run_q14.sh
unchanged; r14x.py is imported from the tree's phase13_patterns as before. The four constants are used only as time
limits (checked by grep on r14c.py: XCORE_TIMEOUT only as the xcore child's hard limit; the cegar limits as the cegar
child's limits and in the reason strings; the controls set and restore CEGAR_TIME_LIMIT themselves or use their own 0.5 s
limit; the 1-in-100 sample check uses neither). Its
code SHA-256 differs from Phase 14's (it hashes r14c.py's content); a controls run in that folder (python r14c.py control
controls.json) must be all_ok before the pin. The driver checks mechanically at every start that the folder's files equal
Phase 14's except those four lines. A raised limit changes nothing for a set that never reached the old one; the second
solver's SAT on a core-closed formula still halts the run, and SOLVED rows and HIT files follow Phase 16's hit rule.

## 4. Pilot (25 November 2026, approved: at most three extra worker processes for at most 8 h; not credited)

Three of T's second-solver time-out sets (s = 35, 36, 37) rerun with XCORE_TIMEOUT 14,400 s and pattern cap 1,000: all
ALL_REFUTED (1, 4 and 1 patterns, cores 1, 4 and 1), the second solver answering UNSAT; time after the cegar step about
3,490, 12,400 and 13,690 s; CPU per set 1.3, 4.3 and 4.5 h (mean 3.4 h). The three were not drawn at random (lowest,
median and highest s); the step's time depends on the node's load. The limit is set at 12 h, about three times the longest
pilot time, and the CPU cap bounds the cost; there is no second escalation in this phase: a set still undecided at the
raised limits is listed by reason and left to a later route (alternative (c)).

## 5. Cost, order and gate

After Phase 16's driver ends, 64 worker processes (within 96). Expected sets: T's 86, S35's some tens, S36's a few hundred
(projected from T's rates by s and the strata's sizes), plus any of G0's 11 for V1 and 13 for V2: roughly 300 to 450 sets.
At 1.3 to 5 h per set (mean 3.4 h in the pilot, more for sets that need longer) about 1,000 to 2,200 CPU-h. Cap: 2,500
CPU-h for the phase, a projection gate for each block (its sets x the mean CPU per set measured so far in V1, V2 and earlier
blocks, x 1.2, within the remaining cap), and a block that does not fit is not started (its sets are listed).

## 6. Statements

summarize17.py (pinned) reads Phase 16's folders with summarize16.py's rules unchanged and Phase 17's folders E17_* with
its own header expectations (the copy's code SHA-256 from its controls.json, k, budget, pattern cap, set-file name and
digest from manifest17). A Phase 17 row replaces a Phase 16 row only when that row is UNDECIDED with one of the three
named reasons. A block or stratum is complete when every representative has a deciding row (Phase 16's, Phase 17's) or a
credited Q3 row. Each statement gives the representatives by source (Q3, Phase 16, Phase 17), the raised limits, the
copy's code SHA-256 and the digest of the list closed here, and lists sets still undecided by reason; a table gives per
closed set the time after the cegar step and its CPU. Regression test: with no E17 folder, summarize17 reproduces
summarize16's strata output on the real Phase 16 folders byte for byte (apart from its own fields).

## 7. Alternatives considered

(a) Accept the incomplete blocks and strata and report the undecided sets by reason (Phase 16's default). (b) Raise only
the second-solver limit, with a conditional later stage for cegar time-outs (Reviewer C's option; not taken: one rule now,
and raising a limit changes nothing for sets that never reached it). (c) Replace the second-solver re-solve by a proof
certificate (DRAT/LRAT) of the core-closed formula: stronger, a new instrument with its own controls; for sets still
undecided after this phase.
