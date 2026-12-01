/-
Mm3x3Verify/Algebra.lean

Exact linear algebra over the rationals and over F2, and three computations of the study that rest on it:
  1. the rank of the Jacobian of the Brent equations restricted to the nonzero coefficients of a scheme, together
     with the 55 explicit tangent vectors of the trivial orbit (diagonal change of basis and rescaling of products);
  2. the search for a monomial change of basis (permutations, signs and diagonal scalings, with the six slot
     symmetries) that maps one scheme onto another;
  3. the linear conditions on a general change of basis (X, Y, Z) that maps one scheme onto another while keeping a
     given correspondence of products.
All arithmetic is exact (QQ from Canon.lean, or bits for F2).
-/
import Std.Data.HashMap
import Mm3x3Verify.Basic
import Mm3x3Verify.Canon

namespace Mm3x3.Alg
open Mm3x3

/-! ### Rank and nullspace over Q -/

def rowSub (x y : Array QQ) (f : QQ) (c0 : Nat) : Array QQ := Id.run do
  let mut out := x
  for j in [c0:x.size] do
    out := out.set! j (QQ.sub x[j]! (QQ.mul f y[j]!))
  return out

/-- Reduced row echelon form; returns the reduced rows and the pivot columns. -/
def rref (rows : Array (Array QQ)) (ncols : Nat) : Array (Array QQ) × Array Nat := Id.run do
  let mut M := rows
  let mut r := 0
  let mut pivs : Array Nat := #[]
  for c in [0:ncols] do
    if r >= M.size then break
    let mut piv : Option Nat := none
    for i in [r:M.size] do
      if piv.isNone && !(M[i]!)[c]!.isZero then piv := some i
    match piv with
    | none => pure ()
    | some i =>
      let tmp := M[r]!
      M := (M.set! r M[i]!).set! i tmp
      let pinv := QQ.inv (M[r]!)[c]!
      M := M.set! r ((M[r]!).map (QQ.mul · pinv))
      for i2 in [0:M.size] do
        if i2 != r then
          let a := (M[i2]!)[c]!
          if !a.isZero then M := M.set! i2 (rowSub M[i2]! M[r]! a 0)
      pivs := pivs.push c
      r := r + 1
  return (M, pivs)

def rankQ (rows : Array (Array QQ)) (ncols : Nat) : Nat := (rref rows ncols).2.size

/-- A basis of the nullspace {x : M x = 0}. -/
def nullspace (rows : Array (Array QQ)) (ncols : Nat) : Array (Array QQ) := Id.run do
  let (R, pivs) := rref rows ncols
  let free := (List.range ncols).filter (fun c => !pivs.contains c)
  let mut out := #[]
  for f in free do
    let mut x : Array QQ := Array.replicate ncols QQ.zero
    x := x.set! f QQ.one
    for k in [0:pivs.size] do
      x := x.set! pivs[k]! (QQ.neg (R[k]!)[f]!)
    out := out.push x
  return out

/-- Is the system M x = b solvable? (rank of M equals rank of the augmented matrix) -/
def consistentQ (rows : Array (Array QQ)) (rhs : Array QQ) (ncols : Nat) : Bool :=
  let aug := (List.range rows.size).toArray.map fun i => rows[i]!.push rhs[i]!
  rankQ rows ncols == rankQ aug (ncols + 1)

/-! ### Solvability over F2 -/

/-- Rows are lists of variable indices (XOR of them) and a right-hand bit. -/
def consistentF2 (rows : Array (Array Bool)) (rhs : Array Bool) (ncols : Nat) : Bool := Id.run do
  let mut M := (List.range rows.size).toArray.map fun i => rows[i]!.push rhs[i]!
  let mut r := 0
  for c in [0:ncols] do
    let mut piv : Option Nat := none
    for i in [r:M.size] do
      if piv.isNone && (M[i]!)[c]! then piv := some i
    match piv with
    | none => pure ()
    | some i =>
      let tmp := M[r]!; M := (M.set! r M[i]!).set! i tmp
      for i2 in [0:M.size] do
        if i2 != r && (M[i2]!)[c]! then
          M := M.set! i2 ((List.range (ncols + 1)).toArray.map fun j => (M[i2]!)[j]! != (M[r]!)[j]!)
      r := r + 1
  -- inconsistent when a zero row has right-hand side 1
  for i in [r:M.size] do
    if (M[i]!)[ncols]! then return false
  return true

