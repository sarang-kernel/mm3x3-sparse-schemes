# PREREG: MAP-Elites over core classes (idea 5)

Overlap check: S9 (population snapshot of core classes) and P15 (Lane B core screening) were one-off.
No earlier effort maintained a continuously improved archive across core classes.

- Archive cell:
  - perfect-pairing schemes: core class, canonical under the 1296 group (classify_cores.py, calibrated in S9);
  - non-perfect schemes: their cell-multiplicity profile.
  The elite is the lowest-support valid rank-23 mod-3 scheme in the cell.
- Seeds: the 47 rank-23 population schemes (S9), the 138 (mod 3) and Smirnov's 139.
- Loop:
  1. Pick a cell **uniformly** (not by support).
  2. Mutate its elite with one flip-graph walk (flipgf3: 300k annealing steps, T 1.0→0.3, plus-prob 0.003, L 30,
     basis descent every 20k steps).
  3. Offer both the walk's best state and its final state to the archive.
  4. Insert if a cell is new, or if support improves within an existing cell.
  The walker verifies validity of every saved state; any BUG stops the run.
- Gates (checked at 15 min):
  - (a) the initial archive has the 8 perfect classes of S9, with the Smirnov-class elite = the 138;
  - (b) at least 20 mutations, no walker BUG.
- Stop rules: any rank-23 support ≤ 137; any rank < 23; STOP file; 8 h deadline.
- Outcome measures:
  - number of cells;
  - best support per non-Smirnov class versus the start (C01 144, C02 151, ...);
  - whether any non-Smirnov class gets to ≤ 143, matching Smirnov's class in the population run.
- Workers: 6.


## LAUNCH 2 (declared): archive merged with the HKS census
- Seeds2: the best mod-3-basis scheme of each of the 28 census cells (RESULT_hks_census.md). They are offered to the existing
  115-cell archive with the same key function, which was checked identical to the census cell keys. They enter only where they beat the archive.
- Gate: after seeding, the archive must contain both 142s: cell0002 (non-perfect) and cell0001 (C01) at 142.
- Same mutation operator, uniform cell selection, stop rules (≤ 137, rank < 23, STOP), 8 h deadline, 6 workers.
- Question: do diversity-preserving, non-local flip walks get below 142 outside Smirnov's class, or below 138 inside it?
