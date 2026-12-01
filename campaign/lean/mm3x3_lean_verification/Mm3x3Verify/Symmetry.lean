/-
Mm3x3Verify/Symmetry.lean

The mirror symmetry behind the orbit reductions of the rebuild sweeps.

Three sweeps of the study (four products mod 5, five products mod 3, five products mod 5) did not send every subset of
freed products to the solver.  They sent one subset of each orbit of the product permutation

  pi = (0 4 2 5 1 3 11 19 10 17 8 6 20 15 16 13 14 9 21 7 12 18 22)      (pi.txt; as a list, pi[t] is the image of t)

and relied on the claim that pi is induced by a symmetry of the problem that fixes the 138.  The argument is: if some
rebuild of the products in I gave a valid scheme S of support at most b, the symmetry would carry S to a valid scheme of
the same support that rebuilds the products in pi(I), so the answers for I and pi(I) agree.  That argument needs the
symmetry to preserve validity and support for every scheme, not only for the 138.

This module proves it.  A mirror acts on one product (u, v, w) by building the new u from the old v and the new v from
the old u, each through a fixed permutation of the 9 coordinates and fixed signs, and the new w from the old w in the same
way (the transposition (AB)^T = B^T A^T composed with signed permutation matrices).  The theorems are:

  coeff_app          every coefficient of the image of any scheme is a fixed sign times a permuted coefficient of the scheme;
  valid_transport    if the mirror satisfies the finite tensor condition, it carries every scheme valid modulo p (any p)
                     to a scheme valid modulo p;
  support_transport  if its coordinate maps are permutations and its signs are 1 or -1, it preserves the support modulo
                     p of every well-formed scheme.

For the two concrete mirrors (unsigned for the mod-3 file of the 138, signed for the mod-5 file; the two files differ by a
change of sign of some coordinates, which is itself a symmetry) the side conditions, the fact that pi is an involution, and
the fact that each mirror sends product t of the 138 to product pi[t] up to rescaling of its three factors by numbers whose
product is 1 are checked by the kernel (`decide +kernel`).
-/
import Mm3x3Verify.Basic
import Mm3x3Verify.Data

namespace Mm3x3.Symmetry
open Mm3x3

/-- A signed coordinate map of one factor: entry e of the image is sign[e] times entry perm[e] of the source. -/
def smap (perm : List Nat) (sign : List Int) (x : List Int) : List Int :=
  (List.range 9).map fun e => get sign e * get x (perm.getD e 0)

/-- A mirror: the u factor of the image is built from the v factor of the source, the v factor from the u factor, and
    the w factor from the w factor. -/
structure Mirror where
  pu : List Nat
  su : List Int
  pv : List Nat
  sv : List Int
  pw : List Nat
  sw : List Int
  deriving Repr

def Mirror.app (g : Mirror) (q : Prod) : Prod := ⟨smap g.pu g.su q.v, smap g.pv g.sv q.u, smap g.pw g.sw q.w⟩

theorem get_smap (perm : List Nat) (sign x : List Int) (i : Nat) (hi : i < 9) :
    get (smap perm sign x) i = get sign i * get x (perm.getD i 0) := by
  simp [get, smap, List.getD_eq_getElem?_getD, hi]

/-- Coefficient (i, j, k) of the image of a scheme is a sign times coefficient (pv j, pu i, pw k) of the scheme. -/
theorem coeff_app (g : Mirror) (S : Scheme) (i j k : Nat) (hi : i < 9) (hj : j < 9) (hk : k < 9) :
    coeff (S.map g.app) i j k
      = (get g.su i * get g.sv j * get g.sw k) * coeff S (g.pv.getD j 0) (g.pu.getD i 0) (g.pw.getD k 0) := by
  unfold coeff
  induction S with
  | nil => simp
  | cons q S ih =>
    simp only [List.map_cons, List.sum_cons] at ih ⊢
    rw [ih, Int.mul_add]
    congr 1
    simp only [Mirror.app, get_smap _ _ _ _ hi, get_smap _ _ _ _ hj, get_smap _ _ _ _ hk]
    simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]

