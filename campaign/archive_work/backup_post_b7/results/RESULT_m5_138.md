# RESULT: exhaustive m=5 rebuild of the 138 mod 3 at budget 137 — no improvement

**All 33649 five-product subsets are UNSAT at support ≤ 137 (mod 3).**
- 27538 are UNSAT by Kruskal's theorem (unique rank-5 decomposition of the residual).
- 6111 reduce to 3066 mirror-orbit representatives, all UNSAT by SAT with the span-restricted encoding, plus their mirror images.
- 3066/3066 UNSAT; 0 LIMIT/TIMEOUT/ERR. Union of the covered subsets = 33649/33649.
- Calibration gate passed: (A) 5/5 reps rebuilt to valid 138 at budget 138; (B) 6/6 Kruskal-certified subsets UNSAT at 137 (empirical audit of the filter).
- Cost: 33.4 solver CPU-h, 5.72 h wall on 6 workers. Per instance: mean 39.2 s, median 16.2 s, max 791 s. Restricted-slot counts per instance: {0: 74, 1: 882, 2: 2110}.
  The pre-optimization estimate for this sweep was ~208 h wall (all 33649 subsets, unrestricted encoding).

## What this establishes
No mod-3 rank-23 scheme with support ≤ 137 differs from the 138 in at most 5 products. Mod-3 reduction is a necessary condition for any rational scheme whose denominators avoid 3, which includes all ±2^k schemes like the 138 itself. So no such 137 lies within 5 product changes of the 138.
Together with the earlier m=4 results (mod 3 and mod 5), the 138 is locally optimal out to radius 5 mod 3.
Not covered: schemes with denominators divisible by 3 (a mod-5 m=5 sweep would address them); changes of 6+ products; schemes not near the 138.
