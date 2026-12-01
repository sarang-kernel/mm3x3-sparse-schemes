# PREREG: exhaustive m=5 rebuild of the 138, mod 3, budget 137 (Kruskal pre-filter + span restriction)

Question: is there a rank-23 scheme of support <= 137 (mod 3) obtained from the 138 by rebuilding any 5 of its 23 products?

- Subsets: all C(23,5)=33649.
  - **27538 are UNSAT by Kruskal's theorem** (k_U+k_V+k_W >= 12 means a unique rank-5 decomposition of the residual, so support cannot change). They are listed with k-ranks in kruskal_certified.json.
  - The remaining 6111 are closed under the mirror involution pi.txt (checked) and reduce to **3066 orbit representatives** (sets.json). The same reduction reproduces the 4465 reps of the m=4 sweep.
- Solver: gf3lns_span (gf3lns_sb encoding plus sound span restriction on every slot whose residual flattening has rank 5), cadical153. Per instance: 60M conflicts, 1800 s wall. LIMIT/TIMEOUT are recorded separately, never counted as UNSAT, and finished in a declared resumption launch.
- **Calibration gate:**
  - (A) 5 random reps at budget 138 must return SAT, valid, support 138.
  - (B) 6 random Kruskal-certified subsets at budget 137 must return UNSAT (an empirical audit of the filter).
  - Any failure stops the run.
- Stop rules: first SAT <= 137 (verify mod 3, then lift with gfplift PRIME=3, then exact Q, then known-scheme check); STOP file; 30 h deadline; completion.
- Workers: 6 (throughput saturates at 6). Expected ~8 h wall (benchmark mean 53 s per instance under 6-way load; heavy tail, so 5–20 h).
- Interpretation: all UNSAT means no mod-3 scheme of support <= 137 lies within 5 product rebuilds of the 138. Combined with Kruskal, this covers all 33649 subsets.
