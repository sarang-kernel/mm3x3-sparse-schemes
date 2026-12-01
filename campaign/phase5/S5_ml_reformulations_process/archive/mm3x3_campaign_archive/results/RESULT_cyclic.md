# New instrument: exact rebuilds inside the cyclically symmetric subspace (Oct 12 2026)

## Idea
The 3×3 product is invariant under rotating the roles of A, B, C; in our coordinates this is (u,v,w) → (v,w,u) with no index shuffle (checked:
the image of Smirnov's scheme is again exact). A scheme invariant under it consists of F cube products (u,u,u) and K = (23−F)/3 orbits of 3
products, so support ≡ 0 (mod 3) (Lane B's law) and 138 is an allowed value. Freeing k generators changes 3k or more products with only 27k unknowns.
Nothing in the campaign had solved this subspace exactly; Lane B ran only capped walks with planted cyclic cores.

## Instrument checks
- Encoder soundness: planting the known cyclic 147 (Ballard–Ikenmeyer–Landsberg–Ryder, arXiv 1801.00843, "addtlthree") → SAT in 1.5 s, exact over Z.
- Fully global solve (nothing planted): **fails its control**. It cannot rediscover the 147/150/153/201 at their own support in 30 min, at any shape
  (F = 2, 5, 8, 11). Not used.
- Partial rebuilds: 3 orbits of the 147 (9 products) → SAT at 147 in 30 s; 2 cubes + 3 orbits (11 products) → SAT in 66 s; 5 orbits (15 products) → TIMEOUT.
  Negative control: 3 orbits at budget 144 → UNSAT in 401 s. So exact rebuilds of 9–12 products work here, versus a ceiling of 7 without the symmetry.
- Positive data: six exact cyclic schemes from BILR parsed and verified over Z: supports 147, 150, 153, 186, 186, 201 (all ±1). None of the 17,376
  HKS schemes is cyclic as written.

## Results (every k-generator subset at budget support − 3, mod 3; TIMEOUT never counted as UNSAT)
| start scheme | cubes F | generators freed | budget | subsets | UNSAT | TIMEOUT (1 h) | status |
|---|---|---|---|---|---|---|---|
| start_addtlthree_F2_s147.txt | 2 | 3 (3–9 products) | 144 | 84 | 84 | 0 | complete |
| start_addtlthree_F2_s147.txt | 2 | 4 (6–12 products) | 144 | 126 | 118 | 8 | complete |
| start_lad_F5_s153.txt | 5 | 3 (3–9 products) | 150 | 165 | 163 | 2 | complete |
| start_twofix_F2_s150.txt | 2 | 3 (3–9 products) | 147 | 84 | 84 | 0 | complete |
| start_twofix_F2_s150.txt | 2 | 4 (6–12 products) | 147 | 126 | 93 | 13 | running |

No level produced an improvement. Not yet run when this was written: 153 k=4, 186 k=3, 201 k=3 (chain continues on disk; see LAUNCHES.md).

## What it means
- The best known cyclic scheme (147) cannot be improved by rebuilding any 3 generators (9+ products) and, for 118 of 126 subsets, any 4 generators (12+ products), mod 3.
  The 150 and 153 are likewise rigid at 3 generators. This mirrors the non-symmetric picture: rigidity at every scale we can reach exactly.
- The cyclic subspace lets exact methods reach 12-product changes, which is new, but still well short of the ~19-product step the only known
  improvement (139 → 138) required, and the subspace's best known point starts 9 above the 138.
- Any cyclic scheme ≤ 138 would be new (none below 147 is known), so a hit here would matter; none appeared.

Run folder: Documents\mm3x3-sweeps\cyclic (cyc3sat.py encoder, symdescent.py driver, chain.py, logs per level, PREREG.md with amendment).


## Status at archive time (2026-10-12 20:39)

| start | k | instances | UNSAT | TIMEOUT |
|---|---|---|---|---|
| addtlthree 147 | 3 | 84 | 84 | 0 |
| addtlthree 147 | 4 | 126 | 118 | 8 |
| twofix 150 | 3 | 84 | 84 | 0 |
| twofix 150 | 4 | 110 of 126 | 94 | 16 |
| lad 153 | 3 | 165 | 163 | 2 |

cyclic 150 k = 4: 110 of 126 instances finished at archive time — 94 UNSAT, 16 timeouts (1 h limit); the chain (150 k4 → 153 k4 → 186 k3 → 201 k3) continues detached and is not part of this archive's claims.


## Final status (phase 2, 2026-10-18)

| start | k | instances | UNSAT | open |
|---|---|---|---|---|
| addtlone 186 | 3 | 165 | 164 | 1 |
| addtlthree 147 | 3 | 84 | 84 | 0 |
| addtlthree 147 | 4 | 126 | 122 | 4 |
| lad 153 | 3 | 165 | 165 | 0 |
| lad 153 | 4 | 330 | 317 | 13 |
| twofix 150 | 3 | 84 | 84 | 0 |
| twofix 150 | 4 | 126 | 95 | 31 |
| zfzt 201 | 3 | 455 | 455 | 0 |

All 3-generator levels complete (one open case for the 186); 4-generator open cases are 3 h timeouts of hard instances.  No SAT at any level.
