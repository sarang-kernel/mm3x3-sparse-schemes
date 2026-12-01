# Attempt at 137: exact symmetric SAT at p != 3

## What was built

`gfpbbsym.py` -- exact mod-p SAT over MIRROR-SYMMETRIC neighbourhoods. This is the solver the corpus was
missing: `gf3bbsym.py`/`symsat3.py` are symmetric but mod-3 only, `gfplns.py` is general-p but non-symmetric.
It extends `gfplns.py`'s encoding (one-hot coefficients, mod-p counters per identity) with the SCALED mirror

    x[mirror(q)] == lambda(q) * x[q]   (mod p),    lambda(q) = (-2)^k

over a mirror-closed freed set (the 3 self-mirror products plus chosen mirrored pairs). Both members of each
pair carry their own variables and are tied by the lambda clauses, so the identity encoding is unchanged from
the calibrated original. Optional shape cap (at most k nonzeros per factor).

Why this region: every exact 137-exclusion in the corpus is mod 3. By the reduction law a 137 whose
coefficients involve 3 or 1/3 does not reduce mod 3 at all, so no amount of mod-3 proof touches it. p = 5 and
p = 7 are where that "thirds" world becomes visible.

## Calibration (the gate)

| check | expected | got |
| --- | --- | --- |
| p=3, pair (18,21), budget 138 | SAT (their gf3bbsym: SAT ~2 s) | SAT, support 138, freed [0,2,18,21,22], 8 s |
| p=3, pair (18,21), budget 137 | UNSAT (theirs: UNSAT ~4 s) | UNSAT, 8 s |
| p=5, pair (18,21), budget 138 | SAT -- the 138 is in the space | SAT, support 138, 2 s |
| p=7, pair (18,21), budget 138 | SAT -- the 138 is in the space | SAT, support 138, 33 s |

Matches their calibrated mod-3 solver exactly, and recovers the 138 at both new primes.

## Result: k = 1, budget 137 -- COMPLETE

All 10 mirrored pairs, at p = 5 and p = 7, uncapped (no shape assumption), 299 s total:

**20 of 20 UNSAT.**

These are the first exact 137-exclusions outside mod 3. They close the k=1 symmetric neighbourhood of the 138
in the coefficient world containing thirds, which the existing mod-3 proofs cannot reach.

## Result: k = 2, budget 137 -- INCONCLUSIVE

All 45 choices of two mirrored pairs at p = 5, shape cap 3, 7-minute per-case bound:
**3 UNSAT, 42 timeouts, 0 SAT** (45 of 45 cases logged). No 137 was found, but the sweep does not exclude one.

Scaling finding: these instances need hours each, not minutes. At p = 3 the shape-capped k=2 cases run in
3-22 s (their addendum); at p = 5 the three that finished took 133 s, 276 s and 411 s and the rest exceeded
420 s. The product encoding carries (p-1)^3 clauses per cell per freed product -- 8 at p=3, 64 at p=5,
216 at p=7 -- so k=2 at p=5 is roughly 10-100x the mod-3 cost. Budget ~2 h per instance.

## No 137 was found.

## Caveat on what the UNSATs mean

They exclude schemes symmetric under one specific involution: the map in `mirror_map.txt` together with the
multiplier lambda inherited from the 138. Rescaling a freed product by (alpha,beta,gamma) with
alpha*beta*gamma = 1 is free and can renormalise lambda on mirrored pairs, so for pairs the gauge is without
loss of generality. It is NOT for the W-factor of a self-mirror product, where lambda is gauge-invariant.
A 137 symmetric under a different multiplier there is not excluded by these runs.

This caveat applies equally to the existing mod-3 results, which impose lambda == 1 -- that is the 138's gauge
mod 3, not the only possible one. Worth stating explicitly in the claim table.

## Next

1. Re-run the 42 unresolved k=2 instances at p=5 with a ~2 h bound (about 15 h on 8 cores; trivially parallel).
2. Then k=2 at p=7, and k=3 at p=5 with the shape cap.
3. Scan the self-mirror W gauge, or encode lambda on those positions as variables rather than constants --
   the cleaner fix, and it removes the caveat above for all primes at once.
