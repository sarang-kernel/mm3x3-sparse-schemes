/-
Mm3x3Verify/FlipDy.lean

Exhaustive breadth-first search of the flip component of a scheme over the ring Z[1/N] on a bounded grid, as
defined procedurally by the original C program phase8/code/bfsdy.c (flipbfs_dy).  This is an independent
re-implementation written from the program's documented semantics:

  * a state is a list of products whose coefficients are numerators over the fixed denominator DEN, each
    numerator bounded in absolute value by CAPN (the grid);
  * a flip of products t and u requires slot k of u to equal mu times slot k of t, where mu = n/d has a
    denominator d built from the primes of DEN only and d <= 4096; for each orientation of the two other slots
    (k1, k2) and each multiplier L from the fixed list, slot k1 of t gains (L mu) times slot k1 of u and slot k2
    of u loses L times slot k2 of t; the flip is rejected when a new coefficient is not on the grid;
  * a product whose modified factor became zero is removed, then the greedy reductions of the original are
    applied; states whose rank drops are counted and not enqueued;
  * states are identified up to the order of the products and the rescaling of each product.

Because the grid is a condition on the stored numerators, the move set depends on which representative of a
state was stored, so this program keeps the raw representative that was enqueued first, exactly as the original
does, and expands states in the original order.  The differences from the original are deliberate: states are
identified by an exact canonical form over Q in full (the original stored a 64-bit hash computed with 32-bit
`long` arithmetic on Windows), and all arithmetic is on unbounded integers.
-/
import Std.Data.HashMap
import Mm3x3Verify.Basic
import Mm3x3Verify.Flip

namespace Mm3x3.FlipDy

/-- A product: 27 numerators over DEN (u at 0..8, v at 9..17, w at 18..26). -/
abbrev P27 := Array Int
abbrev St := Array P27

structure Cfg where
  den : Int
  capn : Int
  primes : Array Int
  mult : Array (Int × Int)

def primesOf (n : Nat) : Array Int := Id.run do
  let mut out := #[]
  let mut x := n
  for p in [2:n + 1] do
    if x % p == 0 then
      out := out.push (p : Int)
      while x % p == 0 do x := x / p
  return out

/-- The multiplier list of the original program, in its order: 1, -1, then for each prime p of DEN:
    p, -p, 1/p, -1/p, and for p = 2 additionally 4, -4, 1/4, -1/4. -/
