"""make_report138.py -- writes RESULT_phase9_more138.md from the files in results/ and bfs6/results.jsonl."""
import json
import os
import re
import sys
from collections import Counter
from fractions import Fraction as F
from functools import reduce

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
sys.path.insert(0, HERE)
import bfs6_runner  # noqa: E402
import family138  # noqa: E402
L = lambda f: json.load(open(os.path.join(RES, f)))


def main():
    fam, ver, eq, cl, dg = L("family.json"), L("verify.json"), L("equivalence.json"), L("classification.json"), L("degeneration.json")
    ladder = [json.loads(l) for l in open(os.path.join(HERE, "bfs6", "results.jsonl"))]
    s1, s2, s3 = cl["step1"], cl["step2"], cl["step3"]
    mem = ver["members"]
    ctrl = [e for e in eq if e.get("control")]
    pairs = [e for e in eq if not e.get("control")]
    verdicts = Counter(e["verdict"] for e in pairs)
    expo = Counter(zip(fam["exp_u"], fam["exp_v"]))
    shape = fam["cell_shape"]
    cf = s2["closed_form_on_curve"]
    assert cf["-u"] == cf["-1/u"] and cf["1/(2v)"] == cf["u/(2v)"] and cf["2v"] == cf["2v/u"]
    # multiplicity of a root other than 1 that is not a root of X^2 - X + 1/(4j): the quadratic X^2 + sX + 1 has a double root
    # only at -1 (s = 2) and X^2 - 4jX + 4j only at 2 (j = 1); 2 is a simple root of the first only for j = -1/8, -1 a simple
    # root of the second only for j = -1/8, and these cases exclude each other as written below
    bound = max(cf["-u"] + cf["2v"], cf["2"] + max(cf["-u"], 2 * cf["2v"]), cf["-1"] + max(2 * cf["-u"], cf["2v"]))
    assert bound < cf["1/(2v)"]
    poly = (f"(X - 1)^{cf['1']} (X - 2)^{cf['2']} (X + 1)^{cf['-1']} (X^2 + sX + 1)^{cf['-u']} "
            f"(X^2 - X + 1/(4j))^{cf['1/(2v)']} (X^2 - 4jX + 4j)^{cf['2v']}")
    dy = sorted({str(v) for b in range(-12, 13) for sg in (1, -1) for v in [sg * F(2) ** b] if v != F(1, 2)
                 and (2 * v - 1) != 0 and abs((2 * v - 1).numerator) & (abs((2 * v - 1).numerator) - 1) == 0
                 and (2 * v - 1).denominator & ((2 * v - 1).denominator - 1) == 0}, key=lambda x: -float(F(x)))
    dyj = sorted({str(family138.jinv(F(v))) for v in dy}, key=lambda x: -float(F(x)))
    den, capn = ladder[0]["den"], ladder[0]["capn"]
    pr = [p for p in (2, 3, 5, 7) if den % p == 0]
    mults = ["1", "-1"] + [x for p in pr for x in (str(p), f"-{p}", f"1/{p}", f"-1/{p}")] + (["4", "-4", "1/4", "-1/4"] if 2 in pr else [])
    starts6 = sorted({d["start"] for d in ladder} - {"R_rescaled_height2"})
    extra = sorted({x["torus_dim"] - x["trivial_rank"] for x in dg["support139"].values()})
    ncoord = len(fam["coords"])
    out = []
    w = out.append
    w("# Phase 9: more schemes of support 138 (3 November 2026)\n")
    w("## 1. Result\n")
    w(f"The rank-23 schemes over Q that have exactly the support pattern of R form one rational curve. Up to rescaling of the products "
      f"and diagonal changes of basis they are the schemes S(v), v rational, v not 0 or 1/2, whose coefficients are R's coefficients "
      f"times (2v - 1)^a v^b with a and b in {{-1, 0, 1}}. R is S(1), and the two Phase 8 siblings A and B are equivalent to S(1/4) and "
      f"S(-1/2). Two members S(v) and S(v') are equivalent under the symmetries of the tensor if and only if j(v) = j(v'), where "
      f"j(v) = v^2 / (2v - 1), which happens exactly when v' = v or v' = v / (2v - 1). The set of values of j is infinite, so there are "
      f"infinitely many pairwise inequivalent schemes of rank 23 and support 138. If some scheme equivalent to S(v) has all its "
      f"coefficients in D = Z[1/2], all its traces lie in D; the trace multiset is an invariant and contains 2v, 1/(2v), u/(2v) and "
      f"2v/u, so x = 2v and x - 1 = u are units of D (signed powers of 2). From x - (x - 1) = 1 the only possibilities are "
      f"x = 2, 1/2, -1, so v = {', '.join(dy)}, that is j = {' and '.join(dyj)} (R, and the class of A and B), the Phase 8 count. "
      f"(Corrected 28 Dec 2026: the earlier text inferred this from u and v being ratios of products of coefficients, which does "
      f"not follow, since D is not closed under division.)\n")
    w(f"Twenty new classes with small coefficients (height at most {max(m['height'] for m in mem)}) are saved as explicit schemes in the "
      f"hill format. Each was checked exactly: all {9 ** 3} coefficient identities, rank 23, support 138 and no zero factor. The complete "
      f"equivalence test, run on all {len(pairs)} pairs among R, A and the twenty, returned {verdicts.get('inequivalent', 0)} "
      f"inequivalent and {verdicts.get('equivalent', 0)} equivalent, in agreement with the invariant j. Neither the family nor the "
      f"four support-139 classes degenerate to a scheme of smaller support, and the flip components of R and of six new members over "
      f"Z[1/6], up to support cap 142, contain no scheme of support 138 other than their start.\n")
    w("## 2. The support pattern of R\n")
    w(f"R has {len(fam['coords'])} nonzero coefficients. On its pattern the 729 cells of the tensor receive "
      f"{shape.get('target_1terms', 0)} target cells with one term, {shape.get('zero_2terms', 0)} zero cells with two terms and "
      f"{shape.get('zero_3terms', 0)} zero cells with three terms; every other cell receives no term. The one-term and two-term cells "
      f"give {s1['binomial_equations']} binomial equations of rank {s1['binomial_rank']}. Their lattice is saturated in Z^{ncoord}, so the "
      f"rational solutions are R times the points of a torus of dimension {s1['torus_dim']}. The rescalings of the products and the "
      f"diagonal changes of basis act on this torus through a subtorus of dimension {s1['trivial_rank']}, whose lattice is also "
      f"saturated, so the quotient is a torus of dimension 2 with coordinates (u, v), normalised to (1, 1) at R. Each of the four "
      f"three-term cells reduces on this quotient to the same equation u = 2v - 1 (checked for "
      f"{sum(s1['three_term_cells_equal_curve'])} of {len(s1['three_term_cells_equal_curve'])} cells). "
      f"The schemes with R's pattern are therefore the points of this curve, and distinct values of v are not related by rescaling "
      f"and diagonal changes of basis.\n")
    w("The exponents of the 138 coefficients are distributed as follows (coefficient = R's coefficient times u^a v^b).\n")
    w("| a | b | coefficients |\n|---|---|---|")
    for (a, b), c in sorted(expo.items()):
        w(f"| {a} | {b} | {c} |")
    w("")
    w("## 3. Classification up to the symmetries of the tensor\n")
    w("Write the three factors of product t as matrices A_t[x][y] = u[3x+y], B_t[y][z] = v[3y+z], C_t[z][x] = w[3z+x]. For two "
      "products p and q, the traces tr(A_p B_b1 C_c1 A_q B_b2 C_c2) with {b1, b2} = {c1, c2} = {p, q} do not change under a change of "
      "basis, because the basis-change matrices cancel around the trace, and do not change under rescaling, because each product appears "
      "once in each slot. The cyclic shift and the transposition map this set of traces onto itself. The multiset of their nonzero "
      "values is therefore an invariant of the equivalence class.\n")
    w(f"On S(v) these traces were computed as Laurent polynomials in u and v ({s2['nonzero_traces_on_torus']} nonzero, "
      f"{s2['distinct_laurent_values']} distinct) and reduced on the curve by exact polynomial identities. With u = 2v - 1, the "
      f"nonzero values are 1 ({cf.get('1')} times), 2 ({cf.get('2')}), -1 ({cf.get('-1')}), -u ({cf.get('-u')}), -1/u ({cf.get('-1/u')}), "
      f"1/(2v) ({cf.get('1/(2v)')}), u/(2v) ({cf.get('u/(2v)')}), 2v/u ({cf.get('2v/u')}) and 2v ({cf.get('2v')}); {cf.get('0')} traces "
      f"vanish identically on the curve and none is left unmatched ({s2['unmatched']}). Writing s = u + 1/u = 4j - 2, the polynomial "
      f"with these roots is {poly}. A root other than "
      f"1 has multiplicity at least {cf['1/(2v)']} only if it is a root of X^2 - X + 1/(4j): the quadratic X^2 + sX + 1 has a double "
      f"root only at -1 (s = 2) and X^2 - 4jX + 4j only at 2 (j = 1), so the factors for 2 and -1 together with the two quadratics give "
      f"any other number multiplicity at most {bound}, and 1 is never a root of X^2 - X + 1/(4j). The multiset therefore determines "
      f"X^2 - X + 1/(4j) and hence j. Equivalent members have equal j.\n")
    w(f"For the converse, the {s3['maps_tested']:,} maps built from the six slot permutations and three permutation matrices were applied to R; "
      f"{len(s3['pattern_automorphisms'])} of them preserve its support pattern, the identity and the map g that sends (A, B, C) to "
      f"(B^T, A^T, C^T) and then permutes the three bases by {', '.join(s3['g'][1:])}. For g the element tau(v) of rescalings and diagonal changes of basis with "
      f"g S(v) = tau(v) S(v / (2v - 1)) was solved exactly: its entries are signed powers of 2 times monomials in u and v, found by "
      f"solving the integer systems for the exponents of u, of v and of 2 and the system for the signs over F_2. The identity holds "
      f"coefficient by coefficient as an identity of monomials, so for every v; it was also evaluated exactly at v = "
      f"{', '.join(c['v'] for c in s3['spot_checks'])}, where it holds in {sum(c['identity_holds'] for c in s3['spot_checks'])} of {len(s3['spot_checks'])} cases. Since j(v) = j(v') "
      f"has exactly the solutions v' = v and v' = v / (2v - 1), the classes on the curve are in bijection with the values of j. The "
      f"only fixed point of v -> v / (2v - 1) is v = 1, so R is the only member whose class meets the curve once.\n")
    w("## 4. Explicit new schemes\n")
    w(f"For each class with v = p/q, |p| and |q| at most {family138.PQ_MAX}, both members v and v/(2v - 1) were brought to small coefficients by "
      "rescaling and diagonal changes of basis (an integer program for each prime that minimises the sum of the absolute "
      "valuations), and the twenty classes with the smallest height were kept. The height is the largest absolute numerator or "
      "denominator. R itself reduces to height 2 in this way (`R_rescaled_height2.json`).\n")
    w("| file | v | j | height | support | rank | valid | no zero factor |\n|---|---|---|---|---|---|---|---|")
    for m in mem:
        w(f"| `{m['name']}.json` | {m['v']} | {m['j']} | {m['height']} | {m['support']} | {m['rank']} | {m['valid_exact']} | {m['all_products_nonzero']} |")
    w("")
    w(f"The complete equivalence test of the re-verification (gl_full_test.complete_test) was run as an independent check. Its two "
      f"controls, S(1/4) against A and S(-1/2) against B, both returned {ctrl[0]['verdict'] if len({c['verdict'] for c in ctrl}) == 1 else ', '.join(c['verdict'] for c in ctrl)}. On the {len(pairs)} pairs "
      f"among R, A and the twenty schemes it returned {verdicts.get('inequivalent', 0)} inequivalent, as the invariant j requires, at "
      f"about {sum(e.get('seconds', 0) for e in pairs) / max(1, len(pairs)):.1f} s per pair.\n")
    w("## 5. Searches for other schemes of support at most 138\n")
    f138 = dg["family138"]
    w(f"Degeneration. A path along the family with all coefficients finite and some tending to zero would end in a scheme of "
      f"smaller support. Up to a positive factor the valuations of (u, v) along such a path are (0, 0), (0, 1), (1, 0) or (-1, -1), "
      f"for v tending to an ordinary value, to 0, to 1/2 or to infinity. The linear program over rescalings and diagonal changes of "
      f"basis found at most {abs(f138['v_to_generic_value']['max_vanishing']):g} vanishing coefficients in the first case and no feasible "
      f"point in the other three (status {f138['v_to_0']['lp_status']}, {f138['v_to_1/2']['lp_status']}, "
      f"{f138['v_to_infinity']['lp_status']}: some coefficient has to grow). For the four classes of support 139 "
      f"({', '.join(dg['support139'])}) the schemes with the same pattern form a torus of dimension "
      f"{', '.join(str(x['torus_dim']) for x in dg['support139'].values())} with no three-term cell, {' or '.join(map(str, extra))} dimensions beyond the "
      f"{', '.join(str(x['trivial_rank']) for x in dg['support139'].values())} of the trivial moves, and the same program found at most "
      f"{abs(max(x['max_vanishing'] for x in dg['support139'].values())):g} vanishing coefficients in each.\n")
    sp = dg["special_points"]
    w(f"Special points. On R's pattern, {sp['same_support_pairs_with_two_or_more_entries']} pairs of factors in the same slot share a "
      f"support of two or more entries, so no factor pair becomes proportional at a special value of v. The only proportional pairs "
      f"are {len(sp['single_entry_pairs'])} pairs of single-entry factors, proportional for every v. Every member therefore has the "
      f"same proportional factor pairs as R, and no value of v opens a flip that R lacks.\n")
    ring = f"Z[1/{reduce(lambda x, y: x * y, pr, 1)}]"
    w(f"Flip components over {ring}. Of the {len(mem)} new schemes, {len(starts6)} have coefficients in {ring}. The Phase 8 program bfsdy.exe enumerated the flip component of each, and of R, on the grid with "
      f"denominator {den} and numerators of absolute value at most {capn} (coefficients of absolute value at most {capn // den}, as in "
      f"the Phase 8 runs over Z[1/8]), with the multipliers {', '.join(mults[:-1])} and {mults[-1]}, at increasing support caps.\n")
    w("| start | cap | states | closed | support histogram |\n|---|---|---|---|---|")
    for d in sorted(ladder, key=lambda d: (d["start"], d["cap"])):
        closed = "yes" if "CLOSED" in d["summary"] else "no (state limit)"
        w(f"| {d['start']} | {d['cap']} | {d['states']} | {closed} | {d['histogram'].replace('support histogram: ', '')} |")
    w("")
    n138 = Counter(d["histogram"].split("138:")[1].split()[0] if "138:" in d["histogram"] else "0" for d in ladder)
    w(f"In {n138.get('1', 0)} of {len(ladder)} runs the states reached include exactly one scheme of support 138, the start, and no "
      f"run reached a support below 138. The program identifies states by a hash, which the Lean re-implementation of Phase 8 found "
      f"is computed with 32-bit arithmetic on Windows; a collision could merge two states and lower a count, but cannot create a "
      f"scheme. A run marked as not closed stopped at the state limit of {bfs6_runner.MAXS:,} and is not exhaustive.\n")
    w("## 6. What this changes\n")
    w("The Phase 8 statement that there are three exact schemes of support 138, forming two classes up to symmetry, holds for "
      "coefficients in Z[1/2] and is the dyadic part of this result: the dyadic points of the curve are v = 1, 1/4 and -1/2. Over Q "
      "the count of classes is infinite. All of them have R's support pattern up to the symmetries, and no scheme of support 138 "
      "with a different pattern is known to the campaign. None has support below 138, so the hill score of the campaign is unchanged.\n")
    w("## 7. Files\n")
    w("`family138.py` derives the family from R and writes `results/family.json` (exponents of every coefficient), "
      "`results/members/*.json` (the twenty schemes and R at height 2), `results/verify.json` and `results/equivalence.json`. "
      "`classify138.py` writes `results/classification.json` (saturation, closed form of the invariant, automorphism and tau). "
      "`degenerate138.py` writes `results/degeneration.json`. `bfs6_runner.py` writes `bfs6/results.jsonl`. `flipq.py` is a "
      "slower search over Q with cancellation multipliers, used only for a timing test. This report is generated by "
      "`make_report138.py`.\n")
    open(os.path.join(HERE, "RESULT_phase9_more138.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print(len(out))


if __name__ == "__main__":
    main()
