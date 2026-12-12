# Phase 20 result: six-product rebuilds of R in strata 37 and 38, and the certificate pilot (2 to 8 December 2026)

Registration: `PREREG_phase20.md` (pinned, ledger entry 633). Results: ledger entries 634 (certificate pilot), 639
(P20.controls) and 640 (P20.strata). Report: `results/strata20_20261208T121628Z.json` (SHA-256 35983c79439aa860...), TC
report `results/tc20_20261202T183914Z.json`, log `driver20.log`, H sets `hsets20.json`. Driver from 09:51:57 UTC on 2
December to 12:16:37 UTC on 8 December. CPU 4,503.21 h of the cap of 8,000 (no amendment): E20_TC 22.97, E20_CAL 342.48,
E20_S37 1,456.12, E20_S38 2,601.77, rehearsal 50.78, pilot 29.09; no CPU of interrupted passes.

## Outcome

No hit (no SOLVED row of support at most 137), no disagreement, no invalid SOLVED row, no veto, no error, and every
folder clean. E20_TC: 9 of 9 SOLVED at support 138 on R's pattern. E20_CAL: 125 rows, 73 UNSAT, 45 ALL_REFUTED, 7
UNDECIDED. E20_S37: 5,255 rows, 4,956 UNSAT, 299 ALL_REFUTED. E20_S38: 4,612 rows, 4,185 UNSAT, 409 ALL_REFUTED, 18
UNDECIDED. Every undecided row ended at the second solver's time limit (XCORE_TIMEOUT 43,200 s). No block stopped at the
cap.

Run (`driver20.log`): every block ran in one pass, with return code 0 and no INTERRUPTED or ERROR row, so no resume pass
ran. E20_TC 09:52:05 to 18:39:14 UTC on 2 December (W 9); E20_CAL 18:39:19 UTC on 2 December to 21:36:10 UTC on 3
December (W 64); E20_S37 21:36:20 UTC on 3 December to 05:41:30 UTC on 5 December (gate: projection 2,107.8 CPU-h,
445.32 used, fits; decision gate: 0 undecided H37 sets); E20_S38 05:41:40 UTC on 5 December to 12:16:19 UTC on 8
December (gate: projection 2,526.5 CPU-h, 1,901.44 used, fits; decision gate: 1 undecided set, limit 25). No alert: free
memory 1,650 to 1,769 GiB at the hourly checks (alert below 200 GiB), at most 89 of our compute processes. Final report
written at 12:16:37 UTC, driver end at 12:16:37 UTC.

## Controls

TC passed. G20 decided 98 of its 104 sets (17 of 17 at s = 37, 15 of 17 at 38, 16 of 17 at 39, 16 of 18 at 40, 17 of 18
at 41 and 17 of 17 at 42), all 98 in agreement with their credited Q3 rows; the other 6 reached the second solver's time
limit, and G20 passed at every stratum. The 12 known-hard sets with a deciding C2_Q3 row agree with it (10 UNSAT, 2
ALL_REFUTED). H37: 4 UNSAT, 6 ALL_REFUTED. H38: 6 UNSAT, 4 ALL_REFUTED, 1 UNDECIDED ({3, 8, 9, 11, 16, 22},
second-solver time-out after 13.66 CPU-h; `hsets20.json`). V20 checked the second-solver class (34 rows: 30 of G20, 4 of
V1); the cegar class has 2 rows, both of V1, and stays unchecked. Phase 17's 120 closures by time class: 115
second-solver only, 1 both, 4 neither.

Certificate pilot (entry 634): passed. V1's 7 sets UNSAT with LRAT proofs verified by lrat-check, the 10 controls UNSAT
with verified proofs, the 3 satisfiable controls SAT, the DIMACS clauses equal to those of `second_solver` on every set;
29.09 CPU-h.

## Statements

Stratum 37 is complete over every field: 7,962 representatives (Q3 2,310, Phase 16 350, Phase 17 37, Phase 20 5,265;
7,450 UNSAT, 512 ALL_REFUTED). It uses 1 Phase 17 closure of the cegar class, which V20 could not check, and says so.
Statement (entry 640):