def mkCfg (den capn : Nat) : Cfg :=
  let ps := primesOf den
  let m := ps.foldl (fun acc p =>
    let acc := acc ++ #[(p, 1), (-p, 1), (1, p), (-1, p)]
    if p == 2 then acc ++ #[(4, 1), (-4, 1), (1, 4), (-1, 4)] else acc) #[((1 : Int), (1 : Int)), (-1, 1)]
  ⟨den, capn, ps, m⟩

/-- Greatest common divisor of the absolute values by Euclid's algorithm. -/
partial def gcdN (a b : Nat) : Nat := if b == 0 then a else gcdN b (a % b)

def gcdW (a b : Int) : Int := (gcdN a.natAbs b.natAbs : Int)

def ringDen (cfg : Cfg) (d : Int) : Bool := Id.run do
  let mut x := d
  for p in cfg.primes do
    while x % p == 0 do x := x / p
  return x == 1

/-- `some (n, d)` with slot ka of qa equal to (n/d) times slot kb of qb, in lowest terms with d > 0, when the
    zero patterns agree, the ratio is constant, d has only primes of DEN and d <= 4096; `none` otherwise. -/
def prop (cfg : Cfg) (qa : P27) (ka : Nat) (qb : P27) (kb : Nat) : Option (Int × Int) := Id.run do
  let mut e0 := 9
  for e in [0:9] do
    let a := qa[9 * ka + e]!; let b := qb[9 * kb + e]!
    if (a == 0) != (b == 0) then return none
    if b != 0 && e0 == 9 then e0 := e
  if e0 == 9 then return none
  let mut n := qa[9 * ka + e0]!; let mut d := qb[9 * kb + e0]!
  if d < 0 then n := -n; d := -d
  for e in [0:9] do
    let b := qb[9 * kb + e]!
    if b != 0 && qa[9 * ka + e]! * d != b * n then return none
  let g : Int := gcdW n d
  if g > 1 then n := n / g; d := d / g
  if !ringDen cfg d then return none
  if d > 4096 then return none
  return some (n, d)

/-- Slot kv of qv plus (ln/ld) times slot kw of qw, if every entry is an integer of absolute value <= CAPN. -/
def axpy (cfg : Cfg) (qv : P27) (kv : Nat) (qw : P27) (kw : Nat) (ln ld : Int) : Option (Array Int) := Id.run do
  let mut out := Array.mkEmpty 9
  for e in [0:9] do
    let num := qv[9 * kv + e]! * ld + ln * qw[9 * kw + e]!
    if num % ld != 0 then return none
    let r := num / ld
    if r > cfg.capn || r < -cfg.capn then return none
    out := out.push r
  return some out

def setSlot (q : P27) (k : Nat) (x : Array Int) : P27 := Id.run do
  let mut r := q
  for e in [0:9] do r := r.set! (9 * k + e) x[e]!
  return r

def nzv (q : P27) (k : Nat) : Nat := Id.run do
  let mut c := 0
  for e in [0:9] do
    if q[9 * k + e]! != 0 then c := c + 1
  return c

def allZero (x : Array Int) : Bool := x.all (· == 0)

def support (s : St) : Nat := s.foldl (fun acc q => acc + nzv q 0 + nzv q 1 + nzv q 2) 0

/-- Zero pattern of slot k of every product (bit e set when entry e is nonzero); equal patterns are a necessary
    condition for proportionality and are used only to skip `prop` calls that must fail. -/
def pow2 : Array Nat := #[1, 2, 4, 8, 16, 32, 64, 128, 256]

def maskOf (q : P27) (k : Nat) : Nat := Id.run do
  let mut m := 0
  for e in [0:9] do
    if q[9 * k + e]! != 0 then m := m + pow2[e]!
  return m

def masks (s : St) : Array Nat :=
  s.foldl (fun out q => out.push (maskOf q 0) |>.push (maskOf q 1) |>.push (maskOf q 2)) (Array.mkEmpty (3 * s.size))

def removeAt (s : St) (t : Nat) : St :=
  let last := s.size - 1
  if t == last then s.pop else (s.set! t s[last]!).pop

/-- The first (t, u, k) in scan order (t < u) at or after the given position whose two other slots are
    proportional with a merged factor on the grid; returns the merged factor. -/
partial def findMerge (cfg : Cfg) (s : St) (ms : Array Nat) (t u k : Nat) : Option (Nat × Nat × Nat × Array Int) :=
  let n := s.size
  if t + 1 >= n then none
  else if u >= n then findMerge cfg s ms (t + 1) (t + 2) 0
  else if k >= 3 then findMerge cfg s ms t (u + 1) 0
  else
    let k1 := (k + 1) % 3; let k2 := (k + 2) % 3
    if ms[3 * u + k1]! != ms[3 * t + k1]! || ms[3 * u + k2]! != ms[3 * t + k2]! then findMerge cfg s ms t u (k + 1)
    else
      match prop cfg s[u]! k1 s[t]! k1, prop cfg s[u]! k2 s[t]! k2 with
      | some (n1, d1), some (n2, d2) =>
        match axpy cfg s[t]! k s[u]! k (n1 * n2) (d1 * d2) with
        | some nc => some (t, u, k, nc)
        | none => findMerge cfg s ms t u (k + 1)
      | _, _ => findMerge cfg s ms t u (k + 1)

/-- The greedy reductions of the original: the first pair (t < u, slot k) in scan order whose two other slots are
    proportional is merged into product t when the merged factor is on the grid (rank drops by one, by two if the
    merged factor is zero), and the scan restarts; pairs whose merge leaves the grid are skipped. -/
partial def reduce (cfg : Cfg) (s : St) : St :=
  match findMerge cfg s (masks s) 0 1 0 with
  | none => s
  | some (t, u, k, nc) =>
    let s2 := removeAt (s.set! t (setSlot s[t]! k nc)) u
    reduce cfg (if allZero nc then removeAt s2 t else s2)

/-- Merge test for one pair (a < b) and slot k, as in `findMerge`. -/
def mergeAt (cfg : Cfg) (s : St) (ms : Array Nat) (a b k : Nat) : Option (Array Int) :=
  let k1 := (k + 1) % 3; let k2 := (k + 2) % 3
  if ms[3 * b + k1]! != ms[3 * a + k1]! || ms[3 * b + k2]! != ms[3 * a + k2]! then none
  else
    match prop cfg s[b]! k1 s[a]! k1, prop cfg s[b]! k2 s[a]! k2 with
    | some (n1, d1), some (n2, d2) => axpy cfg s[a]! k s[b]! k (n1 * n2) (d1 * d2)
    | _, _ => none

/-- `reduce` of a state `c` that differs from a fully reduced state only in products t and u (same size).  No
    pair avoiding t and u can be merged, so the first mergeable pair of the original scan order is the least, in
    lexicographic order of (a, b, k), among the pairs that contain t or u; after that merge the full reduction
    continues.  `ms` holds the zero patterns of `c`. -/
def reduceLocal (cfg : Cfg) (c : St) (ms : Array Nat) (t u : Nat) : St := Id.run do
  let n := c.size
  for a in [0:n] do
    for b in [a + 1:n] do
      if a != t && a != u && b != t && b != u then continue
      for k in [0:3] do
        match mergeAt cfg c ms a b k with
        | none => pure ()
        | some nc =>
          let s2 := removeAt (c.set! a (setSlot c[a]! k nc)) b
          return reduce cfg (if allZero nc then removeAt s2 a else s2)
  return c

/-- One flip as in the original (`flip_det`): `none` when a new factor leaves the grid. -/
def flipDet (cfg : Cfg) (s : St) (t u k1 k2 : Nat) (L : Int × Int) (mn md : Int) : Option St := do
  let nb ← axpy cfg s[t]! k1 s[u]! k1 (L.1 * mn) (L.2 * md)
  let nc ← axpy cfg s[u]! k2 s[t]! k2 (-L.1) L.2
  let c := s.set! t (setSlot s[t]! k1 nb)
  let c := c.set! u (setSlot c[u]! k2 nc)
  if allZero nb then return removeAt c t
  if allZero nc then return removeAt c u
  return c

/-! Exact canonical form.  Each product is put in primitive form: u divided by the gcd of its entries and by the
    sign of its first nonzero entry, likewise v, and w multiplied by both divisors (with both signs), which keeps
    the tensor product unchanged.  Two products are rescalings of each other exactly when their primitive forms
    agree, so this identifies states up to rescaling of products, as the original's rational normalisation does.
    The products are sorted and serialised. -/

def normQ (n d : Int) : Int × Int :=
  if n == 0 then (0, 1) else
    let g : Int := gcdW n d
    let n := n / g; let d := d / g
    if d < 0 then (-n, -d) else (n, d)

def firstNz (q : P27) (k : Nat) : Int := Id.run do
  for e in [0:9] do
    if q[9 * k + e]! != 0 then return q[9 * k + e]!
  return 0

def slotGcd (q : P27) (k : Nat) : Nat := Id.run do
  let mut g := 0
  for e in [0:9] do g := gcdN g q[9 * k + e]!.natAbs
  return g

def primProd (q : P27) : Array Int := Id.run do
  let a := firstNz q 0; let b := firstNz q 1
  let gu : Int := (slotGcd q 0 : Int); let gv : Int := (slotGcd q 1 : Int)
  let su : Int := if a < 0 then -1 else 1; let sv : Int := if b < 0 then -1 else 1
  let mut out : Array Int := Array.mkEmpty 27
  for e in [0:9] do out := out.push (q[e]! * su / gu)
  for e in [0:9] do out := out.push (q[9 + e]! * sv / gv)
  let m := gu * gv * su * sv
  for e in [0:9] do out := out.push (q[18 + e]! * m)
  return out

def ltA (x y : Array Int) : Bool := Id.run do
  for e in [0:min x.size y.size] do
    if x[e]! < y[e]! then return true
    if x[e]! > y[e]! then return false
  return x.size < y.size

/-- Append the integers of `xs` to `b` in zigzag variable-length encoding (arithmetic operations only). -/
def pushInts (b0 : ByteArray) (xs : Array Int) : ByteArray := Id.run do
  let mut b := b0
  for x in xs do
    let mut z : Nat := if x >= 0 then 2 * x.toNat else 2 * (-x).toNat - 1
    while z >= 128 do
      b := b.push (UInt8.ofNat (z % 128 + 128)); z := z / 128
    b := b.push (UInt8.ofNat z)
  return b

def key (_cfg : Cfg) (s : St) : Flip.Key := Id.run do
  let ns := (s.map primProd).qsort ltA
  let mut b := ByteArray.emptyWithCapacity (40 * ns.size)
  b := b.push (UInt8.ofNat ns.size)
  for q in ns do b := pushInts b q
  return ⟨b⟩

/-! Raw states are stored compactly (the representative matters for the grid): each numerator x as w bytes of
    x + 128^w / 2 in base 128... here base 256, with w = 1 when CAPN <= 127 and w = 2 when CAPN <= 32767. -/

def width (capn : Nat) : Nat := if capn <= 127 then 1 else 2

def packSt (w : Nat) (s : St) : ByteArray := Id.run do
  let off : Int := if w == 1 then 128 else 32768
  let mut b := ByteArray.emptyWithCapacity (1 + 27 * w * s.size)
  b := b.push (UInt8.ofNat s.size)
  for q in s do
    for x in q do
      let z := (x + off).toNat
      if w == 1 then b := b.push (UInt8.ofNat z)
      else b := (b.push (UInt8.ofNat (z % 256))).push (UInt8.ofNat (z / 256))
  return b

def readProdW (w : Nat) (b : ByteArray) (pos0 : Nat) : P27 := Id.run do
  let mut q : P27 := Array.mkEmpty 27
  if w == 1 then
    for e in [0:27] do q := q.push (((b.get! (pos0 + e)).toNat : Int) - 128)
  else
    for e in [0:27] do
      let p := pos0 + 2 * e
      q := q.push (((b.get! p).toNat + 256 * (b.get! (p + 1)).toNat : Nat) - (32768 : Int))
  return q

def unpackSt (w : Nat) (b : ByteArray) : St := Id.run do
  let n := (b.get! 0).toNat
  let mut s : St := Array.mkEmpty n
  for t in [0:n] do s := s.push (readProdW w b (1 + 27 * w * t))
  return s

structure Result where
  den : Nat
  capn : Nat
  cap : Nat
  closed : Bool
  size : Nat
  edges : Nat
  overcap : Nat
  grid : Nat
  rankDrops : Nat
  minSupportNew : Nat
  hist : List (Nat × Nat)
  deriving Repr

def histInsert (h : Std.HashMap Nat Nat) (x : Nat) : Std.HashMap Nat Nat := h.insert x (h.getD x 0 + 1)

/-- Breadth-first search from `start` (numerators over DEN) with support cap `cap`, stopping after `maxs` states.
    The counters follow the original's definitions: `edges` counts accepted moves to a new state or to a state
    later in the queue than the one being expanded; `grid` counts flips rejected because a coefficient left the
    grid; `minSupportNew` is the least support among states other than the start (999 when there are none). -/
def bfs (den capn : Nat) (start : St) (cap maxs : Nat) : Result := Id.run do
  let cfg := mkCfg den capn
  let w := width capn
  let target := start.size
  let mut seen : Std.HashMap Flip.Key Nat := Std.HashMap.emptyWithCapacity 1024
  seen := seen.insert (key cfg start) 0
  let mut queue : Array ByteArray := #[packSt w start]
  let mut head := 0
  let mut edges := 0; let mut overcap := 0; let mut grid := 0; let mut rankDrops := 0
  let mut minSup := 999
  let mut hist : Std.HashMap Nat Nat := histInsert {} (support start)
  while head < queue.size do
    let s := unpackSt w queue[head]!
    let n := s.size
    let ms := masks s
    let parentReduced := (findMerge cfg s ms 0 1 0).isNone
    for t in [0:n] do
      for u in [0:n] do
        if t == u then continue
        for k in [0:3] do
          if ms[3 * u + k]! != ms[3 * t + k]! then continue
          match prop cfg s[u]! k s[t]! k with
          | none => pure ()
          | some (mn, md) =>
            for sw in [0:2] do
              let (k1, k2) := if sw == 0 then ((k + 1) % 3, (k + 2) % 3) else ((k + 2) % 3, (k + 1) % 3)
              for L in cfg.mult do
                match flipDet cfg s t u k1 k2 L mn md with
                | none => grid := grid + 1
                | some c0 =>
                  let c := if parentReduced && c0.size == n then
                      let ms2 := (ms.set! (3 * t + k1) (maskOf c0[t]! k1)).set! (3 * u + k2) (maskOf c0[u]! k2)
                      reduceLocal cfg c0 ms2 t u
                    else reduce cfg c0
                  if c.size < target then
                    rankDrops := rankDrops + 1; continue
                  let sup := support c
                  if sup > cap then
                    overcap := overcap + 1; continue
                  let kc := key cfg c
                  match seen.get? kc with
                  | some idx => if idx > head then edges := edges + 1
                  | none =>
                    if queue.size >= maxs then continue
                    seen := seen.insert kc queue.size
                    queue := queue.push (packSt w c)
                    edges := edges + 1
                    hist := histInsert hist sup
                    if sup < minSup then minSup := sup
    head := head + 1
  let hl := (hist.toList.toArray.qsort (fun a b => a.1 < b.1)).toList
  return ⟨den, capn, cap, queue.size < maxs, queue.size, edges, overcap, grid, rankDrops, minSup, hl⟩

/-- Numerators over `den` of a scheme given by rows of 27 rationals, if all are integral. -/
def ofRows (den : Nat) (rows : Array (Array QQ)) : Option St := do
  let mut s : St := #[]
  for r in rows do
    let mut q : P27 := #[]
    for x in r do
      let v := x.num * (den : Int)
      if v % (x.den : Int) != 0 then none
      q := q.push (v / (x.den : Int))
    s := s.push q
  return s

/-- The scheme condition on numerators over `den`: the sum of the products is den^3 times the matrix
    multiplication tensor. -/
def valid (den : Nat) (s : St) : Bool :=
  let sch : Scheme := s.toList.map fun q => ⟨(q.extract 0 9).toList, (q.extract 9 18).toList, (q.extract 18 27).toList⟩
  brentOK sch ((den : Int) ^ 3)

end Mm3x3.FlipDy