/-! ### 1. Jacobian and the trivial orbit -/

structure JacOut where
  nonzeros : Nat
  jacRank : Nat
  trivialVectors : Nat
  trivialInKernel : Bool
  trivialRank : Nat
  kernelDim : Nat
  nontrivial : Nat
  deriving Repr

def qi (x : Int) : QQ := QQ.ofInt x

/-- Positions (product, slot, entry) of the nonzero coefficients. -/
def positions (s : Scheme) : Array (Nat × Nat × Nat) := Id.run do
  let mut out := #[]
  for t in [0:s.length] do
    let q := s[t]!
    for e in [0:9] do if get q.u e != 0 then out := out.push (t, 0, e)
    for e in [0:9] do if get q.v e != 0 then out := out.push (t, 1, e)
    for e in [0:9] do if get q.w e != 0 then out := out.push (t, 2, e)
  return out

def coef (s : Scheme) (t slot e : Nat) : Int :=
  let q := s[t]!
  if slot == 0 then get q.u e else if slot == 1 then get q.v e else get q.w e

/-- Jacobian of the 729 Brent equations with respect to the nonzero coefficients (integers; the common
    denominator of the stored scheme multiplies every entry by the same factor, which changes neither the rank
    nor the kernel). -/
def jacobian (s : Scheme) : Array (Array Int) := Id.run do
  let pos := positions s
  let mut rows := #[]
  for i in [0:9] do
    for j in [0:9] do
      for k in [0:9] do
        rows := rows.push (pos.map fun (t, slot, e) =>
          let q := s[t]!
          if slot == 0 then (if i == e then get q.v j * get q.w k else 0)
          else if slot == 1 then (if j == e then get q.u i * get q.w k else 0)
          else (if k == e then get q.u i * get q.v j else 0))
  return rows

/-- The 55 tangent vectors of the trivial orbit: two rescalings per product and the nine diagonal
    changes of basis (X = I + eps E_ii, and likewise for Y and Z). -/
def trivialVectors (s : Scheme) : Array (Array Int) := Id.run do
  let pos := positions s
  let mut out := #[]
  for t0 in [0:s.length] do
    out := out.push (pos.map fun (t, slot, e) => if t != t0 then 0 else if slot == 0 then coef s t 0 e else if slot == 1 then -(coef s t 1 e) else 0)
    out := out.push (pos.map fun (t, slot, e) => if t != t0 then 0 else if slot == 1 then coef s t 1 e else if slot == 2 then -(coef s t 2 e) else 0)
  for i in [0:3] do
    -- X: u' = X^T U ... (row r = e/3 of U), W' = X^-1 W ... (row x of W, x = e % 3 for w index e = 3z + x)
    out := out.push (pos.map fun (t, slot, e) =>
      if slot == 0 then (if e / 3 == i then coef s t 0 e else 0)
      else if slot == 2 then (if e % 3 == i then -(coef s t 2 e) else 0) else 0)
    -- Y: u' = ... U Y^-T (column c = e % 3 of U), v' = Y^T V ... (row r = e / 3 of V)
    out := out.push (pos.map fun (t, slot, e) =>
      if slot == 0 then (if e % 3 == i then -(coef s t 0 e) else 0)
      else if slot == 1 then (if e / 3 == i then coef s t 1 e else 0) else 0)
    -- Z: v' = ... V Z^-T (column c = e % 3 of V), W' = ... W Z (column z = e / 3 of W)
    out := out.push (pos.map fun (t, slot, e) =>
      if slot == 1 then (if e % 3 == i then -(coef s t 1 e) else 0)
      else if slot == 2 then (if e / 3 == i then coef s t 2 e else 0) else 0)
  return out

def mulMV (M : Array (Array Int)) (x : Array Int) : Array Int :=
  M.map fun row => (List.range row.size).foldl (fun acc j => acc + row[j]! * x[j]!) 0

