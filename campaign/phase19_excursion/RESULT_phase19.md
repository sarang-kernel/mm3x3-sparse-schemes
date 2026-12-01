# Phase 19 result: excursion closure mod p (28 November 2026)

Registration: `PREREG_phase19.md` (pinned, ledger entry 626, `pinned19.sha256` 4554f1fd...). Results: ledger entries 628 (P19.Q1),
629 (P19.Q2) and 630 (P19.theorem). Rows: `results/q19_q1_A.jsonl` (lane A: R at p = 3 and 5, Q2, the 16 classes) and
`results/q19_q1_B.jsonl` (lane B: Smirnov, Lane A, C235e, Class D). R's home sets: `results/H/` (sorted state lists, 621 bytes
per state, index in `results/H/index.tsv`; the SHA-256 of each file equals the `h_sha256` of its rows).

## Outcome

No lead (no state of support at most 137 in any home set), no rank drop, no HALT. Every statement has minimum 138 (R and the
support-138 classes) or 139 (Smirnov, Lane A, C235e, Class D). CPU 161.8 h (lane A 228,274 s, lane B 354,251 s), within the
phase cap of 300 CPU-h.

## Home sets by start (maximal rungs with a statement)

| start | p | maximal rungs (f, c24) | min | |H| at the maximal rungs | rungs without statement |
|---|---|---|---|---|---|
| R | 3 | (3, 158), (4, 154) | 138 | 3,056; 2,844 | none (all 14 closed) |
| R | 5 | (2, 146), (1, 150) | 138 | 60,976; 72,332 | (only 3 rungs registered) |
| Smirnov | 3 | (2, 158), (3, 150) | 139 | 26,244; 435,456 | (3, 154), (4, 150) BUDGET |
| Lane A | 3 | (1, 158), (2, 154), (3, 146) | 139 | 26,244; 26,244; 419,904 | (2, 158), (3, 150) BUDGET |
| C235e | 3 | (1, 158), (2, 154), (3, 150) | 139 | 26,244; 26,244; inherited from Smirnov | (2, 158), (3, 154), (4, 150) BUDGET |
| Class D | 3 | (1, 158), (2, 154), (3, 146) | 139 | 26,244; 26,244; 419,904 | (2, 158), (3, 150) BUDGET |
| 16 support-138 classes | 3 | 2 classes as R; 4 at (2, 158), (3, 150); 4 at (2, 158), (3, 146); 6 at (1, 158), (2, 154), (3, 146) | 138 | as R where closed | BUDGET or same as parent above these |

Rungs dominated by a rung without statement were skipped (SKIPPED_DOMINATED), as registered. R's home set grows from its flip
component (972 states) to 1,801 (c24 = 146), 1,960 (c24 = 150 to 158, f at most 2), 2,356 (f = 3 or 4, c24 = 150), 2,844
(c24 = 154) and 3,056 ((3, 158)); no added state has support below 138. Smirnov's home set is its flip component (26,244) up to
(2, 158) and grows to 419,904 at (3, 146) and 435,456 at (3, 150). Of the 16 classes, 2 lie in R's mod-3 flip component; the
other 14 lie in four other components of 972 states, whose home sets have R's sizes where closed.

Q2 (sizing probe): H(R'; 8, 140) and H(R'; 8, 142) are R's flip component (972 states): with rank-24 support at most 142 no
excursion of up to 8 flips leaves it.

## Integer-side check (z19.py, after the ladder)

On R's home set at (2, 158) (seed 19, NMAX 6,000): 1,125 trials over Z, 14 excluded, 1,111 checked, 3,344 steps, 30 returns
by reduction and 20 by a deleting flip, no failure of the checked invariants of the proof of Theorem 19. Plus moves excluded by condition (*)
(a rank-24 product not 3-primitive): 24 of 12,072 with scalars ±1 and 648 of 109,080 with scalars in {±1, ±2, ±1/2}.

## Statement for the paper

Let S be a rank-23 scheme over a ring Z ⊆ O ⊆ Z_(3) whose image mod 3 lies in R's mod-3 flip component. Every scheme reached
from S by flips between rank-23 schemes and by excursions through rank 24 (one plus move with 3-adic unit scalars, at most f
flips through 3-primitive rank-24 schemes of support at most c24, a return by a deleting flip or a reduction) has rank 23 and
support at least 138, for (f, c24) = (3, 158) and (4, 154) and every smaller pair. The other bounds are those of the table.
Not covered: plus moves whose scalars are divisible by p (their images are splits of one product), excursions through
rank-24 schemes that are not p-primitive, and larger f or c24.
