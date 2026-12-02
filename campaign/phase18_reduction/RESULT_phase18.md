# Phase 18 result: reduction mod p of flip components (27 to 28 November 2026)

Registration: `PREREG_phase18.md` (pinned, ledger 622; amendment 1, ledger 623). Results: ledger 624 (P18.Q1), 625
(P18.dumps), 631 (P18.Q2) and 632 (P18.theorem). Rows: `results/q18_q1.jsonl`, `results/q18_dumps.jsonl`,
`results/q18_q2.jsonl.gz`; log `results/q18.log`. CPU 300.0 h (the phase cap): Q1 12.8, dumps 0.5, Q2 286.5, driver 0.2.

## Q1: the theorem's instances

74 rows: 69 CLOSED, 4 NO_STATEMENT, 1 TRUNCATED, no rank drop. R's mod-p components: 972 states (p = 3), 28,125 (p = 5),
268,912 (p = 7), all with minimum 138. Smirnov's: 26,244 (p = 3) and 3,515,625 (p = 5), minimum 139; p = 7 truncated at
10^7 states. R's exact variants and 58 of the 62 support-138 classes have minimum 138 at the first prime whose premise holds
(16 at p = 3, 25 at p = 5, 17 at p = 7); 4 classes have no statement (p divides a coefficient at 3, 5 and 7). Lane A,
C235e and Class D have minimum 139. 50 components were checked in full by the independent Python BFS, 69 closure checks
passed.

## Dumps

Six dyadic flip-search dumps (R_m5 at three denominators, variants A and B, Smirnov) were checked state by state: every
dumped state is an exact scheme, 3-primitive, its image lies in the start's mod-3 component and its image support is at most
its own. All checks passed.

## Q2: closure census of the Heule-Kauers-Seidl collection

The census is an ordered sample and ended at the phase cap in stage 1. Of 17,376 starts (premise holds at p = 3 for all),
the first 15,551 by image support (139 to 167) were processed: 7,706 CLOSED (distinct components of 1 to 903,744 states;
minima 139 to 161, 137 of them 139), 4,348 members of 672 components found earlier, 3,497 TRUNCATED at 10^6 states (no
statement). 1,825 starts (image support 167 to 186) were not run. No rank drop, no lead, no image of support at most 137.
Stage 2 and the registered sampled re-check (q2check) did not run because the cap was reached, so the Q2 statements rest on
fbp.c alone, with its two-implementation agreement on Q1 as the only check.

## Statement for the paper

Let p be a prime and Z ⊆ O ⊆ Z_(p). A p-primitive rank-23 scheme over O whose image mod p admits no reduction and lies in a
closed mod-p flip component without rank drop cannot reach, by flips through rank-23 schemes over O, a scheme of support
below the component's minimum. In particular, no scheme connected to R by flips through rank-23 schemes over Z_(3) has
support below 138, and none connected in this way to Smirnov's scheme has support below 139. This retires the dyadic
breadth-first ladder at caps of 146 and above. Not covered: plus moves and other rank-24 steps (Phase 19 covers
unit-scalar excursions) and coefficients with p in the denominator.
