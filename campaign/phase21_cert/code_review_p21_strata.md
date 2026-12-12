# Code review of ledger entry 643 (P21.strata) and of stratum 38's statement

The code reviewer reviewed the draft entry P21.strata, the derivation script s38stmt.py and its output, and the statement of stratum 38 that PREREG_phase21.md Section 7 calls for (Phase 20 Section 7's conditions with E21_P20's rows added). The review was static; the operator ran the script on the node and compared the E21_P20 set-file digest with ledger entry 642.

## Revision 1 (verdict CHANGES, 12 December 2026)

L1 (should). The clause on the 19 Phase 21 rows lacked the registered qualification of a checked closure (what the proof shows, the trusted code, the tools) and sat under the opening on second-solver checks, although these were the sets whose second-solver check timed out. Fixed: stmt21's tier wording, the tools, and the sentence that the proof replaces the timed-out second-solver check.

L2 (should). The re-check of the 7 cegar-class closures was described with the audit's term (pattern formula) and could read as lifting the flag. Fixed: the formula was rebuilt by Phase 21's code from the Phase 20 row with its core clauses and without a cegar rerun, and has a checked proof; the cores rest on the cegar step, so the class remains unchecked.

L3 (should). The entry did not record Phase 20's programme rule. Fixed: config.programme_rule_phase20 records met false (8 cegar-class closures in S37 and S38), and the notes state the six-product result in Phase 20 Section 7's tiered form with its flags.

L4 (should). The notes attached the 2 % audit to all one-solver UNSAT answers. Fixed: the audit covers Phase 21's own UNSAT rows (69 selected, 69 checked, no discrepancy); the UNSAT rows of Q3 and Phases 16 to 20 were not audited.

L5 (nit). The script joined E21_P20 without clause digests, did not record the conditions, and had a fallback for the unchecked class. Fixed: the decisions are cited from the report's digest-checked join, the conditions are recorded, the script's and output's SHA-256 are given, and the fallback was removed (output unchanged).

L6 (nit). The statement named Phase 17's rows, which stratum 38 does not use, and gave no digest for the 19 sets. Fixed: Phases 20 and 21 with their code digests, and the E21_P20 set-file SHA-256.

L7 (nit). Coverage of all freed sextuples was not shown. Fixed: config.coverage gives 50,601 representatives for strata 27 to 42, equal to the number of orbit representatives of freed sextuples, with support sums from 27 to 42.

## Revision 2 (verdict APPROVE, 12 December 2026)

All of L1 to L7 verified as resolved. L8 (nit): the parenthetical on Phase 21's statements of strata 39 to 42 could read as if every row were certified; it now says that their Phase 21 ALL_REFUTED rows have checked proofs, that UNSAT rows are one-solver answers, and that Phase 21's were audited. Applied before the merge.

## Correction entry 644 (12 December 2026)

After the final review of the paper, Reviewer C noted that Phase 20's time rule had not been applied to Phase 21's own rows. A read-only tally (classes21.py) found 6 of E21_P20's 19 rows and 269 ALL_REFUTED and 97 UNSAT rows of strata 39 to 42 with a cegar time above 6,000 s. The code reviewer's verdict on the first draft, a note, was CHANGES: N1, the UNSAT rows use no cores, so they are not like the flagged closures (confirmed by unsatcores21.py: 3,862 Phase 21 UNSAT rows, none with cores); N2, stratum 38's flag must count the 6 E21_P20 rows, as a correction of entry 643 rather than a note; N3, the 13 UNSAT rows with more than 3,600 s after the cegar step fall in the second-solver class, which V20 checked. The second draft, entry 644 (P21.strata.correction1), applied all three and was approved. Stratum 38's statement now names 7 cegar-class sets of Phase 20 and 6 rows of Phase 21; Phase 20's programme rule stays not met, for 14 rows of the unchecked cegar class in S37 and S38.
