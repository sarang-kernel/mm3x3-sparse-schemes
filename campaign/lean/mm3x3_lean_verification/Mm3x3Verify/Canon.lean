/-
Mm3x3Verify/Canon.lean

Exact rational numbers, reduction of a scheme modulo a prime, canonical forms of schemes up to the order of
the products and the rescaling of each product, and the action of a change of basis (gauge) on a scheme.
Everything here is defined by structural recursion so that the Lean kernel can evaluate it with `decide`.
-/
import Mm3x3Verify.Basic

namespace Mm3x3

/-! ### Exact rationals -/

/-- A rational number num/den, kept in lowest terms with den > 0 by the constructor `QQ.ofFrac`. -/
structure QQ where
  num : Int
  den : Nat
  deriving Repr, DecidableEq, Inhabited

namespace QQ

/-- The rational n/d in lowest terms (d must be nonzero). -/
def ofFrac (n d : Int) : QQ :=
  let g : Nat := Nat.gcd n.natAbs d.natAbs
  let sgn : Int := if d < 0 then -1 else 1
  ⟨sgn * (n / (g : Int)), d.natAbs / g⟩

def ofInt (n : Int) : QQ := ⟨n, 1⟩
def zero : QQ := ⟨0, 1⟩
def one : QQ := ⟨1, 1⟩
def add (a b : QQ) : QQ := ofFrac (a.num * b.den + b.num * a.den) (a.den * b.den)
def mul (a b : QQ) : QQ := ofFrac (a.num * b.num) (a.den * b.den)
def neg (a : QQ) : QQ := ⟨-a.num, a.den⟩
def sub (a b : QQ) : QQ := add a (neg b)
/-- Inverse (only meaningful for a nonzero argument). -/
def inv (a : QQ) : QQ := ofFrac a.den a.num
def isZero (a : QQ) : Bool := a.num == 0
/-- A total order on representations, used only to sort canonical forms. -/
def le (a b : QQ) : Bool := a.num < b.num || (a.num == b.num && a.den ≤ b.den)

end QQ

/-! ### Sorting by structural recursion (insertion sort) -/

def insertBy {α : Type} (le : α → α → Bool) (x : α) : List α → List α
  | [] => [x]
  | y :: ys => if le x y then x :: y :: ys else y :: insertBy le x ys

def sortBy {α : Type} (le : α → α → Bool) : List α → List α
  | [] => []
  | x :: xs => insertBy le x (sortBy le xs)

/-- Lexicographic order on lists, given an order on entries. -/
def lexLe {α : Type} [BEq α] (le : α → α → Bool) : List α → List α → Bool
  | [], _ => true
  | _ :: _, [] => false
  | x :: xs, y :: ys => if x == y then lexLe le xs ys else le x y

instance : BEq QQ := ⟨fun a b => a.num == b.num && a.den == b.den⟩

/-! ### Reduction modulo a prime -/

/-- Representative of x modulo p in 0..p-1. -/
def modp (p : Nat) (x : Int) : Nat := (x % (p : Int)).toNat

/-- Multiplicative inverse modulo a prime p by search (0 if none). -/
def invMod (p a : Nat) : Nat := ((List.range p).find? (fun b => a * b % p == 1)).getD 0

/-- First nonzero entry of a vector (0 if the vector is zero). -/
def firstNZ : List Nat → Nat
  | [] => 0
  | x :: xs => if x == 0 then firstNZ xs else x

/-- Normal form of one product modulo p: the first nonzero entries of u and v become 1 and w absorbs the
    scale.  `d` is the common denominator of the stored integer scheme (it must be invertible mod p). -/
def normProdMod (p d : Nat) (q : Prod) : List Nat :=
  let di := invMod p (d % p)
  let red := fun (l : List Int) => l.map fun x => modp p x * di % p
  let u := red q.u; let v := red q.v; let w := red q.w
  let a := firstNZ u; let b := firstNZ v
  let ai := invMod p a; let bi := invMod p b; let ab := a * b % p
  u.map (fun x => x * ai % p) ++ v.map (fun x => x * bi % p) ++ w.map (fun x => x * ab % p)

