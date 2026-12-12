"""build_paper_v10.py -- assembles version 1.4 of the paper with Phases 13 to 21 (campaign mm3x3, 6 December 2026).

Usage: python build_paper_v10.py PAPER_v9.md SECTIONS_17_23.md SECTION_24.md SECTION_25.md EDITS.md OUT.md LOG.json
                                 [--date "6 December 2026"] [--version "1.4 (draft)"]
                                 [--extra EDITS_FINAL.md] [--variant complete|incomplete]

PAPER_v9.md is the version 1.3 paper built by build_paper_v9.py (Sections 1 to 16, then 17 Failures, 18 Discussion,
19 Reproducibility, 20 Re-verification, References); SECTIONS_17_23.md holds Sections 17 to 23 (Phases 13 to 19);
SECTION_24.md and SECTION_25.md hold Sections 24 and 25 (Phases 20 and 21), which may carry placeholders of the form
@@R20: what is needed@@ and @@R21: what is needed@@; EDITS.md is the list of proposed edits (edits_v2.md).

Steps: (1) the present Sections 17 to 20 become 26 to 29 (headings, 'Section' and 'Table' references and the Contents
table, as build_paper_v9.py did for its shift; '§' references point to reports/REPORT.md and are not changed); (2) Sections
17 to 25 are inserted before the new Section 26; their references to the later sections are already written as 26 to 29,
and the build checks that every reference in them resolves to a heading of the assembled paper; (3) the edits of EDITS.md
are applied by exact match: each current text must occur exactly once in the scope that the edit names, and a failed match
aborts the build with its edit number (exit code 2); then the edits of each --extra file (Edits F1, F2, ...; written
for the assembled numbering, so not shifted), those of the variant 'all' always and those of the variant 'complete' or
'incomplete' only when --variant names it, by the same exact match; texts that EDITS.md quotes are read from it (current texts in the
numbering of version 1.3, shifted as in step 1 before they are matched), and the texts of edits that EDITS.md describes
without quoting are written in OPS below, each marked with its source; (4) the Contents table is regenerated from the
section headings; (5) LOG.json records every change, the inputs and the output with their SHA-256.
The build counts the placeholders @@R20: ...@@ and @@R21: ...@@ that are left and fails on any other '@@' (exit code 3).
It is meant to be rerun when the placeholders are filled; it then warns about sentences that say that Phases 20 and 21
were running.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys

# a list of numbers is read only after the plural words; '§' refers to reports/REPORT.md, not to this paper, and is left alone
SPAN = re.compile(r"\b(Sections|Tables)( )(\d+(?:\.\d+)*(?:(?:, and |, | and | to | or )\d+(?:\.\d+)*)*)|\b(Section|Table)( )(\d+(?:\.\d+)*)")
LO, HI, D = 17, 20, 9          # Sections 17 to 20 of version 1.3 become 26 to 29


def shift(text, lo, hi, d, log=None, tag=""):
    def one(m):
        def num(n):
            parts = n.group(0).split("."); a = int(parts[0])
            if lo <= a <= hi:
                parts[0] = str(a + d)
            return ".".join(parts)
        w, sp, lst = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(4), m.group(5), m.group(6))
        new = w + sp + re.sub(r"\d+(?:\.\d+)*", num, lst)
        if log is not None and new != m.group(0):
            log.append(dict(kind="ref", where=tag, old=m.group(0), new=new))
        return new
    return SPAN.sub(one, text)


def shift_headings(text, lo, hi, d, log=None):
    def one(m):
        a = int(m.group(2))
        new = m.group(1) + (str(a + d) if lo <= a <= hi else m.group(2)) + m.group(3)
        if log is not None and new != m.group(0):
            log.append(dict(kind="heading", old=m.group(0), new=new))
        return new
    return re.sub(r"(?m)^(#{2,4} )(\d+)((?:\.\d+)*[. ])", one, text)


def sh(t):
    """A current text quoted from EDITS.md, in the numbering of version 1.3, moved to the numbering of this version."""
    return shift(t, LO, HI, D)


class EditError(Exception):
    pass


def norm(t):
    return t.replace("\r\n", "\n")


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- EDITS.md

def edit_para(E, n):
    m = re.search(r"(?ms)^Edit %d \(.*?(?=^Edit %d \(|\Z)" % (n, n + 1), E)
    if not m:
        raise EditError(f"Edit {n}: its paragraph was not found in the edits file")
    return m.group(0)


def quotes(E, n):
    return re.findall(r'"([^"]*)"', edit_para(E, n))


def Q(E, n, start, exact=False):
    """The one quotation of Edit n that begins with start (or, with exact=True, that equals it)."""
    qs = [q for q in quotes(E, n) if (q == start if exact else q.startswith(start))]
    if len(qs) != 1:
        raise EditError(f"Edit {n}: {len(qs)} quotations begin with {start[:60]!r}")
    return qs[0]


# ---------------------------------------------------------------- scopes and operations

def scope(P, key):
    """(start, end) of a scope. 'title' is the text before the Contents; otherwise key is the beginning of exactly one
    heading line, and the scope runs to the next heading of the same or a higher level."""
    if key == "title":
        return 0, P.index("\n## Contents")
    ms = [m for m in re.finditer(r"(?m)^(#{2,4}) (.*)$", P) if m.group(0).startswith(key)]
    if len(ms) != 1:
        raise EditError(f"scope {key!r}: {len(ms)} headings begin with it")
    lvl = len(ms[0].group(1))
    nx = re.compile(r"(?m)^#{2,%d} " % lvl).search(P, ms[0].end())
    return ms[0].start(), (nx.start() if nx else len(P))


def apply(P, op, log):
    s, e = scope(P, op["scope"])
    seg = P[s:e]
    cur = op["cur"]
    n = seg.count(cur)
    if n != 1:
        raise EditError(f"Edit {op['edit']}: the current text occurs {n} times in scope {op['scope']!r}: {cur[:100]!r}")
    i = seg.index(cur)
    if op["kind"] == "replace":
        j = i + len(cur)
    elif op["kind"] == "span":                       # from the current text to the end text, both included
        m = seg.count(op["end"])
        if m != 1 or seg.index(op["end"]) < i:
            raise EditError(f"Edit {op['edit']}: the end text occurs {m} times in scope {op['scope']!r} or before the start: {op['end'][:100]!r}")
        j = seg.index(op["end"]) + len(op["end"])
    else:
        raise EditError(f"Edit {op['edit']}: unknown kind {op['kind']}")
    old = seg[i:j]
    for must in op.get("contains", []):
        if must not in old:
            raise EditError(f"Edit {op['edit']}: the replaced text does not contain {must[:100]!r}")
    P = P[:s] + seg[:i] + op["new"] + seg[j:] + P[e:]
    log.append(dict(kind="edit", edit=op["edit"], scope=op["scope"], action=op["kind"], source=op["source"],
                    note=op.get("note", ""), old_sha256=sha(old), old=old, new=op["new"]))
    return P


def R(edit, sc, cur, new, source, note="", **kw):
    return dict(edit=edit, scope=sc, kind="replace", cur=cur, new=new, source=source, note=note, **kw)


def after(edit, sc, anchor, add, source, sep=" ", note=""):
    """Text added after an anchor: sep=' ' for a sentence, '\\n\\n' for a new paragraph, '\\n' for table rows."""
    return R(edit, sc, anchor, anchor + sep + add, source, note)


QE = "quoted in EDITS.md"
WB = "written for this build from the edit's description"
FX = "fix of the edit text"


def extra_ops(text, path, variant):
    """Edits of a final-build edits file (--extra). Each edit is a block

        **Edit F<n>.** <title>
        Scope: <heading beginning, or title>
        Variant: all | complete | incomplete

        Current:

        > <current text>

        New:

        > <new text>

    Edits of the variant 'all' are always applied; the others only when --variant names them. A file that holds
    variant edits needs --variant."""
    blocks = re.split(r"(?m)^(?=\*\*Edit F\d+\.\*\* )", text)
    out, variants = [], set()
    for b in blocks[1:]:
        m = re.match(r"\*\*Edit (F\d+)\.\*\* (.*)\nScope: (.*)\nVariant: (all|complete|incomplete)\n", b)
        if not m:
            raise EditError(f"{path}: malformed edit block: {b[:80]!r}")
        num, title, sc, var = m.groups()
        parts = re.split(r"(?m)^(Current:|New:)\s*$", b[m.end():])
        if len(parts) != 5 or parts[1] != "Current:" or parts[3] != "New:":
            raise EditError(f"Edit {num} ({path}): needs one Current: and one New: block")
        def quote(q):
            ls = [x for x in q.strip("\n").split("\n")]
            if not ls or not all(x.startswith(">") for x in ls):
                raise EditError(f"Edit {num} ({path}): a Current: or New: block holds a line that is not quoted")
            return "\n".join(x[2:] if x.startswith("> ") else x[1:] for x in ls)
        cur, new = quote(parts[2]), quote(parts[4])
        if var != "all":
            variants.add(var)
        if var in ("all", variant):
            scope_key = sc.strip()
            if re.match(r"#{2,4} \d+(\.\d+)*$", scope_key):
                scope_key += " "              # '### 27.1 ' does not match '### 27.10'"
            out.append(R(num, scope_key, cur, new, f"{path}, Edit {num}, variant {var}", note=title))
    if variants and variant is None:
        raise EditError(f"{path} holds edits for the variants {sorted(variants)}; give --variant")
    return out


def ops(E, a):
    """Every operation of Edits 1 and 3 to 15 (Edit 2, the Contents, is step 4). Current texts quoted in EDITS.md are
    shifted to the new numbering with sh(); new texts are in the new numbering already."""
    O = []
    # Edit 1: version line
    O.append(dict(edit=1, scope="title", kind="span", cur="Version 1.3, 24 November 2026;",
                  end="their completed questions are reported in Sections 15.5 and 27.6.",
                  contains=[sh(Q(E, 1, "Phases 13 to 16 were registered"))],
                  new=(f"Version {a.version}, {a.date}; it extends version 1.3 of 24 November 2026 by Phases 13 to 19 "
                       "(Sections 17 to 23); the corrections to earlier versions are listed in ERRATA.md. Computations ran from "
                       f"4 October to {a.date}: Phases 1 to 11 on one 8-core desktop computer, Phase 12 on a shared GPU node with "
                       "exact computations beside the walks, and Phases 13 to 19, from 20 to 28 November 2026, on the shared node "
                       "of Phase 12. The recount of Section 29.7 was made on 18 November 2026 from logged results. Phases 20 and 21 "
                       "were registered on 2 and 3 December 2026 and were running when this version was written (Sections 24 and 25)."),
                  source=WB, note="the whole version paragraph is replaced; it contained the sentence that Edit 1 deletes"))
    # Edit 3: abstract, second paragraph
    walk13 = sh(Q(E, 3, "In Phase 13 one more GPU walk"))
    O.append(R(3, "## Abstract", walk13, walk13.replace("(Section 27.6)", "(Section 17.7)"), QE))
    O.append(R(3, "## Abstract", Q(E, 3, "in any of the twelve phases"), Q(E, 3, "in any of the nineteen phases"), QE))
    # Edit 4: abstract, new paragraph after the third
    O.append(after(4, "## Abstract", "again without a scheme of support 138 or less (Section 16).",
                   Q(E, 4, "Phases 13 to 19 (20 to 28 November 2026)"), QE, sep="\n\n"))
    # Edit 5: abstract, Lean 4 sentence ('(Section 20)' became '(Section 29)' in step 1)
    O.append(R(5, "## Abstract", Q(E, 5, "predates Phase 12 and does not cover it"), "predates Phases 12 to 21 and does not cover them",
               FX, note="EDITS.md gives 'predates Phases 12 to 19'; Sections 24 and 25 (Phases 20 and 21) are now part of the paper"))
    # Edit 6: Section 1.4
    O.append(R(6, "### 1.4 ", "The work ran in twelve phases. The first eight ran between 4 and 28 October 2026; Phases 9 to 11 followed "
               "on 3 and 4 November 2026 and Phase 12 from 14 November 2026 to 21 November 2026 (Sections 13 to 16).",
               Q(E, 6, "The work ran in nineteen phases"), QE, note="the current text is the sentence named by EDITS.md with its list of dates"))
    O.append(after(6, "### 1.4 ", "it ran flip-graph walks on a GPU of a shared node, with exact computations beside them.",
                   Q(E, 6, "Phase 13 (20 to 26 November)"), QE))
    # Edit 7: Section 1.5
    O.append(R(7, "### 1.5 ", walk13, walk13.replace("(Section 27.6)", "(Section 17.7)"), QE))
    O.append(R(7, "### 1.5 ", Q(E, 7, "It happened twice", exact=True) + ":", Q(E, 7, "It happened twice in Phase 12") + ":", QE))
    O.append(after(7, "### 1.5 ", "7,214 of its 7,219 instances are UNSAT without certificate and 5 are undecided.",
                   Q(E, 7, "Phases 13 to 17 (Sections 17 to 21)"), QE, sep="\n\n"))
    # Edit 8: Table 2 and the sentence after it
    q8 = quotes(E, 8)
    if len(q8) != 14:
        raise EditError(f"Edit 8: 14 quotations expected, {len(q8)} found")
    O.append(R(8, "### 1.5 ", "two walks reached a known 138 modulo 3, none was recorded lower", q8[0], QE,
               note="the quoted new text replaces the clause of the GPU row that it rewrites"))
    O.append(R(8, "### 1.5 ", "a known scheme found again by a new route, twice;", q8[1] + ";", QE))
    rows = "\n".join(f"| {q8[k]} | {q8[k + 1]} | {q8[k + 2]} |" for k in (2, 5, 8, 11))
    O.append(after(8, "### 1.5 ", q8[1] + "; otherwise negative; the walks are samples |", rows, QE, sep="\n",
                   note="the four rows follow the GPU row"))
    O.append(after(8, "### 1.5 ", "and they are derived from a scheme whose origin is unresolved.",
                   "Phases 13 to 19 produced no new scheme.", WB))
    # Edit 9: Section 1.6
    O.append(after(9, "### 1.6 ", "the lifting of their states to exact schemes, and the exact computations run beside them.",
                   Q(E, 9, "Sections 17 to 21 cover Phases 13 to 17"), QE))
    # Edit 10: the references to old Section 18.6 for the Phase 13 walk (abstract and 1.5 under Edits 3 and 7; 15.10 here)
    O.append(R(10, "### 15.10 ", walk13, walk13.replace("(Section 27.6)", "(Section 17.7)"), QE))
    # Edit 11: Sections 15.5, 15.10, 16.2.3 and 16.6
    O.append(R(11, "### 15.5 ", "(ledger entries 580 and 581). The statement therefore stands as written;",
               "(ledger entries 580 and 581; Section 17.6). The statement therefore stands as written;", WB))
    O.append(R(11, "### 15.10 ", "and the complete statements of Table 15.2 hold for their inputs.",
               "and the complete statements of Table 15.2 hold for their inputs; later phases added the five-product statements "
               "of Section 18.6 and the library statements of Sections 18.7 and 19.5 to 19.7.", WB))
    O.append(after(11, "#### 16.2.3 ", "(ledger 559; entries 566 and 568 correct its wording).", Q(E, 11, "Phase 13 decided the five sets"), QE))
    O.append(R(11, "### 16.6 ", Q(E, 11, "caps of 146 and above are open"), Q(E, 11, "caps of 146 and above are covered"), QE))
    O.append(after(11, "### 16.6 ", "and not a proof about six-product neighbourhoods.",
                   "Phase 13 later decided the 5 open instances at the level of support patterns: none has an admissible pattern (Section 17.6).", WB))
    # Edit 12: Section 26
    O.append(R(12, "### 26.9 ", "the failures of Phases 9 to 12 are described in the last subsection without record counts.",
               "the failures of Phases 9 to 12 and of Phases 13 to 19 are described in the last two subsections without record counts.", WB,
               note="the recount from the records that EDITS.md asks for is not made: see the log entry 'edit12_recount'"))
    O.append(after(12, "### 26.10 ", "it does not replace checking each line against the run that produced it.",
                   "Phases 13 to 19 added three lessons. The sixth is that a statement about every pattern of a freed set must be checked "
                   "against the code that enumerates the patterns: way R14 of Phase 11 decided only the first admissible pattern of each "
                   "freed set, so the four-product statement of Section 15.5 rested on 4 of the 19 admissible patterns until Phase 13 refuted "
                   "the other 15 (Sections 17.6 and 17.9). The seventh is that the time limits built into an instrument decide which "
                   "statements can be completed. The second-solver limit of 3,600 s left 120 sets of Phase 16 undecided, and they were closed "
                   "only by a further phase at raised limits, whose closures the registered validation could not check (Sections 20.7 and "
                   "21.6); a registration should name the route by which such sets will be closed before the run starts. The eighth is that "
                   "a positive control predicted independently tests an instrument on its own question: the 1,554 solutions that a "
                   "combinatorial count predicted before B4 ran, and that B4 found pattern by pattern, are stronger evidence for the "
                   "instrument than a control on a related question (Section 19.6).", WB, sep="\n\n",
                   note="EDITS.md cites Section 19.5 for the 1,554 solutions; they are reported in Section 19.6 (B4)"))
    O.append(dict(edit=12, scope="## 26. ", kind="replace",
                  cur="and the registration also admits the reading under which Block 2 would have stopped (Section 16.3).\n\n",
                  new=("and the registration also admits the reading under which Block 2 would have stopped (Section 16.3).\n\n### 26.12 "
                       + Q(E, 12, "Failures in Phases 13 to 19") + "\n\n" + Q(E, 12, "The failure records of Phases 13 to 19") + "\n\n"),
                  source=QE, note="new subsection 26.12 at the end of Section 26"))
    # Edit 13: Section 27
    O.append(after(13, "### 27.1 ", "| exhaustive search over parity-admissible sub-patterns | 15 |", "\n".join([
        "| No scheme of rank at most 23 and support at most 137 over any field keeps the supports of any 18 of the 23 products of R or "
        "of the common pattern of the four support-139 classes; the five open instances of the mod-3 six-product sweep of Phase 12 "
        "are UNSAT | SAT on the admissibility conditions with every admissible pattern refuted by integer certificates, and core "
        "no-goods for the six sets closed in Phase 14; conditional on uncertified UNSAT answers of one solver, the R17 certificate "
        "code and the identification of core cells by construction | 17.8, 18.8 |",
        "| No scheme of rank at most 23 and support at most 137 over any field keeps the supports of any 20 or any 19 of the 23 products "
        "of any of the 142 library patterns, or of any 18 of the products of the 27 library patterns of support 139 to 141 | the same "
        "instrument, with the same conditions | 18.8, 19.8 |",
        "| Every scheme of rank at most 23 and support at most 138 over any field that keeps the supports of any 20 or any 19 of the 23 "
        "products of a library pattern has the support pattern of R | the same instrument at budget 138, with the same conditions and "
        "in addition the pattern solver and an exact re-check of every support-138 scheme | 19.8 |",
        "| With six freed products of R, no scheme of rank at most 23 and support at most 137 over any field keeps exactly the supports "
        "of the other 17 products when the freed products have total support at most 36 in R, or when they form a freed set of block T | "
        "the same instrument, with raised time limits in Phase 17 and the same conditions; for block T and the strata 35 and 36 partly "
        "through 120 closures whose class the registered validation could not check | 20.8, 21.7 |",
        r"| Every flip path through rank-23 schemes over $\mathbb{Z}_{(3)}$ from R stays at support 138 or above, and every such path "
        r"from Smirnov's scheme, Lane A, c235e or class D at 139 or above, at every support cap; the bound 138 holds over "
        r"$\mathbb{Z}_{(3)}$, $\mathbb{Z}_{(5)}$ or $\mathbb{Z}_{(7)}$ for R's exact variants and for 58 of the 62 support-138 classes "
        r"of Phase 10 | Theorem 18, a written proof reviewed but not machine-checked; its instances rest on exact enumerations of "
        r"mod-$p$ flip components by our programs | 22.6, 22.9 |",
        r"| Paths from R through 3-primitive schemes over $\mathbb{Z}_{(3)}$ with excursions through rank 24 (one plus move with unit "
        r"scalars, then at most 3 flips at rank 24 with rank-24 support at most 158, or at most 4 flips with support at most 154) "
        r"reach no rank-23 scheme of support below 138 and no rank-22 scheme; the bound 139 holds for the four support-139 schemes at "
        r"smaller depths and caps | Theorem 19, a written proof reviewed but not machine-checked; its instances rest on exact "
        r"enumerations of home sets by our programs | 23.6, 23.8 |"]), WB, sep="\n",
        note="the statements of Sections 17.8, 18.8, 19.8, 20.8 and 21.7 and the instances of Theorems 18 and 19 as rows of the table of statements over every field"))
    O.append(R(13, "### 27.2 ", walk13, walk13.replace("(Section 27.6)", "(Section 17.7)"), FX,
               note="the third walk is already named in Section 27.2; its reference moves to Section 17.7 because Edit 13 replaces the Phase 13 paragraph of Section 27.6"))
    O.append(after(13, "### 27.2 ", "because a plain greedy walk passed them too (Section 15.6).",
                   "The census of Phase 18 gives a picture of the same kind for flips over $\\mathbb{Z}_{(3)}$: the closed mod-3 flip "
                   "components of 7,706 collection schemes have minimum supports from 139 to 161, and none has minimum 140 or below 139 "
                   "(Section 22.8). The home sets of Phase 19 grew from R's flip component of 972 states to at most 3,056 states at the "
                   "registered rungs, with no state below 138, while those of the support-139 schemes reached 435,456 states (Section 23.6); "
                   "the registration attributed the large sizes to copies of whole components under support-preserving symmetries, which "
                   "was not tested (Section 23.8).", WB, sep="\n\n"))
    O.append(R(13, "### 27.3 ", "ran nine GPU units at the configuration of G02 (Section 27.6).",
               "ran nine GPU units at the configuration of G02 (Sections 17.6 and 17.7).", FX,
               note="reference to the Phase 13 paragraph of Section 27.6, which Edit 13 replaces"))
    O.append(after(13, "### 27.3 ", "ran nine GPU units at the configuration of G02 (Sections 17.6 and 17.7).",
                   "Phases 13 to 19 left further cases open. The 27 support-138 classes found in Phase 11 were not starts of Phases 18 and "
                   "19, which used only the 62 classes of Phase 10 (Sections 22.9 and 23.8). Not covered are the strata 37 to 42 of the "
                   "six-product rebuilds of the 138, which Phases 20 and 21 run (Sections 24 and 25); the six-product rebuilds of the "
                   "support-139 pattern beyond the sample of Q4 (Section 17.6); five freed products on the library patterns of support 142 "
                   "to 145, and five freed products at budget 138 (Section 19.8); the 1,825 collection schemes not run and the 3,497 "
                   "truncated in the census of Phase 18 (Section 22.8); Smirnov's component at $p$ = 7, which was truncated, and the four "
                   "support-138 classes without a statement in Phase 18 (Section 22.6); and plus moves with non-unit scalars, rank-24 "
                   "states that are not $p$-primitive, and excursions deeper or wider than the ladder of Phase 19 (Section 23.8).",
                   WB, sep="\n\n"))
    O.append(R(13, "### 27.4 ", "as did one walk of Phase 13 (Section 27.6).", "as did one walk of Phase 13 (Section 17.7).", FX,
               note="reference to the Phase 13 paragraph of Section 27.6, which Edit 13 replaces"))
    O.append(R(13, "### 27.4 ", "(Phase 13, Section 27.6).", "(Phase 13, Section 17.8).", FX,
               note="reference to the Phase 13 paragraph of Section 27.6, which Edit 13 replaces"))
    O.append(after(13, "### 27.4 ", "do not reach it from the 138 or from Smirnov's 139.",
                   "Phases 13 to 19 narrow the space further. In the coordinates of the 138, a scheme of rank at most 23 and support 137 "
                   "cannot keep the supports of 18 or more of the 23 products of the 138 or of the support-139 pattern, of 19 or more of "
                   "the products of any library pattern, or of 18 or more of the products of the 27 library patterns of support 139 to 141 "
                   "(Sections 17.8, 18.8 and 19.8), and it cannot be reached from the 138 by flips over $\\mathbb{Z}_{(3)}$ or by the "
                   "short excursions of Theorem 19. This holds subject to the conditions of Section 27.1 and within the scope of Sections "
                   "22.9 and 23.8: paths through 3-primitive schemes over $\\mathbb{Z}_{(3)}$ in R's mod-3 flip component, plus moves "
                   "with unit scalars, 3-primitive rank-24 states, and the registered depths and caps.", WB))
    O.append(after(13, "### 27.5 ", "whose sum has rank below the size of the subset (Section 14.5).",
                   "Every pattern-level question of Phases 13 to 17 included rank at most 22 within its budget, because freed products "
                   "may vanish (Section 18.8), and Theorems 18 and 19 exclude rank 22 along the paths they cover (Sections 22.9 and 23.8).", WB))
    O.append(R(13, "### 27.6 ", "(Section 16.2.4); higher caps are open.",
               "(Section 16.2.4), and since Phase 18 at every cap (Theorem 18, Section 22.9).", WB,
               note="the dyadic searches at caps of 146 and above are covered by Theorem 18"))
    O.append(dict(edit=13, scope="### 27.6 ", kind="span", cur="The mod-7 four-product sweep of the 138, which version 1.2 put first,",
                  end="First, therefore, the six open 7-product neighbourhoods.", new="First, the six open 7-product neighbourhoods.",
                  source=WB, note="the mod-7 four-product sweep is removed from the list"))
    O.append(dict(edit=13, scope="### 27.6 ", kind="span", cur="Third, a breadth-first search over Z[1/2] at caps of 146 and above,",
                  end="a closed component without the 138 would extend the negative answer of cap 145. Fourth, rank rigidity",
                  new="Third, rank rigidity", source=WB, note="the dyadic searches at caps of 146 and above are removed from the list"))
    O.append(R(13, "### 27.6 ", "Fifth, the count of $GL_3(F_3)^3", "Fourth, the count of $GL_3(F_3)^3", WB))
    O.append(R(13, "### 27.6 ", "Sixth, the rank-22 shadows", "Fifth, the rank-22 shadows", WB))
    O.append(after(13, "### 27.6 ", "and only the instance generation is missing.",
                   "The mod-7 four-product sweep and the dyadic searches at caps of 146 and above, which earlier versions recommended, "
                   "are no longer listed: the first is implied at the level of support patterns (ledger entries 580 and 581), and Theorem "
                   "18 covers the second at every cap (entries 625 and 632).", WB))
    O.append(dict(edit=13, scope="### 27.6 ", kind="span", cur="Work registered after Phase 12. Phase 13, registered on 20 November 2026",
                  end="It started computing on 24 November (entry 614) and was running when this version was written; its results are not part of this version.",
                  new=("Work registered after Phase 12 is reported in Sections 17 to 25. The computations it leaves open are these: the "
                       "strata 37 to 42 of the six-product rebuilds of the 138, which Phases 20 and 21 run (Sections 24 and 25); the open "
                       "rows of Q4, the six-product question for the support-139 pattern, which ended at its CPU cap as a sample (Section "
                       "17.6); the library patterns of support 142 to 145 with five freed products (Section 19.8); a global excursion "
                       "search with one visited set and no depth limit, and a canonical form reduced by the symmetries, which the "
                       "registration of Phase 19 names for a later phase (Section 23.10); and stage 2 and the re-check of the census of "
                       "Phase 18, which did not run because the phase reached its cap (Section 22.8)."),
                  source=FX, note="the four paragraphs on Phases 13 to 16 as running work are superseded by Sections 17 to 20; their place takes the list of remaining computations that Edit 13 asks for"))
    O.append(after(13, "### 27.7 ", "so their negative results are weak evidence (Section 15.6).",
                   "Phases 13 to 21 add three points of method. Certificate cores, by which one clause excludes every pattern that agrees "
                   "with a refuted pattern on the cells of its certificate, closed the sets at which Phase 13 had reached its cap of "
                   "enumerated patterns (Sections 18.2 and 18.6). A positive control predicted before the run, the 1,554 solutions of B4, "
                   "tested the instrument on its own question and budget (Section 19.8). And every phase from Phase 13 on was registered "
                   "before it ran, after review rounds whose findings and changes are kept in the review records (Sections 17.4, 18.5, "
                   "19.4, 20.4, 21.5, 22.5, 23.5, 24.6 and 25.8).", WB, sep="\n\n"))
    O.append(R(13, "### 27.8 ", "We searched, on one 8-core desktop in Phases 1 to 11 and on a shared GPU node in Phase 12, for",
               "We searched in nineteen phases, on one 8-core desktop in Phases 1 to 11 and on a shared node in Phases 12 to 19, for", WB))
    O.append(after(13, "### 27.8 ", "on the pattern of R and in known classes, and no walk was recorded below 138 (Section 16).",
                   "Phases 13 to 19 added statements over every field at the level of support patterns and two theorems on flip paths "
                   "modulo a prime (Sections 17 to 23), and they found no scheme of support at most 137 and no scheme of rank 22; Phases "
                   "20 and 21 were running when this version was written (Sections 24 and 25).", WB))
    # Edit 14: Section 28
    O.append(R(14, "### 28.1 ", "the phase directories for Phases 9 to 15)", "the phase directories for Phases 9 to 21)", WB))
    O.append(R(14, "### 28.1 ", "which also holds the entries of Phases 12 to 15,",
               "which also holds the entries of Phases 12 to 21 (entries 579 to 632 for Phases 13 to 19, apart from entries 594 and 595, "
               "which belong to Phase 12; entries 633 to 637 for Phases 20 and 21; and entry 638, which corrects the wording of entry 624),", WB,
               note="EDITS.md names entries 633 to 635 for Phases 20 and 21; entries 636 and 637 were appended since"))
    O.append(R(14, "### 28.1 ", "the Phase 13 directory (phase13_patterns), the Phase 14 directory (phase14_cores) and the Phase 15 directory (phase15_lib),",
               "the directories of Phases 13 to 19 under campaign (phase13_patterns, phase14_cores, phase15_lib, phase16_plan, phase16_r6, "
               "phase17_cores, phase17_closure, phase18_reduction and phase19_excursion), with the review records process/REVIEW_phase13.md "
               "to process/REVIEW_phase19.md and the registration of Phase 18 in its amended form (ledger entry 623), the directories of "
               "Phases 20 and 21 (phase20_strata and phase21_cert),", WB, note="the folders of Phases 20 and 21 are added, since Sections 24 and 25 cite them"))
    O.append(R(14, "### 28.1 ", "; for Phases 13 to 15 it is phase13_patterns, phase14_cores or phase15_lib.",
               "; for Phases 13 to 21 it is the directory named at the start of the phase's section.", WB))
    O.append(after(14, "### 28.5 ", "Appendices A to F are generated from these files by code/make_appendices.py.",
                   "Some records of Phases 13 to 19 stay on the node and are not in the archive: the state lists of Phase 18 unless they "
                   "are small, the home sets of Phase 19 except R's, the raw rehearsal files and the instrument copy of Phase 17, and the "
                   "JSON originals of the files that the repository holds as one-line JSON Lines copies (entries 617 to 620). The 'added' "
                   "field of a ledger entry is written by ledger.py with time.strftime in the local time of the workstation that merges "
                   "the fragment, which is India Standard Time (UTC+05:30); the field therefore records when the entry was merged, not "
                   "when it was written, and the paper uses the times marked Z in the entries.", WB, sep="\n\n"))
    # Edit 15: Section 29.6
    O.append(after(15, "### 29.6 ", "stand as reported in the earlier sections, with the evidence described there.",
                   "No result of Phases 12 to 21 was re-verified in Lean 4. The pattern-level statements of Phases 13 to 17 and 20 rest "
                   "on SAT answers without proof certificates; Phase 21 checks proofs of some of its formulas with lrat-check, not in "
                   "Lean 4 (Section 25); and Theorems 18 and 19 have written proofs that were reviewed but not checked in Lean 4 or any "
                   "other proof checker.", FX,
                   note="EDITS.md names Phases 12 to 19; Phases 20 and 21 are now part of the paper, and Phase 21 checks proofs with lrat-check"))
    return O


# ---------------------------------------------------------------- checks

def headings(P):
    return {m.group(2) for m in re.finditer(r"(?m)^(#{2,4}) (\d+(?:\.\d+)*)[. ]", P)}


def unresolved_refs(P, lo=0, hi=None):
    """'Section N' and 'Sections N, M' references whose number names no heading of the paper (references to the sections of
    other documents, such as a registration or reports/REPORT.md, are reported too and need reading)."""
    H = headings(P); out = []
    for m in SPAN.finditer(P, lo, hi if hi is not None else len(P)):
        w = m.group(1) or m.group(4); lst = m.group(3) or m.group(6)
        if not w.startswith("Section"):
            continue
        bad = [x for x in re.findall(r"\d+(?:\.\d+)*", lst) if x not in H]
        if bad:
            out.append(dict(at=m.start(), ref=m.group(0), missing=bad, context=P[max(0, m.start() - 70):m.end() + 20].replace("\n", " ")))
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("paper", "s17_23", "s24", "s25", "edits", "out", "log"):
        ap.add_argument(k)
    d = datetime.datetime.now(datetime.timezone.utc)
    ap.add_argument("--date", default=f"{d.day} {d.strftime('%B')} {d.year}")
    ap.add_argument("--version", default="1.4 (draft)")
    ap.add_argument("--extra", action="append", default=[], help="final-build edits file(s), applied after EDITS.md")
    ap.add_argument("--variant", choices=("complete", "incomplete"), default=None,
                    help="which variant edits of the --extra files to apply")
    a = ap.parse_args()
    raw = {k: open(getattr(a, k), encoding="utf-8").read() for k in ("paper", "s17_23", "s24", "s25", "edits")}
    P, S, S24, S25, E = (norm(raw[k]) for k in ("paper", "s17_23", "s24", "s25", "edits"))
    for n, x in enumerate(a.extra):
        raw[f"extra{n + 1}"] = open(x, encoding="utf-8").read()
    paths = {k: getattr(a, k) for k in ("paper", "s17_23", "s24", "s25", "edits")}
    paths.update({f"extra{n + 1}": x for n, x in enumerate(a.extra)})
    log = [dict(kind="inputs", files={k: dict(path=paths[k], sha256=sha(raw[k]), chars=len(raw[k])) for k in raw},
                date=a.date, version=a.version, variant=a.variant)]
    try:
        # (1) Sections 17 to 20 become 26 to 29
        assert P.count("\n## 17. Failures") == 1 and P.count("\n## 20. Re-verification") == 1, "the paper is not the version 1.3 layout"
        P = shift_headings(P, LO, HI, D, log)
        P = shift(P, LO, HI, D, log, "paper")
        # (2) the new sections
        new = []
        for name, t, nums in (("SECTIONS_17_23", S, range(17, 24)), ("SECTION_24", S24, [24]), ("SECTION_25", S25, [25])):
            got = [int(x) for x in re.findall(r"(?m)^## (\d+)\. ", t)]
            assert got == list(nums), f"{name}: sections {got}, expected {list(nums)}"
            assert t.lstrip().startswith(f"## {nums[0]}. "), f"{name}: text before its first heading"
            new.append(t.strip() + "\n\n")
        k = P.index("\n## 26. ") + 1
        P = P[:k] + "".join(new) + P[k:]
        lo, hi = k, k + sum(len(x) for x in new)
        log.append(dict(kind="insert", before="## 26.", chars=hi - lo, sections=list(range(17, 26))))
        bad = unresolved_refs(P, lo, hi)
        log.append(dict(kind="draft_refs", note="the inserted sections already use 26 to 29 for the later sections; none was moved",
                        refs_to_26_29=sum(1 for m in SPAN.finditer(P, lo, hi) for x in re.findall(r"\d+(?:\.\d+)*", m.group(3) or m.group(6))
                                          if 26 <= int(x.split(".")[0]) <= 29),
                        unresolved=bad))
        # (3) the edits
        for op in ops(E, a):
            P = apply(P, op, log)
        for n, x in enumerate(a.extra):
            xo = extra_ops(norm(raw[f"extra{n + 1}"]), x, a.variant)
            for op in xo:
                P = apply(P, op, log)
            log.append(dict(kind="extra", path=x, variant=a.variant, applied=[op["edit"] for op in xo]))
        log.append(dict(kind="edit12_recount", edit=12, applied=False,
                        note="Edit 12 asks that the counts of failure records in Section 26.9 be recomputed from the records. The counts "
                             "of Tables 26.1 and 26.2 cover the inherited work and Phases 1 to 8 and were computed from the records of "
                             "version 1.2; the records hold no failure records of Phases 13 to 19, so no count of those phases can be "
                             "computed, and the sentence of Section 26.9 now says that their failures are described without record counts."))
    except (EditError, AssertionError, ValueError) as e:
        print("BUILD FAILED: " + str(e), file=sys.stderr)
        with open(a.log, "w", encoding="utf-8", newline="\n") as f:
            json.dump(log + [dict(kind="failure", message=str(e))], f, indent=1)
        sys.exit(2)
    # (4) the Contents table, from the headings (Edit 2)
    ci = P.index("## Contents"); cj = P.index("\n## ", ci + 5)
    tops = re.findall(r"(?m)^## (\d+)\. (.*)$", P)
    assert [int(n) for n, _ in tops] == list(range(1, 30)), [n for n, _ in tops]
    C = "## Contents\n\n| Section | Title |\n|---|---|\n" + "".join(f"| {n} | {t} |\n" for n, t in tops) + "| Appendices A to F | in paper/appendices |\n"
    old = P[ci:cj]
    P = P[:ci] + C + P[cj:]
    log.append(dict(kind="edit", edit=2, scope="## Contents", action="regenerate", source=WB, old=old, new=C,
                    note="rows 1 to 29 from the section headings; EDITS.md shows rows 24 and 25 as 'Phase 20 (to be written)' and "
                         "'Phase 21 (to be written)', which now take the titles of Sections 24 and 25"))
    # (5) placeholders, references, output
    n20, n21 = P.count("@@R20: "), P.count("@@R21: ")
    wf = len(re.findall(r"@@R2[01]: [^@\n]+@@", P))
    if P.count("@@") != 2 * (n20 + n21) or wf != n20 + n21:
        print(f"BUILD FAILED: '@@' outside the placeholders @@R20: ...@@ and @@R21: ...@@ ({P.count('@@')} marks, {n20 + n21} placeholders, {wf} well formed)", file=sys.stderr)
        sys.exit(3)
    warn = []
    if n20 + n21 == 0:
        for m in re.finditer(r"[^.]*\bwere running when th(?:is|e) (?:version|text) was written[^.]*\.", P):
            warn.append(m.group(0).strip()[:200])
    unres = unresolved_refs(P)
    open(a.out, "w", encoding="utf-8", newline="\n").write(P)
    summary = dict(kind="summary", out_sha256=sha(P), chars=len(P), sections=[f"{n}. {t}" for n, t in tops],
                   heading_shifts=sum(1 for x in log if x["kind"] == "heading"), ref_shifts=sum(1 for x in log if x["kind"] == "ref"),
                   edit_operations=sum(1 for x in log if x["kind"] == "edit"),
                   edits=sorted({x["edit"] for x in log if x["kind"] == "edit"}, key=lambda e: (isinstance(e, str), int(str(e).lstrip("F")))),
                   placeholders=dict(R20=n20, R21=n21), unresolved_refs=len(unres), warnings=warn)
    log.append(dict(kind="unresolved_refs", refs=unres))
    log.append(summary)
    with open(a.log, "w", encoding="utf-8", newline="\n") as f:
        json.dump(log, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "sections"}))
    for w in warn:
        print("WARNING: no placeholders are left, but this sentence says that Phases 20 and 21 were running: " + w, file=sys.stderr)


if __name__ == "__main__":
    main()
