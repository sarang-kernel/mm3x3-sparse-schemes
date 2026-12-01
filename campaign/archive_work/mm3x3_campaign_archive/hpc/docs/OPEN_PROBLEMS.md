# Open problems of the campaign, with what exists and what is missing (22 Oct 2026)

> **Citation erratum (23 Oct 2026, phase 7).** Row 1: the "≥10⁹ vCPU-h" figure is superseded by `results/COST_MODEL_F3_addendum.md` (~10^7.4 CPU-h optimistic, conditional on F₃ capacity tables). New opportunities with public code: port the F₂-only matrix module of Wang's tensor-rank-lower-bound (MIT) to F₃ to bound R(S) over F₃; run Perminov's open-source flip-graph framework over Z₃; Tomar's programs (Zenodo 10.5281/zenodo.23236154, Apache-2.0). Row 2 gains Proposition 7.1 (RESULT_phase7 §2). Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

| # | question | status | code here | missing |
|---|---|---|---|---|
| 1 | Is there a rank-22 scheme over F_3 (hence a candidate over Z[1/2])? | open; excluded for every order-13 symmetry, A4, transvections, cyclic f=19/22, S3 f=16, and within 5 products of any known scheme | J1, J7, hensel.py | a Tomar-style exhaustive F_3 enumeration (see COST_MODEL: ≥10⁹ vCPU-h by our scaling; needs Wang-style capacity tables over F_3) |
| 2 | Is there a support-137 rank-23 scheme? | open; floor 87 proven; every known scheme 4- or 5-product rigid; flip basins of all 318 known schemes closed mod 3 with floors ≥139 | J2, J3, J4, J6, J8 | an exact dyadic excursion BFS (flipbfs_exc over Z[1/2]) — not written; a complete move set for bilinear schemes (theory) |
| 3 | Is the 138 reachable from Smirnov's 139 over Z[1/2]? | closed NO at cap 144; cap ≥145 needs ≥10 GB | J2 | a disk-backed or parallel BFS for caps ≥147 |
| 4 | The ten non-monomial symmetric rank-22 instances and 42 track-A classes | open (TIMEOUT at 4 h / 30 min) | J1 | lookahead cube-and-conquer; or an algebraic reduction for order-2/3 symmetries (the orbit-equation trick needs order coprime to 3 and one orbit) |
| 5 | Rank-rigidity beyond m=5 | m=5 mod 3 complete; m=5 mod 5/7, m=6, m=7 open | J5 | compute only |
| 6 | How many GL3(F3)^3 ⋊ S3 classes does the HKS collection have, and which of the 4 known 139 classes do they meet? | sig2 nearly complete | J9 | compute only |
| 7 | Rank 22 over Q(√2), Q(i), Q(√−3) (extension fields) | untried | symsat/linsat support F4, F9 (rings in make_ring) | instance generation for the extension-field shadows; same solvers |
| 8 | Lower bound: raise Bläser's 19 for structured sub-families | untried | — | substitution-method formalisation (Lean, as Tomar) |

## Tomar-style exhaustive enumeration over F_3 — the cost model
# Cost model: a Tomar-style exact rank-22 decision over F_3

Reference: Tomar (arXiv 2610.11823) decided rank 22 over F_2 by enumerating all sets of 22 nonzero first factors in F_2^{3×3} (511 candidates) satisfying capacity constraints from the substitution method, up to a symmetry group of order 56,448, then running a completion search on each leaf; ≈478,000 vCPU-h, Lean-checked.

Over F_3 the first-factor space has 9,841 projective points (3^9 − 1 = 19,682 nonzero matrices, two scalars), the analogous projective symmetry group has order ≈ 63,078,912, and the field has three elements for every coefficient in the completion search.

| model | assumption | cost ratio F_3 / F_2 | projected vCPU-h |
|---|---|---|---|
| A (unpruned orbit count) | cost ∝ C(n,22)/|G| | 10^25 | astronomically infeasible |
| B, effective depth 3 | pruned tree; branching scales with (n3/n2) over 3 effective levels | 10^3.9 | 10^9.5 |
| B, effective depth 4 | same, 4 levels | 10^5.1 | 10^10.8 |
| B, effective depth 5 | same, 5 levels | 10^6.4 | 10^12.1 |
| B, effective depth 6 | same, 6 levels | 10^7.7 | 10^13.4 |

Reading: even the most optimistic pruning model (B, depth 3) puts a complete F_3 decision at ~10^9 vCPU-h — a thousand times the F_2 computation, which itself was a cluster-scale, months-long project.  The capacity tables that make the F_2 enumeration tractable also need recomputing over F_3 (Wang-style class tables), which is a research project in its own right.  Conclusion: a Tomar-style F_3 decision is not a compute purchase; it is a new paper, and only its authors can estimate it properly — which is the first question in the outreach note.  Cheaper exact targets over F_3 do exist: symmetric sub-families (track A), neighbourhood rigidity (track R), and the substitution-method *lower* bound over F_3 (currently 19, Bläser), where raising the bound to 20–21 with Wang's method would be publishable and desktop-feasible for small subspace classes.
