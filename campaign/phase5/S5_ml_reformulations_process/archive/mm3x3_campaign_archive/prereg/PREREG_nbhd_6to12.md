# PREREG: structured-neighbourhood rebuilds of the 138 (6–12 products), mod 3, budget 137 (idea 2)

Motivation: the only known improvement (139 → 138) changed ~19 of 23 products, and all ≤5-product neighbourhoods of
both best schemes are certified empty. So test larger but *related* product sets rather than random ones.

- Families, each with its mirror-closed version:
  - products touching one A, B or C coordinate (27);
  - flip clusters (each product plus all products sharing a factor with it up to scale);
  - unions of the 138's 3-way-cancellation triples (handover fact 7), with and without self-mirror slot 2.
- Sizes 6–12 kept; deduplicated and mirror-orbit reduced: **28 neighbourhoods** (sizes {6: 8, 7: 7, 8: 4, 9: 2, 10: 4, 11: 1, 12: 2}).
  5 are UNSAT by Kruskal; **23 go to SAT**, smallest first. None coincides with P12's case shape (self-mirror slots + 3 pairs).
- Solver: gf3lns_span (span restriction where a flattening has full rank m ≤ 9), cadical153. Per instance: 300M conflicts, 3 h wall.
  LIMIT/TIMEOUT are recorded separately, never counted as UNSAT.
- Calibration:
  - (A) the 3 smallest neighbourhoods at budget 138 return a valid 138;
  - (B) the 2 smallest Kruskal-certified ones return UNSAT at 137;
  - (C) positive control: control_flip.txt (138 + one support-raising flip on products 6 and 15, support 142), rebuilding neighbourhood [3, 5, 6, 7, 8, 10, 11, 12, 13, 15, 19, 20] at budget 141, must return SAT ≤ 141.
- Stop rules: first SAT ≤ 137 (then verify mod 3, lift, exact check, known-scheme check); STOP file; 24 h deadline; completion.
- Workers: 6.


## AMENDMENT 1 (declared before launch 2)
- Launch 1 stopped on its pre-registered rule. Gates A (3/3 valid 138) and B (2/2 UNSAT) passed; **gate C failed**:
  the 12-product positive control timed out at 3 h.
- Control-size scan (138 + flip, budget 141, 30-min limit): 6 products SAT 338 s; 7 products SAT 421 s; 8, 9, 10 products TIMEOUT.
  So exact SAT is a valid instrument only up to 7 freed products on this machine.
- Launch 2 covers only the 10 neighbourhoods of size 6–7 (sets_6to7.json). Gates A and B were already passed in launch 1.
  Gate C is replaced by the size-matched 7-product control [5, 6, 7, 15, 17, 18, 22] at budget 141.
  Limits, stop rules and interpretation are unchanged. Logs: log_launch2.jsonl / status_launch2.json.
- The 13 neighbourhoods of size 8–12 are **not run**: the instrument fails its positive control there, so neither UNSAT nor TIMEOUT would be informative.
