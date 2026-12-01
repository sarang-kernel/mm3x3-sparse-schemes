# Correction for the Lane B record: the mod-7 symmetric walk was dropped on a tool artifact

`REPORT.md` §5.8 records "Mod-7 symmetric walk: negative -- 0/12 at cap 138 on Smirnov's core
(the 138 is a valid mod-7 scheme with full support). Dropped." The claim table carries it as
**Empirical (0/12)**, and the addendum hardens it to "the shape law ... does not make mod-7 walks work".

That conclusion rests on a search space that provably did not contain the target. Two independent
encoding faults, either one sufficient:

1. **All-ones core planting is valid only mod 3.** At the 81 core positions the 138's values are
   1 in all 81 cases mod 3, but only 49 of 81 at p = 5, 7, 11, 13. Planting ones at p = 7 pins 32
   coefficients to values the target does not have.
2. **The naive value mirror is valid only mod 3.** The 138's mirror symmetry over Q is a *scaled*
   symmetry, `x[mirror(p)] = lambda(p) * x[p]` with `lambda(p) = (-2)^k`. Because -2 = 1 (mod 3) the
   multiplier is identically 1 there and nowhere else. Enforcing `x[mirror(p)] == x[p]` at p = 7
   excludes the 138.

## The 2x2 that separates instrument from result

All runs: Smirnov's mirror map, cap 138, same binary (`walk7`), p = 7 unless stated.

| | mirror | core planting | task | hits |
| --- | --- | --- | --- | --- |
| A | naive | all-ones | from scratch, seeds 10000-10011 | 0/12 |
| B | scaled `(-2)^k` | true residues | from scratch, seeds 10000-10011 | 0/12 |
| C | scaled `(-2)^k` | true residues | repair: 14 of 23 products wiped, seeds 1-20 | **20/20** |
| D | naive | all-ones | repair: 14 of 23 products wiped, seeds 1-20 | 0/20 |
| E | p = 3, scaled (= naive there) | true residues | from scratch, seeds 11-20 | 4/10 |

* **A reproduces the reported 0/12.**
* **D is the diagnosis.** With 14 of 23 products wiped the answer is nine products away and the rest
  of the scheme is frozen at the correct values. A correct instrument solves this trivially -- C does,
  20 times out of 20. The configuration actually used solves it 0 times out of 20. It was broken.
* **B is the honest nuance.** With the encoding fixed, the *from-scratch* mod-7 walk still scores 0/12.
  Compared with E (4/10 at p = 3), this says the capped walk weakens as p grows -- the move set is
  p-1 values per position instead of 2 -- which matches the handover's note that mod 5 was "too weak
  from scratch". So the reported *number* was reproducible, for a reason unrelated to the one assumed.

## Corrected claim-table rows

| Claim | Old status | Corrected status |
| --- | --- | --- |
| Mod-7 symmetric walk cannot find the 138 | Empirical (0/12) | **Withdrawn** -- measured with an encoding that excluded the target |
| The shape law does not make mod-7 walks work | Empirical (12 seeds) | **Withdrawn** -- same encoding |
| Mod-7 symmetric walk, from scratch at cap 138, finds nothing | -- | **Empirical (0/12)**, correct encoding; p = 3 control 4/10 |
| Mod-7 symmetric walk in repair mode reaches the 138 | -- | **Empirical (20/20)**, 14 of 23 products freed |

## Why this matters for the campaign

The useful 137 searches are run in repair mode around the 138, not from scratch. That is precisely the
mode in which the mod-7 symmetric walk works once the encoding is fixed. The lead was closed on evidence
from the one mode where it was never going to be informative.

The same correction applies to any mod-p experiment in the corpus that used `smirnov_core.txt` with
`plant=ones`, or enforced the unscaled mirror at p != 3. Multiplier tables (`mirror_lambda_p{3,5,7,11,13}.txt`),
true-residue cores (`core_mod{p}.txt`) and the solver (`walk7.c`) are in `lane_b_handover.tgz`.
