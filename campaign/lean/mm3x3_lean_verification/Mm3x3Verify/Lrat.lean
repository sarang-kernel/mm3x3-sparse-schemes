/-
Mm3x3Verify/Lrat.lean

Checking unsatisfiability certificates with the LRAT checker of the Lean standard library.  The function
`Std.Tactic.BVDecide.LRAT.check` comes with the theorem `Std.Tactic.BVDecide.LRAT.check_sound`:

    check lratProof cnf = true  ->  cnf.Unsat

proved inside Lean.  This module reads a formula in DIMACS format and a proof in LRAT format (text or binary, as
written by the CaDiCaL solver that ships with Lean) and runs that checker.  The SAT solver that produced the proof
is therefore not trusted: a wrong or incomplete proof makes the checker return false.
-/
import Std.Tactic.BVDecide.LRAT.Checker
import Std.Tactic.BVDecide.LRAT.Parser
import Std.Sat.CNF.Dimacs

namespace Mm3x3.Lrat
open Std.Sat Std.Tactic.BVDecide

/-- Parse a DIMACS file.  Returns the declared number of variables and clauses and the formula (variable v of the
    file becomes atom v - 1, as in the checker). -/
def parseDimacs (s : String) : Except String (Nat × Nat × CNF Nat) := Id.run do
  let mut nv := 0; let mut nc := 0; let mut header := false
  let mut cnf : CNF Nat := CNF.empty
  let mut cur : List (Nat × Bool) := []
  for line in s.splitOn "\n" do
    let line := line.trimAscii.copy
    if line.isEmpty || line.startsWith "c" then continue
    if line.startsWith "p" then
      let ws := (line.splitOn " ").filter (· ≠ "")
      if ws.length < 4 then return .error "bad header"
      nv := ws[2]!.toNat!; nc := ws[3]!.toNat!; header := true
      continue
    for w in (line.splitOn " ").filter (· ≠ "") do
      match w.toInt? with
      | none => return .error s!"bad token {w}"
      | some 0 =>
        cnf := cnf.add (CNF.Clause.ofLiterals cur.reverse); cur := []
      | some x =>
        if x > 0 then cur := (x.natAbs - 1, true) :: cur
        else cur := (x.natAbs - 1, false) :: cur
  if !header then return .error "missing header"
  if !cur.isEmpty then return .error "last clause not terminated"
  return .ok (nv, nc, cnf)

structure Out where
  cnfFile : String
  proofFile : String
  vars : Nat
  clauses : Nat
  clausesRead : Nat
  proofSteps : Nat
  verified : Bool
  deriving Repr

/-- Read both files and run the verified checker. -/
def checkFiles (cnfPath proofPath : String) : IO Out := do
  let s ← IO.FS.readFile cnfPath
  match parseDimacs s with
  | .error e => throw <| IO.userError s!"{cnfPath}: {e}"
  | .ok (nv, nc, cnf) =>
    let proof ← LRAT.loadLRATProof proofPath
    let ok := LRAT.check proof cnf
    return ⟨cnfPath, proofPath, nv, nc, cnf.clauses.size, proof.size, ok⟩

end Mm3x3.Lrat
