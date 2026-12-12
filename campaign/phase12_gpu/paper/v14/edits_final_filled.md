# Final-build edits for version 1.4 of the paper, after Phase 21

These edits are applied by build_paper_v10.py with the option --extra after the edits of edits_v2.md, to the assembled paper, so that their current texts are those of the assembled version (numbering 26 to 29 for the former Sections 17 to 20). Each edit names its scope (the beginning of a heading line, or 'title' for the text before the Contents) and a variant: 'all' edits are always applied, 'complete' edits only with --variant complete (the strata 27 to 42 all complete, no hit; the combined six-product statement holds), and 'incomplete' edits only with --variant incomplete; this filled copy for the final build keeps only the 'all' and 'complete' edits. fill_r21.py reports which variant the final records call for. The new texts hold R21 placeholders, each opening with an identifier in square brackets, that fill_r21.py fills from Phase 21's records before the build. Both variants assume that Phase 21 found no hit; a hit needs these texts rewritten.

**Edit F1.** Version line: Phases 13 to 21.
Scope: title
Variant: all

Current:

> it extends version 1.3 of 24 November 2026 by Phases 13 to 19 (Sections 17 to 23);

New:

> it extends version 1.3 of 24 November 2026 by Phases 13 to 21 (Sections 17 to 25);

**Edit F2.** Version line: the period of Phases 13 to 21.
Scope: title
Variant: all

Current:

> and Phases 13 to 19, from 20 to 28 November 2026, on the shared node of Phase 12.

New:

> and Phases 13 to 21, from 20 November to 12 December 2026, on the shared node of Phase 12.

**Edit F3.** Version line: Phases 20 and 21 ended.
Scope: title
Variant: all

Current:

> Phases 20 and 21 were registered on 2 and 3 December 2026 and were running when this version was written (Sections 24 and 25).

New:

> Phases 20 and 21 were registered on 2 and 3 December 2026; Phase 20 ended on 8 December 2026 and Phase 21 on 12 December 2026 (Sections 24 and 25).

**Edit F4.** Abstract: the count of phases.
Scope: ## Abstract
Variant: all

Current:

> in any of the nineteen phases reported here

New:

> in any of the twenty-one phases reported here

**Edit F5.** Abstract: Phases 20 and 21 in the paragraph on Phases 13 to 19.
Scope: ## Abstract
Variant: all

Current:

> Phases 13 to 19 (20 to 28 November 2026) ran on the shared node.

New:

> Phases 13 to 19 (20 to 28 November 2026) ran on the shared node, and Phases 20 and 21 (2 to 12 December 2026) ran the six-product rebuilds of the 138 at removed support 37 to 42 on the same node, Phase 21 with proofs that an independent checker verified for every set that it closed with cores.

**Edit F6.** Abstract: the six-product statement, all strata complete.
Scope: ## Abstract
Variant: complete

Current:

> and with six freed products of the 138, none keeps exactly the supports of the other 17 when the freed products have total support at most 36 in the 138 (for the strata 35 and 36 partly through closures that the registered validation could not check).

New:

> and with six freed products of the 138, none keeps exactly the supports of the other 17, whichever six products are freed (for the strata of removed support 35 to 38 partly through flagged rows, 14 of them in the strata 37 and 38 of a class that no validation checked, and from the stratum 38 on partly through checked proofs, some of whose cores come from steps of that same unchecked class).

**Edit F7.** Section 1.4: the count of phases.
Scope: ### 1.4
Variant: all

Current:

> The work ran in nineteen phases, and two more were running when this version was written.

New:

> The work ran in twenty-one phases.

**Edit F8.** Section 1.4: the dates of Phases 20 and 21.
Scope: ### 1.4
Variant: all

Current:

> Phase 12 from 14 to 21 November 2026, and Phases 13 to 19 from 20 to 28 November 2026 (Sections 13 to 23).

New:

> Phase 12 from 14 to 21 November 2026, Phases 13 to 19 from 20 to 28 November 2026, and Phases 20 and 21 from 2 to 12 December 2026 (Sections 13 to 25).

**Edit F9.** Section 1.4: what Phases 20 and 21 did, all strata complete.
Scope: ### 1.4
Variant: complete

Current:

> Phases 20 and 21 (Sections 24 and 25) continue the six-product rebuilds of the 138 at higher removed support and with checked proofs.

New:

