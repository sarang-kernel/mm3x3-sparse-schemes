# Phase 11 strict algorithms T11 to T50 (assignments; T01 to T10 were run in Phase 10)

Each slice worker may replace an entry that turns out to duplicate METHODS_ALREADY_RUN or another slice, by a different algorithm of
the same theme, and records the replacement. Every entry aims at support <= 137 or rank 22 from allowed starts only.

## Slice 1: exact and combinatorial (T11 to T20)
T11 binomial-pattern XOR-SAT: global SAT for rank-23 patterns in which every zero cell has 0 or 2 terms and every target cell 1,
with the F_2 sign system as XOR constraints (such patterns carry +-1 schemes); support <= 137.
T12 logic-based Benders decomposition: master integer program proposes admissible patterns within a Hamming radius of allowed
schemes' patterns at support <= 137; subproblem is the exact pattern solver; infeasible cores become no-good cuts.
T13 library-assembly MILP: a library of rank-one products (from the collection and the 139 classes, with sign variants); choose 23
with free scalars so that the scalar combination equals the tensor exactly (linear in the scalars), minimising support.
T14 pattern crossover: union of the product sets of two allowed schemes, admissible sub-patterns <= 137 by integer program, exact
solver.
T15 symmetric global pattern search: Z3-cyclic-invariant patterns (orbits of products under the cyclic slot map) found by integer
program at support <= 137, exact solver.
T16 cube-and-conquer SAT: lookahead cubing plus CDCL on 6-product rebuilds of the 139 classes mod 3 at budget 137.
T17 XL / Macaulay-matrix linearisation of rebuild systems mod p.
T18 SMT over nonlinear real arithmetic (z3 nlsat / CAD) deciding real feasibility of candidate patterns (z3 must be pip-installable
into a separate env; otherwise replace).
T19 bounded model checking: SAT encoding of k-step flip paths (k <= 6) mod 3 from a 139 class to a state of support <= 137.
T20 integer gauge sparsification: local search over GL3(Z)^3 with entries in {-1,0,1} applied to collection schemes, then exact
toric descent.

## Slice 2: continuous and numerical (T21 to T30)
T21 iterative hard thresholding ALS with a support budget of 137, rational recognition and exact verification.
T22 ADMM on the l1-penalised Brent least-squares problem.
T23 group-lasso FISTA on whole products (rank-22 attempt).
T24 CMA-ES over GL3(R)^3 gauge parameters maximising the number of near-zero coefficients of collection schemes, then exact
recognition.
T25 random-pattern Levenberg-Marquardt: Brent equations restricted to random 137-coefficient sub-patterns of allowed schemes.
T26 path tracking on the moduli tori of collection patterns towards coordinate vanishing, with exact landing.
T27 augmented Lagrangian on a complementarity (MPCC) formulation of support.
T28 difference-of-convex programming for the l0 constraint (top-k norm).
T29 log-barrier interior-point method on reweighted l1.
T30 Frank-Wolfe (conditional gradient) over rank-one atoms with a support cap.

## Slice 3: stochastic local search on flips and patterns (T31 to T40)
T31 Monte Carlo tree search over flip sequences. T32 variable neighbourhood search (flip, plus-transition, reduction, compound
moves). T33 GRASP: randomised greedy construction plus local search. T34 ant colony optimisation over flip moves. T35 cross-entropy
method over move distributions. T36 iterated local search with plus-transition kicks. T37 great deluge. T38 record-to-record
travel. T39 guided local search with feature penalties. T40 scatter search / path relinking between allowed schemes.

## Slice 4: population, learning and hybrid (T41 to T50)
T41 REINFORCE policy gradient for flip selection. T42 genetic algorithm with product-level crossover and exact pattern-solver
repair. T43 memetic algorithm (GA plus flip local search). T44 fresh-scheme generation from the schoolbook by flip and reduction
walks, lifting and exact descent. T45 multi-armed bandit (UCB) operator portfolio. T46 simulated annealing over support patterns
with the exact solver as oracle. T47 pattern DPLL: backtracking over pattern variables with propagation and no-good learning.
T48 (mu, lambda) evolution strategy on walk hyper-parameters. T49 hyper-heuristic selecting low-level heuristics. T50
estimation-of-distribution algorithm (PBIL) over pattern bits with the exact solver.

## R-allowed track (R07 onward), suggestions
Hensel lifting of mod-p solutions on R's pattern at primes not used before, with rational reconstruction; CRT over several
primes; Newton / LM on R's pattern from random starts with rational recognition; Groebner on R's pattern with random linear slices;
CP-SAT with small integer coefficients on R's pattern; flip components of family members over rings with 5, 7, 11 and the
degeneration limits found there; pattern rebuilds of R and family members at budget 137 with 3 and 4 freed products; special points
on states of larger components; images under the symmetry group with re-normalisation (records the class, not new); anything else.
