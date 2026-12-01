/-
Mm3x3Verify/Flip.lean

Exhaustive breadth-first search of the flip component of a scheme over the field with p elements under a support
cap.  This is an independent re-implementation of the move set of the original C program phase8/code/bfsp.c:
every flip (all ordered pairs of products whose factors in one slot are proportional, both orientations, every
nonzero multiplier), followed by the greedy reductions; states whose rank drops are counted and not enqueued.
States are identified up to the order of the products and the rescaling of each product.  Unlike the original,
which stored 64-bit hashes of states, this program stores every canonical state in full, so two different states
can never be confused.
-/
import Std.Data.HashSet
import Std.Data.HashMap
import Mm3x3Verify.Basic
import Mm3x3Verify.Canon

namespace Mm3x3.Flip

/-- A canonical state: the 27 coefficients of each normalised product, products sorted, concatenated. -/
structure Key where
  b : ByteArray

instance : Inhabited Key := ⟨⟨ByteArray.empty⟩⟩

instance : BEq Key where
  beq x y := x.b.size == y.b.size && (Id.run do
    let mut ok := true
    for i in [0:x.b.size] do
      if x.b.get! i != y.b.get! i then ok := false; break
    return ok)

instance : Hashable Key where
  hash x := Id.run do
    let mut h : UInt64 := 1469598103934665603
    for i in [0:x.b.size] do
      h := (h ^^^ (x.b.get! i).toUInt64) * 1099511628211
    return h

/-- A product: 27 residues mod p (u at 0..8, v at 9..17, w at 18..26). -/
abbrev P27 := Array Nat
abbrev St := Array P27

structure Cfg where
  p : Nat
  inv : Array Nat

def mkCfg (p : Nat) : Cfg :=
  ⟨p, (List.range p).toArray.map fun a => ((List.range p).find? (fun b => a * b % p == 1)).getD 0⟩

def nzv (q : P27) (k : Nat) : Nat := Id.run do
  let mut c := 0
  for e in [0:9] do
    if q[9 * k + e]! != 0 then c := c + 1
  return c

def support (s : St) : Nat := s.foldl (fun acc q => acc + nzv q 0 + nzv q 1 + nzv q 2) 0

/-- `mu` with slot k of q2 equal to mu times slot k of q1 (same zero pattern), or 0 if there is none. -/
def ratio (cfg : Cfg) (q1 : P27) (k1 : Nat) (q2 : P27) (k2 : Nat) : Nat := Id.run do
  let p := cfg.p
  let mut mu := 0
  for e in [0:9] do
    let a := q1[9 * k1 + e]!; let b := q2[9 * k2 + e]!
    if (a == 0) != (b == 0) then return 0
    if a != 0 then
      let m := b * cfg.inv[a]! % p
      if mu == 0 then mu := m
      else if m != mu then return 0
  return mu

/-- Normalise one product: first nonzero entries of u and v become 1, w absorbs the scale. -/
def normProd (cfg : Cfg) (q : P27) : P27 := Id.run do
  let p := cfg.p
  let mut a := 0
  for e in [0:9] do
    if a == 0 && q[e]! != 0 then a := q[e]!
  let mut b := 0
  for e in [0:9] do
    if b == 0 && q[9 + e]! != 0 then b := q[9 + e]!
  let ai := cfg.inv[a]!; let bi := cfg.inv[b]!; let ab := a * b % p
  let mut out := Array.mkEmpty 27
  for e in [0:9] do out := out.push (q[e]! * ai % p)
  for e in [0:9] do out := out.push (q[9 + e]! * bi % p)
  for e in [0:9] do out := out.push (q[18 + e]! * ab % p)
  return out

def ltP (x y : P27) : Bool := Id.run do
  for e in [0:27] do
    if x[e]! < y[e]! then return true
    if x[e]! > y[e]! then return false
  return false

def key (cfg : Cfg) (s : St) : Key := Id.run do
  let ns := (s.map (normProd cfg)).qsort ltP
  let mut b := ByteArray.emptyWithCapacity (27 * ns.size)
  for q in ns do
    for e in [0:27] do b := b.push (q[e]!).toUInt8
  return ⟨b⟩

def decode (k : Key) : St := Id.run do
  let n := k.b.size / 27
  let mut s : St := #[]
  for t in [0:n] do
    let mut q : P27 := Array.mkEmpty 27
    for e in [0:27] do q := q.push (k.b.get! (27 * t + e)).toNat
    s := s.push q
  return s

