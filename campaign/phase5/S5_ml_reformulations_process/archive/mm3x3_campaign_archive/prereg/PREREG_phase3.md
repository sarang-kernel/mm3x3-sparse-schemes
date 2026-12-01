# PREREG — Phase 3 (declared 2026-10-18 before any instance ran): global attacks and checkable proofs

User direction: stop making small changes around Smirnov's 139 and the 138; try something structurally different; also run the two methods proposed (cube-and-conquer on open cases, proof logging).  Hardware: the same 8-core / 16 GB machine, split across three tracks (≈2–3 solver workers each).  Every track pre-registers its instance set and gates here; TIMEOUT is never counted as UNSAT; every claimed SAT must pass the exact verifier.

## Track G — global, unplanted, support-bounded SAT ("search from below")
Question: for which support budgets B does a rank-23 scheme mod p with support ≤ B exist at all?  No scheme is planted; the only inputs are the 729 Brent identities, rank 23, the cardinality bound, and loss-free symmetry breaking (per-product rescaling; product ordering).  Two primes: p = 2 (covers every rational scheme with odd denominators, i.e. the whole ±1 world — UNSAT at B excludes all of them) and p = 3 (sees the 138's coefficient class).
- Ladder: B = 69 (trivial floor, 3 nonzeros per product), 80, 90, 100, 110, 120, 130, 137.  Each rung: cube-and-conquer (split on the shape multiset / first-product pattern) with a 2 h wall per cube and a 12 h cap per rung at 3 workers; stop climbing when a rung times out without a verdict.
- Gates: (1) B = 153 mod 2 must be SAT (Laderman exists) within the limit, or the instrument is declared unable to find and we report only UNSATs; (2) B = 138 mod 3 with the 138's shape multiset streamlined must be SAT (recovers a 138-support scheme); (3) a deliberately wrong identity (one target bit flipped) must be UNSAT at B = 200.
- Outcomes: UNSAT at rung B ⇒ **theorem: no rank-23 scheme mod p with support ≤ B** (a lower bound on support, new); SAT at any B ≤ 137 ⇒ a 137 or better (verify exactly; halt everything).  Timeouts ⇒ the rung is open; report the highest proven rung.
- Secondary: the same ladder restricted to Z3-cyclic schemes (F ∈ {2,5,8,11} cubes + orbits; support ≡ 0 mod 3, so B ∈ {129,132,135}) and to S3-symmetric schemes (cyclic × compatible involution) — tiny instances, far from every known scheme except BILR's.

## Track P — checkable proofs and finishing open cases
- Proof logging: rerun a stratified sample of this campaign's UNSAT certificates with CaDiCaL writing DRAT (binary) proofs and check each with drat-trim (built from source) — 20 instances each from the mod-3 m=4, mod-3 m=5 (solver part), mod-5 m=5, route-exact and cyclic families, plus 3 symmetric k=2 cases.  Gate: a known-SAT instance must produce no UNSAT proof; a corrupted proof file must be rejected by the checker.  Outcome: fraction of sampled certificates independently verified; any failure is reported as such.
- Cube-and-conquer on the open cases: the 6 seven-product neighbourhoods of the 138 (mod 3, budget 137), the 24 open symmetric k=2 cases (p=5), and a pilot of the 95 open symmetric 9-product cases — each split into cubes on the first freed product's nonzero pattern (≤ 729 cubes), 20 min per cube, 3 workers; a case is UNSAT only if every cube is UNSAT; any SAT cube is verified exactly.
- Gate: the cube split must recover the known improvement on the flip-worsened 138 at size 7 (the earlier gate C instance).

## Track T — theory: a lower bound on the support of any rank-23 scheme (any field)
Analytic, no compute beyond small exact checks: (1) counting arguments on how the 27 needed terms a_ij b_jk c_ki are covered by products of factor shapes (a,b,c), with the cancellation accounting forced by the 702 zero identities; (2) the Hurwitz-style idea — which structural invariant of the tensor bounds support from below; (3) literature: known lower bounds on support/sparsity of bilinear algorithms (sparse decompositions, "additive complexity" lower bounds).  Outcome: a stated and proved bound, however weak, with the gap to 137 made explicit, plus a list of what would be needed to tighten it.

## Stop rules
Any verified scheme with rank ≤ 23 and support ≤ 137 (exact over Q, or mod p with a successful lift) halts all tracks and is reported immediately.
