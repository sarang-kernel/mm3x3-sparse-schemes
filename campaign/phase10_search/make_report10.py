"""make_report10.py -- writes RESULT_phase10_search.md from results/summary10.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    S = json.load(open(os.path.join(HERE, "results", "summary10.json")))
    fam, mp, sc, dsc, rb, rd = S["family"], S["modp"], S["screen"], S["descent"], S["rebuild"], S["rank_deficiency"]
    spR, spH = S["special_R"], S["special_HKS"]
    d2 = S.get("descent2", {})
    w = []
    a = w.append
    a("# Phase 10: more support-138 schemes, and searches that are not bounded at 138 (3 and 4 November 2026)\n")
    a("## 1. Result\n")
    a(f"The campaign now holds {fam['total_classes']} pairwise inequivalent rank-23 schemes of support 138, distributed in "
      f"`s138_62_classes.json`: R, A, the {fam['sources'].get('phase9', 0) - 1} further members of Phase 9 and "
      f"{fam['new_members']} new members of the family S(v). They have {fam['distinct_j']} distinct values of the class invariant j, "
      f"so the classification of Phase 9 proves them inequivalent, and each was verified exactly from the distributed file. "
      f"All of them have the support pattern of R, and so does every support-138 scheme the campaign has produced over any field: "
      f"the {mp['distinct_patterns']} distinct patterns of the {mp['files']} mod-p schemes of support 138 in the Phase 8 inventory "
      f"are R's pattern under the symmetries ({mp['r_pattern']} of {mp['distinct_patterns']}).\n")
    methods = [
        ("family enumeration", "S(v), v = p/q with p and q of absolute value at most %d" % fam["pq"], "%d new classes; %d in total" % (fam["new_members"], fam["total_classes"])),
        ("pattern lifting of mod-p schemes", "%d mod-p files of support 138" % mp["files"], "%d of %d patterns are R's" % (mp["r_pattern"], mp["distinct_patterns"])),
        ("admissible sub-patterns and exact solving", "%d flip-component states, %d collection schemes" % (sum(sc[g]["states"] for g in sc if not g.startswith("HKS")), sum(sc[g]["states"] for g in sc if g.startswith("HKS"))), "nothing below 138; only R's pattern at 138"),
        ("toric degeneration with exact limits", "same inputs", "lowest valid limit %d in R's components (R's pattern), %d in the collection" % (
            min(min((int(k) for k in sc[g]["valid_limit_support"]), default=999) for g in sc if g.startswith("R_")),
            min(min((int(k) for k in sc[g]["valid_limit_support"]), default=999) for g in sc if g.startswith("HKS")))),
        ("special points (new flips)", "%d candidates in R's components, %d in the collection" % (spR["candidates"], spH["candidates"]),
         "R's: %s; collection: %s, %d flips explored, none of support at most 138" % (spR["status"], spH["status"], spH["explored"])),
        ("pattern rebuild over Q, two freed products, budget 138", "four 139 classes, all pairs", "integer program infeasible for every pair"),
        ("pattern rebuild over Q, three freed products, budget 138", "four 139 classes, sampled", "integer program infeasible for every sample"),
        ("iterated toric descent", "%d collection schemes" % dsc["schemes"], "lowest %d" % dsc["final_min"]),
        ("descent with special-point flips", "%d collection schemes" % d2.get("schemes", 0), "lowest %s" % d2.get("final_min")),
        ("rank 22: merges at special points", "all screened tori", "%d merges" % sum(sc[g]["merges"] for g in sc)),
        ("rank 22: a product forced to vanish", "all screened tori", "%d valid" % sum(sc[g]["product_vanish_valid"] for g in sc)),
        ("rank 22: pattern rebuild with one freed product vanishing", "R and the four 139 classes, all pairs", "integer program infeasible for every pair"),
        ("rank 22: local rank test, exact cores", "62 classes (K <= 5), 4,000 collection schemes (K <= 3)", "no reducible subset"),
    ]
    a(f"{len(methods)} methods were built and run, each with positive controls where one could be constructed (Section 3). None "
      "produced a scheme of support below 138, a support-138 scheme on a new pattern, or a scheme of rank 22. Several of the "
      "negative results are proofs over every field for the configurations they cover; the others are searches whose scope is "
      "stated in Sections 4 and 5.\n")
    a("| method | input | outcome |\n|---|---|---|")
    for m_ in methods:
        a(f"| {m_[0]} | {m_[1]} | {m_[2]} |")
    a("")
    a("## 2. The family enumeration\n")
    a(f"For v = p/q with |p| and |q| at most {fam['pq']}, {fam['candidates']} classes not yet distributed were rescaled to small "
      f"coefficients and the {fam['new_members']} of smallest height kept (height at most {fam['max_height']}); every one was checked "
      f"to have rank 23, support 138 and no zero factor{'' if fam['all_ok'] else ' (FAILED)'}. The family has infinitely many classes, so the count of 62 is a choice "
      f"of how many to write out, not a limit; `phase10_search/family_more.py NEW PQ` produces more.\n")
    a("## 3. Methods and controls\n")
    a("The pattern solver (`pattern_solver.py`) decides whether a support pattern carries a rational scheme. Signs come from the "
      "binomial cells over F_2, the remaining freedom is a torus, and the cells with three or more terms become polynomial equations "
      "in the moduli. These are solved by Groebner bases over Q, with an extra variable forcing every coordinate to be nonzero, and the "
      "parametrisation covers every rational solution (signs over F_2, absolute values on the torus), so a basis equal to {1} for "
      "every sign choice proves that no rational scheme has the pattern; over C the statement would need the binomial lattice to be "
      "saturated, which is not checked for every pattern. Sign choices that the trivial moves identify are merged. Controls: it rebuilds valid schemes on the patterns of R, A and Smirnov's 139 from the pattern alone, finds none on R "
      "minus one coefficient, and meets a prescribed moduli value on R's pattern exactly.\n")
    a("Special points (`pv_tools.py`, `special_points.py`): on the solution torus of a scheme, two factors with the same support "
      "become proportional at the points where certain monomials take given values, an integer system for each prime and a system "
      "over F_2 for the signs. A solution opens a flip that the grid searches cannot make; proportionality in two slots at once "
      "merges two products (rank 22). Points are re-solved on the full variety by the pattern solver and verified exactly.\n")
    a("Degeneration and sub-patterns (`screen_states.py`): a linear program finds torus directions in which coefficients tend to "
      "zero, also with a whole product forced to vanish (rank 22), and the limit is checked exactly; an integer program finds the "
      "smallest sub-patterns on which every target cell keeps a term and no zero cell keeps exactly one, which is necessary for any "
      "scheme over any field. Controls: R's smallest admissible sub-pattern is R itself and nothing of 137 passes; states of R's "
      "flip component give back R's pattern.\n")
    a("Pattern rebuild (`qpattern_rebuild.py`): K products are freed (any support, or vanishing), the others keep their support, "
      "an integer program enumerates admissible patterns of total support at most a budget, and the pattern solver decides each, "
      "with the kept products free to change their values. With exactly one freed product forced to vanish it tests rank 22. "
      "Control: from a support-139 neighbour of R, freeing the two products changed by the flip recovers valid schemes of support "
      "138 on R's pattern.\n")
    a("Descent (`descent.py`, `descent2.py`): repeated exact degenerations, the sub-pattern solver when they stall, and in the "
      "second form flips taken at special points. Local rank test (`rank_deficiency.py`): if K products could be replaced by K - 1, "
      "their sum would have all three flattenings of rank at most K - 1; every subset of K at most 5 is tested in floating point, "
      "passing subsets exactly, and a core of full multilinear rank K - 1 is decided exactly (rank K - 1 iff the slice quotients "
      "commute and are diagonalisable). Control: a scheme with one product split into two halves gives exactly that pair at K = 2 "
      "and the triples containing it at K = 3, all decided as reducible.\n")
    a("## 4. Results\n")
    a("| input | states | support | moduli | merges | product vanishing | special candidates | admissible sub-patterns of at most 138 | valid limits (lowest support) |\n|---|---|---|---|---|---|---|---|---|")
    for g, x in sc.items():
        if not x["states"]:
            continue
        lowl = min((int(k) for k in x["valid_limit_support"]), default=None)
        a(f"| {g} | {x['states']} | {x['support_min']} to {x['support_max']} | {min(int(k) for k in x['moduli'])} to "
          f"{max(int(k) for k in x['moduli'])} | {x['merges']} | {x['product_vanish_directions']} directions, {x['product_vanish_valid']} valid | "
          f"{x['special_candidates']} | {x['subpattern_le_budget_states']} states (sizes {x['subpattern_sizes'] or 'none'}) | "
          f"{x['valid_limits']} ({lowl}) |")
    a("")
    rcp = S.get("r_component_patterns", {})
    a(f"In R's components the {rcp.get('distinct_subpatterns')} distinct admissible sub-patterns of at most 138 coefficients are "
      f"R's pattern under the symmetries ({rcp.get('subpatterns_on_R_pattern')} of {rcp.get('distinct_subpatterns')}), the valid "
      f"limits lie on {', '.join(sorted(set(rcp.get('limit_patterns', {}).values())))}, and the {rcp.get('rank22_candidate_patterns')} "
      f"distinct rank-22 candidate patterns from product vanishing are {rcp.get('rank22_status')}. In the support-139 components "
      f"and in the screened part of the integer collection no state has an admissible sub-pattern of at most 138 coefficients, so no "
      f"scheme over any field with support at most 138 has a pattern contained in theirs. No merge exists on any screened torus.\n")
    a(f"Special points: in R's components {spR['candidates']} candidates were solved on the full variety, with status "
      f"{spR['status']}; in the integer collection {spH['candidates']} candidates gave {spH['status']}, and the flips opened at the "
      f"solved points ({spH['explored']} schemes explored) reached no scheme of support at most 138 ({spH['low_support']}). The "
      f"{sc.get('HKS_remaining', {}).get('special_candidates', 0)} candidates found in the denser part of the collection were not "
      f"solved.\n")
    a(f"Descent on {dsc['schemes']} of the 4,000 sparsest schemes of the collection (every other one in order of support) lowered the support by up to "
      f"{max(int(k) for k in dsc['drop_hist'])} (distribution {dsc['drop_hist']}); the lowest support reached is {dsc['final_min']}, "
      f"and the {S.get('support139_classes', {}).get('count', 0)} support-139 schemes reached by descent or degeneration lie on "
      f"{', '.join(f'the {k} ({v})' for k, v in S.get('support139_classes', {}).get('classes', {}).items())}; the four known "
      f"support-139 classes have one support pattern under the symmetries and differ only in their values. "
      + (f"The combined descent with special-point flips ran on {d2.get('schemes')} schemes and reached at lowest {d2.get('final_min')}. " if d2 else "") + "\n")
    a("| rebuild | subsets | integer program | patterns solved |\n|---|---|---|---|")
    for k, x in rb.items():
        a(f"| {k} | {x['subsets']} | {x['ilp']} | {x['patterns'] or 'none'} |")
    a("")
    a("For the four support-139 classes, freeing any two products and allowing any supports for them leaves no admissible pattern "
      "of support at most 138, and for R and the four 139 classes no admissible pattern of rank 22; these integer programs are "
      "infeasible, so the statements hold over every field.\n")
    for k, x in rd.items():
        parts = ", ".join(f"K = {kk[1:]}: {v['subsets']} subsets, {v['float_pass']} pass the floating test, {v['exact_pass']} the exact one"
                          + (f", decided {v.get('core')}" if v.get('core') else "") for kk, v in x.items() if kk.startswith("K"))
        a(f"Local rank test on {k} ({x['schemes']} schemes): {parts}.\n")
    a("## 5. What is not covered\n")
    hr = sc.get("HKS_remaining", {})
    a(f"The integer collection has 17,376 schemes; the screen covered the 4,000 sparsest and {hr.get('states', 0)} of the remaining "
      f"13,376 when the run was stopped. Patterns of rank-22 rebuilds with three freed products have dozens of moduli and are not "
      f"decided by the solver; only the two-product case is settled. The descents are heuristics: they show what these moves reach, "
      f"not what exists. The flip components were screened up to the caps stated (Z[1/2] cap 142 and Z[1/24] cap 141 for R, Z[1/2] "
      f"cap 141 for the 139 classes).\n")
    a("## 6. Files\n")
    a("`family_more.py` and `s138_62_classes.json` (the 62 classes); `pattern_solver.py`, `pattern_job.py`, `pattern_canon.py`, "
      "`pv_tools.py` (instruments); `screen_states.py` and `screen/` (state screens); `special_points.py` and `special/`; "
      "`descent.py`, `descent2.py` and `descent/`; `qpattern_rebuild.py` and `rebuild/`; `rank_deficiency.py` and "
      "`rank_deficiency_*.json`; `states/` (dumps of the flip components and of the collection); `results/modp_patterns.json`; "
      "`summarize10.py` writes `results/summary10.json`, from which this report is generated by `make_report10.py`.\n")
    open(os.path.join(HERE, "RESULT_phase10_search.md"), "w", encoding="utf-8", newline="\n").write("\n".join(w))
    print(len(w))


if __name__ == "__main__":
    main()
