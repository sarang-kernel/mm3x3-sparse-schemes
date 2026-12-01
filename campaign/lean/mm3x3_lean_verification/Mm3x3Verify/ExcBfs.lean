/-
Mm3x3Verify/ExcBfs.lean

Exhaustive search of the set of rank-23 ("home") schemes over the field with 3 elements that are reachable from a
start by flips and by depth-limited rank-24 excursions, under support caps, as defined procedurally by the
original C program phase6/flipbfs_exc.c.  Independent re-implementation of its documented move set:

  * home move: every flip (ordered pair i != j with proportional factors in slot k, both orientations of the
    other two slots, multiplier L in {1, 2}), after which products with a zero factor are deleted and the greedy
    reductions are applied; the result is accepted when its rank is still 23 and its support is at most CAP;
  * excursion: every "plus" split of an ordered pair i != j (six slot orders, scalars l, m in {1, 2}) giving a
    rank-24 scheme of support at most CAP24; from a rank-24 scheme with remaining depth d, the reductions are
    tried first (a return to rank 23 is offered to the home set and ends the excursion), and if d > 0 every
    flip is applied: a result of rank at most 23 is offered to the home set unreduced, a result over CAP24 is
    counted and dropped, and any other result is explored with depth d - 1.

States are identified up to the order of the products and the rescaling of each product, by an exact canonical
form stored in full (the original stored 64-bit hashes).  Every factor is held as a pair of 9-bit masks (entries
equal to 1, entries equal to 2), so that addition is a few bitwise operations and proportionality is a comparison
of normalised codes.  All counters reported (states, accepted moves,
excursions tested and returned, over-cap, rank drops, support hits) are sums over home states of quantities
that depend only on the home state, so the home states of one breadth-first layer can be expanded in parallel
and merged in queue order without changing any count.
-/
import Mm3x3Verify.Basic
import Mm3x3Verify.Flip

namespace Mm3x3.ExcBfs

/-- A factor is a vector over the field with 3 elements held as two 9-bit masks in one code:
    bit e is set when entry e is 1, bit 9 + e when entry e is 2. -/
abbrev Code := UInt32

def NC : Nat := 262144

@[inline] def lo (c : Code) : Code := c &&& 511
@[inline] def hi (c : Code) : Code := c >>> 9

/-- Entrywise sum modulo 3. -/
@[inline] def add (a b : Code) : Code :=
  let a1 := lo a; let a2 := hi a; let b1 := lo b; let b2 := hi b
  let za := (~~~(a1 ||| a2)) &&& 511; let zb := (~~~(b1 ||| b2)) &&& 511
  let r1 := (a1 &&& zb) ||| (b1 &&& za) ||| (a2 &&& b2)
  let r2 := (a2 &&& zb) ||| (b2 &&& za) ||| (a1 &&& b1)
  r1 ||| (r2 <<< 9)

@[inline] def neg (a : Code) : Code := hi a ||| (lo a <<< 9)

/-- Tables over codes: number of nonzero entries, leading (lowest-index) nonzero entry, normalised code (leading
    entry 1). -/
structure Tab where
  nz : Array Nat
  lead : Array Nat
  norm : Array Code

def mkTab : Tab := Id.run do
  let mut nz := Array.mkEmpty NC; let mut lead := Array.mkEmpty NC; let mut norm := Array.mkEmpty NC
  for c in [0:NC] do
    let m1 := c % 512; let m2 := c / 512
    let mut z := 0; let mut l := 0
    let ok := m1 &&& m2 == 0
    for e in [0:9] do
      let b1 := (m1 >>> e) % 2; let b2 := (m2 >>> e) % 2
      if b1 + b2 > 0 then
        z := z + 1
        if l == 0 then l := if b1 == 1 then 1 else 2
    if !ok then z := 0; l := 0
    nz := nz.push z; lead := lead.push l
    let cc : Code := c.toUInt32
    norm := norm.push (if l == 2 then neg cc else cc)
  return ⟨nz, lead, norm⟩

@[inline] def scale (c : Code) (m : Nat) : Code := if m % 3 == 1 then c else if m % 3 == 2 then neg c else 0

/-- A state: 3n factor codes, product t at positions 3t, 3t+1, 3t+2. -/
abbrev St := Array Code

@[inline] def rank (s : St) : Nat := s.size / 3

def support (T : Tab) (s : St) : Nat := s.foldl (fun a c => a + T.nz[c.toNat]!) 0

/-- The scalar c in {1, 2} with a = c b (both nonzero), or 0. -/
@[inline] def prop (T : Tab) (a b : Code) : Nat :=
  if a != 0 && T.norm[a.toNat]! == T.norm[b.toNat]! then T.lead[a.toNat]! * T.lead[b.toNat]! % 3 else 0

def del (s : St) (t : Nat) : St := Id.run do
  let n := rank s
  let mut r := s
  if t != n - 1 then
    for k in [0:3] do r := r.set! (3 * t + k) s[3 * (n - 1) + k]!
  return r.pop.pop.pop

