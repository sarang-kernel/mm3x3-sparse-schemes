/-
Mm3x3Verify/F3Orbit.lean

Exhaustive scan of the change-of-basis orbit of a scheme over the field with three elements.  A frame is a triple
(X, Y, Z) of invertible 3x3 matrices modulo scalars (the group PGL3(F3) has 5,616 elements, so there are 5,616^3,
about 1.77 * 10^11, frames).  The frame acts by u' = X^T U Y^-T, v' = Y^T V Z^-T, W' = X^-1 W Z.  The support of the
transformed scheme splits into three parts that each depend on two of the three matrices,
    supp(X, Y, Z) = f(X, Y) + g(Y, Z) + h(X, Z),
so three tables of 5,616^2 entries suffice, and the scan adds three bytes per frame.  This is an independent
re-implementation of phase8/code/f3orbit.py (which used numpy); the scan is split over parallel tasks.
-/
import Mm3x3Verify.Basic
import Mm3x3Verify.Canon

namespace Mm3x3.F3Orbit

abbrev M9 := Array Nat   -- 3x3 matrix mod 3, row major

def mul3 (A B : M9) : M9 := Id.run do
  let mut C : M9 := Array.mkEmpty 9
  for r in [0:3] do
    for c in [0:3] do
      C := C.push ((A[3*r]! * B[c]! + A[3*r+1]! * B[3+c]! + A[3*r+2]! * B[6+c]!) % 3)
  return C

def tr3 (A : M9) : M9 := #[A[0]!, A[3]!, A[6]!, A[1]!, A[4]!, A[7]!, A[2]!, A[5]!, A[8]!]

def det3 (A : M9) : Nat :=
  let d : Int := (A[0]! : Int) * (A[4]! * A[8]! - A[5]! * A[7]!) - (A[1]! : Int) * (A[3]! * A[8]! - A[5]! * A[6]!)
              + (A[2]! : Int) * (A[3]! * A[7]! - A[4]! * A[6]!)
  (d % 3).toNat

/-- Inverse mod 3 by search over the group (used once per element, so speed does not matter). -/
def inv3 (G : Array M9) (A : M9) : M9 :=
  let I : M9 := #[1,0,0,0,1,0,0,0,1]
  let I2 : M9 := #[2,0,0,0,2,0,0,0,2]
  match G.find? (fun B => mul3 A B == I) with
  | some B => B
  | none => match G.find? (fun B => mul3 A B == I2) with
    | some B => B.map (fun x => 2 * x % 3)   -- B = 2 * inverse, so inverse = 2 * B
    | none => #[]

def code (A : M9) : Nat := A.foldl (fun acc x => 3 * acc + x) 0
def nnz9 (A : M9) : Nat := A.foldl (fun acc x => if x == 0 then acc else acc + 1) 0
def ofCode (c : Nat) : M9 := Id.run do
  let mut out : Array Nat := Array.mkEmpty 9
  let mut x := c
  for _ in [0:9] do
    out := out.push (x % 3); x := x / 3
  return out.reverse

/-- PGL3(F3): invertible matrices whose first nonzero entry is 1. -/
def pgl3 : Array M9 := Id.run do
  let mut out := #[]
  for c in [0:19683] do
    let A := ofCode c
    if det3 A != 0 then
      match A.find? (· != 0) with
      | some 1 => out := out.push A
      | _ => pure ()
  return out

def isMonomial (A : M9) : Bool :=
  (List.range 3).all (fun r => ((List.range 3).filter (fun c => A[3*r+c]! != 0)).length == 1) &&
  (List.range 3).all (fun c => ((List.range 3).filter (fun r => A[3*r+c]! != 0)).length == 1)

/-- table[c * n + b] = number of nonzero entries of (matrix with code c) times R b. -/
def rightTable (Rs : Array M9) (lo hi : Nat) : ByteArray := Id.run do
  let n := Rs.size
  let mut out := ByteArray.emptyWithCapacity ((hi - lo) * n)
  for c in [lo:hi] do
    let A := ofCode c
    for b in [0:n] do
      out := out.push (nnz9 (mul3 A Rs[b]!)).toUInt8
  return out

def parTable (Rs : Array M9) (nTasks : Nat) : ByteArray := Id.run do
  let chunk := (19683 + nTasks - 1) / nTasks
  let tasks := (List.range nTasks).map fun i =>
    Task.spawn (fun _ => rightTable Rs (i * chunk) (min 19683 ((i + 1) * chunk))) Task.Priority.dedicated
  let mut out := ByteArray.emptyWithCapacity (19683 * Rs.size)
  for t in tasks do out := out ++ t.get
  return out

/-- pair table: out[a * n + b] = sum over products of table[code(L a t) * n + b] -/
def pairTable (n : Nat) (Lcodes : Array (Array Nat)) (tab : ByteArray) : ByteArray := Id.run do
  let mut out := ByteArray.emptyWithCapacity (n * n)
  for a in [0:n] do
    let cs := Lcodes[a]!
    for b in [0:n] do
      let mut s := 0
      for c in cs do s := s + (tab.get! (c * n + b)).toNat
      out := out.push s.toUInt8
  return out

structure ScanOut where
  best : Nat
  hist : Array Nat          -- hist[v] = number of frames with support v (only v <= thr)
  monoHits : Nat            -- frames with support <= thr whose three matrices are all monomial
  deriving Inhabited

/-- Inner loop over the third matrix, written as a tail-recursive function so that the compiled code is a plain loop
    without allocation.  Returns the smallest value seen and the frames (c, value) with value at most thr. -/
