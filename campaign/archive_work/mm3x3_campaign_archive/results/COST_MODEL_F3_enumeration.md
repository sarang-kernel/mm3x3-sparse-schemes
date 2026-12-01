# Cost model: a Tomar-style exact rank-22 decision over F_3

> **Citation erratum (23 Oct 2026, phase 7).** Superseded in part by `results/COST_MODEL_F3_addendum.md`: the base for scaling should be Tomar's compiled-check time (≈10³–10⁴ CPU-h), not the 478,000 vCPU-h Lean total; the optimistic projection becomes ~10^7.4 CPU-h. Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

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