def hasZero (s : St) (t : Nat) : Bool := s[3 * t]! == 0 || s[3 * t + 1]! == 0 || s[3 * t + 2]! == 0

/-- Greedy reductions of the original (`reduce`): the first pair i < j (slot k) in scan order whose other two
    slots are proportional is merged into product j and product i is deleted; if the merged factor is zero, that
    product is deleted too; the scan restarts. -/
partial def reduce (T : Tab) (s : St) : St := Id.run do
  let n := rank s
  for i in [0:n] do
    for j in [i + 1:n] do
      for k in [0:3] do
        let k1 := (k + 1) % 3; let k2 := (k + 2) % 3
        let c1 := prop T s[3 * i + k1]! s[3 * j + k1]!
        if c1 == 0 then continue
        let c2 := prop T s[3 * i + k2]! s[3 * j + k2]!
        if c2 == 0 then continue
        let x := scale s[3 * i + k]! (c1 * c2)
        let nj := add s[3 * j + k]! x
        let mut r := s.set! (3 * j + k) nj
        r := del r i
        if nj == 0 then
          let jj := if j == rank r then i else j
          r := del r jj
        return reduce T r
  return s

/-- Flip of the original (`flip_at`) followed by deletion of every product with a zero factor (scanning from
    the last product down). -/
def flipAt (T : Tab) (s : St) (i j k p q L : Nat) : St := Id.run do
  let c := prop T s[3 * i + k]! s[3 * j + k]!
  let mut r := s.set! (3 * i + k) s[3 * j + k]!
  r := r.set! (3 * i + p) (scale r[3 * i + p]! c)
  let yi := r[3 * i + q]!
  r := r.set! (3 * i + p) (add r[3 * i + p]! (scale r[3 * j + p]! L))
  r := r.set! (3 * j + q) (add r[3 * j + q]! (scale yi (3 - L)))
  let mut t := rank r
  while t > 0 do
    t := t - 1
    if hasZero r t then r := del r t
  return r

/-- The "plus" split of the original (`plus_at`); `none` when one of the three new factors is zero. -/
def plusAt (T : Tab) (s : St) (i j r0 r1 r2 l m : Nat) : Option St :=
  let a := s[3 * i + r0]!; let b := s[3 * i + r1]!; let c := s[3 * i + r2]!
  let a2 := scale s[3 * j + r0]! l; let b2 := scale s[3 * j + r1]! m; let c2 := scale s[3 * j + r2]! (l * m)
  let d0 := add a (neg a2); let d1 := add b (neg b2); let d2 := add c c2
  if d0 == 0 || d1 == 0 || d2 == 0 then none else
    let n := rank s
    let r := s.set! (3 * i + r0) d0
    let r := r.set! (3 * j + r0) a2
    let r := r.set! (3 * j + r1) d1
    let r := r.set! (3 * j + r2) c
    let extra : Array Code := Id.run do
      let mut e : Array Code := #[0, 0, 0]
      e := e.set! r0 a2; e := e.set! r1 b2; e := e.set! r2 d2
      return e
    let _ := n
    some (r ++ extra)

/-- Exact canonical key: products normalised (u and v to leading entry 1, w scaled accordingly), packed into
    one number below 2^54 each, sorted, serialised in 7 bytes each. -/
def key (T : Tab) (s : St) : Flip.Key := Id.run do
  let n := rank s
  let mut ps : Array Nat := Array.mkEmpty n
  for t in [0:n] do
    let u := s[3 * t]!; let v := s[3 * t + 1]!; let w := s[3 * t + 2]!
    let pw := scale w (T.lead[u.toNat]! * T.lead[v.toNat]!)
    ps := ps.push ((T.norm[u.toNat]!.toNat * NC + T.norm[v.toNat]!.toNat) * NC + pw.toNat)
  ps := ps.qsort (· < ·)
  let mut b := ByteArray.emptyWithCapacity (7 * n)
  for x in ps do
    let mut y := x
    for _ in [0:7] do
      b := b.push (UInt8.ofNat (y % 256)); y := y / 256
  return ⟨b⟩

structure Cnt where
  edges : Nat := 0
  tested : Nat := 0
  returned : Nat := 0
  over : Nat := 0
  rankHits : Nat := 0

/-- What one home state produces: accepted rank-23 candidates (in the order the original offers them) and the
    counters that do not depend on the home set. -/
structure Out where
  cands : Array St := #[]
  cnt : Cnt := {}

structure Par where
  home : Nat
  cap : Nat
  cap24 : Nat
  depth : Nat

/-- `consider_home` up to the lookup: rank and cap tests. -/
def offer (T : Tab) (P : Par) (o : Out) (c : St) : Out :=
  if rank c < P.home then { o with cnt := { o.cnt with rankHits := o.cnt.rankHits + 1 } }
  else if rank c != P.home then o
  else if support T c > P.cap then { o with cnt := { o.cnt with over := o.cnt.over + 1 } }
  else { o with cands := o.cands.push c }