partial def scanC (n thr fab gb ha : Nat) (g h : ByteArray) (c best : Nat) (hits : Array (Nat × Nat)) :
    Nat × Array (Nat × Nat) :=
  if c < n then
    let v := fab + (g.get! (gb + c)).toNat + (h.get! (ha + c)).toNat
    let best := if v < best then v else best
    let hits := if v ≤ thr then hits.push (c, v) else hits
    scanC n thr fab gb ha g h (c + 1) best hits
  else (best, hits)

def scanRange (n thr : Nat) (f g h : ByteArray) (mono : Array Bool) (lo hi : Nat) : ScanOut := Id.run do
  let mut best := 10000
  let mut hist : Array Nat := Array.replicate 700 0
  let mut monoHits := 0
  for a in [lo:hi] do
    let ha := a * n
    for b in [0:n] do
      let fab := (f.get! (a * n + b)).toNat
      let (bst, hits) := scanC n thr fab (b * n) ha g h 0 best #[]
      best := bst
      for (c, v) in hits do
        hist := hist.modify v (· + 1)
        if mono[a]! && mono[b]! && mono[c]! then monoHits := monoHits + 1
  return ⟨best, hist, monoHits⟩

/-- The first implementation of the scan loop (three nested `for` loops), kept as a reference: `mm3x3verify
    f3check` runs it and scanRange on the same slice of the orbit and compares the results. -/
def scanRangeRef (n thr : Nat) (f g h : ByteArray) (mono : Array Bool) (lo hi : Nat) : ScanOut := Id.run do
  let mut best := 10000
  let mut hist : Array Nat := Array.replicate 700 0
  let mut monoHits := 0
  for a in [lo:hi] do
    for b in [0:n] do
      let fab := (f.get! (a * n + b)).toNat
      let gb := b * n; let ha := a * n
      for c in [0:n] do
        let v := fab + (g.get! (gb + c)).toNat + (h.get! (ha + c)).toNat
        if v < best then best := v
        if v <= thr then
          hist := hist.modify v (· + 1)
          if mono[a]! && mono[b]! && mono[c]! then monoHits := monoHits + 1
  return ⟨best, hist, monoHits⟩

structure Out where
  groupSize : Nat
  support0 : Nat
  best : Nat
  thr : Nat
  hist : List (Nat × Nat)
  monoHits : Nat
  monomialFrames : Nat
  deriving Repr

structure Tables where
  n : Nat
  f : ByteArray
  g : ByteArray
  h : ByteArray
  mono : Array Bool

/-- Group elements and the three pair tables of the scheme `s` (residues 0..2, products as 27 entries). -/
def tables (s : Array (Array Nat)) (nTasks : Nat) : Tables := Id.run do
  let G := pgl3
  let n := G.size
  let Ginv := G.map (inv3 G)
  let RT := Ginv.map tr3                 -- (Y^-1)^T
  let R1 := parTable RT nTasks           -- nnz(M * Y^-T)
  let R2 := parTable G nTasks            -- nnz(M * Z)
  let U := s.map fun q => (List.range 9).toArray.map fun e => q[e]!
  let V := s.map fun q => (List.range 9).toArray.map fun e => q[9 + e]!
  let W := s.map fun q => (List.range 9).toArray.map fun e => q[18 + 3 * (e % 3) + e / 3]!   -- W[x][z] = w[3z+x]
  let LU := G.map fun X => U.map fun Ut => code (mul3 (tr3 X) Ut)
  let LV := G.map fun Y => V.map fun Vt => code (mul3 (tr3 Y) Vt)
  let LH := Ginv.map fun Xi => W.map fun Wt => code (mul3 Xi Wt)
  return ⟨n, pairTable n LU R1, pairTable n LV R1, pairTable n LH R2, G.map isMonomial⟩

/-- Scan the whole orbit of the mod-3 scheme `s`. -/
def scan (s : Array (Array Nat)) (thr nTasks : Nat) : Out := Id.run do
  let T := tables s nTasks
  let n := T.n
  let chunk := (n + nTasks - 1) / nTasks
  let tasks := (List.range nTasks).map fun i =>
    Task.spawn (fun _ => scanRange n thr T.f T.g T.h T.mono (i * chunk) (min n ((i + 1) * chunk))) Task.Priority.dedicated
  let mut best := 10000
  let mut hist : Array Nat := Array.replicate 700 0
  let mut monoHits := 0
  for t in tasks do
    let o := t.get
    best := min best o.best
    for v in [0:700] do hist := hist.modify v (· + o.hist[v]!)
    monoHits := monoHits + o.monoHits
  let sup0 := s.foldl (fun acc q => acc + q.foldl (fun a x => if x == 0 then a else a + 1) 0) 0
  let hl := ((List.range 700).filter (fun v => hist[v]! != 0)).map fun v => (v, hist[v]!)
  let monoCount := (T.mono.filter id).size
  return ⟨n, sup0, best, thr, hl, monoHits, monoCount ^ 3⟩

/-- Run the reference loop and the fast loop on the first matrices a in [0, aHi) and compare. -/
def check (s : Array (Array Nat)) (thr aHi nTasks : Nat) : Bool × Nat × Nat × Nat := Id.run do
  let T := tables s nTasks
  let o1 := scanRangeRef T.n thr T.f T.g T.h T.mono 0 aHi
  let o2 := scanRange T.n thr T.f T.g T.h T.mono 0 aHi
  return (o1.best == o2.best && o1.hist == o2.hist && o1.monoHits == o2.monoHits, o2.best,
          o2.hist.foldl (· + ·) 0, o2.monoHits)

end Mm3x3.F3Orbit
