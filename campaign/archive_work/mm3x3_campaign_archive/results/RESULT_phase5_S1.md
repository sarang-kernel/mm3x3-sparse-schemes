# RESULT phase 5 - slice S1 (exact search & logic: SAT / SMT / CP / PB / algebraic)

Generated 2026-10-20 17:44.  Scoring protocol: PREREG_phase5.md (point only for an independently verified exact rational scheme with rank 23 and support <= 138, or rank <= 22, reached from an allowed start).

**Total points: 0.  Methods: 22/22 covered.  Solver wall-time logged: 4.9 h (<= 2 processes at a time, i.e. <= 9.8 core-h upper bound; the desktop was shared with four other slices at ~100% CPU, so wall times are inflated).**

| # | method | decision | gate | budget | best result | pts | s |
|---|---|---|---|---|---|---|---|
| 1 | SMT Z3 integer theory over Z[1/2] | RUN | planted 138 minus m=2 recovered in 15 s, minus m=3 in 61 s (support 138, verified) | 20 min wall, m=3, 300 s/neighbourhood | 139 (12 neighbourhoods from Smirnov 139: 10 exactly UNSAT, 2 timeouts; no SAT) | 0 | 1203 |
| 2 | CP-SAT with integer domains {-8..8} and table constraints | RUN | FAILED: planted Laderman (integer coefficients) minus m=3 -> UNKNOWN at 356 s; minus m=2 -> UNKNOWN at 345 s (1 worker) | gate only (2 x 5 min); scored run skipped because a method that cannot re-complete a planted m=2 neighbourhood in 5 min cannot produce a hit in 20 min | no result (gate failure) | 0 | 700 |
| 3 | MaxSAT / weighted support minimisation (LSU) | RUN | planted 138 minus m=3 (13 s) and m=4 (33 s) recovered at support 138 after exact Hensel lift, verified | 20 min wall, m=4 | 139 (83 neighbourhoods from Smirnov 139; every optimum exceeds the budget; no SAT) | 0 | 1209 |
| 4 | Triangular decomposition / regular chains | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 5 | Resultants and elimination on small residual systems | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 6 | Nullstellensatz infeasibility certificates (degree-bounded LP) | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 7 | Positivstellensatz / SOS infeasibility over R | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 8 | BDD/ZDD enumeration of factor patterns | RUN | n/a (pattern-level count, no scheme can result) | <10 min | count only: 3.09e13 shape multisets (23 shapes up to slot permutation) with support <= 138 and 2.24e13 with support <= 137 survive the two counting conditions (sum abc >= 27, sum min(ab,bc,ca) >= 27) | 0 | 267 |
| 9 | Substitution-method bounds over F_3 | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 55 | Dyadic CP-SAT finder | run by lead | - | - | - | 0 | 0 |
| 56 | PB solver with exact rational sums | RUN | planted 138 minus m=2 (17 s) and m=3 (88 s, 343 s wall) recovered at support 138 by adder-CNF/CaDiCaL; CP-SAT-as-PB variant of the same model: UNKNOWN after 120 s at m=2 (fails gate) | 2 x 20 min wall, m=3, solver cap 300 s/neighbourhood | 139 (no SAT; 17+16 neighbourhoods from Smirnov 139 and Lane A 139 all exactly UNSAT over Z[1/2] at budget 138) | 0 | 2580 |
| 57 | Lazy-clause-generation CP (Chuffed/Gecode) | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 58 | Answer-set programming (clingo) | RUN | planted 138 minus m=2 recovered in 135 s (verified) | 20 min wall, m=2 | 139 (8 neighbourhoods from Smirnov 139 exactly UNSAT over Z[1/2]; no SAT) | 0 | 1400 |
| 59 | Mixed-integer trilinear programming (SCIP spatial B&B) | RUN | planted 138 minus m=2 recovered in 3.4 s (verified); minus m=3 UNKNOWN at 300 s | 20 min wall, m=2, 300 s/neighbourhood | 139 (4 neighbourhoods from Smirnov 139, all UNKNOWN at the 300 s cap - spatial B&B cannot close UNSAT instances that CaDiCaL decides in seconds) | 0 | 1400 |
| 60 | QBF / 2QBF 'no completion exists' | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 61 | Knowledge compilation (d-DNNF) | NOT-RUNNABLE | - | - | - | 0 | 0 |
| 62 | Core-guided MaxSAT (RC2), fixed core | RUN | planted 138 minus m=4 recovered in 55 s (support 138, lifted + verified) | 20 min wall, m=4 | 139 (44 neighbourhoods from Smirnov 139, all optima above budget; no SAT) | 0 | 1200 |
| 63 | Incremental SAT with assumption-based neighbourhood sweeps | RUN | planted 138 minus m=4 recovered in 18 s (lifted + verified) | 20 min wall, m=4 (an m=5 attempt did not finish one neighbourhood in 20 min: without lex/scale symmetry breaking the pinned encoding is much harder) | 139 (32 neighbourhoods from Smirnov 139 exactly UNSAT mod 3 => UNSAT over Z[1/2]; no SAT) | 0 | 2400 |
| 64 | Streamliners from the shape law (<=3 nonzeros per factor) as hard constraints, global | RUN | n/a (search from nothing; encoder is the same family that passes planted gates in methods 3/62/63) | 20 min wall (killed at 25 min) | TIMEOUT - no model (23-product mod-3 encoding, 189,315 vars / 662,796 clauses, shape cap 3, support <= 138, lex + scale symmetry breaking, CaDiCaL) | 0 | 1500 |
| 65 | Exact cover (DLX) with cancellation columns | NOT-RUNNABLE | - | - | structural check: the largest rank-1 {0,1}-tensor whose support lies inside supp(T) has 1 cell (computed exhaustively in m08_shapes.py) | 0 | 0 |
| 66 | Groebner bases of residual systems mod p then lift | RUN | planted 138: m=1 (pattern forced by residual support) and m=2 (pair pattern) re-completed at 138 via GF(3) Groebner + variety enumeration + Hensel lift, verified | 20 min wall (finished early: complete enumeration) | 139: from Smirnov 139 all 23 m=1 systems only recover the removed product (139); all 2596 m=2 systems (every pair x every single deleted nonzero, i.e. every support-138 sub-pattern of a pair) have Groebner basis [1] over GF(3) => no solution over Z[1/2] either | 0 | 245 |
| 67 | Monodromy solving of residual systems over C | NOT-RUNNABLE | - | - | - | 0 | 0 |

