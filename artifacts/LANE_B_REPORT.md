# Lane B report — 3x3 matrix multiplication, support 137 hunt

Session scope: Lane B (section 7 of HANDOVER.md). All walks used seeds >= 10000.
No 137 was found. Two structural findings and one methodological bug are below; the bug
invalidates a class of experiments that are easy to run by accident, so it is the most
immediately actionable item.

## 0. Bundle verification (independent)

All 7 bundled schemes were re-derived from scratch and verified **exactly over Q** --
0 of 729 Brent identities fail in every case. Reproduced independently:

| file | rank | support | cell-hits | coefficients |
| --- | --- | --- | --- | --- |
| `school.txt` | 27 | 81 | 27 | {1} |
| `best138_solution.json` | 23 | 138 | 169 | 13 values: +/-1/8, +/-1/4, +/-1/2, +/-1, +/-2, +/-4, and -8 (no +8) |
| `ours138_mod3.txt` | 23 | 138 | 169 | +/-1 (mod 3) |
| `smirnov.txt`, `ours139.txt`, `smirnov139_solution.json` | 23 | 139 | 163 | +/-1 |
| `laderman.txt` | 23 | 153 | 219 | +/-1 |

Facts 4-7 all reproduce: the 138 is mirror-symmetric in **values** mod 3; parity law
138 = 4 + 2*67; cancellation spectrum 65 pairs + 4 triples (169 = 27 + 2*65 + 3*4);
Smirnov's 139 is 68 pairs + 0 triples (163 = 27 + 2*68). The mirror fixes exactly 9 of
621 positions, 3 each in slots 0, 2, 22, and `pi` fixes exactly those slots.

One correction to the framing in section 7, item 4 (Non-perfect-pairing designs): "every known sparse scheme computes each needed
product exactly once" is false for the hill baseline. **Laderman covers the 27 needed
cells 35 times** (19 slots x1, 4 slots x4). It is already a non-perfect-pairing design and
is therefore a natural seed for Lane B item 4, which currently has no starting point.

## 1. The symmetry class is a free parameter, and fact 5 is specific to one choice

The monomial symmetry group of the needed-cell set (permutations of the three index sets
X, Y, Z, together with the role permutations that preserve the triangle structure) has
order **1296**. It contains **135 non-identity involutions in 5 conjugacy classes**.
Conjugation is by position permutations, so it preserves support: one representative per
class suffices.

| class | size | role perm | fixed positions per self-mirror slot | fixed needed-cells |
| --- | --- | --- | --- | --- |
| 0 | 54 | transpose-type | 3 | 3 |
| 1 | 27 | identity | 7 | 3 |
| 2 | 27 | identity | 3 | 1 |
| 3 | 18 | transpose-type | 9 (cells) / 3 (pos) | 9 |
| 4 | 9 | identity | **15** | 9 |

Smirnov's mirror lies in class 0. `make_mirror(g, pi)` rebuilds `mirror_map.txt`
bit-for-bit from the class-0 element plus `pi.txt`, and Smirnov's core is confirmed
equivariant (`phi(g.c) == pi(phi(c))`) with the 19x1 + 4x2 profile.

Total mirror-fixed positions = (fixed positions per self-mirror slot) x (number of
pi-fixed slots F). Enumerating the core structures compatible with the 19x1 + 4x2 profile
gives, for each class, several admissible F:

