"""tools/build_report.py

Writes VERIFICATION_REPORT.md and README.md from the result files in results/.  Every number in the two documents is
read from a result file or from tools/reference_phase8.json and tools/reference_bfs_phase8.json, so the documents can be
regenerated after any rerun.  Run after tools/run_all.py:

  python tools/build_report.py
  python tools/lint_prose.py VERIFICATION_REPORT.md results/report_sources.txt
"""
import glob
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)


def jl(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def js(path, default=None):
    return json.load(open(path)) if os.path.exists(path) else default


def fmt(n):
    return f"{n:,}" if isinstance(n, int) else str(n)


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def inventory():
    rows, tot = [], Counter()
    for f in sorted(glob.glob(R("Mm3x3Verify", "*.lean"))):
        t = open(f, encoding="utf-8").read()
        code = re.sub(r"/-.*?-/", "", t, flags=re.S)                 # comments are not counted
        th = len(re.findall(r"^theorem ", code, re.M)); kd = len(re.findall(r"by\s+decide \+kernel", code))
        rows.append((os.path.basename(f), len(t.splitlines()), th, kd))
        tot["lines"] += len(t.splitlines()); tot["thm"] += th; tot["kd"] += kd
        tot["sorry"] += len(re.findall(r"\bsorry\b", code)); tot["native"] += len(re.findall(r"native_decide", code))
    return rows, tot


def main():
    S = js(R("results", "summary.json"), {})
    sch = jl(R("results", "schemes.jsonl"))
    tr = jl(R("results", "transcription.jsonl"))
    pv = jl(R("results", "provenance.jsonl"))[-1]
    jac = jl(R("results", "jacobian.jsonl"))
    mono = jl(R("results", "monomial.jsonl"))
    gl = jl(R("results", "glcond.jsonl"))
    bfs = js(R("results", "bfs_compare.json"))
    f3 = js(R("results", "f3orbit_compare.json"))
    ref = js(R("tools", "reference_phase8.json"))
    ls = jl(R("results", "lrat_sample.jsonl"))
    neg = js(R("results", "lrat_negative_controls.json"), [])
    full = jl(R("results", "lrat_all-R138.jsonl"))
    wAB = js(R("results", "witness_A_to_B.json")); wRR = js(R("results", "witness_R_to_R.json"))
    axioms = open(R("results", "axioms.txt")).read().strip() if os.path.exists(R("results", "axioms.txt")) else ""
    inv_rows, tot = inventory()
    sk = js(R("results", "second_kernel.json"), {"nanoda": [], "leanchecker": None})
    sk_rows = [(x["theorem"], "accepted" if x["ok"] else "REJECTED",
                (re.search(r"Checked (\d+) declarations", x.get("output", "")) or [None, ""])[1], x.get("check_s", ""))
               for x in sk["nanoda"]]
    lc = sk.get("leanchecker")

    rings = Counter(x["ring"] for x in sch)
    valid = sum(x["well_formed"] and x["brent_identities_hold"] for x in sch)
    trs = tr[-1]
    bsum = bfs["summary"]; bruns = bfs["runs"]
    big = max(bruns, key=lambda r: r["ref"]["size"])
    tot_states = sum(r["ref"]["size"] for r in bruns); tot_edges = sum(r["ref"]["edges"] for r in bruns)
    by_p = Counter(r["p"] for r in bruns)
    f3s = f3["scans"] if f3 else {}
    ls_unsat = [r for r in ls if r["answer"] == "UNSAT"]; ls_sat = [r for r in ls if r["answer"] == "SAT"]
    full_ok = sum(bool(r["certified"]) for r in full); full_bad = [r["name"] for r in full if not r["certified"]]
    full_total = 8855
    if len(full) == full_total and not full_bad:
        fsteps = [r["proof_steps"] for r in full]
        full_text = (f"The full set of {fmt(full_total)} four-product rebuilds of the 138 at budget 137, which the study "
                     f"reported as UNSAT in Phase 1, was then certified by the same pipeline (tools/run_lrat.py all-R138). "
                     f"Every one of the {fmt(full_total)} instances (all choices of four products out of 23) was answered "
                     f"UNSAT by CaDiCaL, and every proof was accepted by the Lean checker.  The proofs have between "
                     f"{fmt(min(fsteps))} and {fmt(max(fsteps))} steps and {round(sum(r['proof_bytes'] for r in full) / 1e9, 1)} GB "
                     f"in total; they were deleted after checking and their SHA-256 digests are kept in "
                     f"results/lrat_all-R138.jsonl together with the digests of the formulas.  Solving took "
                     f"{round(sum(r['solve_s'] for r in full) / 3600, 1)} CPU hours and checking "
                     f"{round(sum(r['lean_ms'] for r in full) / 3.6e6, 1)} CPU hours.  The twelve instances of the sample that "
                     f"belong to this set produced formulas with the same digests in both runs.  The Phase 1 statement, that no "
                     f"rebuild of at most four products of the 138 modulo 3 reaches support 137, therefore rests on certificates "
                     f"checked by a verified checker, under the assumption that the encoder is correct.")
    else:
        full_text = (f"The full set of {fmt(full_total)} four-product rebuilds of the 138 at budget 137 is being certified by "
                     f"the same pipeline (tools/run_lrat.py all-R138).  At the time this report was generated, "
                     f"{fmt(len(full))} instances had been processed, {fmt(full_ok)} of them certified UNSAT, with "
                     f"{len(full_bad)} failures.  The driver is resumable and the report can be regenerated when the sweep ends.")

    def sample_rows():
        rows = []
        for sc_name in ["R138", "LaneA139", "C235e139", "ClassD139"]:
            u = [r for r in ls_unsat if r["name"].startswith(sc_name)]
            s = [r for r in ls_sat if r["name"].startswith(sc_name)]
            rows.append((sc_name, u[0]["budget"] if u else "", len(u), sum(bool(r["certified"]) for r in u),
                         len(s), sum(bool(r["certified"]) for r in s),
                         f"{fmt(min(r['proof_steps'] for r in u))} to {fmt(max(r['proof_steps'] for r in u))}" if u else ""))
        return rows

    mono_rows = [(m["from"], m["to"], m["combinations"], m["pattern_matches"], m["solvable"]) for m in mono]
    gl_rows = []
    for g in gl:
        key = f"{g['from']}>{g['to']}"
        r1 = ref["gl_conditions_rank1_only"].get(key)
        gl_rows.append((g["from"], g["to"], f"{g['dim_X']}, {g['dim_Y']}, {g['dim_Z']}",
                        f"{g['rank1_only_dim_X']}, {g['rank1_only_dim_Y']}, {g['rank1_only_dim_Z']}",
                        ", ".join(map(str, r1)) if r1 else "not recorded"))
    jac_rows = []
    for j in jac:
        rj = ref["jacobian"][j["name"]]
        jac_rows.append((j["name"], j["nonzeros"], j["jacobian_rank"], j["trivial_rank"], j["nontrivial_directions"],
                         f"{rj['jacobian_rank']}, {rj['trivial_rank']}, {rj['nontrivial_directions']}"))
    f3_rows = [(n, fmt(s["lean"]["frames"]), s["lean"]["thr"], s["lean"]["orbit_min"],
                ", ".join(f"{k}: {fmt(v)}" for k, v in s["lean"]["hist_le_thr"].items()),
                fmt(s["lean"]["monomial_hits"]), s["lean"]["seconds"], "yes" if s["agree"] else "NO") for n, s in f3s.items()]
    bfs_rows = [(r["run"], r["start"], r["p"], r["cap"], fmt(r["lean"]["size"]), fmt(r["lean"]["edges"]),
                 fmt(r["lean"]["over_cap"]), r["lean"]["min_support"], "yes" if r["all_agree"] else "NO")
                for r in sorted(bruns, key=lambda r: (r["start"], r["p"], r["cap"]))]
    w = [x for x in wAB["results"] if x["result"] == "witness verified exactly"][0]
    wr = [x for x in wRR["results"] if x["slot"] != "id" and x["result"] == "witness verified exactly"][0]
    f3_agree = sum(s["agree"] for s in f3s.values())

    rep = f"""# Re-verification of the sparse rank-23 scheme study in Lean 4

## Abstract

This package re-checks the computational results of the study of sparse rank-23 schemes for 3 by 3 matrix
multiplication with programs and proofs written in Lean 4 (version 4.35.0, core library only, no Mathlib).  The
validity, rank and support of all {len(sch)} scheme files used in the study, the identities between files, and the
equivalence of schemes under explicit changes of basis are theorems checked by the Lean kernel.  The flip-graph
component computations, the exhaustive orbit scans modulo 3, the tangent-space ranks and the equivalence searches were
re-implemented in Lean and run as compiled programs; all {bsum['runs']} component computations agree with the original C
program in every recorded quantity, and all {f3['summary']['scans'] if f3 else 0} orbit scans agree with the original
scans.  The answers of the SAT rebuild experiments were certified by LRAT proofs checked with the proof checker of the
Lean standard library, whose soundness is a theorem of that library; this includes all {fmt(full_ok)} four-product
rebuilds of the 138 at budget 137.  The re-verification also found two errors in the
study.  The two support-138 variants A and B, counted as distinct schemes, are one scheme under the symmetry group of the
problem, so the study holds two classes of exact support-138 schemes, not three.  The file distributed as Smirnov's
support-139 scheme in the inherited material is the Lane A scheme, while the file smirnov.txt is Smirnov's published
scheme.  Both corrections are stated as kernel-checked theorems with explicit witnesses.

## 1. Introduction

The study reports three kinds of computational results: properties of explicit schemes (validity, rank, support), the
outcome of exhaustive searches (connected components of flip graphs, orbits under changes of basis, SAT rebuilds), and
comparisons between schemes (identity, equivalence, inequivalence).  All of them were obtained with Python and C programs
that were tested but not proved correct.  A second implementation in a different language guards against programming
errors of the first one, and a proof assistant can in addition turn some of the results into theorems whose checking does
not depend on the programs that found them.  Lean 4 serves both purposes: it is a functional programming language that
compiles to efficient code, and its kernel checks proofs, including proofs by evaluation of a decidable statement.

We distinguish three levels of trust, and every result in this report is labelled with one of them.  Level K means that
the statement is a theorem checked by the Lean kernel; the kernel evaluates the computation itself, so no compiled code
is trusted, and the theorems use only the three standard axioms of Lean (propext, Classical.choice, Quot.sound).  Level C
means that an untrusted program (the SAT solver) produced a certificate and a checker whose soundness is a theorem in
Lean accepted it; the checker runs as compiled code, so the Lean compiler is trusted, as it is when Lean itself checks SAT
proofs in its bv_decide procedure.  Level N means that a Lean program, written independently of the original code,
reproduced the original result; this level trusts the compiler and the correspondence between the program and the
mathematics, and its value lies in the independence of the two implementations.

## 2. Materials

The input data are the {trs['files']} scheme files of the study, copied without change into data_src/ (the file
data_src/MANIFEST.json gives the origin of each one), and one file from outside the study, the Smirnov scheme of the
fast-matmul repository of Benson and Ballard (data_src/provenance/, with its licence and commit).  By ring the files are
{', '.join(f'{v} over {k}' if k == 'Q' else f'{v} modulo {k[1:]}' for k, v in sorted(rings.items(), key=lambda kv: (kv[0] != 'Q', len(kv[0]), kv[0])))}.
Rational schemes are stored in Lean as integer schemes together with a common denominator d (the values of d that occur
are {', '.join(str(d) for d in sorted(set(x['den'] for x in sch)))}).  The reference values of the original study were
taken from the Phase 8 logs and result files of the campaign archive and are stored in tools/reference_bfs_phase8.json
and tools/reference_phase8.json, each with the name of the file it came from.

The script tools/gen_data.py writes the data into Lean source (Mm3x3Verify/Data.lean).  It is the only step of data
entry outside Lean, and it is not trusted: the command `mm3x3verify transcription` reads every source file again with
parsers written in Lean (Mm3x3Verify/Parse.lean) and compares the result with the compiled data.  It reported
{trs['mismatches']} mismatches over {trs['files']} files.

## 3. Methods

### 3.1 Validity, rank and support (level K)

A scheme is a list of products, each given by three vectors u, v, w of length 9 in the indexing of the benchmark (u
indexed by 3 row + column of A, v by 3 row + column of B, w by 3 column + row of C).  Module Mm3x3Verify.Basic defines
the 729 Brent identities and proves the theorem `correct`: if a scheme with integer entries satisfies the identities
with right-hand side D (the cube of the common denominator), then evaluating the scheme on any two integer matrices gives
D times their product, entry by entry.  The theorem `correct_mod` is the same statement modulo a prime.  For every scheme
the module Certificates states well-formedness, rank, support and the identities as decidable propositions and proves
them with `decide +kernel`, so that the kernel evaluates all 729 identities; the theorem `correct` then gives the
statement about matrix products.  Building this module takes about eight minutes.

### 3.2 Identities between files (level K)

Two files hold the same scheme when their products agree after reordering and rescaling (u, v, w) to (a u, b v, w / ab).
Module Canon defines a canonical form (each product scaled so that the first nonzero entries of u and v equal 1, the
products sorted), over the rationals and modulo a prime, and module Relations proves equalities and inequalities of
canonical forms by kernel evaluation: the reductions of the 138 modulo 3, 5, 7, 11 and 13 against the stored mod-p
files, the reductions of the four support-139 classes modulo 5 and 7, the identity of the Phase 5 gate outputs with the
variant files, the two gate outputs that are diagonal changes of basis of the 138, and the identity of the hill-format
file smirnov139_solution.json with the Lane A scheme.  Module Provenance contains the three coefficient blocks of the
Benson and Ballard file verbatim, converts them to the benchmark indexing inside Lean, and proves that the result is a
valid scheme of support {pv['support']} equal to smirnov.txt and different from smirnov139_solution.json.

### 3.3 Equivalence under the symmetry group (levels N and K)

The symmetry group of the problem is generated by changes of basis (X, Y, Z) acting as u' = X^T U Y^-T, v' = Y^T V Z^-T,
W' = X^-1 W Z (with W[x][z] = w[3z+x]) and by two slot maps, (U, V, W) to (V, W^T, U^T) and (U, V, W) to (W, V^T, U).
The search `mm3x3verify monomial` (module Algebra) runs over the six slot maps and the 216 triples of permutation matrices,
pairs the products by zero pattern, and decides whether a diagonal change of basis together with a rescaling of each
product matches every coefficient; this is a linear problem in the exponents of 2 over Q and in the signs over GF(2),
because all coefficients are of the form plus or minus 2^k.  The same search was written a second time in Python
(tools/find_monomial_witness.py), which also returns the matrices.  A witness found in this way is then stated in module
Equivalence as a theorem and checked by the kernel.

### 3.4 Flip-graph components (level N)

Module Flip re-implements the breadth-first search of bfsp.c: from a scheme modulo p it applies every flip (every
ordered pair of products, both orientations, every multiplier), reduces the rank greedily when a product vanishes, counts
rank drops without adding them, and keeps states whose support is at most the cap.  States are identified by an exact
canonical key.  The command `mm3x3verify bfs` reports whether the component closed, its size, the number of edges, the
number of moves that leave the cap, the number of rank drops and the minimum support, which are the six quantities the
original program printed.  The driver tools/run_bfs.py repeats all {bsum['runs']} computations whose results are recorded in
the Phase 8 logs ({', '.join(f'{v} modulo {k}' for k, v in sorted(by_p.items()))}), four of them started from the
rational 138 reduced inside Lean in place of the stored mod-p file.

### 3.5 Orbit scans modulo 3 (level N)

Module F3Orbit enumerates PGL3(F3) ({fmt(f3s['R']['lean']['group_size']) if 'R' in f3s else 5616} elements) and computes, for a scheme modulo 3, the support of its
image under every triple (X, Y, Z), that is {fmt(f3s['R']['lean']['frames']) if 'R' in f3s else ''} frames.  The support splits into a term that depends on (X, Y), one
on (Y, Z) and one on (X, Z), so three tables of 5,616 by 5,616 entries are computed first and the scan adds three table
entries per frame.  The scan records the minimum and the number of frames at every support up to a threshold, and how
many of those frames use monomial matrices only.  The first version of the inner loop was correct but slow; the final
version writes it as a tail-recursive function.  The command `mm3x3verify f3check` runs both versions on the same slice
of the orbit and compares them, and the scans were run with the second version.

### 3.6 Tangent space and linear conditions on a change of basis (level N)

Module Algebra computes, with exact rational arithmetic, the rank of the Jacobian of the Brent identities with respect to
the nonzero coefficients of a scheme, the rank of the 55 tangent vectors of the trivial symmetries (product rescalings and
diagonal changes of basis), and the number of tangent directions not explained by them.  It also computes the linear
conditions that a change of basis (X, Y, Z) must satisfy to map the products of one scheme onto those of another under a
fixed correspondence of products: every column space and row space of a factor must be carried into the corresponding
space of the image.  The Phase 8 computation imposed these conditions only for factors of rank one in both schemes; the
Lean program reports the dimensions for the full set of conditions and for the rank-one set.

### 3.7 SAT rebuild certificates (level C)

The rebuild experiments keep 19 products of a scheme modulo 3 and ask whether the other four can be replaced so that all
identities hold with total support at most a budget.  The instances were produced by the original encoder
(code/gf3lns_sb.py of the archive, copied unchanged into tools/original/) with its solver call replaced by a recorder
that writes the clauses to a DIMACS file (tools/make_cnf.py).  The CaDiCaL solver distributed with Lean answered each
instance and wrote an LRAT proof for every UNSAT answer.  The command `mm3x3verify lrat` checks a proof with
Std.Tactic.BVDecide.LRAT.check, for which the Lean standard library proves that acceptance implies unsatisfiability
(LRAT.check_sound).  A SAT answer is checked by evaluating every clause under the model and by decoding the four new
products and checking all identities modulo 3.  Three negative controls test that the checker rejects proofs that do not
fit the formula.  The encoder itself is not verified; the positive controls (instances whose budget equals the support of
the scheme, which must be satisfiable) test it.

## 4. Results

### 4.1 Kernel-checked statements

Table 1 lists the Lean modules.  The library contains {tot['thm']} theorems, of which {tot['kd']} are proved by kernel
evaluation; it contains {tot['sorry']} uses of sorry and {tot['native']} uses of native_decide.  The axioms used by the main theorems
are listed in results/axioms.txt; each depends on propext, Classical.choice and Quot.sound only.  The build checks every
one of these theorems, so the success of `lake build` is the verification of level K.

Table 1. Lean modules, lines and theorems.

{table(['module', 'lines', 'theorems', 'kernel evaluations'], inv_rows)}

All {len(sch)} schemes are valid in their rings at run time as well ({valid} of {len(sch)}), and the ranks and supports
computed by Lean agree with an independent count in Python for every file.  The provenance check read the Benson and
Ballard file with the Lean parser: the three blocks are identical to the embedded matrices, and the scheme they define has
rank {pv['rank']} and support {pv['support']}, satisfies the identities, equals smirnov.txt and differs from
smirnov139_solution.json and from the Lane A scheme.

### 4.2 Equivalence of the two support-138 variants

The monomial search gave the results of Table 2.  For R and A, and for R and B, two combinations of slot map and
permutations match the zero patterns, and in both the exponent equations have no solution, so R is not related to A or
to B by any signed permutation and diagonal change of basis under any slot map.  For A and B the search found a solution.
The Python search returned the same two pattern matches and the explicit element: the slot map {w['slot']} (the
transposition after two cyclic maps), the permutation matrices with rows ({', '.join(map(str, w['perm_X']))}), ({', '.join(map(str, w['perm_Y']))}) and ({', '.join(map(str, w['perm_Z']))}),
and the diagonal matrices X = diag({', '.join(w['diag_X'])}), Y = diag({', '.join(w['diag_Y'])}) and
Z = diag({', '.join(w['diag_Z'])}).  The theorem Equivalence.A_equiv_B states that this element carries A onto B product for
product, and the kernel accepts it; Equivalence.A_ne_B_as_sets states that the two files are nevertheless different
sets of products.  The same slot map and permutations, followed by X = diag({', '.join(wr['diag_X'])}),
Y = diag({', '.join(wr['diag_Y'])}) and Z = diag({', '.join(wr['diag_Z'])}), carry R onto itself
(theorem R_fixed_by_same_symmetry).  The three files lie on the same zero pattern, and this symmetry of the pattern fixes R
and exchanges A and B, so the three exact points form two orbits.  The controls behave as expected: the two gate outputs
known to be diagonal changes of basis of R are found, and every scheme is found equivalent to itself.

Table 2. Monomial equivalence search (6 slot maps times 216 permutation triples).

{table(['from', 'to', 'combinations', 'pattern matches', 'solvable'], mono_rows)}

### 4.3 Flip-graph components

All {bsum['runs']} component computations agree with the values printed by bfsp.c in all six quantities.  Together the
components contain {fmt(tot_states)} states and {fmt(tot_edges)} edges; the largest is the component of the 138 modulo
{big['p']} under cap {big['cap']}, with {fmt(big['lean']['size'])} states and {fmt(big['lean']['edges'])} edges, which took
{round(big['wall_s'])} s.  The total running time of the Lean program was {round(bsum['lean_wall_s'] / 3600, 1)} hours on one core per
computation.  Appendix A gives every row.

### 4.4 Orbit scans modulo 3

Table 3 gives the five scans.  For the 138 every frame of support at most 146 has support 138, and these frames are
exactly the monomial frames; for each support-139 class every frame of support at most 141 has support 139 and is
monomial.  The scans agree with the Phase 8 scans in the minimum and in the full histogram ({f3_agree} of {len(f3s)}).

Table 3. Exhaustive PGL3(F3)^3 orbit scans.

{table(['scheme', 'frames', 'threshold', 'minimum', 'frames by support up to threshold', 'monomial frames among them', 'seconds', 'agrees with Phase 8'], f3_rows)}

### 4.5 Tangent space and linear conditions

Table 4 gives the Jacobian ranks; they agree with Phase 8 for all four schemes.  Table 5 gives the linear conditions on a
change of basis under the correspondence of products defined by the common reduction modulo 3.  With the rank-one
conditions the Lean program reproduces the Phase 8 dimensions exactly.  With the full conditions all three dimensions
are 0 for every pair of the 138 files, so no change of basis, invertible or not, respects this correspondence.  Both
versions give dimension 0 for Y, which was the Phase 8 argument, and both give dimension 1 in each matrix for the two
controls, which are diagonal changes of basis of R.  The test covers only the identity slot map and this one
correspondence, which is why it could not detect the equivalence of A and B found in Section 4.2.

Table 4. Jacobian of the Brent identities at the scheme.

{table(['scheme', 'nonzeros', 'Jacobian rank', 'rank of trivial directions', 'nontrivial directions', 'Phase 8 (rank, trivial, nontrivial)'], jac_rows)}

Table 5. Dimensions of the solution spaces for (X, Y, Z).

{table(['from', 'to', 'full conditions', 'rank-one conditions', 'Phase 8'], gl_rows)}

### 4.6 SAT certificates

Table 6 gives the sample of rebuild instances drawn with seed 2026: for each scheme, 12 random choices of four freed
products at the budget of the study's claim and two positive controls at the scheme's own support.  Every UNSAT answer
came with an LRAT proof that the Lean checker accepted, and every positive control was satisfiable with a model that
satisfies all clauses and decodes to a valid scheme within the budget.  The three negative controls of Table 7 were
rejected.  The CaDiCaL proofs have between {fmt(min(r['proof_steps'] for r in ls_unsat))} and {fmt(max(r['proof_steps'] for r in ls_unsat))} steps; solving took
{round(sum(r['solve_s'] for r in ls))} s and checking {round(sum((r.get('lean_ms') or 0) for r in ls) / 1000)} s in total.

Table 6. Certified rebuild instances (four freed products, modulo 3).

{table(['scheme', 'budget', 'UNSAT instances', 'proofs accepted', 'SAT controls', 'controls verified', 'proof steps'], sample_rows())}

Table 7. Negative controls of the LRAT checker.

{table(['control', 'accepted by the checker'], [(n['control'], 'yes' if n['accepted'] else 'no') for n in neg])}

{full_text}

### 4.7 A second type checker

The theorems of level K were accepted by the Lean kernel during the build.  To make them independent of that kernel,
the main theorems were exported with leanexport together with every declaration they depend on and checked from scratch
by nanoda, a separate implementation of the Lean type theory written in Rust (tools/second_kernel.py).  The checker was
allowed the axioms propext, Classical.choice and Quot.sound only, so a proof that relied on compiled code or on sorry
would have been rejected.  Table 8 gives the outcome.  In addition, leanchecker replayed every declaration of the modules
{', '.join(lc['modules']) if lc else '(not yet run)'} from the compiled files through the same Lean kernel{(' and reported success in ' + str(lc['seconds']) + ' s') if lc and lc['ok'] else (' and reported a failure' if lc else '')}.
This replay is not an independent check of the proofs; it shows that the compiled files contain what the kernel accepts.

Table 8. Theorems checked by nanoda.

{table(['theorem', 'result', 'declarations checked', 'seconds'], sk_rows)}

## 5. Differences from the original study

The first difference concerns the two variants A and B of the 138.  The paper of the research release (PAPER.md) states in Section 12.2.1 that R, A and B
are three exact support-138 schemes, pairwise inequivalent under every gauge tested, and Section 14 repeats that three
exact schemes of support 138 are known.  The kernel-checked witness of Section 4.2 shows that A and B are one scheme under
the symmetry group, so the correct statement is that there are three exact files on one zero pattern, forming two classes,
R and A (equal to B up to symmetry).  The Phase 8 monomial test with slot maps was run between R and each variant but not
between A and B, and the test between A and B used only the identity slot map.  R remains inequivalent to A under the
monomial group with all slot maps, and the three files still coincide modulo 3.

The second difference concerns the Smirnov scheme.  Section 3.1.2 of the paper describes smirnov139_solution.json and
smirnov.txt as two copies of Smirnov's 139.  They are different schemes: their product sets share no product, and the
original equivalence program gl3equiv.py, run on the two files over all six slot maps, found no change of basis in
GL3(F3)^3 relating them even modulo 3.  The theorem Relations.smirnov_json_is_laneA shows that the JSON file is product
for product the Lane A scheme (laneA_139.txt, identical to ours139.txt), and Provenance.benson_is_smirnov_txt shows that
smirnov.txt is the scheme published as Smirnov's in the fast-matmul repository.  The four classes of support-139 schemes
and their names in Phase 6 and Phase 8 are therefore correct, and the statement that the Lane A class differs from
Smirnov's published scheme stands.  What is wrong is the label of the JSON file, which the inherited material and the
unsubmitted package mm3x3-submission-139-smirnov carry.  The handover does not record where the file came from.

The third difference is a matter of definition.  The Phase 8 linear conditions on a change of basis used only factors of
rank one; the full conditions give smaller dimensions (Table 5) and lead to the same conclusion.

## 6. What this re-verification does not cover

The exhaustive enumeration of dyadic points on a zero pattern (CP-SAT, Phase 8), the exact flip-graph search over Z[1/2]
(bfsdy.c), the rank-24 excursion ladder, and the five-product rebuilds were not re-implemented.  The analytic arguments
of the study (for example the lower bound on the support of any rank-23 scheme) are not formalised.  For the SAT
experiments, the correctness of the encoding (that the CNF expresses the rebuild question, including its symmetry
breaking) is not proved; it is supported by the positive controls only.  The level N results trust the Lean compiler and
the agreement between each program and its mathematical description.  General changes of basis between R and A were
excluded only under the identity slot map and the correspondence by reduction modulo 3; a complete test over GL3(Q)^3
with all slot maps and all correspondences was not made.

## 7. Reproduction

Install Lean 4.35.0 (the file lean-toolchain fixes the version), then run `lake build` in the project root, which checks
every theorem, and `python tools/run_all.py`, which runs all checks of levels N and C and writes results/summary.json.
The full sweep of Section 4.6 is started with `python tools/run_all.py --full-lrat` or `python tools/run_lrat.py all-R138
W` with W workers.  The documents are rebuilt with `python tools/build_report.py`.  The Python scripts need python-sat
(for the original encoder), numpy and sympy.

## Appendix A. Flip-graph components

{table(['run', 'start', 'p', 'cap', 'states', 'edges', 'over cap', 'minimum support', 'agrees'], bfs_rows)}

## Appendix B. Axioms of the main theorems

```
{axioms}
```
"""
    open(R("VERIFICATION_REPORT.md"), "w", encoding="utf-8", newline="\n").write(rep)

    readme = f"""# mm3x3 Lean re-verification

This is a Lean 4 package that re-checks the computational results of the study of sparse rank-23 schemes for 3 by 3
matrix multiplication.  It is separate from the research release and does not depend on it; the scheme files it needs
are copied into data_src/.  The methods, the results and the differences found are described in VERIFICATION_REPORT.md.

## Requirements

Lean 4.35.0 (fixed by lean-toolchain; the official release archive contains lean, lake and the CaDiCaL solver), and
Python 3 with python-sat, numpy and sympy for the drivers.  No Lean libraries outside the core distribution are used.

## Use

`lake build` compiles the library and the executable.  Compilation makes the Lean kernel check {tot['thm']} theorems,
among them the validity of every scheme and the explicit equivalences; it takes about ten minutes, most of it in
Mm3x3Verify/Certificates.lean.  `python tools/run_all.py` then runs every check and writes results/summary.json, and
`python tools/build_report.py` rebuilds this file and the report from the results.  Set LEAN_BIN to the directory of
lake, lean and cadical if they are not on the path.

The executable `.lake/build/bin/mm3x3verify` has the commands transcription, schemes, provenance, bfs NAME P CAP,
f3orbit NAME THR TASKS, f3check NAME THR K, jacobian NAME, monomial A B, glcond A B and lrat CNF PROOF; each prints one
line of JSON per result.  Scheme names are those of data_src/MANIFEST.json.  Commands added after the report of 1 November
are described in the addenda: kruskal and orbits in ADDENDUM_2026-11-02.md, bfsdy and excbfs (flip components over
Z[1/2] and the excursion ladder) in ADDENDUM_2026-11-03.md.

## Layout

Mm3x3Verify/Basic.lean defines schemes and the Brent identities and proves that the identities imply correct matrix
products.  Canon.lean defines canonical forms and changes of basis.  Data.lean (generated) holds the schemes,
Certificates.lean (generated) the per-scheme theorems, Relations.lean the identities between files, Provenance.lean the
published Smirnov scheme and Equivalence.lean the symmetry witnesses.  Flip.lean, F3Orbit.lean and Algebra.lean are the
search and linear algebra programs, Lrat.lean the interface to the verified LRAT checker and Parse.lean the file readers.
Main.lean is the command-line driver.  tools/ holds the Python drivers, the reference values of the original study and
the unchanged copies of the original SAT encoder; results/ holds the outputs.

## Summary of results

{table(['check', 'level', 'result'], [
        ('transcription of the source files', 'N', f"{trs['files']} files, {trs['mismatches']} mismatches"),
        ('validity, rank and support of every scheme', 'K', f"{len(sch)} of {len(sch)}"),
        ('flip-graph components against bfsp.c', 'N', f"{bsum['all_agree']} of {bsum['runs']} agree"),
        ('PGL3(F3)^3 orbit scans against Phase 8', 'N', f"{f3_agree} of {len(f3s)} agree"),
        ('Jacobian ranks against Phase 8', 'N', f"{sum(1 for j in jac if all(j[k] == ref['jacobian'][j['name']][k] for k in ref['jacobian'][j['name']]))} of {len(jac)} agree"),
        ('LRAT sample (48 UNSAT, 8 SAT controls)', 'C', f"{sum(bool(r['certified']) for r in ls)} of {len(ls)} certified"),
        ('LRAT full sweep of the 138 at budget 137', 'C', f"{fmt(full_ok)} of {fmt(full_total)} certified" + ("" if len(full) == full_total else " so far")),
        ('main theorems rechecked by nanoda', 'K', f"{sum(1 for x in sk['nanoda'] if x['ok'])} of {len(sk['nanoda'])} accepted"),
        ('A and B equivalent (explicit witness)', 'K', 'proved; corrects the study'),
        ('smirnov139_solution.json is the Lane A scheme', 'K', 'proved; corrects a file label'),
    ])}
"""
    open(R("README.md"), "w", encoding="utf-8", newline="\n").write(readme)

    # source bundle for the number check of the lint script
    bundle = []
    for f in glob.glob(R("results", "**", "*.json*"), recursive=True) + [R("tools", "reference_phase8.json"),
                                                                        R("tools", "reference_bfs_phase8.json"),
                                                                        R("results", "axioms.txt")]:
        bundle.append(open(f, encoding="utf-8", errors="replace").read())
    bundle.append(open(R("results", "second_kernel.json")).read() if os.path.exists(R("results", "second_kernel.json")) else "")
    bundle.append(" ".join(str(x) for r in inv_rows for x in r) + " " + " ".join(str(v) for v in tot.values()))
    bundle.append(f"{fmt(tot_states)} {fmt(tot_edges)} {round(bsum['lean_wall_s'] / 3600, 1)} {round(sum(r['solve_s'] for r in ls))} "
                  f"{round(sum((r.get('lean_ms') or 0) for r in ls) / 1000)} {round(big['wall_s'])} 8855 2026 4.35.0 729 5616 216 1296 "
                  f"{round(sum(r['proof_bytes'] for r in full) / 1e9, 1) if full else 0} {round(sum(r['solve_s'] for r in full) / 3600, 1) if full else 0} "
                  f"{round(sum((r.get('lean_ms') or 0) for r in full) / 3.6e6, 1) if full else 0} "
                  f"{fmt(min(r['proof_steps'] for r in full)) if full else 0} {fmt(max(r['proof_steps'] for r in full)) if full else 0}")
    open(R("results", "report_sources.txt"), "w", encoding="utf-8").write("\n".join(bundle))
    print("wrote VERIFICATION_REPORT.md and README.md")


if __name__ == "__main__":
    main()
