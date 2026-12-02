# Review record, Phase 18 (reduction mod p of flip components)

Council: Reviewers A, B and C (the same three as Phases 13 to 17). Code: the code reviewer. Pre-registration:
campaign/phase18_reduction/PREREG_phase18.md; its Section 11 maps every review condition to the text that answers it.

## Council rounds

| round | document | A | B | C | outcome |
|---|---|---|---|---|---|
| 1 | planning brief, 27 Nov 2026 | proposed the reduction argument | proposed the reduction argument | reviewed | direction: prove that reduction mod p maps flip paths onto mod-p flip paths, instead of a larger dyadic search |
| 2 | planning brief round 2 (theorem, Q1, Q2 census) | GO with conditions, 9 | 8.5 | 8 (induction correct) | conditions written into draft 1 |
| 3 | pre-registration draft 2 | APPROVE with two conditions, 9.5 | APPROVE, 9 | APPROVE | conditions written into draft 3 |
| 4 | pre-registration draft 3 | APPROVE, 9.5 | APPROVE, 9.5 | APPROVE, 9.5 | pinned (ledger 622) |

## Code review

Six rounds on fbp.c, lib18.py, q18.py, t18_synth.py, t18_dry.sh, pin18.sh and run18.sh: rounds 1 to 3 CHANGES (findings T1
to T33, among them the lock before cleaning, BUSY without a row, the dump lock and the q2check rerun limit), round 4 APPROVE
with nits T34 and T35 (fixed), round 5 on the wrappers, round 6 on amendment 1 (the pool loop waits on the in-flight
reserve; ledger 623) APPROVE. Tests at the pin: SYNTH18_OK (52 checks), DRY18_OK (22 checks; 23 after amendment 1).
