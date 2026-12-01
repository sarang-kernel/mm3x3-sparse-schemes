# Pre-registration: exhaustive 4-product rebuild of the 138 at support 137, MOD 5

Written 2026-10-06 21:37 local, BEFORE the sweep runs. Run folder: this directory.

## Question
Is there a scheme, valid mod 5, with support <= 137, sharing at least 19 of its 23 rank-one terms with the
138 (mod 5)? Non-symmetric rebuild. Mod 5 sees coefficients involving 3 and 1/3, which the completed mod-3
sweep (8,855/8,855 four-sets, all UNSAT) cannot.

## Method
* Solver: gfplns.py encoding plus loss-free symmetry breaking (gfplns_sb.py): first nonzero of U and of V in each
  freed product is 1; freed products sorted by first nonzero U position.
  Calibrated: 7/7 SAT at budget 138 (support 138, independently valid); 7/7 UNSAT at 137 agreeing with the
  unmodified solver; mean 64 s vs 384 s, max 100 s.
* Space: all C(23,4) = 8,855 four-sets -> 4465 orbit representatives under the scaled mirror
  (verified mod-5 tensor symmetry: maps Smirnov and Laderman to different valid mod-5 schemes, fixes the 138
  mod 5). Phase 1: the 780 representatives containing slot 2. Phase 2: the other 3685.
* Per instance: wall limit 900 s (9x the slowest calibration instance).

## Stop rules (fixed now)
1. Calibration gate at launch: 5 random four-sets at budget 138 must all be SAT at support 138, else abort.
2. Any SAT at support <= 137: stop immediately; re-validate independently, lift to Q (PRIME=5), check all 729
   identities exactly, compare with known schemes. Nothing is claimed before that.
3. More than 2 TIMEOUT/ERR among the first 100 instances: stop and debug the instrument.
4. Hard deadline: 16 h wall (expected ~11-12 h). On deadline, stop and report exact coverage.
5. TIMEOUT is reported as unresolved, never as UNSAT.

## What each outcome means
* All UNSAT: proven mod 5 -- no support-137 scheme is within 4 rank-one terms of the 138 among schemes whose
  coefficients are 5-adic units (this includes 3, 1/3 and every +/-2^k).
* SAT: a candidate, not a result, until stop rule 2 completes.