> Phase 20 (2 to 8 December) decided the stratum 37 of the six-product rebuilds of the 138 and all but 19 sets of the stratum 38, and Phase 21 (3 to 12 December 2026) decided those 19 sets and the strata 39 to 42, with a proof checked by an independent checker for every set closed with cores (Sections 24 and 25).

**Edit F10.** Section 1.5: the six-product strata, all complete.
Scope: ### 1.5
Variant: complete

Current:

> and for six freed products of the 138 in every stratum of removed support 27 to 36;

New:

> and for six freed products of the 138 in every stratum of removed support 27 to 42, that is, for every freed sextuple (Sections 20, 21, 24 and 25);

**Edit F11.** Section 1.5: the closures of the strata 37 to 42.
Scope: ### 1.5
Variant: all

Current:

> the answer rests in part on 120 closures at raised time limits whose class the registered validation could not check (Section 21.6).

New:

> the answer rests in part on 120 closures at raised time limits whose class the registered validation could not check (Section 21.6), of which the 116 that belong to the second-solver class by recorded times lie in a class that Phase 20's validation later checked (1 of them also belongs to the unchecked cegar class, and 4 belong to neither class). Of the rows used in the strata 37 and 38, 14 are of the cegar class, 1 of Phase 17's closures at $s$ = 37, 7 of Phase 20's closures and 6 of Phase 21's rows at $s$ = 38, and no registered validation checked that class; the 8 closures have checked proofs of their rebuilt formulas and the 6 rows of Phase 21 checked proofs of their own, but these proofs do not check the cegar step that produced the cores, so the flags stand and Phase 20's programme rule is not met. In the strata 39 to 42, and for the last 19 sets of the stratum 38, every ALL_REFUTED row of Phase 21 has a proof of its core-closed formula that an independent checker verified (1,214 of the 1,606 ALL_REFUTED representatives of the strata 39 to 42; the other 392 are credited rows of Q3, with one-solver exhaustion and no proof), while the UNSAT rows and the ALL_REFUTED rows credited from Q3 rest on one solver's exhaustion, and of the UNSAT rows only a sample of about 2 percent of Phase 21's own, 69 rows, was audited, with no discrepancy. By Phase 20's time rule, applied to Phase 21's rows of the strata 39 to 42 as a read-only tally (entry 644), 269 of their ALL_REFUTED rows are of the cegar class and rest on that step as the flagged closures do, with their final step proved; 97 UNSAT rows also have a cegar time above 6,000 s but use no cores, so their answers are one-solver UNSAT answers, which the statements already name; and the 13 UNSAT rows with more than 3,600 s after the cegar step fall in the second-solver class, which V20 checked. The registered statements of the strata 39 to 42 stand as issued (Sections 24.9, 25.10 and 25.11).

**Edit F12.** Section 1.5, Table 2: the phases of the pattern-level statements.
Scope: ### 1.5
Variant: all

Current:

> | pattern-level rebuild statements over every field (Phases 13 to 17) |

New:

> | pattern-level rebuild statements over every field (Phases 13 to 17, 20 and 21) |

**Edit F13.** Section 16.5: the project owner.
Scope: ### 16.5
Variant: all

Current:

> with the user's approval, which was given

New:

> with the project owner's approval, which was given

**Edit F14.** Section 16.5: the project owner.
Scope: ### 16.5
Variant: all

Current:

> which lies outside the condition of the approval; the user was informed.

New:

> which lies outside the condition of the approval; the project owner was informed.

**Edit F15.** Section 23.10: Phases 20 and 21 in the past tense.
Scope: ### 23.10
Variant: all

Current:

> The two phases that were running when this text was written, Phase 20 (Section 24) and Phase 21 (Section 25), continue the rebuild side instead:

New:

> The next two phases, Phase 20 (Section 24) and Phase 21 (Section 25), continued the rebuild side instead:

**Edit F16.** Section 26.11: the project owner.
Scope: ### 26.11
Variant: all

Current:

> The duty and the choice of GPU were changed with the user's approval,

New:

> The duty and the choice of GPU were changed with the project owner's approval,

**Edit F17.** Section 27.1: the six-product row, all strata complete.
Scope: ### 27.1
Variant: complete

Current:

> keeps exactly the supports of the other 17 products when the freed products have total support at most 36 in R, or when they form a freed set of block T | the same instrument, with raised time limits in Phase 17 and the same conditions; for block T and the strata 35 and 36 partly through 120 closures whose class the registered validation could not check | 20.8, 21.7 |

New:

> keeps exactly the supports of the other 17 products, whichever six products of R are freed | the same instrument, with raised time limits from Phase 17 and the same conditions; for block T and the strata 35 and 36 partly through 120 closures whose class the registered validation could not check, of which the 116 that belong to the second-solver class by recorded times lie in a class that Phase 20's validation later checked (1 of them also belongs to the unchecked cegar class, and 4 belong to neither class), for the strata 37 and 38 partly through 14 flagged rows of the unchecked cegar class, 8 of them closures, and for the last 19 sets of the stratum 38 and Phase 21's ALL_REFUTED rows in the strata 39 to 42 through proofs of the core-closed formulas checked by an independent checker; UNSAT rows, and ALL_REFUTED rows closed without cores such as Q3's credited rows, rest on one solver's exhaustion in every stratum, and only a 2 percent sample of Phase 21's UNSAT rows was audited | 20.8, 21.7, 24.10, 25.11 |

**Edit F18.** Section 27.3: the strata 37 to 42, all complete.
Scope: ### 27.3
Variant: complete

Current:

> Not covered are the strata 37 to 42 of the six-product rebuilds of the 138, which Phases 20 and 21 run (Sections 24 and 25); the six-product rebuilds of the support-139 pattern

New:

> Not covered are the six-product rebuilds of the support-139 pattern

**Edit F19.** Section 27.6: the strata 37 to 42, all complete.
Scope: ### 27.6
Variant: complete

Current:

> the strata 37 to 42 of the six-product rebuilds of the 138, which Phases 20 and 21 run (Sections 24 and 25); the open rows of Q4,

New:

> the open rows of Q4,

**Edit F20.** Section 27.8: the count of phases.
Scope: ### 27.8
Variant: all

Current:

> We searched in nineteen phases, on one 8-core desktop in Phases 1 to 11 and on a shared node in Phases 12 to 19,

New:

> We searched in twenty-one phases, on one 8-core desktop in Phases 1 to 11 and on a shared node in Phases 12 to 21,

**Edit F21.** Section 27.8: the outcome of Phases 20 and 21, all strata complete.
Scope: ### 27.8
Variant: complete

Current:

> ; Phases 20 and 21 were running when this version was written (Sections 24 and 25).

New:

> ; Phases 20 and 21 completed the six-product rebuilds of the 138 for every removed support, with no hit, Phase 21's ALL_REFUTED rows with checked proofs and one-solver UNSAT rows, Q3's credited ALL_REFUTED rows without proofs, and 14 rows of the strata 37 and 38, 8 of them closures, flagged as of an unchecked class (Sections 24 and 25).

**Edit F22.** Section 28.1: the ledger entries of Phases 20 and 21.
Scope: ### 28.1
Variant: all

Current:

> entries 633 to 637 for Phases 20 and 21;

New:

> entries 633 to 637 and 639 to 644 for Phases 20 and 21;

**Edit F23.** Abstract: the second solver in Phases 14 to 20 only.
Scope: ## Abstract
Variant: all

Current:

> and re-solved every set closed with certificate cores,

New:

> and, in Phases 14 to 20, re-solved every set closed with certificate cores (in Phase 21 a proof verified by an independent checker takes its place),

**Edit F24.** Section 1.5: the phases of the pattern-level questions.
Scope: ### 1.5
Variant: all

Current:

> Phases 13 to 17 (Sections 17 to 21) asked,

New:

> Phases 13 to 17, 20 and 21 (Sections 17 to 21, 24 and 25) asked,

**Edit F25.** Section 1.5: the second solver in Phases 14 to 20 only.
Scope: ### 1.5
Variant: all

Current:

> and re-solved every set closed with cores, while credited rows

New:

> and, in Phases 14 to 20, re-solved every set closed with cores (in Phase 21 a checked proof takes its place), while credited rows

**Edit F26.** Section 27.4: Phases 13 to 21.
Scope: ### 27.4
Variant: all

Current:

> Phases 13 to 19 narrow the space further.

New:

> Phases 13 to 21 narrow the space further.

**Edit F27.** Section 27.4: the six-product result.
Scope: ### 27.4
Variant: all

Current:

> (Sections 17.8, 18.8 and 19.8)

New:

> (Sections 17.8, 18.8 and 19.8), nor, in the tiered form and with the flags of Section 25.11, exactly the supports of 17 of the products of the 138 (Sections 20.8, 21.7, 24.10 and 25.11)

**Edit F28.** Section 10.4.3: the generator.
Scope: #### 10.4.3
Variant: all

Current:

> the model's responses

New:

> the generator's responses