## Extra scored runs (additional allowed starts / descent mode; all 0 points)

| method | start / budget | best result | pts | s |
|---|---|---|---|---|
| 1 SMT Z3 integer theory over Z[1/2] (extra run) | 20 min wall, m=3, Lane A 139 start | 139 (20 neighbourhoods: 18 exactly UNSAT, 2 timeouts) | 0 | 1202 |
| 3 MaxSAT LSU (extra run, descent mode) | 20 min wall, m=4, start Laderman 153, budget = current support - 1 | 153 (70 neighbourhoods, 70 optima above budget, 0 unknown; no strict descent found) | 0 | 1200 |
| 3 MaxSAT LSU (extra run, descent mode) | 20 min wall, m=4, start BILR cyclic addtlthree 147, budget = current support - 1 | 147 (76 neighbourhoods, 76 optima above budget, 0 unknown; no strict descent found) | 0 | 1200 |

## Notes per method

- **1** coefficients x/8 with x in {0,+-2^k, k=0..6}, nonlinear Int sums == 512*rhs; solve times [24.85, 44.7, 46.53, 63.54, 71.21, 78.92, 85.09, 106.11, 106.43, 112.37, 160.36, 302.7]
- **2** two-stage AddAllowedAssignments tables (u,v,uv) 289 tuples and (uv,w,p) 1105 tuples per product, 729 linear sums; replicates the lead's finding that CP-SAT over integer coefficient domains is far weaker than one-hot SAT here; note dyadic schemes (the 138) are not even expressible in this integer domain without rescaling
- **3** hard = mod-3 one-hot Brent encoding, soft = zero literals, LSU linear search with CaDiCaL; hits lifted to Q by my own Hensel lift; median 15.3s
- **4** needs Maple RegularChains (not installable; no free regular-chains implementation on this host); same scale limit as Groebner on 54+ unknowns
- **5** for m=1 the pattern is forced by the residual support and the system is decided by the rank-1 test (run inside method 66); for m>=2 sequential resultant elimination over 54 unknowns is doubly exponential and no implementation that handles it is available (sympy resultants blow up beyond ~6 variables); the only runnable version coincides with method 66's Groebner run
- **6** the support bound is not polynomial, so a certificate needs one LP per zero pattern; at m=2 a degree-1 certificate alone is a 424k-monomial x 40k-unknown linear system per pattern (C(58,4) monomials) and there are thousands of patterns per neighbourhood; m=1 is trivial (rank-1 test). Not runnable in 20 min on 2 cores; certificate-only output cannot score
- **7** cvxpy/SCS not installed and the smallest non-trivial instance (m=2 residual, 54 unknowns) needs a 1540x1540 moment matrix per Lasserre level 2 - beyond 20 min on 2 contended cores; m=1 residuals are decided trivially by the rank-1 projection test; certificate-only, cannot score
- **8** layered DP equivalent to a ZDD over the shape alphabet; the pattern class is far too large to exhaust before SAT - the method cannot produce coefficients, hence 0 by construction
- **9** lower-bound route only: it can never output a scheme, so it cannot score under the protocol; a faithful F_3 table computation is a formalisation-scale project (recursive enumeration of quotient subspaces), not a 20-minute run
- **55** already_run_by_lead=yes (failed gate: 138 minus 4 not re-completed in 600 s)
- **56** RoundingSat/Sat4j not installable (no Java/binary); PB->CNF adder translation, exact mod 2^W arithmetic, k in [-3,3]; median solve 78s, max 140s
- **57** no MiniZinc/Chuffed/Gecode binaries on the host; the pip 'minizinc' package needs the MiniZinc installer (not pip); CP-SAT already covers the LCG family (methods 2/56)
- **58** exact dyadic one-hot model (125k atoms, ~900k integrity constraints, #sum with weights up to 2^18) ground+solved by clingo 5; per-neighbourhood [102.47, 126.07, 126.36, 139.66, 140.59, 181.88, 184.2, 216.55] s - ~5x slower than the same model via CaDiCaL adders (method 56)
- **59** x = 8*coef in [-64,64] integer, trilinear equality constraints, binaries for support; pyscipopt 5/SCIP; [('UNKNOWN', 299.71), ('UNKNOWN', 300.01), ('UNKNOWN', 300.43), ('UNKNOWN', 307.54)]
- **60** no QBF solver installable as a wheel on Windows (DepQBF/CAQE are source builds); certificate-only output cannot score
- **61** no d-DNNF compiler (c2d/d4/dsharp) installable without building from source; pattern-level compilation yields no coefficient values and cannot score
- **62** RC2 (adapt/exhaust/minz) on soft zero-literals over the mod-3 encoding, core = the 19 kept products; median 24.9s max 74s
- **63** one CaDiCaL instance, full 23-product mod-3 encoding with hard support<=138, assumptions pin the 19 kept products; median 34.1s max 115s; learned clauses persist but per-neighbourhood time (34s) is ~34x the reference lex-broken encoder
- **64** global rank-23 search from scratch is out of reach for CDCL at this budget, as expected; the streamliner alone does not make it tractable
- **65** without cancellation every product covers one target cell, so exact cover needs 27 products; with cancellation the problem is a signed sum = T, which is integer programming (method 59), not exact cover - DLX has no faithful formulation
- **66** sympy groebner (grevlex, modulus 3), mean 0.09 s / system; the algebraic decision agrees with mod-3 SAT; patterns beyond one-deletion sub-patterns are combinatorially too many for Groebner per pattern (this is why SAT wins)
- **67** no numerical algebraic-geometry package installable (HomotopyContinuation.jl needs Julia, Bertini/PHCpack are source builds; no phcpy Windows wheel); solution counting over C cannot output an exact scheme

## Honest reading

**Score: 0 points from 22 methods.** No run produced a rank-23 scheme of support <= 138 or any rank-22 scheme from an allowed start.  Every scored neighbourhood that a solver closed was closed as UNSAT; the remaining ones were timeouts.  Nothing here is a near-miss: the best support seen from any allowed start is the start's own 139.

**What was actually new in this slice.**  Three engines decide completions *exactly over Z[1/2]* with no prime shadow, and all three pass the planted-138 gate:
- method 56, a PB-to-CNF adder encoding of the scaled dyadic identities (`Σ_t ±2^(E_t+9) = 512·T`, decided modulo 2^W with W chosen so no wrap can fake equality), solved by CaDiCaL: m=2 in 17 s, m=3 in 1.5-6 min (wall, on a contended machine);
- method 1, Z3 nonlinear integer arithmetic with coefficients x/8, x ∈ {0, ±2^k}: m=2 in 15 s, m=3 in 61 s - the fastest exact-over-Q engine in the slice and about 3x faster than the adder CNF at m=3;
- method 58, the same one-hot dyadic model in clingo (#sum with weights up to 2^18): m=2 in 135 s.
The CP-SAT variants (lead's 55 with AddMultiplicationEquality, my 2 with integer domains and table constraints, and the CP-SAT-as-PB backend of 56) and SCIP spatial B&B (59; m=2 in 3 s on a planted SAT instance, but no UNSAT instance closed in 300 s) are all much weaker than CDCL on this problem.

**Why zero was the expected outcome, and what the runs add.**  Reduction mod 3 is a faithful relaxation of the dyadic problem (every nonzero dyadic is a unit mod 3, with the same support), so any neighbourhood that the campaign's mod-3 engines proved UNSAT is UNSAT over Z[1/2]; the exact engines can only remove *false positives* of the mod-3 shadow, never add solutions.  The campaign's bottleneck was never false positives - the mod-3 hits lifted - but that the 138 sits in a flip component not reached from Smirnov/Lane A/Laderman/HKS starts.  Exact engines are 10-100x slower than the mod-3 one-hot encoder (1 s at m=4), so they explore *smaller* neighbourhoods (m=2-3 vs 4-5) in the same wall time.  They therefore cannot do what mod-3 LNS could not, and the runs confirm this directly: 17+16 (56), 10+18 (1; a further 2+2 neighbourhoods timed out), 8 (58) exact UNSATs at budget 138 around the two 139s.

**MaxSAT (3, 62) and incremental assumptions (63)** are cheaper reformulations of the same mod-3 neighbourhood question; they pass the planted gate at m=4 in 13-55 s and reproduce the known local optimum (83, 44, 31 neighbourhoods around Smirnov 139, every optimum > 138) [correction of 3 November 2026: method 63 ran 32 neighbourhoods, as the method table and status.json of m63_inc_smirnov_m4 record] <!-- correction 0c243d20-m63 -->.  Their value is engineering (one optimisation call returns the neighbourhood optimum instead of a SAT/UNSAT answer at one budget), not reach: the per-neighbourhood cost is comparable to or above the reference encoder, and the lex-free pinned encoding needed by assumption-based sweeps (63) is markedly harder (no m=5 neighbourhood closed in 20 min).

**Algebraic methods (66; 5/6/7/67 not runnable at scale).**  The Groebner decision agrees with SAT where both apply: 2,596 residual systems (every pair of Smirnov products, every support-138 sub-pattern obtained by deleting one nonzero) have Groebner basis [1] over GF(3) in 0.09 s each.  The limitation is structural: the support bound is not polynomial, so algebra needs one computation per zero pattern, and pattern enumeration is exactly what SAT does implicitly.  Nullstellensatz/Positivstellensatz/QBF/d-DNNF/substitution bounds are certificate- or pattern-level methods: even when runnable they produce no scheme and cannot score under this protocol.

**Global search with the shape-law streamliner (64)** - 23 products from nothing, every factor <= 3 nonzeros, support <= 138, 189k variables / 663k clauses - did not return in 25 min; the streamliner alone does not make a from-scratch rank-23 search tractable for CDCL.

**Recommendation.**  If exact-over-Q decision is ever needed (e.g. to certify that a mod-3 hit does not lift, or to search for a rank-22 scheme where even denominators are forced and mod 2 is useless), use the Z3 integer encoding (method 1) or the adder CNF (56) at m <= 3; both are gate-validated and self-contained in `methods/`.  For the 137 question itself, nothing in this slice changes the picture: the exact engines agree with the mod-3 engines, and the barrier is the flip-component reachability, not arithmetic.