/-- Canonical form modulo p: normalised products sorted lexicographically.  Two schemes have the same canonical
    form exactly when they agree modulo p up to the order of the products and the rescaling of each product. -/
def canonMod (p d : Nat) (s : Scheme) : List (List Nat) :=
  sortBy (lexLe (fun a b => decide (a ≤ b))) (s.map (normProdMod p d))

/-! ### Canonical form over the rationals -/

def firstNZQ : List QQ → QQ
  | [] => QQ.zero
  | x :: xs => if x.isZero then firstNZQ xs else x

/-- A product with rational entries. -/
structure ProdQ where
  u : List QQ
  v : List QQ
  w : List QQ
  deriving Repr, Inhabited

/-- The rational scheme with entries x/d. -/
def toQ (d : Nat) (s : Scheme) : List ProdQ :=
  s.map fun q => ⟨q.u.map (QQ.ofFrac · d), q.v.map (QQ.ofFrac · d), q.w.map (QQ.ofFrac · d)⟩

def normProdQ (q : ProdQ) : List QQ :=
  let a := firstNZQ q.u; let b := firstNZQ q.v
  q.u.map (QQ.mul · (QQ.inv a)) ++ q.v.map (QQ.mul · (QQ.inv b)) ++ q.w.map (QQ.mul · (QQ.mul a b))

/-- Canonical form over Q (products normalised as in `normProdMod`, then sorted). -/
def canonQ (s : List ProdQ) : List (List QQ) :=
  sortBy (lexLe QQ.le) (s.map normProdQ)

/-! ### Change of basis (gauge) -/

abbrev Mat := List (List QQ)   -- 3x3, row major

def mget (M : Mat) (r c : Nat) : QQ := (M.getD r []).getD c QQ.zero
def mmul (A B : Mat) : Mat :=
  (List.range 3).map fun r => (List.range 3).map fun c =>
    QQ.add (QQ.add (QQ.mul (mget A r 0) (mget B 0 c)) (QQ.mul (mget A r 1) (mget B 1 c))) (QQ.mul (mget A r 2) (mget B 2 c))
def mT (A : Mat) : Mat := (List.range 3).map fun r => (List.range 3).map fun c => mget A c r
def idQ : Mat := (List.range 3).map fun r => (List.range 3).map fun c => if r == c then QQ.one else QQ.zero
def diagQ (a b c : QQ) : Mat := [[a, QQ.zero, QQ.zero], [QQ.zero, b, QQ.zero], [QQ.zero, QQ.zero, c]]

/-- vector of length 9 -> 3x3 matrix with M[r][c] = x[3r+c] -/
def toMat (x : List QQ) : Mat := (List.range 3).map fun r => (List.range 3).map fun c => x.getD (3 * r + c) QQ.zero
def ofMat (M : Mat) : List QQ := (List.range 9).map fun e => mget M (e / 3) (e % 3)

/-- Apply the gauge (X, Y, Z) given with inverses (Xi, Yi, Zi):
      u' = X^T U Y^-T,  v' = Y^T V Z^-T,  W' = X^-1 W Z,  where W[x][z] = w[3z+x]. -/
def gaugeProd (X Xi Y Yi Z Zi : Mat) (q : ProdQ) : ProdQ :=
  let U := toMat q.u; let V := toMat q.v
  let W := mT (toMat q.w)          -- W[x][z] = w[3z+x]
  let U' := mmul (mmul (mT X) U) (mT Yi)
  let V' := mmul (mmul (mT Y) V) (mT Zi)
  let W' := mmul (mmul Xi W) Z
  ⟨ofMat U', ofMat V', ofMat (mT W')⟩

def gaugeScheme (X Xi Y Yi Z Zi : Mat) (s : List ProdQ) : List ProdQ := s.map (gaugeProd X Xi Y Yi Z Zi)

/-- Check that a matrix and its claimed inverse multiply to the identity. -/
def isInv (M Mi : Mat) : Bool := mmul M Mi == idQ

end Mm3x3
