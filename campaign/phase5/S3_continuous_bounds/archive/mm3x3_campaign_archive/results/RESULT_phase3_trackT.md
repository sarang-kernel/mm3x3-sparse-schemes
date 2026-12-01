# RESULT (phase 3, track T): a lower bound on the support of any rank-23 scheme

Analytic; checks in the session kernel (0 violations of the structural step in all known schemes).  Companion to the computational lower bounds of track G.

## Setting
A scheme is Σ_{r=1}^{23} u_r ⊗ v_r ⊗ w_r = T over a field F, with u_r ∈ F^9 indexed by A-entries (x,y), v_r by B-entries (y,z), w_r by C-entries (x,z).  Support = Σ_r (|u_r| + |v_r| + |w_r|) where |·| counts nonzeros.  For an A-coordinate i = (x,y) let n_i = #{r : u_r[i] ≠ 0} and let M_i = Σ_r u_r[i] v_r ⊗ w_r be the slice of T at i: M_i = Σ_z e_{(y,z)} ⊗ e_{(x,z)}, a 9×9 matrix of rank 3 whose column space is span{e_{(y,z)}}_z (row y of B) and whose row space is span{e_{(x,z)}}_z (row x of C).

## Lemma 1 (slice rank).  n_i ≥ 3 for every i, hence |U| := Σ_r |u_r| = Σ_i n_i ≥ 27; same for V and W.  (Any rank, any field.)  This is tight for the schoolbook scheme (rank 27).

## Lemma 2 (structure at n_i = 3).  If n_i = 3 for i = (x,y), then each of the three products r with u_r[i] ≠ 0 has v_r supported in row y of B and w_r supported in row x of C.
Proof: three rank-one terms summing to a rank-3 matrix must have v_r spanning the column space and w_r spanning the row space, so each v_r ∈ span{e_{(y,z)}} and each w_r ∈ span{e_{(x,z)}}.  ∎
Corollary: if n_i = n_{i'} = 3 with i ≠ i', no product has both u_r[i] ≠ 0 and u_r[i'] ≠ 0 (its v_r would lie in two different rows of B or its w_r in two different rows of C).

## Theorem.  For any rank-r scheme over any field, |U|, |V|, |W| ≥ 36 − ⌊r/3⌋, hence support ≥ 108 − 3⌊r/3⌋.  For r = 23: **|U|, |V|, |W| ≥ 29 and support ≥ 87**.
Proof: let Z = {i : n_i = 3}, z = |Z|.  By the corollary the 3z products touching Z are pairwise distinct, so 3z ≤ r and z ≤ ⌊r/3⌋.  Then |U| = Σ_i n_i ≥ 3z + 4(9 − z) = 36 − z ≥ 36 − ⌊r/3⌋.  Apply the same to V (slices at B-coordinates) and W.  ∎

## How the known schemes compare
| scheme | abs U | abs V | abs W | support | coordinates with n_i = 3 (U/V/W) |
|---|---|---|---|---|---|
| 138 | 47 | 47 | 44 | 138 | 3/3/4 |
| smirnov139 | 49 | 45 | 45 | 139 | 2/2/2 |
| laneA139 | 45 | 45 | 49 | 139 | 2/2/2 |
| hks139_c235e | 45 | 45 | 49 | 139 | 2/2/2 |
| flip139 | 47 | 48 | 44 | 139 | 3/3/3 |
| laderman | 51 | 51 | 51 | 153 | 1/1/1 |

Every known rank-23 scheme has per-slot support 44–51, far above the bound of 29, and only 2–4 coordinates per slot at the minimum n_i = 3 (the theorem allows up to 7).  The structural step of Lemma 2 holds in every one of them (checked: 0 violations).

## Honest assessment
- 87 is the first non-trivial support lower bound in the project's record (the trivial one is 69, three nonzeros per product; Lemma 1 alone gives 81 for every rank), but it is 50 below the target.  It says nothing about 137.
- The slack is in the cancellation structure: the known schemes touch 163–219 tensor cells to produce 27, i.e. most of the support is spent cancelling zero cells.  A bound that reaches the 130s would have to count forced cancellations, which the slice argument ignores entirely.  The substitution method that gives rank lower bounds (Bläser's 19 for ⟨3,3,3⟩) controls dimension, not sparsity, and does not obviously transfer.
- The computational counterpart is track G: an UNSAT verdict for "rank 23, support ≤ B" mod 2 or mod 3 at some B > 87 would improve this bound for that coefficient class (mod 2 covers every rational scheme with odd denominators).
- Lemma 2 is also a cheap filter for searches from below: any product attached to a coordinate with n_i = 3 has shape (·, ≤3, ≤3) with v and w confined to one row each.  Track G may use it as a sound streamliner only when n_i = 3 is itself imposed.
