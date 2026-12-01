"""reverification/rectify/apply_corrections.py

Applies the corrections of 1 and 2 November 2026 to the documents of the study.  Two kinds of document are treated
differently.

Publication documents (the paper, its long form, the chapters it was assembled from, the blog and the release README)
state results, so their wrong statements are rewritten and a new Section 16 reports the re-verification.

Campaign records (the REPORT, the phase-8 result, the summary of all efforts, the campaign README and the blog part on
phase 8) are dated records of what was concluded at the time, so their text is kept and a dated correction note is
inserted after each affected passage, or appended to the affected table cell.

Every replacement is an exact string that must occur the stated number of times in each file it is applied to; the
script stops otherwise.  It writes corrections_log.json with the SHA-256 of every file before and after.

Usage:  python apply_corrections.py [--dry-run]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
ART = os.path.join(PROJ, "artifacts")
ARCH = os.path.join(PROJ, "campaign", "archive_work", "mm3x3_campaign_archive")

ERR = "ERRATA.md"

# ---------------------------------------------------------------------------------------------------------------------
# Publication documents: rewrites.  Each entry: (label, old, new).  Applied to every publication file containing `old`.
# ---------------------------------------------------------------------------------------------------------------------
PUB_PAIRS = [
    ("title-12", "the three 138s and their isolation", "the support-138 schemes and their isolation"),
    ("abstract-138",
     "A complete enumeration of all schemes with the 138's zero pattern and coefficients that are signed powers of two up "
     "to 2^8 finds exactly three schemes, which are pairwise inequivalent under every basis change we tested; two of them "
     "had been produced in Phase 5 and filed as copies of the first.",
     "A complete enumeration of all schemes with the 138's zero pattern whose coefficients are signed powers of two finds "
     "exactly three schemes, for every bound on the exponents; two of them had been produced in Phase 5 and filed as "
     "copies of the first. These two are one scheme under a symmetry of the problem that our tests had not covered, so "
     "the pattern carries two schemes up to symmetry, and these two are inequivalent under the full symmetry group "
     "(Section 16)."),
    ("abstract-lean",
     "The paper describes every experiment with the reason it was tried,",
     "A later re-verification in the Lean 4 proof assistant (Section 16) checked the main claims in its kernel or with "
     "verified proof checkers and corrected two errors: the three exact support-138 schemes are two up to symmetry, and "
     "the file distributed as Smirnov's 139 holds a different support-139 scheme.\n\nThe paper describes every experiment "
     "with the reason it was tried,"),
    ("toc-16", "| 15 | Reproducibility |\n", "| 15 | Reproducibility |\n| 16 | Re-verification and corrections |\n"),
    ("overview-16", "and Section 15 explains how to reproduce them.",
     "and Section 15 explains how to reproduce them. Section 16 reports the re-verification of the study in Lean 4 and "
     "the corrections it produced."),
    ("intro-138",
     "There are three exact ones: scheme R and two siblings with coefficients in Z[1/2], the ring of rational numbers "
     "whose denominators are powers of 2. We call the siblings schemes A and B; they were found in Phase 5 and recognised "
     "as distinct in Phase 8. The three are inequivalent under every gauge we tested, they are one scheme modulo 3, and "
     "the count found nothing else on their support pattern with coefficients",
     "There are three exact files but two schemes up to symmetry: scheme R, and a scheme with coefficients in Z[1/2], "
     "the ring of rational numbers whose denominators are powers of 2, that Phase 5 produced twice, as the files A and B. "
     "Phase 8 counted A and B as two schemes; the re-verification of 1 and 2 November 2026 found a symmetry of the problem "
     "that carries A onto B and showed that R is not equivalent to A under the full symmetry group (Section 16). The two "
     "schemes are one scheme modulo 3, and the count found nothing else on their support pattern with coefficients"),
    ("s12-table", "The table shows that the exact files hold three different schemes.",
     "The table shows that the exact files hold three different sets of products."),
    ("s12-answer",
     "The answer is three exact 138s, R, A and B, pairwise inequivalent under every gauge tested below, and one scheme "
     "modulo 3.",
     "Phase 8 concluded that there are three exact 138s, R, A and B, pairwise inequivalent under every gauge tested "
     "below, and one scheme modulo 3. The conclusion about A and B is wrong. The monomial test with slot permutations was "
     "run only against R, and A was compared with B only under changes of basis that keep their common mod-3 pairing of "
     "products. A slot permutation followed by permutation and diagonal matrices, which pairs the products differently, "
     "carries A onto B product for product; the Lean re-verification checked this in the kernel (theorem A_equiv_B). The "
     "corrected count is two exact 138s up to symmetry, R and A, with B a copy of A. R and A are inequivalent under the "
     "full symmetry group (Section 16), and all three files are one scheme modulo 3."),
    ("s12-reading",
     "The support-138 schemes we know are R and its two dyadic siblings A and B. All three have the same mod-3 image,",
     "The support-138 schemes we know are R and the dyadic scheme A, of which the file B holds a copy under a symmetry of "
     "the problem. All three files have the same mod-3 image,"),
    ("s13-phase8",
     "so a gauge inducing a different correspondence is not excluded.",
     "so a gauge inducing a different correspondence is not excluded. The re-verification of 1 November 2026 showed that "
     "the problem was larger than a missing caveat: A and B are the same scheme under a symmetry that pairs their products "
     "differently from their common mod-3 image, exactly the case that the caveat left open (a slot permutation followed "
     "by permutation and diagonal matrices), so the count of three was wrong and the correct count is two. It also showed that the file smirnov139_solution.json, listed in the handover as Smirnov's "
     "139, holds the Lane A scheme, a different support-139 class, while smirnov.txt is Smirnov's published scheme. No "
     "computed result used the mislabelled file, but the submission archive and the recommendation to submit Smirnov's "
     "139 from it did (Section 16)."),
    ("glossary-138",
     "Three exact schemes of support 138 are known: R and its two dyadic siblings A and B. They have the same support "
     "pattern and the same reduction modulo 3, so they are one scheme modulo 3. They are pairwise inequivalent under every "
     "gauge we tested; a gauge that induces a different correspondence between products is not excluded by the test "
     "(results/RESULT_phase8.md).",
     "Two exact schemes of support 138 are known up to symmetry: R and the dyadic scheme A. A third file, B, holds a copy "
     "of A under a symmetry of the problem. R, A and B have the same support pattern and the same reduction modulo 3, so "
     "they are one scheme modulo 3. R and A are inequivalent under the full symmetry group, over the rationals and every "
     "extension field (Section 16)."),
    ("glossary-dyadic", "and on this pattern only these three points of the families are dyadic.",
     "and on this pattern only these three points of the families are dyadic, for every bound on the exponents "
     "(Section 16)."),
    ("conclusion-138",
     "The sparsest schemes we know are the three exact 138s, R, A and B, which are one scheme modulo 3,",
     "The sparsest schemes we know are two exact 138s up to symmetry, R and A (the file B holds a copy of A), which are "
     "one scheme modulo 3,"),
    ("repro-files", "the three support-138 schemes were in addition checked",
     "the three support-138 files were in addition checked"),
    ("status-files",
     "The three support-138 schemes are provided in the benchmark's JSON format (data/schemes/best138_solution.json, "
     "s138_variantA_solution.json and s138_variantB_solution.json) and pass its format rules.",
     "The three support-138 files are provided in the benchmark's JSON format (data/schemes/best138_solution.json, "
     "s138_variantA_solution.json and s138_variantB_solution.json) and pass its format rules; they hold two schemes up to "
     "symmetry, since B is a copy of A."),
    ("handover-table", "| data/smirnov139_solution.json (Smirnov's 139) |",
     "| data/smirnov139_solution.json (labelled Smirnov's 139; it holds the Lane A scheme, Section 16) |"),
    ("bundle-3.1.2", "and Smirnov's 139 (smirnov139_solution.json) as exact rational solutions;",
     "and a support-139 scheme labelled as Smirnov's (smirnov139_solution.json) as exact rational solutions (the "
     "re-verification showed that this file holds the Lane A scheme; Smirnov's scheme is the one in smirnov.txt, "
     "Section 16);"),
    ("submission-files",
     "The two submission files best138_solution.json and smirnov139_solution.json verified exactly,",
     "The two submission files best138_solution.json and smirnov139_solution.json (the latter holding the Lane A scheme, "
     "Section 16) verified exactly,"),
    ("walk5s-seeds", "| walk5s, core only, cap 137, seeds 30001 to 30033 | 0 of 33, best residual 1 |",
     "| walk5s, core only, cap 137, seeds 30001 to 30021, with 30001 to 30012 run twice | 0 of 33 runs, best residual 1 |"),
    ("m63-count", "m=4:31 neighbourhoods;", "m=4:32 neighbourhoods;"),
    ("guided-walks",
     "version 1 made 63 guided walks and version 2 made 41 guided walks, each of 20,000 steps, from Smirnov, Lane A and "
     "Laderman.",
     "version 1 made 63 guided walks and version 2 made 41 guided walks, each of at most 20,000 steps, from Smirnov, "
     "Lane A and Laderman; the walks from Laderman's scheme ended at step 0."),
    ("blog-files", "The archive holds the three support-138 schemes in the benchmark's own format",
     "The archive holds the three support-138 files in the benchmark's own format (they hold two schemes up to symmetry, "
     "as the errata explain)"),
    ("release-version", "Version 1.0, 30 October 2026.",
     "Version 1.1, 2 November 2026; it corrects version 1.0 of 30 October 2026 as listed in ERRATA.md."),
    ("release-files",
     "including the three support-138 schemes in the format of the public benchmark (best138_solution.json, "
     "s138_variantA_solution.json and s138_variantB_solution.json) and Smirnov's support-139 scheme.",
     "including the three support-138 files in the format of the public benchmark (best138_solution.json, "
     "s138_variantA_solution.json and s138_variantB_solution.json), which hold two schemes up to symmetry since B is a "
     "copy of A, and the support-139 file smirnov139_solution.json, which the inherited handover labelled as Smirnov's "
     "scheme but which holds the Lane A scheme; Smirnov's scheme is smirnov.txt (ERRATA.md)."),
    ("release-main",
     "and exactly three schemes share its zero pattern with coefficients that are signed powers of two up to 2^8, all of "
     "support 138 and pairwise inequivalent under every basis change tested.",
     "and exactly three schemes share its zero pattern with coefficients that are signed powers of two, for every bound "
     "on the exponents; two of them are the same scheme under a symmetry of the problem, so the pattern carries two "
     "schemes up to symmetry, and these are inequivalent under the full symmetry group."),
    ("release-contents",
     "README.md is this file. REPRODUCE.md explains",
     "README.md is this file. ERRATA.md lists the corrections of version 1.1 and where each was made. The directory "
     "verification holds the re-verification of 1 and 2 November 2026: the Lean 4 project with its results and the "
     "scripts and results of the further checks (verification/README.md). REPRODUCE.md explains"),
    ("cav-11.7",
     "A caveat remains: a mod-3 test cannot exclude equivalence over Q by a basis change whose denominators are divisible by 3.",
     "A mod-3 test alone cannot exclude equivalence over Q by a basis change whose denominators are divisible by 3; the complete "
     "test of Section 16.4 closes this gap, and the four classes are pairwise inequivalent over Q and over every extension field."),
    ("row-139-equiv",
     "The four support-139 classes are pairwise inequivalent under $GL_3(F_3)^3 \\rtimes S_3$; modulo 2 all four are Smirnov's F2 class | exact equivalence classification | 11, 12 |",
     "The four support-139 classes are pairwise inequivalent under $GL_3(F_3)^3 \\rtimes S_3$ and, by the complete test of Section 16.4, over Q and every extension field; modulo 2 all four are Smirnov's F2 class | exact equivalence classification | 11, 12, 16 |"),
    ("open-139",
     "whether they are equivalent under general basis changes is open; Section 11 returns to them as the four 139 classes.",
     "whether they are equivalent under general basis changes was open at that stage; Section 11 returns to them as the four 139 "
     "classes, and Section 16.4 shows that no basis change over any field relates them."),
    ("release-dates",
     "verification holds the re-verification of 1 and 2 November 2026:",
     "verification holds the re-verification of 1 to 3 November 2026:"),
    ("release-version-1.2",
     "Version 1.1, 2 November 2026; it corrects version 1.0 of 30 October 2026 as listed in ERRATA.",
     "Version 1.2, 3 November 2026; it corrects version 1.0 of 30 October 2026 and version 1.1 of 2 November 2026 as listed in ERRATA."),
    ("release-errata-versions",
     "ERRATA.md lists the corrections of version 1.1 and where each was made.",
     "ERRATA.md lists the corrections of versions 1.1 and 1.2 and where each was made."),
]

# Expected number of occurrences of each label in the two paper files (other publication files: whatever occurs).
PAPER_EXPECT = {"title-12": 3, "abstract-138": 1, "abstract-lean": 1, "toc-16": 1, "overview-16": 1, "intro-138": 1,
                "s12-table": 1, "s12-answer": 1, "s12-reading": 1, "s13-phase8": 1, "glossary-138": 1,
                "glossary-dyadic": 1, "conclusion-138": 1, "repro-files": 1, "status-files": 1, "handover-table": 1,
                "bundle-3.1.2": 1, "submission-files": 1, "walk5s-seeds": 1, "guided-walks": 1,
                "cav-11.7": 1, "row-139-equiv": 1, "open-139": 1}
PUB_FILES = ["PAPER.md", "PAPER_with_appendices.md", "ch01.md", "ch02.md", "ch06.md", "ch09.md", "ch10.md", "ch11.md", "ch12.md", "ch13.md",
             "BLOG.md", "RELEASE_README.md"]

# ---------------------------------------------------------------------------------------------------------------------
# Campaign records: dated notes.  (label, anchor, kind, text): kind "after_line" inserts a blockquote after the line that
# contains the anchor; kind "cell" appends text to the anchor (used inside table rows).
# ---------------------------------------------------------------------------------------------------------------------
NOTE_138 = ("> Correction (1 and 2 November 2026). A and B are not two schemes: a symmetry of the problem that pairs their "
            "products differently from their common mod-3 image, and so lies outside these tests (a slot permutation "
            "followed by permutation and diagonal changes of basis), carries A onto B product for product (kernel-checked, theorem Mm3x3.Equivalence.A_equiv_B in "
            "campaign/lean/mm3x3_lean_verification). The 138s in hand are two schemes up to symmetry, R and A, and R and A "
            "are inequivalent under the full symmetry group over the rationals and every extension field "
            "(reverification/gl_equivalence). On R's support pattern the dyadic schemes are exactly R, A and B for every "
            "bound on the exponents (reverification/dyadic). See " + ERR + ".")
NOTE_SUB = ("> Correction (1 and 2 November 2026). The folder mm3x3-submission-139-smirnov of the archive of 5 October "
            "holds the Lane A scheme, not Smirnov's: the file smirnov139_solution.json, labelled as Smirnov's 139 in the "
            "handover, is the Lane A scheme (Lean theorem smirnov_json_is_laneA). The corrected archive keeps that file "
            "under mm3x3-submission-139-laneA and adds Smirnov's published scheme under mm3x3-submission-139-smirnov. "
            "See " + ERR + ".")
REC_NOTES = {
    "README.md": [("readme-p8", "Nothing has been submitted yet; see `reports/REPORT.md` §7.6.", "after_line", NOTE_138)],
    "REPORT.md": [
        ("report-abstract", "Phase 8 (§17) counted the 138s", "after_line", NOTE_138),
        ("report-7.6", "1. **Submit to the hill.** Smirnov's 139", "after_line", NOTE_SUB),
        ("report-17", "- **Count.** Three exact 138s are in hand", "after_line", NOTE_138),
        ("report-S59", "3 exact 138s (R, A, B), inequivalent under the gauges tested; 2 gate outputs are gauge copies of R",
         "cell", " (corrected 1 November 2026: A and B are equivalent, so two schemes; see " + ERR + ")"),
        ("report-appB", "| `smirnov139_solution.json` | 23 | 139 | {-1, 1} | exact over Q",
         "cell", "; holds the Lane A scheme, not Smirnov's (see " + ERR + ")"),
    ],
    "RESULT_phase8.md": [
        ("p8-answer", "**Answer: three exact 138s (R, A, B), pairwise inequivalent under every gauge tested below, one "
                      "scheme mod 3.**", "after_line", NOTE_138),
        ("p8-reading", "the support-138 schemes we know are R and its two dyadic siblings A and B", "after_line",
         "> Correction (1 and 2 November 2026): two schemes up to symmetry, R and A, with B a copy of A; see " + ERR + "."),
    ],
    "ALL_EFFORTS_SUMMARY.md": [
        ("summary-S59", "three exact 138s (R, A, B), inequivalent under the gauges tested, one mod-3 scheme", "cell",
         " (corrected 1 November 2026: A and B are equivalent, so two schemes; see " + ERR + ")")],
    "14_phase8.md": [("blog-p8", "We started this phase by counting what we already had.", "after_line", NOTE_138)],
}
# Campaign copies of the records (besides the copy in artifacts/).
REC_COPIES = {
    "README.md": [os.path.join(ARCH, "README.md")],
    "REPORT.md": [os.path.join(ARCH, "reports", "REPORT.md")],
    "RESULT_phase8.md": [os.path.join(ARCH, "results", "RESULT_phase8.md"), os.path.join(ARCH, "phase8", "RESULT_phase8.md"),
                         os.path.join(PROJ, "campaign", "phase8", "RESULT_phase8.md")],
    "ALL_EFFORTS_SUMMARY.md": [os.path.join(ARCH, "results", "ALL_EFFORTS_SUMMARY.md")],
    "14_phase8.md": [os.path.join(ARCH, "blog", "14_phase8.md")],
}


# Notes of 3 November 2026 for discrepancies reported by the reviews (ERRATA.md, Section 5).
D3 = "3 November 2026"
REC_NOTES.update({
    "RESULT_phase3_trackP.md": [
        ("fccd2d22-cubes", "0 of the 6 cases were closed (all 511 cubes UNSAT)", "after_line",
         "> Correction (" + D3 + "). The parenthesis states the condition for closing a case, not a result: a case is closed only "
         "when all 511 of its cubes are UNSAT. In this phase 74 cubes ran (44 UNSAT, 30 TIMEOUT, none SAT; see the table of Part 2), "
         "so no case was closed.")],
    "RESULT_phase4_trackA.md": [
        ("5c541450-pairs", "Seventeen of the eighteen (type, τ-class) pairs were decided by a plain run", "after_line",
         "> Correction (" + D3 + "). Eighteen orbit types and two τ-classes give thirty-six (type, τ-class) pairs, as the table "
         "lists. Thirty-five were decided by a plain run and one, (12, 2, 0, 1) with τ-class 1, by the cube-and-conquer split. "
         "The conclusion that every S3 orbit type with f = 16 is excluded is unchanged.")],
    "RESULT_phase5_S1.md": [
        ("0c243d20-m63", "(83, 44, 31 neighbourhoods around Smirnov 139, every optimum > 138)", "cell",
         " [correction of " + D3 + ": method 63 ran 32 neighbourhoods, as the method table and status.json of "
         "m63_inc_smirnov_m4 record]")],
    "RESULT_phase5_S2.md": [
        ("e630f09a-m11", "139 exact in 8/8 seeds (Z[1/6]); histogram 139:8", "cell",
         " [note of " + D3 + ": this row was first written while seed 7 was running; the completed run "
         "(runs/m11_Z16/stdout.log) ended all 8 seeds at support 139 after 1,204 s]")],
    "RESULT_phase5_S3.md": [
        ("494f3850-plus94", "laneA 139/139 (+94)", "cell",
         " [note of " + D3 + ": the session's output printed +97 for Lane A; not re-derived]"),
        ("ff599f25-m87", "Method 87 shows that every one of 47 verified rank-23 schemes", "after_line",
         "> Correction (" + D3 + "). The tangent-space table of method 87 also contains the rank-27 schoolbook scheme, as an "
         "outlier; the 47 schemes counted here are those of rank 23."),
        ("a65f2df0-accounts", "7. **Deviations:** the machine was shared", "after_line",
         "> Correction (" + D3 + "). Items 3, 6 and 7 give counts that differ from the method table: 131 of 139 coordinates "
         "of Smirnov's 139 and 113 or more of Lane A's for 24b, where the table gives 139 of 139; 8 restarts for method 84, "
         "where the table gives 14; 193 restarts for method 91 at rank 22, where the table gives 194 (77 and 117). The paper "
         "follows the method table. None of these methods produced a candidate, so no conclusion changes.")],
    "RESULT_phase5_S4.md": [
        ("c3ba5d9a-hensel", "Denominator freedom (powers of 2) is already in hensel.py's rational reconstruction.", "after_line",
         "> Correction (" + D3 + "). hensel.py is not in this slice's folder or code bundle; the program is "
         "phase4/trackA/code/hensel.py (code/hensel.py of Phase 4 track A, and hpc/common/hensel.py in the shipped archive).")],
    "RESULT_phase5_S5.md": [
        ("d04d44e6-wall", "the slice's wall time was ~7.7 h.", "cell",
         " [note of " + D3 + ": the measured wall time is 7.3 h, as stated at the top of this report; the paper uses 7.3 h]")],
})
REC_NOTES["RESULT_phase8.md"].append(
    ("p8-bfs-reverified", "Over F₃ the capped component grows only from 952 to 968 states between caps 156 and 158.", "after_line",
     "> Re-verified (" + D3 + "). An independent implementation in compiled Lean (reverification/phase8_bfs in the repository) "
     "reproduces every count of the Z[1/2] table above and of the excursion ladder, counter by counter, and Smirnov's component at "
     "cap 144 of Phase 6. The runs dy138_cap138 to dy138_cap144 started from phase5/M5_dyadic/s138_exact.txt, which equals R row "
     "for row; schemes/s138_num8.txt holds eight times the coefficients of R and is rejected by the program."))
_RB = os.path.join(PROJ, "scratch", "release_build", "mm3x3_sparse_schemes_release")
_CP = os.path.join(PROJ, "campaign")
for _n, _rel in [("RESULT_phase3_trackP.md", ["phase3/trackP"]), ("RESULT_phase4_trackA.md", ["phase4/trackA"]),
                 ("RESULT_phase5_S1.md", ["phase5/S1_exact"]), ("RESULT_phase5_S2.md", ["phase5/S2_metaheuristics_physics"]),
                 ("RESULT_phase5_S3.md", ["phase5/S3_continuous_bounds"]), ("RESULT_phase5_S4.md", ["phase5/S4_algebra_combinatorics"]),
                 ("RESULT_phase5_S5.md", ["phase5/S5_ml_reformulations_process"])]:
    _rb = [os.path.join(_RB, "results", _n)] + [os.path.join(_RB, *r.replace("phase4/trackA", "phase4").split("/"), _n) for r in _rel if r.startswith("phase5")]
    REC_COPIES[_n] = [os.path.join(_CP, *r.split("/"), _n) for r in _rel] + _rb
REC_COPIES["RESULT_phase8.md"] = REC_COPIES.get("RESULT_phase8.md", []) + [os.path.join(_RB, "results", "RESULT_phase8.md"),
                                                                           os.path.join(_RB, "phase8", "RESULT_phase8.md")]


# The living campaign archive (campaign/archive_work/mm3x3_campaign_archive) receives the same notes.
for _n in ["RESULT_phase3_trackP.md", "RESULT_phase4_trackA.md", "RESULT_phase5_S1.md", "RESULT_phase5_S2.md", "RESULT_phase5_S3.md",
           "RESULT_phase5_S4.md", "RESULT_phase5_S5.md"]:
    for _r, _ds, _fs in os.walk(ARCH):
        if _n in _fs:
            REC_COPIES[_n].append(os.path.join(_r, _n))


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def apply_pub(path, section16, log, dry):
    t = open(path, encoding="utf-8").read()
    before = sha(path)
    counts = {}
    for label, old, new in PUB_PAIRS:
        if new in t:   # already applied (some replacements contain their original text)
            continue
        n = t.count(old)
        if n:
            counts[label] = n
            t = t.replace(old, new)
    name = os.path.basename(path)
    if name in ("PAPER.md", "PAPER_with_appendices.md"):
        newtext = {label: new for label, old, new in PUB_PAIRS}
        for label, n in PAPER_EXPECT.items():
            got = counts.get(label, 0)
            if got != n and not (got == 0 and newtext[label] in t):   # 0 is fine when the pair was applied before
                raise SystemExit(f"{name}: {label} occurs {got} times, expected {n}")
        h16 = "## 16. Re-verification and corrections"
        if h16 not in t:
            k = t.index("\n## References")
            t = t[:k] + "\n" + section16.rstrip() + "\n" + t[k:]
            counts["section16"] = 1
        else:   # replace the existing Section 16 by the current text of section16.md
            a = t.index(h16); b = t.index("\n## References", a)
            cur = t[a:b].rstrip() + "\n"
            if cur != section16.rstrip() + "\n":
                t = t[:a] + section16.rstrip() + "\n" + t[b:]
                counts["section16-updated"] = 1
    if not dry:
        open(path, "w", encoding="utf-8", newline="\n").write(t)
    log.append(dict(file=os.path.relpath(path, PROJ), kind="publication", replacements=counts, sha256_before=before,
                    sha256_after=sha(path) if not dry else None))


def apply_rec(path, notes, log, dry):
    t = open(path, encoding="utf-8").read()
    before = sha(path)
    done = {}
    for label, anchor, kind, text in notes:
        marker = f"<!-- correction {label} -->"
        if marker in t:
            done[label] = "already present"
            continue
        text = text + " " + marker
        n = t.count(anchor)
        if n != 1:
            done[label] = f"anchor found {n} times; not applied"
            continue
        if kind == "cell":
            t = t.replace(anchor, anchor + text)
        else:
            k = t.index(anchor)
            e = t.find("\n", k)
            e = len(t) if e < 0 else e
            t = t[:e] + "\n\n" + text + "\n" + t[e:]
        done[label] = "applied"
    if not dry:
        open(path, "w", encoding="utf-8", newline="\n").write(t)
    log.append(dict(file=os.path.relpath(path, PROJ), kind="record", notes=done, sha256_before=before,
                    sha256_after=sha(path) if not dry else None))


def main():
    dry = "--dry-run" in sys.argv
    section16 = open(os.path.join(HERE, "section16.md"), encoding="utf-8").read()
    log = []
    for f in PUB_FILES:
        apply_pub(os.path.join(ART, f), section16, log, dry)
    for name, notes in REC_NOTES.items():
        for p in [os.path.join(ART, name)] + REC_COPIES.get(name, []):
            if os.path.exists(p):
                apply_rec(p, notes, log, dry)
    json.dump(log, open(os.path.join(HERE, "corrections_log" + ("_dry" if dry else "") + ".json"), "w"), indent=1)
    for r in log:
        print(r["file"], r.get("replacements") or r.get("notes"))


if __name__ == "__main__":
    main()