/-- Remove product `t` (the last product takes its place, as in the original program). -/
def removeAt (s : St) (t : Nat) : St :=
  let last := s.size - 1
  if t == last then s.pop else (s.set! t s[last]!).pop

/-- The greedy reductions of the original program: two products whose factors agree up to scalars in two slots
    are merged into one product (the rank drops by one); if the merged factor is zero the rank drops by two. -/
partial def reduce (cfg : Cfg) (s : St) : St := Id.run do
  let p := cfg.p
  for t in [0:s.size] do
    for u in [t + 1:s.size] do
      for k in [0:3] do
        let k1 := (k + 1) % 3; let k2 := (k + 2) % 3
        let m1 := ratio cfg s[t]! k1 s[u]! k1; let m2 := ratio cfg s[t]! k2 s[u]! k2
        if m1 != 0 && m2 != 0 then
          let m := m1 * m2 % p
          let mut qt := s[t]!
          for e in [0:9] do
            qt := qt.set! (9 * k + e) ((qt[9 * k + e]! + m * s[u]![9 * k + e]!) % p)
          let mut s2 := (s.set! t qt)
          s2 := removeAt s2 u
          if nzv s2[t]! k == 0 then s2 := removeAt s2 t
          return reduce cfg s2
  return s

structure Result where
  p : Nat
  cap : Nat
  closed : Bool
  size : Nat
  edges : Nat
  overcap : Nat
  rankDrops : Nat
  minSupport : Nat
  hist : List (Nat × Nat)
  deriving Repr

def histInsert (h : Std.HashMap Nat Nat) (x : Nat) : Std.HashMap Nat Nat := h.insert x (h.getD x 0 + 1)

/-- Breadth-first search from `start` (residues mod p) with support cap `cap`, stopping after `maxs` states. -/
def bfs (p : Nat) (start : St) (cap maxs : Nat) : Result := Id.run do
  let cfg := mkCfg p
  let target := start.size
  let k0 := key cfg start
  let mut seen : Std.HashSet Key := Std.HashSet.emptyWithCapacity 1024
  seen := seen.insert k0
  let mut queue : Array Key := #[k0]
  let mut head := 0
  let mut edges := 0; let mut overcap := 0; let mut rankDrops := 0
  let s0 := support start
  let mut minSup := s0
  let mut hist : Std.HashMap Nat Nat := histInsert {} s0
  while head < queue.size do
    let s := decode queue[head]!
    head := head + 1
    let n := s.size
    for t in [0:n] do
      for u in [0:n] do
        if t == u then continue
        for k in [0:3] do
          let mu := ratio cfg s[t]! k s[u]! k
          if mu == 0 then continue
          for sw in [0:2] do
            let (k1, k2) := if sw == 0 then ((k + 1) % 3, (k + 2) % 3) else ((k + 2) % 3, (k + 1) % 3)
            for L in [1:p] do
              let Lm := L * mu % p
              let mut qt := s[t]!; let mut qu := s[u]!
              for e in [0:9] do
                qt := qt.set! (9 * k1 + e) ((s[t]![9 * k1 + e]! + Lm * s[u]![9 * k1 + e]!) % p)
                qu := qu.set! (9 * k2 + e) ((s[u]![9 * k2 + e]! + (p - L) * s[t]![9 * k2 + e]!) % p)
              let mut c := (s.set! t qt).set! u qu
              if nzv c[t]! k1 == 0 then c := removeAt c t
              else if nzv c[u]! k2 == 0 then c := removeAt c u
              c := reduce cfg c
              if c.size < target then
                rankDrops := rankDrops + 1; continue
              let sup := support c
              if sup > cap then
                overcap := overcap + 1; continue
              edges := edges + 1
              let kc := key cfg c
              if seen.contains kc then continue
              if queue.size >= maxs then continue
              seen := seen.insert kc
              queue := queue.push kc
              hist := histInsert hist sup
              if sup < minSup then minSup := sup
  let hl := (hist.toList.toArray.qsort (fun a b => a.1 < b.1)).toList
  return ⟨p, cap, queue.size < maxs, queue.size, edges, overcap, rankDrops, minSup, hl⟩

/-- Residues of a stored scheme modulo p (denominator d must be invertible mod p). -/
def ofScheme (p d : Nat) (s : Scheme) : St :=
  let di := invMod p (d % p)
  s.toArray.map fun q => (q.u ++ q.v ++ q.w).toArray.map fun x => modp p x * di % p

end Mm3x3.Flip
