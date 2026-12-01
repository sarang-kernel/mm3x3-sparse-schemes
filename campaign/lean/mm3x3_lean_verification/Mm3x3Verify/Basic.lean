/-
Mm3x3Verify/Basic.lean

Definitions for bilinear schemes for 3x3 matrix multiplication, the 729 Brent identities, the support,
and the soundness theorems that connect the identities to the correctness of the algorithm.

Layout (the layout of the public benchmark and of every file in the study):
  a scheme is a list of products; a product is three integer vectors u, v, w of length 9;
  u is indexed by 3*row+col of A, v by 3*row+col of B, w by 3*col+row of C.
  The target tensor is T[i,j,k] = 1 exactly when i = 3x+y, j = 3y+z, k = 3z+x for some x, y, z.

Rational schemes are handled by clearing denominators: a scheme whose coefficients all lie in (1/d)Z is
stored as the integer scheme d*u, d*v, d*w, and it is correct exactly when its integer form satisfies the
identities with scale D = d^3 (theorem `correct` below with D = d^3).
-/
namespace Mm3x3

/-- One product of a bilinear scheme: three coefficient vectors of length 9. -/
structure Prod where
  u : List Int
  v : List Int
  w : List Int
  deriving Repr, BEq, DecidableEq, Inhabited

/-- A bilinear scheme is a list of products; its rank is the length of the list. -/
abbrev Scheme := List Prod

/-- Entry `i` of a coefficient vector (0 outside the vector). -/
def get (l : List Int) (i : Nat) : Int := l.getD i 0

/-- The 3x3 matrix multiplication tensor in the layout described above. -/
def T (i j k : Nat) : Int :=
  if i % 3 = j / 3 ∧ j % 3 = k / 3 ∧ k % 3 = i / 3 then 1 else 0

/-- Finite sum `f 0 + f 1 + ... + f (n-1)`, defined by structural recursion so that the kernel can evaluate it. -/
def sumR : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | n + 1, f => sumR n f + f n

/-- `allLt n P` is true when `P i` holds for every `i < n`. -/
def allLt : Nat → (Nat → Bool) → Bool
  | 0, _ => true
  | n + 1, P => allLt n P && P n

/-- Coefficient (i, j, k) of the tensor computed by a scheme: the sum over products of u[i] v[j] w[k]. -/
def coeff (s : Scheme) (i j k : Nat) : Int :=
  (s.map fun p => get p.u i * get p.v j * get p.w k).sum

/-- All 729 Brent identities with scale `D`: coefficient (i,j,k) equals D * T[i,j,k]. -/
def brentOK (s : Scheme) (D : Int) : Bool :=
  allLt 9 fun i => allLt 9 fun j => allLt 9 fun k => coeff s i j k == D * T i j k

/-- All 729 Brent identities modulo `p`. -/
def brentModOK (s : Scheme) (p : Nat) : Bool :=
  allLt 9 fun i => allLt 9 fun j => allLt 9 fun k => (coeff s i j k - T i j k) % (p : Int) == 0

/-- Every vector has length 9. -/
def wellFormed (s : Scheme) : Bool :=
  s.all fun p => p.u.length == 9 && p.v.length == 9 && p.w.length == 9

/-- Number of nonzero entries of a vector. -/
def nnz (l : List Int) : Nat := (l.filter (· != 0)).length

/-- Support of a scheme: the number of nonzero coefficients in all products. -/
def support (s : Scheme) : Nat := (s.map fun p => nnz p.u + nnz p.v + nnz p.w).sum

/-- Number of entries that are nonzero modulo `p`. -/
def nnzMod (p : Nat) (l : List Int) : Nat := (l.filter (fun x => x % (p : Int) != 0)).length

/-- Support of a scheme read modulo `p`. -/
def supportMod (p : Nat) (s : Scheme) : Nat := (s.map fun q => nnzMod p q.u + nnzMod p q.v + nnzMod p q.w).sum

/-- Inner product of a coefficient vector with a matrix written as a vector of 9 entries. -/
def dot (u a : List Int) : Int := sumR 9 fun i => get u i * get a i

