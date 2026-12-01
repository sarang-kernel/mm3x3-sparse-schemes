# 122 untried methods (phase-5 candidate pool)

Only methods not run in this campaign and not reported in the literature or the parallel-lane archives.  Parallel tempering and genetic algorithms were removed from the untried pool: the laneB1/B2 archives report both converging to invalid pseudo-solutions.  Each row is a candidate for a scored run under the phase-5 protocol (`PREREG_phase5.md`).

| field | untried methods |
|---|---|
| A. Exact search & logic | 22 |
| B. Local search & metaheuristics | 20 |
| C. Continuous optimisation & numerical algebraic geometry | 20 |
| D. Algebra, representation theory & number theory | 17 |
| E. Combinatorics, designs & coding | 8 |
| F. Physics-inspired | 8 |
| G. Machine learning | 10 |
| H. Lower bounds & impossibility (knowing when to stop) | 4 |
| I. Reformulations & external structure | 7 |
| J. Process, people & compute | 6 |
| **total** | **122** |

| # | field | approach | mechanism | feas. | promise | note |
|---|---|---|---|---|---|---|
| 1 | Exact search & logic | SMT with bit-vector/integer theory (Z3, cvc5) over Z[1/2] | coefficients = ±2^k encoded as bounded integers; exact over Q, no prime shadow | M | 4 | directly attacks the ring Tomar leaves open |
| 2 | Exact search & logic | CP-SAT (OR-Tools) with integer domains {−8..8} | constraint programming with linearised products and propagation | M | 3 | bilinear terms via table constraints; good at support minimisation |
| 3 | Exact search & logic | MaxSAT / weighted support minimisation | hard Brent clauses, soft "coefficient is zero" clauses | H | 2 | turns the support race into one optimisation call per neighbourhood |
| 4 | Exact search & logic | Triangular decomposition / regular chains | case-split the polynomial system into triangular sets | L | 2 | Maple RegularChains; same scale limits as Gröbner |
| 5 | Exact search & logic | Resultants and elimination on small residual systems | for m−1 unknown products rebuilding a residual, eliminate variables one slot at a time | M | 2 | alternative decision procedure for track R survivors over Q |
| 6 | Exact search & logic | Nullstellensatz infeasibility certificates (degree-bounded LP) | find polynomials g_i with Σ g_i f_i = 1 by linear algebra | M | 3 | would give field-independent (char 0) UNSAT certificates; degree may be high |
| 7 | Exact search & logic | Positivstellensatz / SOS infeasibility over R | real infeasibility of Brent equations under support bound | L | 2 | Lasserre hierarchy on 27·23 variables is beyond a desktop except for small residuals |
| 8 | Exact search & logic | BDD/ZDD enumeration of factor patterns | decision diagrams over nonzero patterns; count/enumerate shape multisets | M | 2 | useful for exhausting pattern classes before SAT |
| 9 | Exact search & logic | Substitution-method bounds computed over F_3 | rank(T mod subspace) tables à la Wang/Rudich–Rousseau over F_3 | L | 3 | lower-bound route; Lean formalisation exists for F_2 to copy |
| 10 | Local search & metaheuristics | Flip graphs directly over Z[1/2] (exact rationals, denominator cap 2^k) | same moves with exact dyadic arithmetic; no shadow, no lifting | H | 4 | the obvious next walker: the 138 lives here; reductions need exact proportionality |
| 11 | Local search & metaheuristics | Flip graphs over Z[1/6] or Z[1/2,1/3] | allow denominators 2 and 3 | H | 2 | wider ring, same walker |
| 12 | Local search & metaheuristics | Tabu search over flips | forbid recently undone flips; escape plateaus deterministically | H | 2 | cheap variant of the walker |
| 13 | Local search & metaheuristics | Cross-entropy / estimation-of-distribution methods | learn a product-level distribution from good schemes, resample | M | 2 | needs a scheme-level generative model (see ML) |
| 14 | Local search & metaheuristics | Beam search over partial schemes (product by product) | grow a scheme by adding rank-one terms that reduce residual rank most | M | 2 | greedy construction; residual-rank oracle is the bottleneck |
| 15 | Local search & metaheuristics | Monte-Carlo tree search over flips (AlphaTensor-style without the net) | UCT over move sequences with a rank/support reward | M | 2 | compute-heavy; the plain walker already visits 10^6 states/s |
| 16 | Local search & metaheuristics | Novelty search | reward unseen scheme hashes rather than support | H | 2 | addresses the small-component problem found in track B |
| 17 | Continuous optimisation & numerical algebraic geometry | Riemannian optimisation on products of Segre manifolds | trust-region on the manifold of rank-r tensors | M | 2 | manopt-style; same landscape as LM |
| 18 | Continuous optimisation & numerical algebraic geometry | Homotopy continuation of the Brent system (HomotopyContinuation.jl / Bertini) | track solution paths from a start system; counts isolated solutions | L | 2 | 27·22 unknowns is far too many for total-degree homotopy; feasible on symmetric ansätze |
| 19 | Continuous optimisation & numerical algebraic geometry | Nuclear-norm / tensor-norm relaxations of rank | convex relaxations of CP rank | H | 1 | known to be loose for CP rank; worthless at this precision |
| 20 | Continuous optimisation & numerical algebraic geometry | Lasserre / SOS lower bounds on rank | moment relaxations of the Brent system | L | 1 | theoretical interest only at this size |
| 21 | Continuous optimisation & numerical algebraic geometry | Border-rank algorithms evaluated at ε = 2^{-k} + error-rank measurement | T = Σ_{20} u(ε)v(ε)w(ε) + ε·E(ε); at ε a power of 2 the error tensor might have rank ≤ 2 | H | 3 | new idea from track D; needs Smirnov's border-rank-20 algorithm (data to obtain) |
| 22 | Continuous optimisation & numerical algebraic geometry | LLL / PSLQ lattice reduction to lift numerical near-solutions to Z[1/2] | recognise coefficients as small dyadics from 1e-12 accurate floats | H | 3 | missing step after every numerical run so far; cheap |
| 23 | Continuous optimisation & numerical algebraic geometry | Interval-arithmetic / Krawczyk certification of isolated real solutions | prove a numerical solution is a true one | H | 2 | turns a float hit into a theorem; only matters after a hit |
| 24 | Continuous optimisation & numerical algebraic geometry | Hamiltonian Monte Carlo on the rank-23 solution manifold | sample the manifold of exact schemes and look for boundary points where a product vanishes | M | 2 | explores the 1-dimensional deformation space systematically |
| 25 | Continuous optimisation & numerical algebraic geometry | Quantisation-aware gradient descent (round-while-training) | straight-through estimator to dyadic grid | M | 2 | ML-flavoured version of LM + rounding |
| 26 | Algebra, representation theory & number theory | Larger symmetry groups (Z3×Z3, Z9, A4, S4 sub-actions of GL3^3) | non-monomial symmetries conjugate under GL3 | M | 3 | symmetry census found only monomial stabilisers; GL3-conjugates never searched |
| 27 | Algebra, representation theory & number theory | Schemes over quadratic extensions Q(√2), Q(i), Q(√−3) | rank can drop over a field extension; a 22 over Q(√2) would be new mathematics even if not a hill entry | M | 3 | mod-p shadows: p splitting in the extension; hill requires rationals so this is science, not scoring |
| 28 | Algebra, representation theory & number theory | Cyclotomic / DFT bases (Winograd-style) | diagonalise cyclic structure with roots of unity | M | 2 | non-commutativity limits the trick |
| 29 | Algebra, representation theory & number theory | Structure-tensor view: M3(K) ⊗ L ≅ algebra isomorphisms | decompositions from algebra maps over extension fields | L | 2 | relates to Cohn–Umans group-theoretic method |
| 30 | Algebra, representation theory & number theory | Quiver / module-theoretic reformulation | schemes as modules over a path algebra | L | 1 | reformulation without an algorithm |
| 31 | Algebra, representation theory & number theory | Shadow-first search: fix a mod-2 collision pattern, solve mod 3 | choose the leading 2-adic level's collision groups, then complete over F_3 | M | 3 | streamliner suggested by track D §4 |
| 32 | Algebra, representation theory & number theory | Galois-cohomology / descent of a scheme over an extension to Q | if a 22 exists over Q(√d) with conjugate symmetry, descend | L | 1 | only relevant after an extension-field hit |
| 33 | Combinatorics, designs & coding | Latin-square / design constructions (Laderman's index patterns) | build products from combinatorial designs on the 3×3 index set | H | 2 | how Laderman reasoned in 1976; systematic enumeration never done |
| 34 | Combinatorics, designs & coding | Polyhedral/zonotope view of support vectors | support as a lattice point of a polytope cut by Brent constraints | L | 1 | reformulation |
| 35 | Combinatorics, designs & coding | Difference sets / finite-geometry (PG(2,2), Fano plane) ansätze | index 3×3 by a projective plane point/line structure | H | 1 | speculative but cheap to enumerate |
| 36 | Physics-inspired | Tensor-network (MPS/PEPS/DMRG) optimisation of the 9×9×9 tensor | variational minimisation over structured networks; CP is the extreme case | M | 1 | bond dimension ≠ CP rank; unlikely to bite |
| 37 | Physics-inspired | Qudit QUBO over F_3 on simulators | ternary variables; small symmetric instances | L | 1 | no hardware advantage expected |
| 38 | Physics-inspired | Variational quantum eigensolver on a Brent Hamiltonian | encode residual as Hamiltonian, minimise | L | 0 | no advantage over classical annealing at this size |
| 39 | Machine learning | Learned flip-move selection (idea 7) | policy network trained on walks that reduced support | M | 2 | the one untried item of the original programme |
| 40 | Machine learning | Surrogate model predicting SAT/UNSAT of subsets to order cubes | GNN/boosted trees on subset features | H | 2 | would prioritise the 143-h cube passes |
| 41 | Machine learning | Generative model over the 17,376 HKS schemes | VAE/diffusion in scheme space; sample and repair by SAT | M | 2 | all HKS schemes are ±1 → mod-2-visible → cannot contain a 22 by Tomar; useful only for support |
| 42 | Machine learning | Latent interpolation between known schemes | walk in a learned latent space between Smirnov and the 138 | M | 1 | components are disconnected at low support; latent paths pass through invalid schemes |
| 43 | Machine learning | Bayesian optimisation of solver streamliners | tune cube variables, walls, symmetry choices | H | 2 | engineering gain, not a new direction |
| 44 | Machine learning | Program synthesis of index-pattern rules | search for a rule generating products from index arithmetic | M | 1 | Laderman-style rediscovery |
| 45 | Lower bounds & impossibility (knowing when to stop) | Lean formalisation of our exclusions | mechanise the flattening and symmetry certificates | M | 2 | Tomar/Rudich–Rousseau infrastructure exists to reuse |
| 46 | Lower bounds & impossibility (knowing when to stop) | Field-independent UNSAT via Nullstellensatz certificates | char-0 infeasibility proofs for residual systems | M | 3 | would lift track R's mod-3 statements to Q |
| 47 | Reformulations & external structure | Matrix-pencil / simultaneous-diagonalisation view of slices | 9 slices as 9×9 matrices; rank via joint decompositions (Jennrich-type) | M | 2 | exact for rank ≤ 9 slices only; heuristic beyond |
| 48 | Reformulations & external structure | Restriction from larger formats (⟨3,3,4⟩, ⟨3,4,3⟩, ⟨4,4,4⟩ schemes) | project a bigger scheme onto 3×3 | H | 1 | best ⟨3,3,4⟩ has rank 29 → no gain; worth a census for support only |
| 49 | Reformulations & external structure | Census of coefficient rings in public catalogues (FMM Lille, Perminov) | which 3×3 schemes are non-2-integral besides the 138 | H | 2 | only non-2-integral schemes can be deformed toward a 22 |
| 50 | Reformulations & external structure | Approximate-algorithm catalogue → exact 22 via error cancellation at special ε | enumerate ε values and border-rank algorithms | M | 2 | same as the ε = 2^{-k} item, extended to all catalogued approximate algorithms |
| 51 | Process, people & compute | Contact the field (Smirnov, Kauers, Heule, Tomar, Perminov) for data and compute | obtain border-rank algorithms, flip-graph collections, Lean infrastructure | H | 3 | cheapest high-value action remaining |
| 52 | Process, people & compute | Cloud or cluster compute for a Tomar-style F_3 enumeration | scale the only method that ever closed a case | L | 4 | cost estimate first; likely 10^5–10^6 CPU-h |
| 53 | Process, people & compute | Crowd / Polymath-style open problem page | publish the archive and open items for others to attack | H | 2 | the archive is already written for this |
| 54 | Process, people & compute | Submit the exclusions to the matrix-challenges SAT benchmark community | rank-22 mod-3 symmetric instances as public benchmarks | H | 2 | makes the open instances someone else's compute problem |
| 55 | Exact search & logic | Dyadic CP-SAT finder (coefficients ±2^k as integers scaled by 8) | exact over Q: integer products via AddMultiplicationEquality, support as a sum of Booleans | H | 3 | phase-5 batch 1 |
| 56 | Exact search & logic | Pseudo-Boolean (PB) solver with exact rational sums | scale denominators, encode each Brent identity as a PB equality over one-hot coefficients | H | 3 | RoundingSat / Sat4j PB; exact over Z[1/2] |
| 57 | Exact search & logic | Lazy-clause-generation CP (Chuffed/Gecode) on the support objective | branch on nonzero patterns, propagate identities | M | 2 |  |
| 58 | Exact search & logic | Answer-set programming (clingo) formulation | stable-model search with symmetry-breaking rules | M | 2 |  |
| 59 | Exact search & logic | Mixed-integer bilinear programming (Gurobi/SCIP spatial B&B) | McCormick envelopes on products of bounded integers | M | 2 | free solvers only (SCIP/HiGHS) |
| 60 | Exact search & logic | QBF / 2QBF formulation of "no completion exists" | ∀ completions ∃ violated identity, for small residuals | L | 1 |  |
| 61 | Exact search & logic | Knowledge compilation (d-DNNF) of factor-pattern feasibility | compile the pattern constraints once, query many budgets | L | 1 |  |
| 62 | Exact search & logic | Core-guided MaxSAT (RC2) for minimum support given a fixed core | soft zero-literals, hard identities | H | 2 |  |
| 63 | Exact search & logic | Incremental SAT with assumption-based neighbourhood sweeps | one solver instance, assumptions select the freed subset | H | 2 | engineering speed-up of the certificates |
| 64 | Exact search & logic | Streamliners from the shape law (≤3 nonzeros per factor) as hard constraints | search only shape-law schemes globally | H | 2 | B2 law holds for the 138; unknown for a 137 |
| 65 | Exact search & logic | Exact cover (Knuth DLX) over needed terms with cancellation columns | products as rows covering 27 needed monomials plus zero-sum side constraints | M | 2 |  |
| 66 | Exact search & logic | Gröbner bases of residual systems mod p then lift | small residual systems (m−1 products) decided algebraically | M | 2 | alternative to SAT for track R survivors |
| 67 | Exact search & logic | Sparse-polynomial system solving via monodromy (numerical) for residuals | count solutions of the residual system over C | M | 2 | decides the m = 4 survivors over C |
| 68 | Local search & metaheuristics | Tabu search over flips with aspiration | forbid reversing recent flips; accept non-improving moves | H | 2 |  |
| 69 | Local search & metaheuristics | Iterated local search with kick moves (plus-transitions as kicks) | perturb then descend | H | 2 |  |
| 70 | Local search & metaheuristics | Variable-neighbourhood search over m-product rebuilds | alternate SAT rebuilds of size 3,4,5 around the incumbent | H | 2 | LNS with adaptive m |
| 71 | Local search & metaheuristics | Late-acceptance hill climbing on support | accept if better than the state L steps ago | H | 2 |  |
| 72 | Local search & metaheuristics | Great-deluge / threshold accepting | water-level schedule on support | H | 2 |  |
| 73 | Local search & metaheuristics | Hyper-heuristic selecting among move types online | bandit over flip/reduce/plus/rebuild operators | M | 2 |  |
| 74 | Local search & metaheuristics | Scatter search / path relinking between elite schemes | interpolate along flip paths between two schemes | M | 2 | components analysis makes this hard between 138 and Smirnov |
| 75 | Local search & metaheuristics | Restart portfolio with learned seed classes | seed from each HKS class, short runs, keep the best classes | H | 2 |  |
| 76 | Local search & metaheuristics | Walks over Z[1/2] with denominator-aware energy | penalise 2-adic poles as well as support | H | 3 | requires the dyadic walker |
| 77 | Local search & metaheuristics | Walks over Z[1/3], Z[1/5] rings | other singular rings | M | 2 |  |
| 78 | Local search & metaheuristics | Self-avoiding walks with a visited-hash exclusion | never revisit a state | H | 2 | addresses small components |
| 79 | Local search & metaheuristics | Multi-objective (support, 2-adic depth, shape) Pareto search | NSGA-style archive over schemes | M | 2 |  |
| 80 | Local search & metaheuristics | Walks in the dual (transpose/cyclic) roles simultaneously | apply moves to all three cyclic images at once | M | 2 |  |
| 81 | Continuous optimisation & numerical algebraic geometry | Levenberg–Marquardt + LLL/PSLQ rounding to dyadics | LM on Brent residual, gauge-fix, recognise dyadics, verify exactly | H | 3 | phase-5 batch 1 |
| 82 | Continuous optimisation & numerical algebraic geometry | Gauss–Newton with sparsity-promoting reweighting (IRLS) | iteratively reweighted least squares toward few nonzeros | H | 2 |  |
| 83 | Continuous optimisation & numerical algebraic geometry | Projected gradient onto the dyadic grid with annealed step | discrete relaxation with rounding schedule | H | 2 |  |
| 84 | Continuous optimisation & numerical algebraic geometry | Trust-region on the quotient manifold (gauge removed) | remove per-product scaling before optimising | M | 2 |  |
| 85 | Continuous optimisation & numerical algebraic geometry | Deflation to find multiple distinct exact solutions | deflate found solutions to force new ones | M | 2 |  |
| 86 | Continuous optimisation & numerical algebraic geometry | Homotopy from a scheme with 24 products to 23 (and 22) by parameter continuation | parametrise one product shrinking to zero along a path | M | 2 |  |
| 87 | Continuous optimisation & numerical algebraic geometry | Algebraic-geometric dimension of the rank-23 variety at each known scheme (tangent space) | compute Jacobian rank at the 15 schemes; find positive-dimensional families | H | 2 | phase 2 did this for the 138 and the 139 only |
| 88 | Continuous optimisation & numerical algebraic geometry | Newton–Puiseux expansion of degenerating families | extract exact ε-families from numerical degenerations | M | 2 |  |
| 89 | Continuous optimisation & numerical algebraic geometry | Border-rank-20 algorithm construction by numerical optimisation then ε-recognition | ALS with growing norms, fit polynomial families | M | 2 | needed input for the ε = 2^-k idea |
| 90 | Continuous optimisation & numerical algebraic geometry | Semidefinite lower bounds on sparse rank (restricted isometry-type) | SDP relaxation of support-constrained decomposition | L | 1 |  |
| 91 | Continuous optimisation & numerical algebraic geometry | Random-restart Newton on the symmetric (S3) reduced system | far fewer unknowns; exact rational recognition | H | 2 |  |
| 92 | Algebra, representation theory & number theory | Exhaustive stabiliser-subgroup ansätze under GL3^3 (non-monomial) | enumerate conjugacy classes of small subgroups, impose invariance | M | 3 | census found only monomial stabilisers among published schemes |
| 93 | Algebra, representation theory & number theory | Twisted symmetries (invariance up to a nontrivial permutation of products with scalars) | σ·scheme = scheme with product relabelling and λ scalings | M | 2 |  |
| 94 | Algebra, representation theory & number theory | Schemes over Q(√2) with Galois-conjugate pairs of products | search over the quadratic field, descend if conjugation-invariant | M | 2 |  |
| 95 | Algebra, representation theory & number theory | Schemes over Q(ζ_3) / Eisenstein integers | cube roots of unity match the Z3 symmetry | M | 2 |  |
| 96 | Algebra, representation theory & number theory | Trace-form (Waring) decompositions of tr(XYZ) of length 22–23 | symmetric algorithms via apolarity; cactus decompositions | M | 2 |  |
| 97 | Algebra, representation theory & number theory | Group-algebra search over all groups of order ≤ 60 (triple product property) | Cohn–Umans embeddings exhaustively | H | 2 |  |
| 98 | Algebra, representation theory & number theory | Structured matrices: Toeplitz/circulant/Hankel-indexed products | products built from structured 3×3 patterns | H | 1 |  |
| 99 | Algebra, representation theory & number theory | Modular lifting from F_9, F_25 (extension fields) | shadows over small extension fields instead of prime fields | M | 2 |  |
| 100 | Algebra, representation theory & number theory | Hensel lifting of F_3 pseudo-solutions with free denominators | lift partial solutions and let 2-adic poles appear | M | 2 |  |
| 101 | Algebra, representation theory & number theory | Invariant-theory degree bounds and syzygies of the leading 2-adic level | classify possible leading-level syzygies for rank 22 | M | 2 |  |
| 102 | Combinatorics, designs & coding | Exhaustive index-pattern designs for the 27 needed terms (Laderman-style) | enumerate how needed terms are grouped into products | M | 2 |  |
| 103 | Combinatorics, designs & coding | Steiner-system / block-design indexing of products | products indexed by blocks of a design on 9 points | H | 1 |  |
| 104 | Combinatorics, designs & coding | Graph-colouring formulation of cancellation structure | conflict graph of spurious terms must be coverable | M | 1 |  |
| 105 | Combinatorics, designs & coding | Sparse-code constraint: factor vectors as low-weight codewords of a ternary code | restrict factors to a code with good cancellation | M | 1 |  |
| 106 | Combinatorics, designs & coding | Integer-partition enumeration of shape multisets with the slot-rank lemma | list all admissible per-slot nonzero profiles, seed searches | H | 2 |  |
| 107 | Physics-inspired | Belief propagation / survey propagation on the Brent CSP mod 3 | message passing to guide decimation | M | 1 | laneB1 BP over reals gave pseudo-solutions; mod-3 decimation untried |
| 108 | Physics-inspired | Population annealing with exact repair | anneal populations, repair invalid states by SAT rebuild | M | 2 | laneB1 population annealing without repair failed |
| 109 | Physics-inspired | Replica-exchange over primes (p=3,5,7 shadows exchanged) | run walks mod different primes, exchange lifted states | M | 1 |  |
| 110 | Physics-inspired | Dynamical-systems view: flip graph as Markov chain, spectral gap per component | measure mixing; target poorly mixed components | H | 1 |  |
| 111 | Physics-inspired | Percolation analysis of the low-support flip graph | where do components connect as the cap rises | H | 2 | extends the components analysis |
| 112 | Machine learning | generator-guided program search (AlphaEvolve-style) over search heuristics | the generator proposes/mutates heuristics scored by support reached | M | 2 |  |
| 113 | Machine learning | Imitation learning of the 139→138 step from aligned pairs | learn which 19-product changes work | L | 1 | one example only |
| 114 | Machine learning | Contrastive embedding of schemes to predict flip-component membership | guide walks toward unexplored components | M | 1 |  |
| 115 | Machine learning | Active learning over cube ordering for 7-product neighbourhoods | predict UNSAT-fast cubes | H | 2 |  |
| 116 | Lower bounds & impossibility (knowing when to stop) | Field-independent rank-rigidity via Nullstellensatz for the 18 m=4 survivors | char-0 certificates | M | 3 |  |
| 117 | Lower bounds & impossibility (knowing when to stop) | Dimension/tangent-space argument for isolation of the 138 at support 138 | rigidity of the exact point | H | 2 |  |
| 118 | Reformulations & external structure | Census of non-2-integral schemes in public catalogues | find other dyadic schemes to deform | H | 2 |  |
| 119 | Reformulations & external structure | Rank-24 and rank-25 low-support schemes as intermediate waypoints | search support-minimal schemes at higher rank, then reduce | H | 2 | plus-transitions do this implicitly |
| 120 | Reformulations & external structure | Transposition/cyclic-image canonicalisation to dedupe 17,376 HKS schemes into true classes | reduce redundant starts | H | 1 |  |
| 121 | Process, people & compute | Public rank-22 F_3 benchmark set | release the open symmetric instances | H | 2 |  |
| 122 | Process, people & compute | Cost model for a Tomar-style F_3 enumeration | estimate CPU-hours before anyone pays for them | H | 2 |  |