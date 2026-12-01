# RESULT (idea 0): distance Smirnov 139 → the 138, and rebuild sweeps around the 139 (mod 3, budget 138)

## 1. Product distance
- Over all 663,552 signed-monomial alignments (signed permutations P, Q, R; cyclic shifts; transposition), the 139 and the 138 share at most **4 of 23 products** (as rank-1 tensors mod 3), so the **product distance is 19**.
- Controls: Smirnov vs itself scores 23/23; transformed copies stay valid.
- At the best alignment, the 138's 23 products share 3/2/1/0 factors (U, V, W up to scale) with some aligned Smirnov product as follows: 4 / 6 / 10 / 3.
- Caveat: alignment over monomial changes of basis only, not all of GL3(F3)^3.

## 2. Sweeps around the 139, mod 3, budget 138
- **All 8,855 four-product subsets: UNSAT.** 7,613 by Kruskal, 1,242 by SAT (0.9 CPU-h, max 12 s).
- **All 33,649 five-product subsets: UNSAT.** 25,516 by Kruskal, 8,133 by SAT (77.3 CPU-h; median 14 s). One instance, [2, 4, 11, 18, 20], timed out at 1800 s in launch 1. A declared resumption (launch 2, same code, 1e9 conflicts) returned UNSAT in 898.9 s.
- Calibration gate passed:
  - (A) 5/5 valid 139s at budget 139.
  - (B) 6/6 Kruskal-certified sets UNSAT at 138.
  - (C) **Positive control:** the 138 with one support-raising flip (support 142) was rebuilt to 141 at budget 141, and to the 138 at budget 138.
- Wall time: 13.3 h (launch 1, 6 workers) + 15 min (launch 2).

## What it means
- No support-138 scheme (mod 3, so including ±2^k coefficients) lies within 5 product rebuilds of Smirnov's 139. P2 had shown this mod 2 only.
- The only known improvement, 139 → 138, changed ~19 of 23 products. **Improving steps in this problem are large.**
  Exhaustive 4–5-product neighbourhoods are therefore the wrong size for finding improvements. They are certificates of local optimality, not search engines.
- Combined with S15: both best-known schemes are locally optimal to radius 5 mod 3. A 137, if it exists, is likely to be about as far from the 138 as the 138 is from the 139.
