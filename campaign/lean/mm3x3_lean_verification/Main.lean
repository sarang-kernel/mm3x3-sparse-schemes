/-
Main.lean: command-line driver of the re-verification.  Every command prints one line of JSON per result.

  mm3x3verify transcription              compare data_src/* (read by Lean's own parsers) with Data.lean
  mm3x3verify schemes                    evaluate rank, support and the Brent identities of every scheme at run time
  mm3x3verify bfs NAME P CAP [MAXS]      flip component of scheme NAME modulo P under support cap CAP
  mm3x3verify bfsdy FILE DEN CAPN CAP [MAXS]   flip component over Z[1/DEN] on the grid (numerators over DEN, |n| <= CAPN)
  mm3x3verify excbfs NAME CAP CAP24 DEPTH TS [THREADS]   home set mod 3 under flips and depth-limited rank-24 excursions
  mm3x3verify f3orbit NAME THR [TASKS]   exhaustive PGL3(F3)^3 orbit scan of NAME modulo 3
  mm3x3verify jacobian NAME              Jacobian rank and trivial tangent vectors of exact scheme NAME
  mm3x3verify monomial NAME1 NAME2       monomial and diagonal change of basis from NAME1 to NAME2
  mm3x3verify glcond NAME1 NAME2         linear conditions on (X, Y, Z) for the mod-3 product correspondence
  mm3x3verify lrat FILE.cnf FILE.lrat    check an LRAT unsatisfiability proof with Lean's verified checker
  mm3x3verify provenance [FILE]          read the published Smirnov file of Benson and Ballard and compare it with the data
  mm3x3verify kruskal NAME M [FILE FMT]  Kruskal ranks of every M-subset of NAME's products modulo its prime
  mm3x3verify orbits NAME M PI REPS U [X] one representative per pi-orbit of the universe U (all | nonkruskal)
-/
import Mm3x3Verify

open Mm3x3

def jstr (s : String) : String := "\"" ++ (s.replace "\\" "/").replace "\"" "'" ++ "\""
def jlist (l : List (Nat × Nat)) : String := "{" ++ ", ".intercalate (l.map fun (a, b) => s!"\"{a}\": {b}") ++ "}"

def findEntry (name : String) : IO Data.Entry :=
  match Data.entries.find? (·.name == name) with
  | some e => pure e
  | none => throw <| IO.userError s!"unknown scheme {name}"

def primeOf (e : Data.Entry) : Nat := if e.ring.startsWith "p" then (e.ring.drop 1).toNat! else 0

def cmdTranscription (dir : String) : IO Unit := do
  let mut bad := 0
  for e in Data.entries do
    let rows ← Parse.readFile (dir ++ "/" ++ e.file)
    let ok := Parse.sameRows rows (Parse.rowsOf e.scheme e.den)
    if !ok then bad := bad + 1
    IO.println s!"\{\"check\": \"transcription\", \"name\": {jstr e.name}, \"file\": {jstr e.file}, \"products\": {rows.size}, \"identical\": {ok}}"
  IO.println s!"\{\"check\": \"transcription_summary\", \"files\": {Data.entries.length}, \"mismatches\": {bad}}"

def cmdSchemes : IO Unit := do
  for e in Data.entries do
    let p := primeOf e
    let D : Int := (e.den : Int) ^ 3
    let valid := if p == 0 then brentOK e.scheme D else brentModOK e.scheme p
    let sup := if p == 0 then support e.scheme else supportMod p e.scheme
    IO.println s!"\{\"check\": \"scheme\", \"name\": {jstr e.name}, \"ring\": {jstr e.ring}, \"den\": {e.den}, \"rank\": {e.scheme.length}, \"support\": {sup}, \"well_formed\": {wellFormed e.scheme}, \"brent_identities_hold\": {valid}}"

def cmdBfs (name : String) (p cap maxs : Nat) : IO Unit := do
  let e ← findEntry name
  let st := Flip.ofScheme p e.den e.scheme
  let t0 ← IO.monoMsNow
  let r := Flip.bfs p st cap maxs
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"bfs\", \"name\": {jstr name}, \"p\": {p}, \"cap\": {cap}, \"closed\": {r.closed}, \"size\": {r.size}, \"edges\": {r.edges}, \"over_cap\": {r.overcap}, \"rank_drops\": {r.rankDrops}, \"min_support\": {r.minSupport}, \"hist\": {jlist r.hist}, \"seconds\": {(t1 - t0) / 1000}}"

def cmdF3 (name : String) (thr tasks : Nat) : IO Unit := do
  let e ← findEntry name
  let st := Flip.ofScheme 3 e.den e.scheme
  let t0 ← IO.monoMsNow
  let r := F3Orbit.scan st thr tasks
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"f3orbit\", \"name\": {jstr name}, \"group_size\": {r.groupSize}, \"frames\": {r.groupSize ^ 3}, \"support_mod3\": {r.support0}, \"orbit_min\": {r.best}, \"thr\": {r.thr}, \"hist_le_thr\": {jlist r.hist}, \"monomial_hits\": {r.monoHits}, \"monomial_frames\": {r.monomialFrames}, \"seconds\": {(t1 - t0) / 1000}}"

def cmdJacobian (name : String) : IO Unit := do
  let e ← findEntry name
  let r := Alg.jacobianReport e.scheme
  IO.println s!"\{\"check\": \"jacobian\", \"name\": {jstr name}, \"nonzeros\": {r.nonzeros}, \"jacobian_rank\": {r.jacRank}, \"kernel_dim\": {r.kernelDim}, \"trivial_vectors\": {r.trivialVectors}, \"trivial_in_kernel\": {r.trivialInKernel}, \"trivial_rank\": {r.trivialRank}, \"nontrivial_directions\": {r.nontrivial}}"

def cmdMonomial (n1 n2 : String) : IO Unit := do
  let e1 ← findEntry n1; let e2 ← findEntry n2
  let r := Alg.monomialEquiv (Alg.ofScheme e1.scheme e1.den) (Alg.ofScheme e2.scheme e2.den)
  IO.println s!"\{\"check\": \"monomial_equivalence\", \"from\": {jstr n1}, \"to\": {jstr n2}, \"combinations\": {r.combos}, \"pattern_matches\": {r.patternMatches}, \"bijections_tested\": {r.bijectionsTested}, \"solvable\": {r.solvable}, \"undecided\": {r.overflow}}"

def cmdGl (n1 n2 : String) : IO Unit := do
  let e1 ← findEntry n1; let e2 ← findEntry n2
  match Alg.correspondenceMod 3 e1.scheme e1.den e2.scheme e2.den with
  | none => IO.println s!"\{\"check\": \"gl_conditions\", \"from\": {jstr n1}, \"to\": {jstr n2}, \"correspondence\": \"not a bijection\"}"
  | some pi =>
    let src := Alg.ofScheme e1.scheme e1.den
    let dst0 := Alg.ofScheme e2.scheme e2.den
    let dst := pi.map (dst0[·]!)
    let r := Alg.glConditions src dst
    let r1 := Alg.glConditions src dst true
    IO.println s!"\{\"check\": \"gl_conditions\", \"from\": {jstr n1}, \"to\": {jstr n2}, \"dim_X\": {r.dimX}, \"dim_Y\": {r.dimY}, \"dim_Z\": {r.dimZ}, \"rank1_only_dim_X\": {r1.dimX}, \"rank1_only_dim_Y\": {r1.dimY}, \"rank1_only_dim_Z\": {r1.dimZ}}"

def cmdLrat (cnf proof : String) : IO Unit := do
  let t0 ← IO.monoMsNow
  let r ← Lrat.checkFiles cnf proof
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"lrat\", \"cnf\": {jstr r.cnfFile}, \"proof\": {jstr r.proofFile}, \"vars\": {r.vars}, \"clauses\": {r.clauses}, \"clauses_read\": {r.clausesRead}, \"proof_steps\": {r.proofSteps}, \"unsat_verified\": {r.verified}, \"ms\": {t1 - t0}}"

def cmdProvenance (path : String) : IO Unit := do
  let s ← IO.FS.readFile path
  match Parse.readBlocks s with
  | .error e => throw <| IO.userError s!"{path}: {e}"
  | .ok bs =>
    let emb : Array (Array (Array Int)) :=
      #[Provenance.bensonU, Provenance.bensonV, Provenance.bensonW].map fun m => (m.map List.toArray).toArray
    let sch := Provenance.BensonSmirnov
    let cs := canonQ (toQ 1 sch)
    let eqTxt := decide (cs = canonQ (toQ 1 Data.Smirnov))
    let eqJson := decide (cs = canonQ (toQ 1 Data.Smirnov_json))
    let eqLaneA := decide (cs = canonQ (toQ 1 Data.LaneA139))
    IO.println s!"\{\"check\": \"provenance\", \"file\": {jstr path}, \"blocks\": {bs.size}, \"identical_to_embedded\": {bs == emb}, \"rank\": {sch.length}, \"support\": {support sch}, \"brent_identities_hold\": {brentOK sch 1}, \"equals_smirnov_txt\": {eqTxt}, \"equals_smirnov139_solution_json\": {eqJson}, \"equals_laneA_139\": {eqLaneA}}"

def cmdF3Check (name : String) (thr aHi : Nat) : IO Unit := do
  let e ← findEntry name
  let st := Flip.ofScheme 3 e.den e.scheme
  let t0 ← IO.monoMsNow
  let (same, best, hits, mono) := F3Orbit.check st thr aHi 8
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"f3orbit_loop_comparison\", \"name\": {jstr name}, \"thr\": {thr}, \"first_matrices\": {aHi}, \"identical\": {same}, \"best\": {best}, \"frames_le_thr\": {hits}, \"monomial_hits\": {mono}, \"ms\": {t1 - t0}}"

def readJsonFile (path : String) : IO Lean.Json := do
  match Lean.Json.parse (← IO.FS.readFile path) with
  | .ok j => pure j
  | .error e => throw <| IO.userError s!"{path}: {e}"

def certifiedSet (p : Nat) (S : Scheme) (m : Nat) : Array (Array Nat) × Std.HashMap (Array Nat) (Array Nat) := Id.run do
  let mut cert := #[]
  let mut ks : Std.HashMap (Array Nat) (Array Nat) := {}
  for I in Kruskal.subsets 23 m do
    let k := Kruskal.kranks p S I
    ks := ks.insert I k
    if k[0]! + k[1]! + k[2]! >= 2 * m + 2 then cert := cert.push I
  return (cert, ks)

/-- kruskal NAME M [STORED FORMAT]: Kruskal ranks of every M-subset of the products of NAME modulo its prime; with a
    stored file, compares the certified set (FORMAT withk: entries [set, [kU, kV, kW]]; FORMAT sets: a list of sets). -/
def cmdKruskal (name : String) (m : Nat) (stored : Option (String × String)) : IO Unit := do
  let e ← findEntry name
  let p := primeOf e
  let t0 ← IO.monoMsNow
  let (cert, ks) := certifiedSet p e.scheme m
  let t1 ← IO.monoMsNow
  let C : Std.HashSet (Array Nat) := cert.foldl (fun s I => s.insert I) {}
  let mut extra := ""
  match stored with
  | none => pure ()
  | some (file, fmt) =>
    let arrs := Kruskal.numArrays (← readJsonFile file)
    if fmt == "withk" then
      let n := arrs.size / 2
      let sets := (List.range n).toArray.map fun i => Kruskal.sortArr arrs[2 * i]!
      let kOk := (List.range n).all fun i => ks.getD (Kruskal.sortArr arrs[2 * i]!) #[] == arrs[2 * i + 1]!
      let S : Std.HashSet (Array Nat) := sets.foldl (fun s I => s.insert I) {}
      let equal := S.size == C.size && sets.all (C.contains ·)
      extra := s!", \"stored_entries\": {n}, \"stored_set_equals_certified_set\": {equal}, \"stored_kranks_agree\": {kOk}"
    else
      let sets := arrs.map Kruskal.sortArr
      extra := s!", \"stored_entries\": {sets.size}, \"stored_all_certified\": {sets.all (C.contains ·)}"
  IO.println s!"\{\"check\": \"kruskal\", \"name\": {jstr name}, \"p\": {p}, \"m\": {m}, \"subsets\": {(Kruskal.subsets 23 m).size}, \"certified\": {cert.size}{extra}, \"ms\": {t1 - t0}}"

/-- orbits NAME M PIFILE REPS UNIV [EXCL]: checks that the representative subsets in REPS (JSON), minus those in EXCL,
    contain one subset of every pi-orbit of the universe UNIV (all: every M-subset; nonkruskal: the M-subsets that the
    Kruskal filter does not settle for NAME). -/
def cmdOrbits (name : String) (m : Nat) (piFile repsFile univ : String) (excl : Option String) : IO Unit := do
  let e ← findEntry name
  let p := primeOf e
  let piToks := ((← IO.FS.readFile piFile).replace "\r" " ").replace "\n" " " |>.splitOn " " |>.filter (· ≠ "")
  let pi := piToks.toArray.map String.toNat!
  let mut reps := (Kruskal.numArrays (← readJsonFile repsFile)).map Kruskal.sortArr
  match excl with
  | none => pure ()
  | some f =>
    let X : Std.HashSet (Array Nat) := (Kruskal.numArrays (← readJsonFile f)).foldl (fun s I => s.insert (Kruskal.sortArr I)) {}
    reps := reps.filter fun r => !X.contains r
  let all := Kruskal.subsets 23 m
  let U := if univ == "nonkruskal" then
      let C : Std.HashSet (Array Nat) := (certifiedSet p e.scheme m).1.foldl (fun s I => s.insert I) {}
      all.filter fun I => !C.contains I
    else all
  let c := Kruskal.cover pi U reps
  let piInv := (List.range pi.size).all fun t => pi[pi[t]!]! == t
  IO.println s!"\{\"check\": \"orbits\", \"name\": {jstr name}, \"p\": {p}, \"m\": {m}, \"universe_kind\": {jstr univ}, \"pi_involution\": {piInv}, \"universe\": {c.univSize}, \"closed_under_pi\": {c.closedUnderPi}, \"reps\": {c.reps}, \"distinct_reps\": {c.distinctReps}, \"orbits\": {c.orbits}, \"one_rep_per_orbit\": {c.oneRepPerOrbit}, \"reps_cover_universe\": {c.repsCoverUniverse}, \"reps_inside_universe\": {c.repsInsideUniverse}}"

def cmdBfsDy (file : String) (den capn cap maxs : Nat) : IO Unit := do
  let rows ← Parse.readFile file
  let some st := FlipDy.ofRows den rows | throw <| IO.userError s!"{file}: coefficients not on the grid 1/{den}"
  let ok := FlipDy.valid den st
  let same := (Data.entries.filter fun e => Parse.sameRows rows (Parse.rowsOf e.scheme e.den)).map (·.name)
  if !ok then
    IO.println s!"\{\"check\": \"bfsdy\", \"file\": {jstr file}, \"start_valid\": false}"
    return
  let t0 ← IO.monoMsNow
  let r := FlipDy.bfs den capn st cap maxs
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"bfsdy\", \"file\": {jstr file}, \"same_rows_as\": [{", ".intercalate (same.map jstr)}], \"start_valid\": true, \"rank\": {st.size}, \"start_support\": {FlipDy.support st}, \"den\": {den}, \"capn\": {capn}, \"cap\": {cap}, \"closed\": {r.closed}, \"size\": {r.size}, \"edges\": {r.edges}, \"over_cap\": {r.overcap}, \"grid_rejects\": {r.grid}, \"rank_drops\": {r.rankDrops}, \"min_support_new\": {r.minSupportNew}, \"hist\": {jlist r.hist}, \"seconds\": {(t1 - t0) / 1000}}"

def cmdExc (name : String) (cap cap24 depth ts threads : Nat) : IO Unit := do
  let e ← findEntry name
  if primeOf e != 3 then throw <| IO.userError s!"{name} is not a scheme modulo 3"
  let st := ExcBfs.ofScheme e.scheme
  let t0 ← IO.monoMsNow
  let r ← ExcBfs.run st cap cap24 depth 3000000 ts threads
  let t1 ← IO.monoMsNow
  IO.println s!"\{\"check\": \"excbfs\", \"name\": {jstr name}, \"cap\": {cap}, \"cap24\": {cap24}, \"depth\": {depth}, \"closed\": {r.closed}, \"states\": {r.states}, \"edges\": {r.edges}, \"excursions_tested\": {r.tested}, \"excursions_returned\": {r.returned}, \"over_cap\": {r.over}, \"rank_hits\": {r.rankHits}, \"support_hits\": {r.supHits}, \"support_hit_bound\": {ts}, \"min_support_new\": {r.minSupportNew}, \"hist\": {jlist r.hist}, \"seconds\": {(t1 - t0) / 1000}}"

def benchPrims (st : FlipDy.St) (reps : Nat) : IO Unit := do
  let flat : Array Int := st.foldl (· ++ ·) #[]
  let mut acc : Nat := 0
  let t0 ← IO.monoNanosNow
  for _ in [0:reps] do
    for x in flat do acc := acc + (if x >= 0 then 2 * x.toNat else 2 * (-x).toNat - 1)
  let t1 ← IO.monoNanosNow
  for _ in [0:reps] do
    let mut b := ByteArray.emptyWithCapacity 1000
    for x in flat do b := b.push (UInt8.ofNat (x.natAbs % 128))
    acc := acc + b.size
  let t2 ← IO.monoNanosNow
  for _ in [0:reps] do
    for x in flat do acc := acc + (FlipDy.normQ x 8).1.natAbs
  let t3 ← IO.monoNanosNow
  for _ in [0:reps] do
    for x in flat do acc := acc + (FlipDy.gcdW x 8).natAbs
  let t4 ← IO.monoNanosNow
  for _ in [0:reps] do
    acc := acc + (FlipDy.pushInts ByteArray.empty flat).size
  let t5 ← IO.monoNanosNow
  for _ in [0:reps] do
    for x in flat do acc := acc + (x / 8).natAbs + (x % 8).natAbs
  let t6 ← IO.monoNanosNow
  IO.println s!"toNat {(t1 - t0) / reps} push {(t2 - t1) / reps} normQ {(t3 - t2) / reps} gcdW {(t4 - t3) / reps} pushInts {(t5 - t4) / reps} divmod {(t6 - t5) / reps} ns per {flat.size} ({acc})"

def cmdBenchDy (file : String) (den capn reps : Nat) : IO Unit := do
  let rows ← Parse.readFile file
  let some st := FlipDy.ofRows den rows | throw <| IO.userError "grid"
  let cfg := FlipDy.mkCfg den capn
  let mut acc := 0
  let t0 ← IO.monoNanosNow
  for i in [0:reps] do
    let s := st.set! 0 (st[0]!.set! 0 (st[0]![0]! + (i % 2 : Nat)))
    acc := acc + (FlipDy.key cfg s).b.size
  let t1 ← IO.monoNanosNow
  for i in [0:reps] do
    let s := st.set! 0 (st[0]!.set! 0 (st[0]![0]! + (i % 2 : Nat)))
    acc := acc + (FlipDy.reduce cfg s).size
  let t2 ← IO.monoNanosNow
  for i in [0:reps] do
    let s := st.set! 0 (st[0]!.set! 0 (st[0]![0]! + (i % 2 : Nat)))
    acc := acc + FlipDy.support s
  let t3 ← IO.monoNanosNow
  for i in [0:reps] do
    let s := st.set! 0 (st[0]!.set! 0 (st[0]![0]! + (i % 2 : Nat)))
    acc := acc + (FlipDy.masks s).size
  let t4 ← IO.monoNanosNow
  for i in [0:reps] do
    acc := acc + (FlipDy.unpackSt 1 (FlipDy.packSt 1 (st.set! 0 (st[0]!.set! 0 (st[0]![0]! + (i % 2 : Nat)))))).size
  let t5 ← IO.monoNanosNow
  benchPrims st reps
  IO.println s!"key {(t1 - t0) / reps} reduce {(t2 - t1) / reps} support {(t3 - t2) / reps} masks {(t4 - t3) / reps} pack {(t5 - t4) / reps} ns ({acc})"

def main (args : List String) : IO UInt32 := do
  match args with
  | ["transcription"] => cmdTranscription "data_src"
  | ["transcription", dir] => cmdTranscription dir
  | ["schemes"] => cmdSchemes
  | ["bfs", n, p, cap] => cmdBfs n p.toNat! cap.toNat! 50000000
  | ["bfs", n, p, cap, maxs] => cmdBfs n p.toNat! cap.toNat! maxs.toNat!
  | ["benchdy", f, d, cn, r] => cmdBenchDy f d.toNat! cn.toNat! r.toNat!
  | ["bfsdy", f, d, cn, cap] => cmdBfsDy f d.toNat! cn.toNat! cap.toNat! 50000000
  | ["bfsdy", f, d, cn, cap, maxs] => cmdBfsDy f d.toNat! cn.toNat! cap.toNat! maxs.toNat!
  | ["excbfs", n, cap, c24, dp, ts] => cmdExc n cap.toNat! c24.toNat! dp.toNat! ts.toNat! 2
  | ["excbfs", n, cap, c24, dp, ts, th] => cmdExc n cap.toNat! c24.toNat! dp.toNat! ts.toNat! th.toNat!
  | ["f3orbit", n, thr] => cmdF3 n thr.toNat! 8
  | ["f3orbit", n, thr, tasks] => cmdF3 n thr.toNat! tasks.toNat!
  | ["f3check", n, thr, a] => cmdF3Check n thr.toNat! a.toNat!
  | ["jacobian", n] => cmdJacobian n
  | ["monomial", a, b] => cmdMonomial a b
  | ["glcond", a, b] => cmdGl a b
  | ["lrat", c, p] => cmdLrat c p
  | ["provenance"] => cmdProvenance "data_src/provenance/smirnov333-23-139"
  | ["provenance", f] => cmdProvenance f
  | ["kruskal", n, m] => cmdKruskal n m.toNat! none
  | ["kruskal", n, m, f, fmt] => cmdKruskal n m.toNat! (some (f, fmt))
  | ["orbits", n, m, pi, reps, univ] => cmdOrbits n m.toNat! pi reps univ none
  | ["orbits", n, m, pi, reps, univ, ex] => cmdOrbits n m.toNat! pi reps univ (some ex)
  | _ =>
    IO.println "usage: mm3x3verify (transcription [DIR] | schemes | bfs NAME P CAP [MAXS] | bfsdy FILE DEN CAPN CAP [MAXS] | excbfs NAME CAP CAP24 DEPTH TS [THREADS] | f3orbit NAME THR [TASKS] | jacobian NAME | monomial A B | glcond A B | lrat CNF LRAT | provenance [FILE] | kruskal NAME M [FILE withk|sets] | orbits NAME M PIFILE REPS all|nonkruskal [EXCL])"
    return 1
  return 0