/-- Entry `k` of the result computed by the scheme on matrices `a` and `b`: sum over products of
    (u . a) (v . b) w[k].  This is the algorithm: one multiplication per product. -/
def run (s : Scheme) (a b : List Int) (k : Nat) : Int :=
  (s.map fun p => dot p.u a * dot p.v b * get p.w k).sum

/-- Entry `k` (k = 3z + x, the entry C[x][z]) of the ordinary product C = A B, with A[x][y] = a[3x+y]
    and B[y][z] = b[3y+z]. -/
def mm (a b : List Int) (k : Nat) : Int :=
  sumR 3 fun y => get a (3 * (k % 3) + y) * get b (3 * y + k / 3)

/-! ### Lemmas about finite sums -/

theorem sumR_add (n : Nat) (f g : Nat → Int) : sumR n (fun i => f i + g i) = sumR n f + sumR n g := by
  induction n with
  | zero => simp [sumR]
  | succ n ih => simp only [sumR, ih]; omega

theorem sumR_sub (n : Nat) (f g : Nat → Int) : sumR n (fun i => f i - g i) = sumR n f - sumR n g := by
  induction n with
  | zero => simp [sumR]
  | succ n ih => simp only [sumR, ih]; omega

theorem sumR_mul_left (n : Nat) (c : Int) (f : Nat → Int) : c * sumR n f = sumR n (fun i => c * f i) := by
  induction n with
  | zero => simp [sumR]
  | succ n ih => simp only [sumR, Int.mul_add, ih]

theorem sumR_mul_right (n : Nat) (c : Int) (f : Nat → Int) : sumR n f * c = sumR n (fun i => f i * c) := by
  induction n with
  | zero => simp [sumR]
  | succ n ih => simp only [sumR, Int.add_mul, ih]

theorem sumR_congr (n : Nat) (f g : Nat → Int) (h : ∀ i, i < n → f i = g i) : sumR n f = sumR n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [sumR]
    rw [ih (fun i hi => h i (by omega)), h n (by omega)]

theorem sumR_zero (n : Nat) : sumR n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [sumR, ih]

theorem sumR_dvd (n : Nat) (p : Int) (f : Nat → Int) (h : ∀ i, i < n → p ∣ f i) : p ∣ sumR n f := by
  induction n with
  | zero => exact Int.dvd_zero p
  | succ n ih =>
    simp only [sumR]
    exact Int.dvd_add (ih (fun i hi => h i (by omega))) (h n (by omega))

theorem allLt_spec {n : Nat} {P : Nat → Bool} (h : allLt n P = true) : ∀ i, i < n → P i = true := by
  induction n with
  | zero => intro i hi; omega
  | succ n ih =>
    simp only [allLt, Bool.and_eq_true] at h
    intro i hi
    by_cases hlt : i < n
    · exact ih h.1 i hlt
    · have : i = n := by omega
      subst this; exact h.2

/-- Product of two inner products as a double sum, with the indices in the order (i of u, j of v). -/
theorem dot_mul_dot (u a v b : List Int) (c : Int) :
    dot u a * dot v b * c = sumR 9 (fun i => sumR 9 (fun j => (get u i * get a i) * ((get v j * get b j) * c))) := by
  unfold dot
  rw [Int.mul_assoc, sumR_mul_right 9 (sumR 9 (fun j => get v j * get b j) * c) (fun i => get u i * get a i)]
  apply sumR_congr; intro i _
  rw [sumR_mul_right 9 c (fun j => get v j * get b j), sumR_mul_left]

/-! ### The scheme as a bilinear form -/

theorem coeff_cons (p : Prod) (s : Scheme) (i j k : Nat) :
    coeff (p :: s) i j k = get p.u i * get p.v j * get p.w k + coeff s i j k := by
  simp [coeff]

theorem run_cons (p : Prod) (s : Scheme) (a b : List Int) (k : Nat) :
    run (p :: s) a b k = dot p.u a * dot p.v b * get p.w k + run s a b k := by
  simp [run]

/-- The bilinear form with coefficients `coeff s i j k`. -/
def bil (s : Scheme) (a b : List Int) (k : Nat) : Int :=
  sumR 9 fun i => sumR 9 fun j => coeff s i j k * (get a i * get b j)

