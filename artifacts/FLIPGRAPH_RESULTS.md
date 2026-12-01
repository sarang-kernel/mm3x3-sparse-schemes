# A core-free search: the mod-3 flip graph (results)

Goal: search for sparse rank-23 schemes without Smirnov's planted core or any imposed symmetry, i.e. outside the
framework every previous success used.

## What was built (all new to this project)

| component | what it does | validation |
| --- | --- | --- |
| `flipgf3.c` | flip-graph walk over GF(3): flips (rank kept), reductions (rank -1), plus moves (rank +1); every state is an exact valid scheme | CHECK mode re-verifies all 729 identities after **every** move; no failures |
| basis descent (in `flipgf3.c`) | cyclic single-sided basis change over GL3(F3) (11,232 matrices per side), derived from A->XAY^-1, B->YBZ^-1 | reproduces the project's own Python sweep exactly (313 -> 250 -> 204 -> 169); 138/139/153 are local minima, as previously proven; validity kept under 20 random basis changes |
| basis hopping | random-restart basis search | **control: scrambled Smirnov 139 (support 320) -> 139 in 400/400 restarts; scrambled 138 (315) -> 138 in 400/400** |
| hybrid | flips + periodic basis descent | as above |
| `lnsdescent.py` | exact rebuild descent (symmetry-broken SAT) from any start | each step independently re-validated |
| fingerprint | multiset of (rank u, rank v, rank w) per product mod 3; invariant under basis change and role permutation | 138: 15/4/4, Smirnov 139: 11/8/4, Laderman has rank-3 factors |

## Results

1. **Rank 23 from schoolbook, unaided.** Starting from the 27-product schoolbook algorithm, 16 of 28 seeds walked down
   to rank 23 by flips and reductions alone (12 stalled at rank 24-25 within 4M flips).
2. **Supports from scratch:** best per seed after flip+basis annealing: 143, 144, 147, 148, 148, 149, 150, 150, 151,
   152, 157, 159, 162, 169, 169, 172. Ten of sixteen beat Laderman's 153.
3. **The undirected walk finds Smirnov's structure by itself.** The 144 has Smirnov's fingerprint; the 143 has a
   different fingerprint but its core (which product computes which needed term) is **Smirnov's core up to the
   1,296-element symmetry group**. The 143 lifts to an exact rational scheme with coefficients +/-1 (support 143,
   0/729 failures over Q).
4. **Calibration was not passed by the flip graph itself.** From the 144 and 143 it could not reach 139/138:
   - 30M-step annealing (7 runs): zero improvement;
   - 400 random basis restarts: 144 and 143 are already basis-optimal (so 144 is NOT Smirnov's 139 in another basis);
   - ~100 exact random 4-product rebuilds each (plus a few 5-product): zero improvement.
5. **Planting the 143's core** in the capped mod-3 walk: cap 143 4/14 (calibration), cap 141 5/28, cap 140 10/56,
   cap 139 8/56, cap 138 0/28; 13 distinct files at support 139. All 13 have Smirnov's fingerprint and lift to exact
   +/-1 schemes: consistent with Smirnov's 139 in a rotated frame. **Not new**, because the core is Smirnov's.

## Instrument problems caught before they became results

* Laderman's scheme has **no** pair of products sharing a factor mod 3: it is an isolated point in the flip graph.
  The first runs reported "153 on every seed" because the walker never moved.
* Random sampling of flip partners failed ~28% of the time and each failure triggered a plus move, pinning the rank
  at the ceiling. Fixed by exact enumeration of candidate pairs.

## What this says

* The flip graph is a working, core-free explorer, and the hybrid with basis search is essential (313 -> 169 from
  basis alone). It is not, at this budget, a search engine for the record region.
* Independently of the campaign, an unbiased walk from schoolbook gravitates to Smirnov's core and fingerprint.
  This is evidence (not proof) that Smirnov's structure dominates the low-support landscape mod 3 at rank 23, which
  supports, rather than undermines, the campaign's anchoring on it.

## On SDP / lattice formulations (user suggestion)

The archives record SDP lifts as tried without going below 139. Lattice reduction needs a linear problem; the
Brent equations are trilinear, and when two of U, V, W are fixed the third is uniquely determined (handover fact 8),
leaving nothing to reduce. Lattice methods already enter where the problem is linear: rational reconstruction when
lifting mod-p schemes to Q.