/-- The finite condition that makes a mirror a symmetry of the tensor. -/
def tensorOK (g : Mirror) : Bool :=
  allLt 9 fun i => allLt 9 fun j => allLt 9 fun k =>
    get g.su i * get g.sv j * get g.sw k * T (g.pv.getD j 0) (g.pu.getD i 0) (g.pw.getD k 0) == T i j k

/-- Every coordinate map sends 0..8 into 0..8. -/
def rangeOK (g : Mirror) : Bool :=
  allLt 9 fun e => decide (g.pu.getD e 0 < 9) && decide (g.pv.getD e 0 < 9) && decide (g.pw.getD e 0 < 9)

theorem allLt_intro {n : Nat} {P : Nat → Bool} (h : ∀ i, i < n → P i = true) : allLt n P = true := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [allLt, Bool.and_eq_true]
    exact ⟨ih (fun i hi => h i (by omega)), h n (by omega)⟩

/-- A mirror satisfying the tensor condition carries every scheme valid modulo p to a scheme valid modulo p. -/
theorem valid_transport (g : Mirror) (hT : tensorOK g = true) (hR : rangeOK g = true) (S : Scheme) (p : Nat)
    (h : brentModOK S p = true) : brentModOK (S.map g.app) p = true := by
  unfold brentModOK at h ⊢
  apply allLt_intro; intro i hi
  apply allLt_intro; intro j hj
  apply allLt_intro; intro k hk
  have hr := allLt_spec hR
  have hri := hr i hi
  have hrj := hr j hj
  have hrk := hr k hk
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hri hrj hrk
  have ht := allLt_spec (allLt_spec (allLt_spec hT i hi) j hj) k hk
  have hs := allLt_spec (allLt_spec (allLt_spec h _ hrj.1.2) _ hri.1.1) _ hrk.2
  simp only [beq_iff_eq] at ht hs ⊢
  rw [coeff_app g S i j k hi hj hk, ← ht]
  have hd : (p : Int) ∣ coeff S (g.pv.getD j 0) (g.pu.getD i 0) (g.pw.getD k 0)
      - T (g.pv.getD j 0) (g.pu.getD i 0) (g.pw.getD k 0) := Int.dvd_of_emod_eq_zero hs
  apply Int.emod_eq_zero_of_dvd
  rw [← Int.mul_sub]
  exact Int.dvd_trans hd (Int.dvd_mul_left _ _)

/-- The coordinate maps are permutations of 0..8 and the signs are 1 or -1. -/
def permsOK (g : Mirror) : Bool :=
  ((List.range 9).map fun e => g.pu.getD e 0).isPerm (List.range 9) &&
  ((List.range 9).map fun e => g.pv.getD e 0).isPerm (List.range 9) &&
  ((List.range 9).map fun e => g.pw.getD e 0).isPerm (List.range 9)

def signOK (s : List Int) : Bool := allLt 9 fun e => get s e == 1 || get s e == -1

def signsOK (g : Mirror) : Bool := signOK g.su && signOK g.sv && signOK g.sw

theorem emod_neg_zero_iff (p y : Int) : (-y) % p = 0 ↔ y % p = 0 := by
  constructor
  · intro h0; exact Int.emod_eq_zero_of_dvd (Int.dvd_neg.mp (Int.dvd_of_emod_eq_zero h0))
  · intro h0; exact Int.emod_eq_zero_of_dvd (Int.dvd_neg.mpr (Int.dvd_of_emod_eq_zero h0))

theorem nz_sign (p : Nat) (s y : Int) (hs : s = 1 ∨ s = -1) :
    ((s * y) % (p : Int) != 0) = (y % (p : Int) != 0) := by
  rcases hs with h | h
  · subst h; rw [Int.one_mul]
  · subst h
    rw [Int.neg_one_mul, Bool.eq_iff_iff, bne_iff_ne, bne_iff_ne]
    exact not_congr (emod_neg_zero_iff _ _)

