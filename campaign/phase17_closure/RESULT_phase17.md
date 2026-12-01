# Phase 17 result: closure of Phase 16's undecided sets at raised limits (28 November 2026)

Registration: `PREREG_phase17.md` (pinned, ledger entry 620). Result: ledger entry 627 (P17.closure). Report:
`results/strata17_20261128T065654Z.json` (written after V1's evaluation), gate reports `results/v1_17_20261128T065653Z.json`
and `results/v2_17_20261127T153817Z.json`, folder summaries `results/E17_*_summary_*.json`, `results/driver17.log`.

## Outcome

No hit (no scheme of support at most 137), no SOLVED row, no conflict. All 120 closure sets (E17_T 86, E17_S35 1, E17_S36 33)
were decided ALL_REFUTED over every field at the raised limits (XCORE_TIMEOUT 43,200 s, CEGAR_TIME_LIMIT 42,000 s, CERT_END
43,000 s, CEGAR_TIMEOUT 43,200 s). CPU 427.6 h (E17_T 214.3, E17_S35 1.2, E17_S36 65.1, V1 137.7, V2 9.3).

Gates: V2 passed (10 of 10 sets decided by Phase 16 rerun at the raised limits, same status and counts). V1 passed (no
disagreement), but decided only 4 of its 7 second-solver-class sets (all 4 agree; 5 were needed) and none of its 4
cegar-class sets; the other 7 ended UNDECIDED at the second-solver time-out. Both classes are therefore unchecked.

## Statements

Block T (11,806 representatives: 3,409 from Phase 13 Q3, 8,311 from Phase 16, 86 from Phase 17) and the strata 27 to 36 are
complete. Their statements use 86 (T), 12 (stratum 35) and 71 (stratum 36) Phase 17 closures of the second-solver class, and
say so in their text. Strata 37 to 42 remain incomplete; sets without a row in this phase: 5,265, 4,623, 2,904, 1,522, 570
and 80.

Programme rule (PREREG_phase17.md Section 6): not met, because the closures used are of a class V1 did not check. As
registered, this is read as a capacity limit of V1, not as a fault of the closures. The incomplete strata and the
undecided sets are named in the paper as the next computation; the route registered for them is a proof certificate of the
core-closed formula, in a later phase with its own registration.