| class | admissible F -> total fixed positions |
| --- | --- |
| 0 | F=3 -> **9 (Smirnov's choice)**, F=5 -> 15, F=7 -> 21 |
| 1 | F=3 -> 21, F=5 -> 35, F=7 -> 49 |
| 2 | F=1 -> 3, F=3 -> 9, F=5 -> 15 |
| 3 | F=9 -> 27, F=11 -> 33, F=13 -> 39 |
| 4 | F=9 -> **135**, F=11 -> 165, F=13 -> 195 |

**Consequence for fact 5.** The parity law is support = f + 2*(mirrored pairs), where f
counts nonzeros on the mirror-fixed positions. Fact 5's conclusion -- that a symmetric 137
needs an odd f among only 9 positions, hence must touch slots 0, 2 or 22 -- is a
consequence of choosing class 0 with F=3. It is not intrinsic. Under class 0 with F=7 the
constraint spreads over 21 positions; under class 4 with F=9 it spreads over 135, where
parity is essentially unconstrained. If Lane A's slot-2 triple lead stalls, that is the
reason to look at a different (class, F) rather than at a cleverer move set.

### Search result (negative, and weak)

16 configurations -- classes 0 (F=5,7), 1 (F=3,7), 2 (F=1), 3 (F=9), 4 (F=9,13), two
randomly drawn equivariant cores each -- were run with `walk5` at cap **139**, seeds
10000-10019.

* **0 hits in all 16 configurations (320 seeds).**
* Control in the same harness and seeds (Smirnov's mirror + core): **4 hits, all support 138**.

Honest strength of evidence: this is weak. Each (class, F) admits a very large number of
equivariant cores and only 2 were sampled, at 20 seeds each. It shows the alternative
subspaces are not *trivially* productive; it does not show they are empty. The cheap
follow-up is many more cores per configuration rather than more seeds per core.

## 2. The 138's mirror symmetry is a *scaled* symmetry, trivial exactly mod 3

This refines fact 4, which says the 138 is "exactly mirror-symmetric mod 3".

Over Q the 138 is mirror-symmetric **only in its zero pattern**. Its values are not
mirror-invariant. Fitting the per-position ratio a[mirror(p)] / a[p] to the model
`ratio = c(t,s) * m(s,e)` (per-product scalar times global position factor) succeeds with
**zero inconsistencies** on all three roles, and the global factors are exactly a diagonal
basis change:

    d_X = diag(2^-2, 1, 2^-2),   d_Y = 1,   d_Z = diag(2^2, 2^2, 1)

acting as U:(x,y) -> d_X(x), V:(y,z) -> d_Z(z), W:(z,x) -> d_Z(z)^-1 d_X(x)^-1, which is
the standard diagonal sandwiching; wherever all three roles of a slot are determined, the
three ratios multiply to exactly 1, as the product-rescaling freedom requires.

The resulting multiplier, determined on all 621 positions, is

    **lambda(p) = (-2)^k,    k in -5..5**

and it satisfies lambda(p)*lambda(mirror(p)) = 1 identically. **Since -2 = 1 (mod 3),
lambda is identically 1 mod 3 and non-trivial at every other prime** (4 distinct values
mod 5, 6 mod 7, 5 mod 11, 11 mod 13). That is the entire reason the value symmetry appears
exact mod 3. The reduced 138 satisfies the scaled mirror at p = 3, 5, 7, 11, 13.

**Consequence for Lane B item 3.** "Mod 7 symmetric walk" as specified is ill-posed: the
symmetry `x[p] == x[mirror(p)]` that `walk5` enforces is a mod-3 artifact. At any other
prime the condition to enforce is `x[mirror(p)] == lambda(p) * x[p]`. A walk enforcing the
naive version at p != 3 excludes the 138 and everything near it.

## 3. Methodological bug: planting the core as all-ones is valid only mod 3

At the 81 core positions the 138's values mod 3 are **1, all 81 of them**. At other primes
only **49 of 81** are 1 (mod 7 the rest are spread over 2,3,4,5,6). So invoking any of the
walks with the bundled `smirnov_core.txt` and `plant=ones` at p != 3 pins 32 coefficients
to values the target does not have: **the target is not in the search space and the run is
guaranteed to find nothing.**

This is section 8's "generalised code must be tested on the new case" with a sharp edge,
and it is silent -- the run simply reports 0 hits. It cost this session two rounds of
experiments. Any mod-p run must use `plant=given` with a core carrying the true residues
(`core_mod{p}.txt`, included).

Discarded as invalid for this reason: 40 seeds of cap-138-from-core at p=5,7,11,13, and
160 seeds of cap-137-near-138 at p=5,7,11,13. They are not evidence of anything.

## 4. New tools, calibrated

* **`walk6.c`** -- `walk4` (general p, init scheme, mfree) merged with `walk5` (every move
  mirrored). The slot involution is derived from `mirror_map.txt`, so no `pi.txt` is
  needed and the free-term set is always mirror-closed. RNG seeding copied from `walk5`,
  so at p=3 it must reproduce `walk5` exactly. **It does: identical 4 hits at identical
  iteration counts (seed 13 @976086, 15 @35618, 18 @108217, 19 @61389).**
* **`walk7.c`** -- `walk6` plus the scaled mirror, reading a 621-entry multiplier table and
  refusing to start unless `lambda(p)*lambda(mirror(p)) == 1 (mod p)` everywhere. A
  mirror-fixed position with lambda != 1 is pinned to zero (does not occur for this
  lambda: it is 1 on all 9). At p=3 the table is all ones and walk7 reproduces walk5
  bit-for-bit.
  Usage: `walk7 p core plant(ones|given) init|none mfree cap s0 s1 n1 n2 T outdir [lambdafile]`

Calibration, the only reason the negatives below mean anything -- wipe 14 of 23 products
from the 138 and ask for cap 138 back (the `walk4` 20/20 protocol):

| p | 3 | 5 | 7 | 11 | 13 |
| --- | --- | --- | --- | --- | --- |
| recovered, `plant=ones` (wrong) | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 |
| recovered, `plant=given` (correct) | **20/20** | **20/20** | **20/20** | **20/20** | **20/20** |

With `plant=ones` a sweep of mfree = 2,4,6,8,10 at p=5 and p=7 also gives 0/20 throughout
-- failing to repair even 2 freed products is what exposed the bug.

## 5. Calibrated negative results at cap 137

All with the scaled mirror, `plant=given`, Smirnov's class-0 F=3 configuration,
seeds from 10000, n1=n2=200000, T=1.5:

| run | p | freed | seeds | hits |
| --- | --- | --- | --- | --- |
| p3_m14 | 3 | 14 | 100 | 0 |
| p5_m14 | 5 | 14 | 100 | 0 |
| p7_m14 | 7 | 14 | 100 | 0 |
| p11_m14 | 11 | 14 | 60 | 0 |
| p13_m14 | 13 | 14 | 60 | 0 |
| p5_m23 | 5 | all | 100 | 0 |
| p7_m23 | 7 | all | 100 | 0 |
| p7_m18 | 7 | 18 | 100 | 0 |

**720 calibrated seeds at cap 137 across p = 3, 5, 7, 11, 13: 0 hits.** Nothing is
*proven* here -- these are searches, not certificates -- but unlike the discarded runs the
target was reachable in every one of these spaces.

Taken with Lane A's mod-3 results, the capped walk now looks exhausted at 137 in Smirnov's
configuration at every prime that can see the 138's coefficient class, not just mod 3.

## 6. Suggested next moves

1. **Many cores per alternative configuration** (section 1), at cap 138 first. Current
   evidence against the alternative classes is 2 cores deep and should not be trusted.
2. **Non-perfect-pairing from Laderman** (item 4). It is the one known scheme that already
   covers needed cells multiply; `walk7` with a Laderman-derived core is a concrete start,
   where previously item 4 had none.
3. **Exact SAT with the scaled mirror**, i.e. `gf3lns.py`/`gf3target.py` generalised to
   p=7 with the lambda constraint, which turns the 720-seed silence into certificates.
   This is the highest-value follow-up: the walk is clearly at its limit, and exact methods
   at p != 3 have never been run because the correct symmetry was not known.
4. Drop the mod-7 **unscaled** symmetric walk from the plan entirely.

## Files

* `walk6.c`, `walk7.c` -- new tools (build: `gcc -O3 -o walk7 walk7.c -lm`)
* `mirror_lambda_p{3,5,7,11,13}.txt` -- the scaled-mirror multiplier tables
* `core_mod{3,5,7,11,13}.txt` -- Smirnov's core with true residues, for `plant=given`
* `ours138_mod{5,7,11,13}.txt` -- the 138 reduced to each prime (support 138, verified)
* `altmirrors/` -- the 16 alternative configurations (`mirror_map.txt`, `pi.txt`, `core.txt`)
* `mirror_scaling.png` -- the lambda structure and its mod-3 collapse