/-- Expanding the products: running the scheme equals evaluating its coefficient tensor. -/
theorem run_eq_bil (s : Scheme) (a b : List Int) (k : Nat) : run s a b k = bil s a b k := by
  induction s with
  | nil => simp [run, bil, coeff, sumR_zero]
  | cons p s ih =>
    rw [run_cons, ih]
    unfold bil
    simp only [coeff_cons, Int.add_mul]
    rw [show (fun i => sumR 9 fun j => get p.u i * get p.v j * get p.w k * (get a i * get b j)
                + coeff s i j k * (get a i * get b j))
          = (fun i => sumR 9 (fun j => get p.u i * get p.v j * get p.w k * (get a i * get b j))
                + sumR 9 (fun j => coeff s i j k * (get a i * get b j))) from
        funext fun i => sumR_add _ _ _]
    rw [sumR_add]
    congr 1
    rw [dot_mul_dot]
    apply sumR_congr; intro i _
    apply sumR_congr; intro j _
    first
      | ac_rfl
      | simp only [Int.mul_comm, Int.mul_assoc, Int.mul_left_comm]

/-- The tensor T, used as a bilinear form, is matrix multiplication. -/
theorem bil_T (a b : List Int) (k : Nat) (hk : k < 9) :
    (sumR 9 fun i => sumR 9 fun j => T i j k * (get a i * get b j)) = mm a b k := by
  have h9 : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 8 := by omega
  rcases h9 with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    simp [sumR, T, mm] <;> omega

/-- **Soundness over the integers.** If the integer scheme `s` satisfies the 729 identities with scale `D`,
    then for all integer matrices A and B the algorithm returns D times the product.  For a rational scheme
    stored with common denominator d this is the statement that the rational scheme computes A B (D = d^3). -/
theorem correct (s : Scheme) (D : Int) (h : brentOK s D = true) (a b : List Int) (k : Nat) (hk : k < 9) :
    run s a b k = D * mm a b k := by
  rw [run_eq_bil, ← bil_T a b k hk, sumR_mul_left]
  unfold bil
  apply sumR_congr; intro i hi
  rw [sumR_mul_left]
  apply sumR_congr; intro j hj
  have h1 : allLt 9 (fun j => allLt 9 fun k => coeff s i j k == D * T i j k) = true := allLt_spec h i hi
  have h2 : allLt 9 (fun k => coeff s i j k == D * T i j k) = true := allLt_spec h1 j hj
  have h3 : (coeff s i j k == D * T i j k) = true := allLt_spec h2 k hk
  have hc : coeff s i j k = D * T i j k := by simpa using h3
  rw [hc, Int.mul_assoc]

/-- **Soundness modulo p.** If the scheme satisfies the identities modulo `p`, the algorithm computes the
    product of any two integer matrices modulo `p`. -/
theorem correct_mod (s : Scheme) (p : Nat) (h : brentModOK s p = true) (a b : List Int) (k : Nat) (hk : k < 9) :
    (p : Int) ∣ run s a b k - mm a b k := by
  rw [run_eq_bil, ← bil_T a b k hk]
  unfold bil
  rw [← sumR_sub]
  apply sumR_dvd; intro i hi
  rw [← sumR_sub]
  apply sumR_dvd; intro j hj
  have h1 : allLt 9 (fun j => allLt 9 fun k => (coeff s i j k - T i j k) % (p : Int) == 0) = true := allLt_spec h i hi
  have h2 : allLt 9 (fun k => (coeff s i j k - T i j k) % (p : Int) == 0) = true := allLt_spec h1 j hj
  have h3 : ((coeff s i j k - T i j k) % (p : Int) == 0) = true := allLt_spec h2 k hk
  have hc : (coeff s i j k - T i j k) % (p : Int) = 0 := by simpa using h3
  have hd : (p : Int) ∣ coeff s i j k - T i j k := Int.dvd_of_emod_eq_zero hc
  rw [← Int.sub_mul]
  exact Int.dvd_trans hd (Int.dvd_mul_right _ _)

end Mm3x3
