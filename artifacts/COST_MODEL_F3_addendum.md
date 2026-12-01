# Addendum to COST_MODEL_F3_enumeration.md (23 October 2026)
<!-- phase7-2026-10-23 -->

The phase-5 model scaled from Tomar's total of ≈478,000 vCPU-h. His paper (arXiv 2610.11823, §8.4) separates the costs: the compiled checkers take 1–2 ms per node of the rank-22 search, 0.004–0.03 ms per node of an enumeration and ≈0.02 ms per leaf, and the 478,000 vCPU-h is the Lean machine time for the proof with compiled checks (the kernel-only proof took ≈530,000 vCPU-h to build).

| item (Tomar's counts) | nodes | leaves / sets | compiled-check CPU-h |
|---|---|---|---|
| rank-22 search, Table 3 (cases I, I′, II) | 3,397,379,082 | 75,327,600 admissible sets | 944–1,887 |
| point enumeration (§3.2) | 809,336,049 | 7,409,768 | |
| dimension-2 classes (Table 1) | 26,301,783,827 | 5,211,895,431 | |
| Theorem 5.1 enumeration | 737,787,637,822 | 189,298,650,178 | |
| the three enumerations together | 764,898,757,698 | 194,517,955,377 | 1,931–7,455 |

So the computation that decides F₂ is ≈2,874 CPU-h or more of compiled checking (other enumerations are not itemised in the paper); 478,000 vCPU-h is an upper bound that includes verification. Re-basing model B on this range:

| model B depth | F₃/F₂ ratio (phase 5) | projected CPU-h, compiled base 2,874 | with the Lean total as base |
|---|---|---|---|
| 3 | 10^3.9 | 10^7.4 | 10^9.6 |
| 4 | 10^5.1 | 10^8.6 | 10^10.8 |
| 5 | 10^6.4 | 10^9.9 | 10^12.1 |
| 6 | 10^7.7 | 10^11.2 | 10^13.4 |

For comparison, the unpruned count of the analogue of Tomar's smallest enumeration (20 coset representatives out of 3,280 projective cosets of a rank-one point over F₃, stabiliser order 373,248, against 255 and 1,152 over F₂) is 10^20.0 times larger. Pruning has to absorb almost all of that.

Conclusion (replaces the phase-5 one): the optimistic projection is ~10^7.4 CPU-h rather than ~10⁹. That is still a large-allocation project, and it is only meaningful if F₃ capacity bounds prune like the F₂ ones. Nobody knows whether they do until F₃ tables of R(S) exist. The tractable first step is to port the matrix module of Wang's framework (MIT; currently F₂-only) to F₃ and compute R(S) bounds for the low-dimensional subspace classes; that alone could raise the F₃ lower bound above Bläser's 19.