"no scheme of rank at most 23 (freed products may vanish) and support at most 137 over every field keeps exactly the
supports of the 17 products of R outside any freed sextuple whose supports in R sum to 37 (uncertified UNSAT answers of
one solver with the second-solver checks of PREREG_phase16.md Section 3; 2310 of the representatives rest on Phase 13
Q3's rows and instrument, 350 on Phase 16's rows, 37 on Phase 17's rows and 5265 on Phase 20's rows, the rows of Phases
17 and 20 obtained with the limits of PREREG_phase17.md Section 2 (XCORE_TIMEOUT 43200, CEGAR_TIME_LIMIT 42000, CERT_END
43000, CEGAR_TIMEOUT 43200 s; code SHA-256 d173a4bfecc0c979...); closed: 1 sets closed in Phase 17 of the cegar class by
recorded times, without an agreement check of that class in V20; list digest of Phase 20's closures
30246dd2da150d31...)"

Stratum 38 is not complete within Phase 20: of 6,475 representatives, 1,852 rest on Q3 and 4,604 on Phase 20 (5,887
UNSAT, 569 ALL_REFUTED); 19 have no deciding row (18 of E20_S38, 1 of H38), all at the second solver's time limit, and 7
of its Phase 20 closures are of the cegar class. No statement within Phase 20. The 19 sets: {3, 5, 8, 13, 16, 20}, {3,
6, 14, 16, 20, 22}, {3, 8, 9, 11, 14, 20}, {3, 8, 9, 11, 14, 22}, {3, 8, 9, 11, 16, 20}, {3, 8, 9, 11, 16, 22}, {3, 8,
9, 13, 18, 20}, {3, 8, 11, 14, 16, 20}, {3, 8, 11, 16, 19, 22}, {3, 8, 13, 16, 18, 20}, {3, 8, 13, 16, 20, 22}, {3, 8,
13, 18, 19, 20}, {3, 9, 11, 16, 18, 20}, {3, 11, 14, 16, 18, 22}, {6, 8, 9, 18, 19, 20}, {6, 8, 14, 16, 20, 22}, {6, 10,
14, 16, 18, 22}, {6, 10, 14, 17, 18, 22} and {8, 13, 16, 18, 20, 22}. They are Phase 21's block E21_P20 (set file in
ledger entry 642, SHA-256 c506cd5a186abbf7...), which started at 17:05:35 UTC on 8 December. Phase 21 decided all 19,
each ALL_REFUTED with an LRAT proof verified by lrat-check (tier checked 19, one-solver 0; summarize21 final report of
12 December, strata['38'].phase21_p20), so that every representative of stratum 38 is decided with the rows of Phases 20
and 21. Its statement follows Phase 20's conditions with Phase 21's rows added (PREREG_phase21.md Section 7) and is
recorded with Phase 21's result (entry 643, corrected by entry 644), flagged for its 7 cegar-class closures of Phase 20
and the 6 cegar-class rows of E21_P20.

Complete after Phase 20: block T and the strata 27 to 37; with Phase 21's E21_P20 also stratum 38. Strata 39 to 42 were
run only as controls; their 2,904, 1,522, 570 and 80 sets without a row are Phase 21's, which completed all four
(entries 643 and 644).

Programme rule (PREREG_phase20.md): not met, because stratum 38 is incomplete within Phase 20 and the strata 37 and 38
use 8 closures of the unchecked cegar class (1 of Phase 17 at s = 37, 7 of Phase 20 at s = 38). Its other conditions
held: TC passed, G20 passed at s = 37 and 38, no disagreement, no hit, no veto. After Phase 21 decided stratum 38, the
rule stays not met because of 14 cegar-class rows in S37 and S38: 1 Phase 17 closure in S37 (an E17_T closure), 7 Phase
20 closures in S38 and 6 rows of E21_P20 in S38. Phase 21's checks of earlier closures (PREREG_phase21.md Section 7)
re-checked the 8 closures with proofs of the formulas rebuilt from their rows (core clauses kept, no cegar rerun), and
the 6 E21_P20 rows have checked proofs, but none of these proofs checks the cegar step that produced the cores, so the
class remains unchecked and the flags stand (entries 643 and 644). The E17_T closure at s = 37 also belongs to block T's
statement, which Phase 17 issued before the time rule existed (entry 644).