def jacobianReport (s : Scheme) : JacOut :=
  let J := jacobian s
  let n := (positions s).size
  let toQ := fun (M : Array (Array Int)) => M.map (·.map qi)
  let r := rankQ (toQ J) n
  let tv := trivialVectors s
  let inK := tv.all fun v => (mulMV J v).all (· == 0)
  let tr := rankQ (toQ tv) n
  ⟨n, r, tv.size, inK, tr, n - r, n - r - tr⟩

/-! ### 2. Monomial and diagonal changes of basis with slot symmetries -/

abbrev QM := Array (Array QQ)        -- 3x3 rational matrix
structure PQ where
  U : QM
  V : QM
  W : QM                              -- W[x][z] = w[3z+x]
  deriving Inhabited

def toQM (l : List Int) (d : Nat) (wslot : Bool) : QM :=
  (List.range 3).toArray.map fun r => (List.range 3).toArray.map fun c =>
    QQ.ofFrac (if wslot then get l (3 * c + r) else get l (3 * r + c)) d

def ofScheme (s : Scheme) (d : Nat) : Array PQ :=
  s.toArray.map fun q => ⟨toQM q.u d false, toQM q.v d false, toQM q.w d true⟩

def tQM (A : QM) : QM := (List.range 3).toArray.map fun r => (List.range 3).toArray.map fun c => (A[c]!)[r]!

/-- The six slot symmetries generated by cyc (U,V,W) -> (V, W^T, U^T) and tr (U,V,W) -> (W, V^T, U). -/
def cyc (q : PQ) : PQ := ⟨q.V, tQM q.W, tQM q.U⟩
def trs (q : PQ) : PQ := ⟨q.W, tQM q.V, q.U⟩
def slotSyms : List (PQ → PQ) := [id, cyc, cyc ∘ cyc, trs, cyc ∘ trs, cyc ∘ cyc ∘ trs]