theorem map_get_range (x : List Int) (hx : x.length = 9) : (List.range 9).map (get x) = x := by
  apply List.ext_getElem
  · simp [hx]
  · intro n h1 h2
    simp [get, List.getD_eq_getElem?_getD, List.getElem?_eq_getElem h2]

theorem nnzMod_smap (p : Nat) (perm : List Nat) (sign x : List Int)
    (hp : ((List.range 9).map fun e => perm.getD e 0).isPerm (List.range 9) = true)
    (hs : signOK sign = true) (hx : x.length = 9) : nnzMod p (smap perm sign x) = nnzMod p x := by
  unfold nnzMod smap
  rw [← List.countP_eq_length_filter, ← List.countP_eq_length_filter, List.countP_map]
  have h1 : List.countP ((fun y : Int => y % (p : Int) != 0) ∘ fun e => get sign e * get x (perm.getD e 0)) (List.range 9)
      = List.countP (fun e => get x (perm.getD e 0) % (p : Int) != 0) (List.range 9) := by
    apply List.countP_congr
    intro e he
    have he9 : e < 9 := List.mem_range.mp he
    have hse := allLt_spec hs e he9
    simp only [Bool.or_eq_true, beq_iff_eq] at hse
    simp only [Function.comp_apply]
    rw [nz_sign p _ _ hse]
  rw [h1]
  have h2 : List.countP (fun e => get x (perm.getD e 0) % (p : Int) != 0) (List.range 9)
      = List.countP ((fun y : Int => y % (p : Int) != 0) ∘ get x) ((List.range 9).map fun e => perm.getD e 0) := by
    rw [List.countP_map]; rfl
  rw [h2, (List.isPerm_iff.mp hp).countP_eq, ← List.countP_map, map_get_range x hx]

/-- A mirror with permutation coordinate maps and signs 1 or -1 preserves the support modulo p. -/
theorem support_transport (g : Mirror) (hP : permsOK g = true) (hS : signsOK g = true) (S : Scheme)
    (hw : wellFormed S = true) (p : Nat) : supportMod p (S.map g.app) = supportMod p S := by
  unfold permsOK at hP
  unfold signsOK at hS
  simp only [Bool.and_eq_true] at hP hS
  unfold supportMod
  induction S with
  | nil => rfl
  | cons q S ih =>
    unfold wellFormed at hw
    simp only [List.all_cons, Bool.and_eq_true, beq_iff_eq] at hw
    simp only [List.map_cons, List.sum_cons, List.map_map]
    simp only [List.map_map] at ih
    rw [ih (by unfold wellFormed; exact hw.2)]
    simp only [Mirror.app]
    rw [nnzMod_smap p _ _ _ hP.1.1 hS.1.1 hw.1.1.2, nnzMod_smap p _ _ _ hP.1.2 hS.1.2 hw.1.1.1,
      nnzMod_smap p _ _ _ hP.2 hS.2 hw.1.2]
    omega

/-! ### The two mirrors of the study -/

/-- The mirror that fixes the mod-3 file of the 138 (all signs +1). -/
def mirror3 : Mirror :=
  ⟨[6, 3, 0, 8, 5, 2, 7, 4, 1], [1, 1, 1, 1, 1, 1, 1, 1, 1],
   [2, 8, 5, 1, 7, 4, 0, 6, 3], [1, 1, 1, 1, 1, 1, 1, 1, 1],
   [0, 6, 3, 2, 8, 5, 1, 7, 4], [1, 1, 1, 1, 1, 1, 1, 1, 1]⟩

/-- The mirror that fixes the mod-5 file of the 138 (the same permutations with signs). -/
def mirror5 : Mirror :=
  ⟨[6, 3, 0, 8, 5, 2, 7, 4, 1], [1, 1, 1, -1, -1, -1, 1, 1, 1],
   [2, 8, 5, 1, 7, 4, 0, 6, 3], [1, 1, -1, 1, 1, -1, 1, 1, -1],
   [0, 6, 3, 2, 8, 5, 1, 7, 4], [1, -1, 1, 1, -1, 1, -1, 1, -1]⟩

