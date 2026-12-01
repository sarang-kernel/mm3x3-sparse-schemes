/-
Mm3x3Verify/Kruskal.lean

Compiled re-computation (level N) of the two reductions applied before the solver in the rebuild sweeps of the 138.

Kruskal filter.  For a set I of m products of a scheme read modulo a prime p, let k_U, k_V, k_W be the Kruskal ranks of
the three families of factors over F_p (the largest k such that every k of the vectors are linearly independent).  If
k_U + k_V + k_W >= 2m + 2, Kruskal's theorem, which holds over every field, says that the tensor computed by the m
products has rank m and a unique decomposition of rank m up to order and rescaling.  Any rebuild of these m products then
reproduces them up to rescaling, so it cannot change the support.  The study used this with m = 5 at p = 3 and p = 5.

Orbit coverage.  The sweeps sent one subset of each orbit of the product permutation pi to the solver; that this is
sound is proved in Symmetry.lean.  What remains is combinatorial: the representative list must contain one subset of every
orbit of its universe (all m-subsets, or those the Kruskal filter does not settle).

Both are computed here by code that shares nothing with the study's Python: exact Gaussian elimination over F_p on
natural-number arrays, and an explicit enumeration of the C(23, m) subsets.
-/
import Lean.Data.Json
import Mm3x3Verify.Basic

namespace Mm3x3.Kruskal
open Mm3x3 Lean

/-- Rank over F_p (p prime) of a list of vectors with entries in 0..p-1. -/
def rankMod (p : Nat) (rows : Array (Array Nat)) : Nat := Id.run do
  if rows.size == 0 then return 0
  let n := rows[0]!.size
  let mut M := rows
  let mut r := 0
  for c in [0:n] do
    if r >= M.size then break
    let mut piv : Option Nat := none
    for i in [r:M.size] do
      if piv.isNone && (M[i]!)[c]! % p != 0 then piv := some i
    match piv with
    | none => pure ()
    | some i =>
      let rowI := M[i]!
      M := (M.set! i M[r]!).set! r rowI
      let a := rowI[c]! % p
      let inv := ((List.range p).find? (fun x => (a * x) % p == 1)).getD 0
      let pr := rowI.map fun x => (x * inv) % p
      M := M.set! r pr
      for k in [0:M.size] do
        if k != r then
          let f := (M[k]!)[c]! % p
          if f != 0 then
            M := M.set! k ((M[k]!).zipWith (fun x y => (x + (p - f) * y) % p) pr)
      r := r + 1
  return r

/-- All subsets of {0, ..., n-1} of size m, in lexicographic order. -/
partial def subsets (n m : Nat) : Array (Array Nat) := Id.run do
  let rec go (start k : Nat) (acc : Array Nat) (out : Array (Array Nat)) : Array (Array Nat) :=
    if k == 0 then out.push acc
    else Id.run do
      let mut o := out
      for i in [start:n] do
        if n - i >= k then o := go (i + 1) (k - 1) (acc.push i) o
      return o
  return go 0 m #[] #[]

/-- Kruskal rank of a family of vectors over F_p. -/
def krank (p : Nat) (vs : Array (Array Nat)) : Nat := Id.run do
  let mut k := 0
  for size in [1:vs.size + 1] do
    let ok := (subsets vs.size size).all fun c => rankMod p (c.map fun i => vs[i]!) == size
    if ok then k := size else break
  return k

/-- Factor s (0 = u, 1 = v, 2 = w) of a product, reduced modulo p into 0..p-1. -/
def factorMod (p : Nat) (q : Prod) (s : Nat) : Array Nat :=
  let l := if s == 0 then q.u else if s == 1 then q.v else q.w
  (List.range 9).toArray.map fun e => ((get l e) % (p : Int)).toNat

/-- The three Kruskal ranks of the products of S with indices in I. -/
def kranks (p : Nat) (S : Scheme) (I : Array Nat) : Array Nat :=
  #[0, 1, 2].map fun s => krank p (I.map fun t => factorMod p (S.getD t default) s)

/-- All numbers of a JSON document, in order, as flat arrays of naturals per innermost array of numbers. -/
partial def numArrays (j : Json) : Array (Array Nat) :=
  match j with
  | .arr xs =>
    if xs.all (fun x => match x with | .num _ => true | _ => false) then
      #[xs.map fun x => (x.getNat?).toOption.getD 0]
    else xs.foldl (fun acc x => acc ++ numArrays x) #[]
  | .obj kvs => kvs.toList.foldl (fun acc kv => acc ++ numArrays kv.2) #[]
  | _ => #[]

def sortArr (a : Array Nat) : Array Nat := a.qsort (· < ·)

/-- Image of a subset under the product permutation pi, sorted. -/
def img (pi : Array Nat) (I : Array Nat) : Array Nat := sortArr (I.map fun i => pi[i]!)

structure CoverOut where
  univSize : Nat
  closedUnderPi : Bool
  reps : Nat
  distinctReps : Nat
  orbits : Nat
  oneRepPerOrbit : Bool
  repsCoverUniverse : Bool
  repsInsideUniverse : Bool

/-- Checks that `reps` contains exactly one subset of every pi-orbit of `univ` and nothing outside `univ`. -/
def cover (pi : Array Nat) (univ : Array (Array Nat)) (reps : Array (Array Nat)) : CoverOut := Id.run do
  let U : Std.HashSet (Array Nat) := univ.foldl (fun s I => s.insert I) {}
  let R : Std.HashSet (Array Nat) := reps.foldl (fun s I => s.insert (sortArr I)) {}
  let closed := univ.all fun I => U.contains (img pi I)
  -- orbit key: the lexicographically smaller of I and pi(I)
  let key := fun (I : Array Nat) => let J := img pi I; if decide (J.toList < I.toList) then J else I
  let mut orbitCount : Std.HashMap (Array Nat) Nat := {}
  let mut repCount : Std.HashMap (Array Nat) Nat := {}
  for I in univ do
    orbitCount := orbitCount.insert (key I) 0
  for r in R.toArray do
    repCount := repCount.insert (key r) ((repCount.getD (key r) 0) + 1)
  let one := orbitCount.toArray.all fun (k, _) => repCount.getD k 0 == 1
  let inside := R.toArray.all fun r => U.contains r && U.contains (img pi r)
  let covered := univ.all fun I => R.contains I || R.contains (img pi I)
  return ⟨U.size, closed, reps.size, R.size, orbitCount.size, one, covered, inside⟩

end Mm3x3.Kruskal
