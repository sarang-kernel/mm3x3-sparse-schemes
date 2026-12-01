# Pre-registration: flip-graph population as a core generator

Written 2026-10-07 23:06 local, before the population run.

## Plan
1. Generate: 70 independent flip-graph walks from schoolbook (seeds 1000-1069): up to 4M flips to reach rank 23,
   then 2M flip+basis annealing steps. Every rank-23 end state is saved.
2. Classify each end state: perfect pairing or not; core partition (27 needed cells -> products) up to the
   1,296-element symmetry group; rank fingerprint. Smirnov's core is the reference class.
3. Plant: each NON-Smirnov perfect-pairing core class is planted in the capped mod-3 walk (walk3, plant=given).
   Calibration gate per core: cap = the support of the scheme it came from must be hit; if not, that core's
   negatives are discarded. Then caps descend to 139, 138, 137.

## Stop rules
* Any support <= 137: stop, verify independently (mod 3, lift to Q, 729 exact, hill format, symmetry check).
* A support-138 or 139 hit from a non-Smirnov core is checked against the known 138 / Smirnov 139 by fingerprint and
  core class before it is called anything.
* Total budget: 4 h wall.
