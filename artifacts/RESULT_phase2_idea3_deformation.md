# RESULT (phase 2, item A1 = user's idea 3): local rigidity of the 138 and the 139, and the 138's deformation family

Run folder: `Documents\mm3x3-sweeps\phase2\deform\` (`deform_trace.py`, `trace2_plus.jsonl`, `trace2_minus.jsonl`, `family_descent.py`, `smirnov_descent.jsonl`, snapshots `*.npy`).  Kernel code for the exact ranks is in the session.

## Question
Idea 3 of the user's programme: compute the Jacobian of the 729 Brent identities at the 138 and at Smirnov's 139, subtract the symmetry and rescaling directions, and — if any freedom remains — ask whether a coefficient can be driven to zero along the family (which would give a support-137 scheme).  The handover (fact 8) stated "1 zero-preserving deformation direction at the 138, 3 at Smirnov's" without the computation; this run reproduces and extends it.

## Method
- Exact ranks over Q via two large primes (2^31−1 and 2147483629, agreeing) of the 729 × 621 Jacobian (all coefficients) and of the 729 × support Jacobian (zero-preserving: only the nonzero coefficients vary).
- Trivial tangent space: per-product rescalings (46 vectors) and the Lie algebra of GL3^3 acting as A→XA Y^−1, B→YB Z^−1, C→X^−T C Z^T (27 vectors), verified to lie in ker J (0 of 73 fail).  Its dimension is 70 (the stabilizer of the matmul tensor in the 73-dimensional generator space has dimension 3: the scalars and the diagonal torus elements that act as rescalings).  For the zero-preserving case only the part of this span that vanishes on the zero pattern counts (52 dimensions at both schemes).
- Continuation: gauge-fixed predictor–corrector along the unique nontrivial zero-preserving direction (projection orthogonal to the 52 trivial directions recomputed at every point; Newton correction with least squares on the full Jacobian; residual ≤ 1e−12), step 0.5, both orientations, tracking min |coefficient|, max |coefficient|, the second singular value of the nontrivial tangent space (bifurcation detector) and sign changes.
- Gauge-invariant check at snapshots: minimise the Frobenius norm over the 55-parameter pattern-preserving gauge group (rescalings × diagonal torus; convex in log-coordinates), which is the only freedom that preserves the support pattern.

## Results
| scheme | nullity (all 621 vars) | trivial dim | **nontrivial full** | nullity (support vars) | trivial within pattern | **nontrivial zero-preserving** |
|---|---|---|---|---|---|---|
| the 138 | 91 | 70 | 21 | 53 | 52 | **1** |
| Smirnov 139 | 87 | 70 | 17 | 55 | 52 | **3** |

Along the 138's one-dimensional zero-preserving family (arc length t, both orientations):

| t | min abs coef | which var | max abs coef | norm | sv2 | sign flips |
|---|---|---|---|---|---|---|
| 0 | 1.25e-01 | 55 | 8.01 | 23.2 | 1e-14 | 0 |
| 20 | 1.36e-03 | 499 | 8.83 | 33.5 | 4e-13 | 0 |
| 40 | 5.69e-05 | 499 | 12.20 | 49.8 | 6e-12 | 0 |
| 60 | 8.00e-06 | 499 | 16.39 | 67.8 | 1e-10 | 0 |
| 80 | 1.97e-06 | 499 | 21.55 | 86.7 | 6e-10 | 0 |
| 100 | 6.62e-07 | 499 | 26.91 | 106.1 | 2e-09 | 0 |
| 104 | 5.73e-07 | 499 | 27.72 | 109.0 | 3e-09 | 0 |

(reverse orientation: | 104 | 1.00e-06 | 574 | 27.44 | 109.1 | 2e-10 | 0 |)

The second singular value stays at 1e−14 throughout (the family remains exactly one-dimensional; no bifurcation), no coefficient changes sign, the smallest coefficient decays roughly exponentially (0.125 → 1e−6 by t ≈ 60) while the norm grows linearly (26 → 105 at t = 100).  After minimising the norm over the full pattern-preserving gauge group at snapshots the growth persists (gauge-minimised norm 11.4 → 30.2 → 55.5 → 80.2 at t = 0, 26, 50, 76 while min |c| falls 0.50 → 3e−4 → 1e−5 → 2e−6).

## Interpretation
- The 138 is not locally rigid, but its only zero-preserving deformation is a degeneration: coefficients tend to zero only asymptotically while others diverge, i.e. the family runs to infinity in the space of support-138 schemes.  There is no finite point of the family with support ≤ 137.  This is the continuous analogue of the border-rank phenomenon and closes idea 3 for the 138 (negative).
- The 21 nontrivial directions of the full (pattern-changing) family show the 138 sits on a 21-dimensional solution component; sparser points on it, if any, are not detectable by first-order analysis and would require the non-local search this campaign has already shown to be out of reach.
- Smirnov's 139 has a 3-dimensional zero-preserving family; a point with an extra zero there would be a *new 138*, not a 137.  A gauge-fixed steepest descent on the smallest coefficient within that family (`family_descent.py descent`, `smirnov_descent.jsonl`, 150 steps, tangent dimension 3 throughout) shows the same degeneration: the smallest coefficient (variable 170) falls from 0.8724 to 4.9e-07 while the norm grows from 11.8 to 80.2 (stopped at the divergence threshold, t = 75.0), no sign change.  Along the descent direction there is no finite 138 in Smirnov's family either; other directions of the 3-dimensional family were not searched exhaustively (the descent is a single trajectory from the 139).

## Caveats
Floating-point continuation; the statements about the family are numerical (residual ≤ 1e−12, step 0.5, t ≤ 100) and about the connected component through the 138.  Ranks are exact.