partial def excursion (T : Tab) (P : Par) (x : St) (d : Nat) (o : Out) : Out := Id.run do
  let r := reduce T x
  if rank r <= P.home then
    let o := { o with cnt := { o.cnt with returned := o.cnt.returned + 1 } }
    return offer T P o r
  if d == 0 then return o
  let n := rank x
  let mut o := o
  for i in [0:n] do
    for j in [0:n] do
      if i == j then continue
      for k in [0:3] do
        if prop T x[3 * i + k]! x[3 * j + k]! == 0 then continue
        for sw in [0:2] do
          for L in [1:3] do
            let (p, q) := if sw == 0 then ((k + 1) % 3, (k + 2) % 3) else ((k + 2) % 3, (k + 1) % 3)
            let c := flipAt T x i j k p q L
            if rank c <= P.home then
              o := offer T P o c; continue
            if support T c > P.cap24 then
              o := { o with cnt := { o.cnt with over := o.cnt.over + 1 } }; continue
            o := { o with cnt := { o.cnt with tested := o.cnt.tested + 1 } }
            o := excursion T P c (d - 1) o
  return o

def perms : Array (Nat × Nat × Nat) := #[(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]

/-- All moves out of one home state, in the original order. -/
def expand (T : Tab) (P : Par) (s : St) : Out := Id.run do
  let n := rank s
  let mut o : Out := {}
  for i in [0:n] do
    for j in [0:n] do
      if i == j then continue
      for k in [0:3] do
        if prop T s[3 * i + k]! s[3 * j + k]! == 0 then continue
        for sw in [0:2] do
          for L in [1:3] do
            let (p, q) := if sw == 0 then ((k + 1) % 3, (k + 2) % 3) else ((k + 2) % 3, (k + 1) % 3)
            o := offer T P o (reduce T (flipAt T s i j k p q L))
  for i in [0:n] do
    for j in [0:n] do
      if i == j then continue
      for (r0, r1, r2) in perms do
        for l in [1:3] do
          for m in [1:3] do
            if n >= 25 then continue
            match plusAt T s i j r0 r1 r2 l m with
            | none => pure ()
            | some c =>
              if support T c > P.cap24 then
                o := { o with cnt := { o.cnt with over := o.cnt.over + 1 } }; continue
              o := { o with cnt := { o.cnt with tested := o.cnt.tested + 1 } }
              o := excursion T P c P.depth o
  return o

structure Result where
  cap : Nat
  cap24 : Nat
  depth : Nat
  closed : Bool
  states : Nat
  edges : Nat
  tested : Nat
  returned : Nat
  over : Nat
  rankHits : Nat
  supHits : Nat
  minSupportNew : Nat
  hist : List (Nat × Nat)

def histInsert (h : Std.HashMap Nat Nat) (x : Nat) : Std.HashMap Nat Nat := h.insert x (h.getD x 0 + 1)

/-- Layered search: the home states of the current layer are expanded in parallel batches of `threads` tasks;
    their candidates are merged in queue order. -/
def run (start : St) (cap cap24 depth maxs ts threads : Nat) : IO Result := do
  let T := mkTab
  let P : Par := ⟨rank start, cap, cap24, depth⟩
  let mut seen : Std.HashSet Flip.Key := {}
  seen := seen.insert (key T start)
  let mut queue : Array St := #[start]
  let mut head := 0
  let mut edges := 0; let mut tested := 0; let mut returned := 0; let mut over := 0; let mut rankHits := 0
  let mut supHits := 0; let mut minSup := 999
  let mut hist : Std.HashMap Nat Nat := histInsert {} (support T start)
  while head < queue.size do
    let hi := min queue.size (head + 4 * threads)
    let batch := queue.extract head hi
    let tasks := batch.map fun s => Task.spawn (prio := Task.Priority.dedicated) fun _ => expand T P s
    for tk in tasks do
      let o := tk.get
      edges := edges + o.cands.size
      tested := tested + o.cnt.tested; returned := returned + o.cnt.returned
      over := over + o.cnt.over; rankHits := rankHits + o.cnt.rankHits
      for c in o.cands do
        let kc := key T c
        if seen.contains kc then continue
        if queue.size >= maxs then continue
        seen := seen.insert kc
        queue := queue.push c
        let sup := support T c
        hist := histInsert hist sup
        if sup < minSup then minSup := sup
        if sup <= ts then supHits := supHits + 1
    head := hi
  let hl := (hist.toList.toArray.qsort (fun a b => a.1 < b.1)).toList
  return ⟨cap, cap24, depth, queue.size < maxs, queue.size, edges, tested, returned, over, rankHits, supHits, minSup, hl⟩

/-- Codes of a scheme with entries reduced modulo 3. -/
def ofScheme (s : Scheme) : St := Id.run do
  let enc (l : List Int) : Code := Id.run do
    let mut c : Nat := 0
    for e in [0:9] do
      let x := modp 3 (get l e)
      if x == 1 then c := c + 2 ^ e
      else if x == 2 then c := c + 2 ^ (9 + e)
    return c.toUInt32
  let mut out := #[]
  for q in s do out := out.push (enc q.u) |>.push (enc q.v) |>.push (enc q.w)
  return out

end Mm3x3.ExcBfs