def perms3 : List (Array Nat) := [#[0,1,2], #[0,2,1], #[1,0,2], #[1,2,0], #[2,0,1], #[2,1,0]]

/-- Permutation change of basis: U'[r][c] = U[px r][py c], V'[r][c] = V[py r][pz c], W'[x][z] = W[px x][pz z]. -/
def permQ (px py pz : Array Nat) (q : PQ) : PQ :=
  let ap := fun (A : QM) (pr pc : Array Nat) => (List.range 3).toArray.map fun r => (List.range 3).toArray.map fun c => (A[pr[r]!]!)[pc[c]!]!
  ⟨ap q.U px py, ap q.V py pz, ap q.W px pz⟩

def patKey (q : PQ) : List Bool := ([q.U, q.V, q.W].map fun A => (List.range 9).map fun e => !((A[e / 3]!)[e % 3]!).isZero).flatten

/-- Exponent of a prime in a nonzero natural number. -/
partial def vp (p n : Nat) : Int := if n == 0 then 0 else if n % p == 0 then 1 + vp p (n / p) else 0

/-- Remaining part after removing the primes 2, 3, 5 and 7; a ratio whose magnitude has another prime factor is
    handled by also requiring that remaining part to match (see `diagSolvable`). -/
partial def strip (n : Nat) : Nat :=
  if n == 0 then 0 else if n % 2 == 0 then strip (n / 2) else if n % 3 == 0 then strip (n / 3)
  else if n % 5 == 0 then strip (n / 5) else if n % 7 == 0 then strip (n / 7) else n

/-- Is there a diagonal change of basis (x, y, z) and per-product scalars (alpha, beta, gamma with product 1)
    taking the products `src` (in order) to the products `dst` (in order)?  Logarithms of magnitudes give one
    linear system over Q per prime 2, 3, 5, 7; signs give one linear system over F2.  Variables: x0..2, y0..2,
    z0..2, alpha_t, beta_t, gamma_t. -/
def diagSolvable (src dst : Array PQ) : Option Bool := Id.run do
  let m := src.size
  let nv := 9 + 3 * m
  let mut rows : Array (Array QQ) := #[]
  let mut signs : Array (Array Bool) := #[]
  let mut rhs : Array (Array Int) := #[]    -- exponents of 2, 3, 5, 7
  let mut srhs : Array Bool := #[]
  let mut ok := true
  for t in [0:m] do
    let s := src[t]!; let d := dst[t]!
    -- (matrix selector, variable of the row factor, variable of the column factor (subtracted or added), product scalar)
    for slot in [0:3] do
      let (A, B) := if slot == 0 then (s.U, d.U) else if slot == 1 then (s.V, d.V) else (s.W, d.W)
      for r in [0:3] do
        for c in [0:3] do
          let a := (A[r]!)[c]!; let b := (B[r]!)[c]!
          if a.isZero != b.isZero then ok := false
          if !a.isZero && !b.isZero then
            let ratio := QQ.mul b (QQ.inv a)
            let nn := ratio.num.natAbs; let dd := ratio.den
            if strip nn != 1 || strip dd != 1 then return none   -- a prime above 7: not handled, reported as undecided
            -- U: alpha + x_r - y_c ; V: beta + y_r - z_c ; W: gamma - x_r + z_c
            let (vr, vc, sr, sc, va) :=
              if slot == 0 then (r, 3 + c, (1 : Int), (-1 : Int), 9 + t)
              else if slot == 1 then (3 + r, 6 + c, 1, -1, 9 + m + t)
              else (r, 6 + c, -1, 1, 9 + 2 * m + t)
            let row := ((Array.replicate nv QQ.zero).set! vr (QQ.ofInt sr)).set! vc (QQ.ofInt sc) |>.set! va QQ.one
            rows := rows.push row
            rhs := rhs.push #[vp 2 nn - vp 2 dd, vp 3 nn - vp 3 dd, vp 5 nn - vp 5 dd, vp 7 nn - vp 7 dd]
            signs := signs.push ((((Array.replicate nv false).set! vr true).set! vc true).set! va true)
            srhs := srhs.push (ratio.num < 0)
    -- alpha + beta + gamma = 0 (logs) and the product of signs is +1
    rows := rows.push ((((Array.replicate nv QQ.zero).set! (9 + t) QQ.one).set! (9 + m + t) QQ.one).set! (9 + 2 * m + t) QQ.one)
    rhs := rhs.push #[0, 0, 0, 0]
    signs := signs.push ((((Array.replicate nv false).set! (9 + t) true).set! (9 + m + t) true).set! (9 + 2 * m + t) true)
    srhs := srhs.push false
  if !ok then return some false
  for pi in [0:4] do
    if !consistentQ rows (rhs.map fun r => QQ.ofInt r[pi]!) nv then return some false
  return some (consistentF2 signs srhs nv)

/-- All bijections between `src` and `dst` that preserve the zero pattern of every product (at most `cap`). -/
def patternMatchings (src dst : Array PQ) (cap : Nat) : Option (List (Array Nat)) := Id.run do
  let m := src.size
  if dst.size != m then return some []
  -- candidates for each source product
  let cand := (List.range m).toArray.map fun t => (List.range m).filter fun t2 => patKey src[t]! == patKey dst[t2]!
  let mut acc : List (Array Nat) := [#[]]
  for t in [0:m] do
    let mut next : List (Array Nat) := []
    for p in acc do
      for t2 in cand[t]! do
        if !p.contains t2 then next := (p.push t2) :: next
    acc := next
    if acc.length > cap then return none
  return some acc

structure EquivOut where
  combos : Nat               -- slot symmetries x permutation triples tested
  patternMatches : Nat       -- combos whose zero patterns match product by product for some bijection
  bijectionsTested : Nat
  solvable : Nat             -- (combo, bijection) pairs with a diagonal solution
  overflow : Nat             -- cases not decided (more than `cap` bijections, or a prime above 7 in a ratio)
  deriving Repr

/-- Exhaustive monomial test: is `dst` the image of `src` under some slot symmetry, permutation triple, sign
    change and diagonal rescaling, up to the order and rescaling of products? -/
def monomialEquiv (src dst : Array PQ) (cap : Nat := 100000) : EquivOut := Id.run do
  let mut out : EquivOut := ⟨0, 0, 0, 0, 0⟩
  for sym in slotSyms do
    for px in perms3 do
      for py in perms3 do
        for pz in perms3 do
          out := { out with combos := out.combos + 1 }
          let img := src.map (fun q => permQ px py pz (sym q))
          match patternMatchings img dst cap with
          | none => out := { out with overflow := out.overflow + 1 }
          | some ms =>
            if !ms.isEmpty then out := { out with patternMatches := out.patternMatches + 1 }
            for mtch in ms do
              out := { out with bijectionsTested := out.bijectionsTested + 1 }
              match diagSolvable img (mtch.map (dst[·]!)) with
              | some true => out := { out with solvable := out.solvable + 1 }
              | some false => pure ()
              | none => out := { out with overflow := out.overflow + 1 }
  return out

/-! ### 3. General change of basis with a fixed correspondence of products -/

/-- Basis of {n : n^T A = 0} (orthogonal complement of the column space of A). -/
def colPerp (A : QM) : Array (Array QQ) := nullspace (tQM A) 3
/-- Basis of {n : A n = 0} (orthogonal complement of the row space of A). -/
def rowPerp (A : QM) : Array (Array QQ) := nullspace A 3
def cols (A : QM) : Array (Array QQ) := (tQM A)
def rowsOf (A : QM) : Array (Array QQ) := A

/-- Linear conditions on the 9 entries of M (row major) for "M maps every s into the span whose complement is
    spanned by the n's" (n^T M s = 0), or for M^T when `transposed`. -/
def incl (ss ns : Array (Array QQ)) (transposed : Bool) : Array (Array QQ) := Id.run do
  let mut out := #[]
  for s in ss do
    for n in ns do
      out := out.push ((List.range 9).toArray.map fun e =>
        let i := e / 3; let j := e % 3
        if transposed then QQ.mul s[i]! n[j]! else QQ.mul n[i]! s[j]!)
  return out

structure GLOut where
  dimX : Nat
  dimY : Nat
  dimZ : Nat
  deriving Repr

/-- Dimensions of the solution spaces of the linear conditions that a change of basis (X, Y, Z) taking product
    t of `src` to product t of `dst` (up to scalars) must satisfy:
      X^T CS(U) in CS(U'),  X CS(W') in CS(W);   Y RS(U') in RS(U),  Y^T CS(V) in CS(V');
      Z RS(V') in RS(V),    Z^T RS(W) in RS(W').
    A dimension 0 means that no change of basis, invertible or not, respects the correspondence.
    With `rank1Only` the conditions of a factor are used only when the factor has rank one in both schemes; this is
    the weaker set of conditions used by the Phase 8 computation, kept so that its numbers can be reproduced. -/
def glConditions (src dst : Array PQ) (rank1Only : Bool := false) : GLOut := Id.run do
  let use := fun (A B : QM) => !rank1Only || (rankQ A 3 == 1 && rankQ B 3 == 1)
  let mut cx := #[]; let mut cy := #[]; let mut cz := #[]
  for t in [0:src.size] do
    let s := src[t]!; let d := dst[t]!
    if use s.U d.U then
      cx := cx ++ incl (cols s.U) (colPerp d.U) true
      cy := cy ++ incl (rowsOf d.U) (rowPerp s.U) false
    if use s.V d.V then
      cy := cy ++ incl (cols s.V) (colPerp d.V) true
      cz := cz ++ incl (rowsOf d.V) (rowPerp s.V) false
    if use s.W d.W then
      cx := cx ++ incl (cols d.W) (colPerp s.W) false
      cz := cz ++ incl (rowsOf s.W) (rowPerp d.W) true
  return ⟨9 - rankQ cx 9, 9 - rankQ cy 9, 9 - rankQ cz 9⟩

/-- Correspondence of products by equal normal form modulo p (returns none if it is not a bijection). -/
def correspondenceMod (p : Nat) (s1 : Scheme) (d1 : Nat) (s2 : Scheme) (d2 : Nat) : Option (Array Nat) := Id.run do
  let n1 := s1.toArray.map (normProdMod p d1)
  let n2 := s2.toArray.map (normProdMod p d2)
  let mut out := #[]
  for x in n1 do
    let hits := (List.range n2.size).filter fun j => n2[j]! == x
    if hits.length != 1 then return none
    out := out.push hits[0]!
  return some out

end Mm3x3.Alg
