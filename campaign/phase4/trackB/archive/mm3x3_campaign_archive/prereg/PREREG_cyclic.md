# PREREG: exact descent in the cyclically symmetric subspace (new instrument)

## Idea
Schemes invariant under (u,v,w) -> (v,w,u) have F cube products (u,u,u) and K = (23-F)/3 orbits of 3 products; support ≡ 0 (mod 3).
Freeing k generators changes 3k (or more) products but adds only 27k unknowns, so exact SAT reaches 9–11 changed products here
(unconstrained SAT fails its control at 8).  Lane B only ran capped walks with planted cyclic cores; no exact solve of this subspace exists.

## Instrument checks (done before launch)
- Soundness: the known 147 (BILR arXiv 1801.00843, addtlthree) planted into the encoder is SAT in 1.5 s and decodes to an exact scheme over Z.
- Fully global solve (nothing planted) fails its control: cannot find the 147/150/153/201 at their own support in 30 min, so it is NOT used.
- Partial control: free 3 orbits of the 147 at budget 147 → SAT 30 s (valid, exact over Z); 2 cubes + 3 orbits → SAT 66 s; 5 orbits → TIMEOUT 15 min.
- Negative control: free orbits O0,O1,O2 of the 147 at budget 144 → UNSAT in 401 s.

## Protocol
- Starts: the six BILR cyclic schemes, normalised to the encoder's gauge: 147 (F=2), 150 (F=2), 153 (F=5), 186, 186 (F=5), 201 (F=11).
- Level: all C(F+K, 3) 3-generator subsets at budget support−3 (300M conflicts, 1 h wall each). TIMEOUT never counts as UNSAT.
  On a verified improvement, restart the enumeration from the new scheme. Stop at ≤ 138, STOP file, deadline, or a level completed with no improvement.
- Order: 147 first (8 h deadline, 6 workers), then 150 and 153 with 4 h each.
- Interpretation: a level completed all-UNSAT proves the scheme is optimal under any 3-generator (≥ 9-product) symmetric rebuild mod 3.
  Any symmetric scheme ≤ 138 is new (no known cyclic scheme is below 147) and goes to the full verification pipeline.

## Amendment 1 (declared before launch 2)
The k=3 level of the 147 completed all-UNSAT in 6 min (84/84), so the chain is extended, same rules: 147 k=4 (6 h cap); 150 k=3, 153 k=3 (3 h each);
150 k=4, 153 k=4 (5 h each); 186 (addtlone) k=3 and 201 k=3 (3 h each). Deadline hits leave levels incomplete and are reported as such.
