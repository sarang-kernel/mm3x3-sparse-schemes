# PREREG: rebuild sweeps around Smirnov's 139, mod 3, budget 138 (idea 0, positive-control framing)

Measured first: at the best of 663,552 signed-monomial alignments, the 139 and the 138 share only 4 of 23 products
(product distance 19). So this sweep CANNOT reach our 138. It asks whether ANY support-138 scheme lies within 4 or 5
product rebuilds of the 139 mod 3. P2 answered this mod 2 only, and mod 2 is blind to ±2^k coefficients.

- Subsets: all 4- and 5-subsets of 23. Kruskal certifies 7613/8855 (m=4) and 25516/33649 (m=5).
  SAT is needed for 1242 + 8133 = 9375, with m=4 first.
  No orbit reduction: Smirnov is not value-mirror-symmetric mod 3.
- Solver: gf3lns_span (span-restricted symmetry-broken mod-3 SAT); 60M conflicts and 1800 s per instance.
  LIMIT/TIMEOUT are never counted as UNSAT.
- Calibration gate (all must pass):
  - (A) 5 random sets at budget 139 return a valid 139.
  - (B) 6 Kruskal-certified sets at 138 return UNSAT.
  - (C) **Positive control:** control_flip.txt is the 138 with one support-raising flip on products 6 and 15 (support 142).
    Rebuilding [0, 1, 6, 15] at budget 141 must return SAT, valid, ≤141. Pre-checked: SAT at 141 in 1.0 s; at budget 138 it
    recovers the 138 in 1.3 s.
- Stop rules: first SAT ≤ 138 (then verify, lift, and measure its product distance to our 138); STOP file; 30 h deadline; completion.
- Expected: m=4 stage ~20 min, m=5 stage ~15 h, on 6 workers.
