# Review record, Phase 19 (excursion closure mod p)

Council: Reviewers A, B and C. Code: the code reviewer. Pre-registration: campaign/phase19_excursion/PREREG_phase19.md.

## Council rounds

| round | document | A | B | C | outcome |
|---|---|---|---|---|---|
| 1 | planning brief, 27 Nov 2026 | reviewed | reviewed | reviewed | consensus on direction P: home sets of rank-24 excursions computed exactly mod p |
| 2 | pre-registration draft 1 | CHANGES, 7.5 | CHANGES, 7 | CHANGES, 7 | all three found the non-unit plus-move gap: with a scalar divisible by p the new products can be p-primitive while their image is a split of one product; Theorem 19 restricted to p-adic unit scalars, both non-unit families stated as not covered, a probe added |
| 3 | pre-registration draft 2 | APPROVE with conditions, 8.5 | APPROVE, 9 (asked for minimum counts in the integer-side check) | APPROVE with conditions, 8.5 | conditions written into draft 3 |
| 4 | pre-registration draft 3 | APPROVE, 9.5 | APPROVE, 9.5 | APPROVE, 9 | pinned (ledger 626); optional notes: flag propagation, an f + 2 rerun, the double count of processes when lane B starts |

## Code review

Four rounds on exc19.c, lib19.py, q19.py, z19.py, t19.py, run19.sh and pin19.sh: round 1 CHANGES (U1 to U10), round 2
CHANGES (U11 to U18), round 3 CHANGES (U19 flag propagation through inheritance, U20 to U22 nits), round 4 APPROVE with
nits U23 to U25 (applied before the pin). The code reviewer read the code and did not compile or run it; the tests were run
on the node (T19_OK, 37 checks, 1,848 s).
