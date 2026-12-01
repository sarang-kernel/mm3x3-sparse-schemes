# RESULT (phase 4, track D): what a rank-22 scheme must look like — reduction lemma and the 2-adic structure of the 138

> **Citation erratum (23 Oct 2026, phase 7).** "Yang (≥ 21)" should read: C. Wang (arXiv 2609.06725) and, independently, Yang et al. (arXiv 2609.18722); "≈478,000 vCPU-h" is Lean machine time, not search time (compiled checks ≈10³–10⁴ CPU-h). Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Analytic plus exact checks in the kernel; no solver time.  Companion to tracks A, B, R.

## 1. The external fact
Tomar, *The rank of 3×3 matrix multiplication over F_2 is 23* (arXiv 2610.11823, 8 Oct 2026; Lean-verified; ≈478,000 vCPU-h), building on Rudich–Rousseau (≥ 22, arXiv 2610.01639), Yang (≥ 21) and Wang (≥ 20).  Corollary there: every bilinear algorithm over F_2 or with integer coefficients uses ≥ 23 multiplications; R_Z(⟨3,3,3⟩) = 23.  Open: F_3, Q, C (char 0: 19 ≤ R ≤ 23).

## 2. Reduction lemma (what the hill's rank-22 prize now requires)
Let Y = Σ_{r=1}^{22} u_r ⊗ v_r ⊗ w_r = T be a bilinear scheme over Q.  Rescale each product so that u_r and v_r are primitive integer vectors (gcd 1); then w_r ∈ Q^9 is determined.
(a) **Some w_r has an even denominator.**  Otherwise all coefficients lie in Z_(2) (rationals with odd denominator) and reduction mod 2 gives a rank-≤22 scheme over F_2, contradicting Tomar.  Equivalently: no gauge makes Y 2-integral; Y is a *2-adically singular* algorithm.  Every ±1, ternary and integer search for rank 22 — including every mod-2 flip-graph or SAT campaign — was looking in a provably empty set.
(b) **Shadows at odd primes.**  For every prime p that divides no denominator of Y (all but finitely many p; for Y ∈ Z[1/2] every odd p), Y mod p is a rank-≤22 scheme over F_p.  So "rank 22 over F_3", "over F_5", "over F_7" are necessary conditions for a rank-22 scheme in Z[1/2], the ring in which the only known non-±1 champion (the 138) lives; an UNSAT theorem over F_3 for a class of schemes excludes that class over Z[1/2] and over Z_(3).
(c) **Leading-level syzygy.**  Let k = max_r (−min_e v_2(w_r[e])) ≥ 1 be the largest 2-adic pole order and L the set of products attaining it.  Multiplying Y = T by 2^k and reducing mod 2 gives Σ_{r∈L} ū_r ⊗ v̄_r ⊗ (2^k w_r mod 2) = 0 over F_2 with every term nonzero: the leading products form a non-trivial F_2-linear dependency of rank-one tensors, so |L| ≥ 2, and in the simplest realisation products collide mod 2 in two slots (same ū, same v̄) and their third factors cancel.  This is the structure flip-graph "reduction" moves exploit mod 2; over Q the colliding products do *not* merge because their w's sit at different 2-adic levels.
(d) **Support.**  Track T's bound is unchanged at rank 22: ⌊22/3⌋ = 7, so |U|,|V|,|W| ≥ 29 and support ≥ 87 over every field.

## 3. The 138 as a model of (a)–(c)
The 138 (coefficients ±2^k, k ∈ [−3, 3]) is the only scheme in hand that is not 2-integral, so it is the one example of the structure a rank-22 scheme must carry.  After normalising u_r, v_r to primitive integers, the pole orders −min v_2(w_r) are distributed as: order 3: 5 products, order 2: 10, order 1: 3, integral: 5.  The leading level L = {3, 5, 6, 11, 19} (5 products).  Check: Σ_{r∈L} ū_r ⊗ v̄_r ⊗ (8 w_r mod 2) ≡ 0 over F_2 — **holds** (computed).  Its structure: 2 collision groups with identical (ū, v̄): products [3, 11] share ū=001000000, v̄=001000000; products [5, 6, 19] share ū=000001000, v̄=100000000; within each group the leading w-digits sum to zero mod 2.  As an integer tensor the leading-level sum E has flattening ranks [5, 5, 3] — it is a genuine rank-≤5 tensor that vanishes mod 2, i.e. E = 2E′.  The next level (8T − E)/2 has 5 odd entries, so the second-level products carry the first "real" contribution.

## 4. Consequences for the phase-4 design
- Tracks A and B work mod 3, 5, 7 only (the mod-2 world is closed) and treat any F_p hit as a candidate for Hensel lifting into Z[1/2] — never into Z.
- Track R's flattening and SAT certificates are statements about sharing products with a known rank-23 scheme; by (b) their F_p versions bound the Z[1/2] case, and the flattening part is exact over C.
- A constructive route suggested by (c): search for rank-22 schemes over Q *by their mod-2 shadow*: choose the leading-level collision pattern (pairs or triples sharing ū, v̄), then solve for the remaining structure over F_3/F_5 — a streamliner, not a complete method.  Not run in this phase (declared as a future direction).

## 5. Honest assessment
Nothing here produces a rank-22 scheme or excludes one over Q.  The lemma redirects effort (odd primes, Z[1/2], 2-adically singular structure) and the 138 shows the structure is realisable at rank 23.  The open question remains exactly where Tomar left it: F_3, Q, C.
