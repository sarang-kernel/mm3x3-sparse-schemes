/-
Mm3x3Verify/Parse.lean

Independent readers for the two scheme file formats of the study, used to confirm that the schemes compiled into
Data.lean are exactly the schemes in the original files:
  text format: the rank r, then 27*r coefficients (u, v, w of each product), integers or fractions such as -1/2;
  JSON format: an object with keys "u", "v", "w", each a list of r rows of 9 numbers, where a rational is an
               integer or a two-element list [numerator, denominator].
-/
import Lean.Data.Json
import Mm3x3Verify.Canon

namespace Mm3x3.Parse
open Mm3x3 Lean

def parseQ (s : String) : Option QQ :=
  match s.splitOn "/" with
  | [a] => a.toInt?.map QQ.ofInt
  | [a, b] => do let n ← a.toInt?; let d ← b.toInt?; if d == 0 then none else some (QQ.ofFrac n d)
  | _ => none

/-- Rows of 27 rationals, one per product. -/
def readText (s : String) : Except String (Array (Array QQ)) := do
  let toks := ((s.replace "\r" " ").replace "\n" " ").splitOn " " |>.filter (· ≠ "")
  match toks with
  | [] => throw "empty file"
  | r :: rest =>
    let some r := r.toNat? | throw "bad rank"
    if rest.length < 27 * r then throw "too few coefficients"
    let mut out := #[]
    for t in [0:r] do
      let mut row := #[]
      for e in [0:27] do
        match parseQ rest[27 * t + e]! with
        | some q => row := row.push q
        | none => throw s!"bad coefficient {rest[27 * t + e]!}"
      out := out.push row
    return out

def jsonQ (j : Json) : Except String QQ := do
  match j with
  | .arr xs =>
    if xs.size != 2 then throw "rational must be [num, den]"
    let n ← xs[0]!.getInt?; let d ← xs[1]!.getInt?
    if d == 0 then throw "zero denominator"
    return QQ.ofFrac n d
  | _ => return QQ.ofInt (← j.getInt?)

def readJson (s : String) : Except String (Array (Array QQ)) := do
  let j ← Json.parse s
  let get := fun (key : String) => do
    let rows ← (← j.getObjVal? key).getArr?
    rows.mapM fun row => do (← row.getArr?).mapM jsonQ
  let U ← get "u"; let V ← get "v"; let W ← get "w"
  if U.size != V.size || U.size != W.size then throw "u, v, w differ in length"
  return (List.range U.size).toArray.map fun t => U[t]! ++ V[t]! ++ W[t]!

def readFile (path : String) : IO (Array (Array QQ)) := do
  let s ← IO.FS.readFile path
  let r := if s.trimAsciiStart.copy.startsWith "{" then readJson s else readText s
  match r with
  | .ok x => return x
  | .error e => throw <| IO.userError s!"{path}: {e}"

/-- Rational rows of a stored integer scheme with common denominator d. -/
def rowsOf (s : Scheme) (d : Nat) : Array (Array QQ) :=
  s.toArray.map fun q => (q.u ++ q.v ++ q.w).toArray.map (QQ.ofFrac · d)

def sameRows (a b : Array (Array QQ)) : Bool :=
  a.size == b.size && (List.range a.size).all fun t =>
    a[t]!.size == b[t]!.size && (List.range a[t]!.size).all fun e => a[t]![e]! == b[t]![e]!

/-- Blocks of integer rows separated by lines that start with '#', as in the algorithm files of Benson and Ballard. -/
def readBlocks (s : String) : Except String (Array (Array (Array Int))) := do
  let mut out : Array (Array (Array Int)) := #[]
  let mut cur : Array (Array Int) := #[]
  for line0 in s.splitOn "\n" do
    let line := line0.trimAscii.copy
    if line.startsWith "#" then
      if cur.size > 0 then out := out.push cur
      cur := #[]
    else if !line.isEmpty then
      let mut row : Array Int := #[]
      for w in (line.splitOn " ").filter (· ≠ "") do
        match w.toInt? with
        | some x => row := row.push x
        | none => throw s!"bad token {w}"
      cur := cur.push row
  if cur.size > 0 then out := out.push cur
  return out

end Mm3x3.Parse
