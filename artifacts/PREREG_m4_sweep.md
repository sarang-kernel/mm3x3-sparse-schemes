# Pre-registration: exhaustive 4-product rebuild of the 138 at support 137, mod 3

Written 2026-10-06 09:48 local, BEFORE the sweep runs.

## Question
Is there a scheme, valid mod 3, with support <= 137, that agrees with the 138 (mod 3) on at least 19 of its
23 products? Non-symmetric: no mirror constraint is imposed on the rebuild.

## Why this, why now
Every exact exclusion near the 138 so far is either symmetric (gf3bbsym, symsat3, gfpbbsym) or a random sample
(5 random 4-sets mod 3, 13 mod 5). The complete non-symmetric 4-product neighbourhood has never been checked.
It is finite, cheap, and returns a certificate either way.

## Method
* Solver: gf3lns.solve, encoding unchanged (calibrated: 6/6 random sets SAT at budget 138, 16/16 UNSAT at 137
  in 11-30 s each with 7 workers).
* Space: all C(23,4) = 8,855 four-sets, reduced to 4,465 orbit representatives under the mirror (a verified
  tensor symmetry that fixes the 138 mod 3).
* Phase 1: the 780 representatives containing slot 2 (the near-miss slot: deleting one W entry of slot 2 gives
  support 137 with exactly one identity wrong). Phase 2: the other 3,685.
* Per instance: wall limit 300 s (10x the slowest observed) and a 10M-conflict backstop inside the solver.

## Stop rules (fixed now)
1. Calibration gate at launch: 5 random sets at budget 138 must all be SAT, else abort.
2. Any SAT at support <= 137: stop immediately. Re-validate with independent code, lift to Q, check all 729
   identities exactly, check against known schemes. Nothing is claimed before that.
3. More than 2% TIMEOUT/LIMIT/ERR among the first 100 instances: stop and debug the instrument.
4. Hard deadline: 4.5 h wall for both phases combined. On deadline, stop and report exact coverage.
5. TIMEOUT and LIMIT are reported as unresolved, never as UNSAT.

## What each outcome means
* All UNSAT: proven (mod 3) -- no support-137 scheme is within 4 products of the 138 in any scheme whose
  coefficients are units mod 3 (which includes every +/-2^k scheme). Says nothing about 3 or 1/3 coefficients.
* SAT: a candidate, not a result, until stop rule 2 completes.