/-- The product permutation of pi.txt. -/
def piList : List Nat := [0, 4, 2, 5, 1, 3, 11, 19, 10, 17, 8, 6, 20, 15, 16, 13, 14, 9, 21, 7, 12, 18, 22]

/-- Two factors are proportional modulo p with the factor r: a = r b entrywise modulo p. -/
def propMod (p : Nat) (r : Int) (a b : List Int) : Bool :=
  allLt 9 fun e => (get a e - r * get b e) % (p : Int) == 0

/-- Products a and b are the same rank-one term modulo p: a = (r1 b.u, r2 b.v, r3 b.w) with r1 r2 r3 = 1 modulo p, for
    some r1, r2, r3 in 1..p-1.  Such products contribute the same amount to every coefficient and have the same support
    modulo p. -/
def sameTermMod (p : Nat) (a b : Prod) : Bool :=
  (List.range p).any fun r1 => (List.range p).any fun r2 => (List.range p).any fun r3 =>
    decide (r1 ≠ 0) && decide (r2 ≠ 0) && decide (r3 ≠ 0) &&
    ((r1 * r2 * r3 : Int) - 1) % (p : Int) == 0 &&
    propMod p r1 a.u b.u && propMod p r2 a.v b.v && propMod p r3 a.w b.w

/-- The mirror g sends product t of S to product pi[t], up to rescaling, for every t. -/
def fixesMod (p : Nat) (g : Mirror) (S : Scheme) (pi : List Nat) : Bool :=
  S.length == 23 && allLt 23 fun t => sameTermMod p (g.app (S.getD t default)) (S.getD (pi.getD t 0) default)

theorem pi_involution : allLt 23 (fun t => piList.getD (piList.getD t 0) 0 == t) = true := by decide +kernel

theorem mirror3_tensor : tensorOK mirror3 = true := by decide +kernel
theorem mirror5_tensor : tensorOK mirror5 = true := by decide +kernel
theorem mirror3_side : rangeOK mirror3 = true ∧ permsOK mirror3 = true ∧ signsOK mirror3 = true := by decide +kernel
theorem mirror5_side : rangeOK mirror5 = true ∧ permsOK mirror5 = true ∧ signsOK mirror5 = true := by decide +kernel

theorem mirror3_fixes_138_mod3 : fixesMod 3 mirror3 Data.Ours138_mod3 piList = true := by decide +kernel
theorem mirror5_fixes_138_mod5 : fixesMod 5 mirror5 Data.Ours138_mod5 piList = true := by decide +kernel

/-- Main statement for the mod-3 sweeps: the mirror carries every well-formed scheme valid modulo 3 to a scheme valid
    modulo 3 with the same support modulo 3. -/
theorem mirror3_transport (S : Scheme) (hw : wellFormed S = true) (h : brentModOK S 3 = true) :
    brentModOK (S.map mirror3.app) 3 = true ∧ supportMod 3 (S.map mirror3.app) = supportMod 3 S :=
  ⟨valid_transport mirror3 mirror3_tensor mirror3_side.1 S 3 h,
   support_transport mirror3 mirror3_side.2.1 mirror3_side.2.2 S hw 3⟩

/-- Main statement for the mod-5 sweeps. -/
theorem mirror5_transport (S : Scheme) (hw : wellFormed S = true) (h : brentModOK S 5 = true) :
    brentModOK (S.map mirror5.app) 5 = true ∧ supportMod 5 (S.map mirror5.app) = supportMod 5 S :=
  ⟨valid_transport mirror5 mirror5_tensor mirror5_side.1 S 5 h,
   support_transport mirror5 mirror5_side.2.1 mirror5_side.2.2 S hw 5⟩

end Mm3x3.Symmetry
